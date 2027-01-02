---
tags: [combat, data-driven, move-data, frame-data, luau, types, table-freeze, modulescript, schema]
source_confidence: medium (table.freeze / table.clone semantics from the Luau library docs; require-by-string from the LihFolk vault citing Roblox docs; fighting-game and Unreal storage from public docs and wiki tables; schema is ours; the pure modules ran under Lune 0.10.5 on 2026-11-05 but were NOT type-checked or run in Studio)
updated: 2026-11-05
---
# Move Data Schema

> [!tldr]
> - Every move is **one typed record** in a shared ModuleScript under `ReplicatedStorage/Combat/MoveData/`. Server, client, dummies, the budget test and the patch-note tool all read the same record. Code never holds a move number.
> - Keep the record **pure data**: numbers, strings, booleans and plain tables. Write vectors as `{ x, y, z }` records, not `Vector3`. Then the same file round-trips through CSV/JSON, runs under **Lune** in CI, and diffs cleanly. Convert to `Vector3`/`CFrame` once at load (`MoveRuntime`).
> - All times are **seconds from cast start at the move's base playback speed** (`anim.speed`, usually 1); attack-speed buffs divide them further at runtime. Recovery is written **per outcome** (hit / block / whiff). Each hit names its **animation marker**, so [[Validating Move Data at Startup]] can check marker time = data time.
> - **Freeze deeply.** `table.freeze` is shallow and errors on a table that is already frozen. A recursive `deepFreeze` that skips frozen tables makes the whole move tree read-only, so a stray `def.damage *= 2` errors instead of buffing the move for everyone on that server. Live changes make a **new** frozen table ([[Live Tuning and Balance Configs]]).
> - Fighting games store the same thing: per-move rows of startup / active / recovery / on-hit / on-block / cancels / damage (SF6, Guilty Gear wikis). Unreal stores it as a **DataTable**: a row struct, a `Name` key column, CSV/JSON import. Copy the shape; write seconds, not 60 fps frames.

Labels: **[Docs]** official docs · **[Wiki]** community frame-data wikis · **[LihFolk]** LihFolk vault · **[Ran]** executed under Lune here · **[Ours]** our design · **[Unverified]**.

## 1. Where the data lives

| Item | Location | Why |
|---|---|---|
| Types, validator, overrides, `deepFreeze`, generated `Moves` | `ReplicatedStorage/Combat/MoveData/` (a **Folder** of sibling ModuleScripts) | Client needs startup, hooks and windows for prediction and VFX; server needs everything. One copy. |
| Live registry (current frozen table, version, override source) | `ServerScriptService/Combat/MoveRegistry` | Only the server decides which numbers are live |
| Anti-cheat thresholds, rate limits, reward values | `ServerStorage` | Anything in ReplicatedStorage is readable by exploiters. Frame data being public is fine (fighting games publish it); detection thresholds are not |
| Sheet / CSV, exporter, snapshots | Git repo (`data/`, `tools/`) | Every balance change gets a diff and an author ([[Spreadsheet to Luau Move Data Pipeline]]) |

Sibling modules use **require-by-string**: `require("./MoveTypes")` starts at `script.Parent` in Roblox and at the file's folder in Lune, so the same file works in both. It is non-blocking: if the target has not replicated yet on a client, it errors instead of waiting. Require these modules after the folder exists (or from server code). **[LihFolk, citing Docs]**

Don't make `Moves` a ModuleScript with child modules unless you switch to `@self/` paths: `./` in a module points at its *parent*, not its children. **[LihFolk]**

## 2. The types (strict Luau) [Ours, Ran under Lune, not type-checked]

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/MoveTypes.luau
-- Pure data types: no Roblox datatypes, so the file runs under Lune and survives JSON round trips.
-- All times are seconds from cast start at the base speed anim.speed (marker time / anim.speed).

export type Vec3 = { x: number, y: number, z: number }
export type Window = { from: number, to: number }

export type Tag =
	"Melee" | "Projectile" | "Parryable" | "Feintable" | "Unblockable"
	| "GuardBreak" | "HyperArmor" | "HitsAirborne" | "Grab"

export type BoxShape = { kind: "Box", size: Vec3, offset: Vec3 }
export type SphereShape = { kind: "Sphere", radius: number, offset: Vec3 }
export type HitShape = BoxShape | SphereShape

export type HitEvent = {
	marker: string,                 -- KeyframeMarker name in the clip ("Hit", "Hit1", ...)
	at: number,                     -- must equal the marker time (validated)
	shape: HitShape,
	damage: number,                 -- % of max HP before combo scaling
	posture: number,                -- posture damage when blocked
	hitstun: number,
	blockstun: number,
	knockback: { strength: number, up: number },
	hooks: { vfx: string, sfx: string }, -- hook ids, resolved by the client FX registry
}

export type CancelRule = { into: { string }, window: Window, onlyOnHit: boolean }

export type MoveDef = {
	id: string,
	name: string,
	schema: number,                 -- bump when the shape changes; validator rejects old rows
	anim: { id: string, speed: number },
	startup: number,
	recovery: { hit: number, block: number, whiff: number },
	cooldown: number,
	cost: { stamina: number },
	maxRange: number,               -- server aim clamp
	tags: { Tag },
	hits: { HitEvent },
	cancels: { CancelRule },
	windows: { feint: Window?, armor: Window?, iframes: Window? },
}

local MoveTypes = {
	SCHEMA = 1,
	TAGS = {
		Melee = true, Projectile = true, Parryable = true, Feintable = true, Unblockable = true,
		GuardBreak = true, HyperArmor = true, HitsAirborne = true, Grab = true,
	} :: { [string]: boolean },
}

return MoveTypes
```

Design choices:
- **Tags as an array of literals**, not booleans scattered across the record. They export as `Melee|Parryable` in a CSV cell and are checked against `TAGS`. Build a set at load if you look them up per hit.
- **Windows are absolute** (`from`/`to` from cast start), never durations chained off each other, so moving one window doesn't shift the rest.
- **Startup = first hit time.** Store `startup` explicitly anyway: it is what designers read, and the validator checks that it equals `hits[1].at`.
- **Hooks are ids, not asset ids.** `vfx = "sable_palm_burst"` maps to an effect in the client FX library ([[Building an Effect Library]]). Re-skinning a move never touches balance data. Name hooks by marker, not by effect ([[Markers for Hitboxes and VFX]]).
- **Schema 2 is only a proposal.** The fields other notes have asked for (mana/Ether cost, dash movement, interruptible flag, status on hit, on-confirm branch, scaling group, armor and invuln records, registry-key `anim`, height tag) are collected in [[Move Data Schema v2 Proposal]], awaiting a decision. The types above stay schema 1 until then.
- Revised 2026-11-05: the example record (section 3) now matches the sheet. Gale Step is not feintable, so it has no `Feintable` tag and `windows = {}` (it showed the old 0–0.2 feint window). It was edited by hand to match the sample CSV and not regenerated ([[Move Sheet Template]]).
- This is a richer cousin of `AbilityDef` in [[Ability Framework]] and the data row in [[Move Sheet Template]]. Migrate those to `MoveDef` rather than keeping two shapes.

## 3. Example record (generated, Sable's Gale Step) [Ran]

Generated by the exporter from the sheet values in [[Move Sheet Template]]. Keys are sorted, so diffs stay small.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Moves.luau
-- GENERATED by tools/export_moves.py from data/moves.csv + data/hits.csv. Do not edit by hand.
local MoveTypes = require("./MoveTypes")

local Moves: { [string]: MoveTypes.MoveDef } = {
	sable_gale_step = {
		anim = { id = "rbxassetid://1000001", speed = 1 },  -- placeholder id
		cancels = {
			{ into = { "sable_cyclone" }, onlyOnHit = true, window = { from = 0.4, to = 0.7 } },
		},
		cooldown = 11,
		cost = { stamina = 0 },
		hits = {
			{
				at = 0.3, blockstun = 0.2, damage = 6, hitstun = 0.75, posture = 15,
				hooks = { sfx = "palm_crack", vfx = "sable_palm_burst" },
				knockback = { strength = 20, up = 0 },
				marker = "Hit",
				shape = { kind = "Box", offset = { x = 0, y = 0, z = -2.5 }, size = { x = 5, y = 6, z = 5 } },
			},
		},
		id = "sable_gale_step",
		maxRange = 14,
		name = "Gale Step",
		recovery = { block = 0.55, hit = 0.25, whiff = 0.6 },
		schema = 1,
		startup = 0.3,
		tags = { "Melee", "Parryable" },
		windows = {},
	},
	-- sable_cyclone, sable_downburst ...
}

return Moves
```

(The real generator writes one field per line; it is compacted here for reading.)

## 4. Freezing [Docs + Ran]

What the Luau library docs say **[Docs]**:
- `table.freeze(t)` freezes **in place** and returns the same table. Later writes, or setting its metatable, raise an error.
- It is **shallow**: nested tables, keys, values and the metatable keep their own state.
- It **errors** if the table is already frozen or has a protected metatable.
- `table.clone(t)` returns a **shallow, unfrozen** copy (same metatable). Nested tables are still the frozen originals.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/DeepFreeze.luau
-- table.freeze is shallow and errors on an already-frozen table, so walk and skip frozen ones.
local function deepFreeze<T>(t: T): T
	if type(t) == "table" and not table.isfrozen(t :: any) then
		for _, v in t :: any do
			deepFreeze(v)
		end
		table.freeze(t :: any)
	end
	return t
end

return deepFreeze
```

Under Lune: writing `frozen.sable_cyclone.hits[2].damage = 99` errored, re-freezing a frozen tree did not, and `table.clone` of a frozen move was writable at the top level while its `recovery` table stayed frozen. **[Ran]**

Freeze at the registry, not in the generated file. The registry validates first, then freezes, then publishes. Tests can then copy and break the raw data.

## 5. Runtime form (Roblox only) [Ours, UNTESTED]

Combat code wants `Vector3` and `CFrame`. Compile once per data version, not per swing.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/MoveRuntime.luau  (UNTESTED sketch, not run in Studio)
local MoveTypes = require("./MoveTypes")
local deepFreeze = require("./DeepFreeze")

export type RuntimeHit = {
	src: MoveTypes.HitEvent,
	offset: CFrame,
	size: Vector3?,    -- Box
	radius: number?,   -- Sphere
}
export type RuntimeMove = { def: MoveTypes.MoveDef, hits: { RuntimeHit }, tagSet: { [string]: boolean } }

local function v3(v: MoveTypes.Vec3): Vector3
	return Vector3.new(v.x, v.y, v.z)
end

local MoveRuntime = {}

function MoveRuntime.compile(moves: { [string]: MoveTypes.MoveDef }): { [string]: RuntimeMove }
	local out: { [string]: RuntimeMove } = {}
	for id, def in moves do
		local hits: { RuntimeHit } = {}
		for _, h in def.hits do
			local shape = h.shape
			table.insert(hits, {
				src = h,
				offset = CFrame.new(v3(shape.offset)),
				size = if shape.kind == "Box" then v3(shape.size) else nil,
				radius = if shape.kind == "Sphere" then shape.radius else nil,
			})
		end
		local tagSet = {}
		for _, t in def.tags do
			tagSet[t] = true
		end
		out[id] = { def = def, hits = hits, tagSet = tagSet }
	end
	return deepFreeze(out)
end

return MoveRuntime
```

At cast time the runner captures `local move = registry.current[id]` **once** and uses that reference until the move ends. A live update mid-swing then can't change a hit that is already scheduled. Server hit time = `hit.at / speedMultiplier − latencyLead` ([[Hit Timing - Markers vs Timers]]).

## 6. How other games store frame data

| Source | Storage | Fields | Borrow |
|---|---|---|---|
| Street Fighter 6 wiki tables **[Wiki]** | One row per move | input, damage, startup, active, recovery, total, hit advantage, block advantage, guard, cancel, hit-confirm window | Per-outcome advantage columns. Startup **counts the first active frame**: a Juri row reads 17 / 3 / 27 with total 46 (17 + 3 + 27 − 1). Our `startup = hits[1].at` already means "time until the hit exists" |
| Guilty Gear / Dustloop style **[Wiki]** | Same, plus level, proration, invulnerability ranges, hitstop | Invuln as frame ranges ("1-9 Strike") | Our `windows.iframes` / `windows.armor` are the same idea in seconds |
| Unreal DataTable **[Docs]** | `USTRUCT` deriving `FTableRowBase`; the first column `Name` is the row key; CSV or JSON import, matched to struct field names; **Reimport** from the source file | Any property, including soft asset references | Stable key column; the struct as the schema; reimport, never hand-edit. Epic warns not to cache rows beyond local scope, which matches our "new table per update" rule |
| Unreal CurveTable **[Docs]** | Float rows with X columns, interpolated | Scaling curves | A combo-scaling curve or a damage-by-level curve belongs in a curve table, not in each move |

We use seconds because Roblox has no fixed simulation tick for our combat. 60 fps frame numbers copied into data lose precision once they're turned into `task.delay` calls ([[Combat Balancing Numbers]]).

## Common mistakes
- `Vector3`/`CFrame`/`Enum` values inside the data. Then it can't be exported, diffed or tested outside Roblox.
- Freezing only the top table. `Moves.gale.hits[1].damage = 99` still works.
- Calling `table.freeze` on something already frozen (it errors). Use `deepFreeze`, which checks `table.isfrozen`.
- Mutating the live table to tune ("just set damage in the command bar"). Every in-flight cast and every client prediction drifts. Build a new frozen table and swap the reference.
- One recovery number for every outcome. On-block punishes can't be computed.
- Durations chained (`activeEnd = startup + active`), so one edit shifts every later window.
- Display names as keys. Use stable snake_case ids. Renames then don't break saves, analytics or cancel references.
- Detection thresholds or server-only secrets in ReplicatedStorage next to the move data.
- `Moves` as a module with children while using `./` requires (resolves to the parent).

## Checklist
- [ ] `MoveTypes` is the one shape; `AbilityDef` and the sheet row are migrated to it.
- [ ] Data is pure (no Roblox datatypes); vectors are `{ x, y, z }`.
- [ ] Times are in seconds at the base speed; recovery is per outcome; windows are absolute.
- [ ] Every hit names its marker; `startup == hits[1].at`.
- [ ] Registry validates, then `deepFreeze`s, then publishes; runtime compile cached per version.
- [ ] Casts capture the move reference once.
- [ ] `schema` field bumped on shape changes.

## Sources
- [Luau library: table.freeze / isfrozen / clone](https://luau.org/library) (shallow, in place, errors on already-frozen; clone is shallow and unfrozen)
- [Roblox docs: table library](https://create.roblox.com/docs/reference/engine/libraries/table)
- [Unreal Engine: Data Driven Gameplay Elements](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine) (DataTable, CurveTable, import, reimport)
- SuperCombo SF6 frame-data tables (column names and the Juri 17/3/27/46 row, read via search result snippets; the wiki itself blocked automated reads on 2026-11-05)
- LihFolk Vault V2: Data and Config Pipeline - Spreadsheets to Game (ids as keys, typed generated modules, `table.freeze`, 200k source cap); Module Scripts and Requiring (require-by-string rules)
- Run log: the pure modules and two spec files ran under Lune 0.10.5 on 2026-11-05 (8 tests passed)

Related: [[Move Data Schema v2 Proposal]] · [[Validating Move Data at Startup]] · [[Live Tuning and Balance Configs]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Ability Framework]] · [[Move Sheet Template]] · [[Combat Architecture Overview]] · [[Combat Systems MOC]]
