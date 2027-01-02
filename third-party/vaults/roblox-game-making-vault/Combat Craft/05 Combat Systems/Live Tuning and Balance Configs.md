---
tags: [combat, data-driven, move-data, live-ops, configservice, experience-configs, open-cloud, attributes, hot-reload, balance, tooling]
source_confidence: medium (ConfigService and the Open Cloud configs endpoints from the Roblox docs read 2026-11-05, endpoints marked Beta; override module and its spec ran under Lune 0.10.5; the registry, dev panel and hot-reload code are UNTESTED in Studio)
updated: 2026-11-05
---
# Live Tuning and Balance Configs

> [!tldr]
> - Use **four speeds of change**, each with one tool: **Studio session** (attributes dev panel, instant), **one live server** (`ConfigService:SetTestingValue`, from the server console), **every live server without republishing** (experience configs: a JSON `move_overrides` value), and the **real patch** (edit the sheet, regenerate, publish). Overrides are temporary; fold them back into the sheet in the next publish.
> - All four feed **one pure function**: `MoveOverrides.apply(base, overrides)`. It writes numbers only, into fields that already exist, then runs the full validator. It is **all-or-nothing**: a bad patch is rejected and the previous table stays live. Under Lune it applied a valid patch without touching the frozen base and rejected unknown moves, non-number fields and a startup change that wasn't matched by the hit time.
> - **Never mutate the live table.** Build a new frozen table, bump a version, swap the reference. Casts already running keep the move they captured at start ([[Move Data Schema]]).
> - Experience configs: strings, numbers, booleans and **JSON (up to 100,000 characters)**, up to 1,000 configs. Changes are **staged**, then published (live in about 15 s–1 min; clients can take minutes). Snapshots **don't update on their own**: `UpdateAvailable` fires, and you call `Refresh()` when it suits you. **Server only.** Open Cloud has Beta endpoints to edit the draft and publish it from a script.
> - Clients must predict with the same numbers. Replicate the override JSON and version (an attribute on the MoveData folder) and run the same `apply` on the client. The server stays authoritative when versions briefly disagree.

Labels: **[Docs]** · **[LihFolk]** · **[Ran]** · **[Ours]** · **[Unverified]**.

## 1. Which tool for which change

| Need | Tool | Reach | Latency | Persistence |
|---|---|---|---|---|
| Feel out a number while playtesting | Attributes dev panel (Studio only) | Your Studio session | Instant | None; copy the values to the sheet |
| Reload an edited data module without restarting | Clone-require | Edit mode, plugins, command bar | Instant | The module itself |
| Try a change on one live server | `ConfigService:SetTestingValue(key, value)` from the server Developer Console | That server only | Instant (fires `UpdateAvailable`) | Until `ClearTestingValue` or shutdown **[Docs]** |
| Hotfix a broken move on every server | Experience config `move_overrides` (JSON) or `disabled_moves` | All servers | ~15 s–1 min publish; your refresh policy on top **[Docs]** | Until removed |
| Normal balance patch | Sheet → exporter → publish | New servers | A publish | Permanent, with patch notes ([[Spreadsheet to Luau Move Data Pipeline]]) |

Rule: an override older than one patch is a bug. Fold it into the sheet and delete it, or the baked data and the live game drift apart.

## 2. The override function [Ours, Ran under Lune]

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/MoveOverrides.luau
-- Applies numeric overrides { [moveId]: { ["hits.1.damage"] = 5.5 } } on top of frozen base data.
-- Pure: same code for Studio attributes, ConfigService JSON and tests. All-or-nothing.
local MoveTypes = require("./MoveTypes")
local MoveValidator = require("./MoveValidator")
local deepFreeze = require("./DeepFreeze")
type Moves = { [string]: MoveTypes.MoveDef }

local function deepCopy(t: any): any
	if type(t) ~= "table" then
		return t
	end
	local out = {}
	for k, v in t do
		out[k] = deepCopy(v)
	end
	return out
end

local MoveOverrides = {}

-- Accepts "." or "_" as the separator ("hits_1_damage" fits attribute naming rules).
function MoveOverrides.apply(base: Moves, overrides: { [string]: { [string]: number } }): (Moves?, { string })
	local errs: { string } = {}
	local result: { [string]: any } = table.clone(base) -- shallow: untouched moves stay shared and frozen
	for moveId, fields in overrides do
		if not base[moveId] then
			table.insert(errs, `override for unknown move {moveId}`)
			continue
		end
		local move = deepCopy(base[moveId])
		for path, value in fields do
			if type(value) ~= "number" or value ~= value then
				table.insert(errs, `{moveId}.{path}: value must be a number`)
				continue
			end
			local dotted = string.gsub(path, "_", ".") -- gsub returns two values; keep the string only
			local parts = string.split(dotted, ".")
			local node: any = move
			for i = 1, #parts - 1 do
				local key: any = tonumber(parts[i]) or parts[i]
				node = if type(node) == "table" then node[key] else nil
			end
			local leaf: any = tonumber(parts[#parts]) or parts[#parts]
			if type(node) ~= "table" or type(node[leaf]) ~= "number" then
				table.insert(errs, `{moveId}.{path}: not an existing number field`)
				continue
			end
			node[leaf] = value
		end
		result[moveId] = move
	end
	if #errs == 0 then
		for _, e in MoveValidator.validate(result) do
			table.insert(errs, e)
		end
	end
	if #errs > 0 then
		return nil, errs -- caller keeps the previous data
	end
	return deepFreeze(result), errs
end

return MoveOverrides
```

Lune results on 2026-11-05 **[Ran]**:
- `{ sable_gale_step = { ["hits.1.damage"] = 5.5, cooldown = 12 }, sable_cyclone = { hits_3_knockback_up = 50 } }` applied. The base kept damage 6, the untouched `sable_downburst` was the same (shared) table, and the result was frozen.
- `sable_nope`, `anim.id = 5` (a string field) and `hits.9.damage` were all rejected, and nothing applied.
- `startup = 0.25` alone was rejected (`first hit at 0.3 but startup is 0.25`). `startup` together with `hits.1.at` passed. **Re-timing a move live means moving the hit too**, and the animation won't match until the next publish. Prefer damage, posture, stun, cooldown and size changes live; leave timing for patches.
- Range errors (damage 500) are reported only after the path errors are fixed, because the validator runs only on a structurally clean patch.

Field names in the schema are camelCase with no underscores, which is what makes `_` safe as a separator. A move id like `sable_gale_step` is never part of a path, because the override table is keyed by move id first.

## 3. Server registry with experience configs [UNTESTED]

```lua
--!strict
-- ServerScriptService/Combat/MoveRegistry.luau  (UNTESTED sketch, not run in Studio)
local ConfigService = game:GetService("ConfigService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoveData = ReplicatedStorage.Combat.MoveData
local MoveTypes = require(MoveData.MoveTypes)
local MoveOverrides = require(MoveData.MoveOverrides)
local MoveValidator = require(MoveData.MoveValidator)
local deepFreeze = require(MoveData.DeepFreeze)

type Moves = { [string]: MoveTypes.MoveDef }

local KEY = "move_overrides"           -- JSON config: { "sable_gale_step": { "hits.1.damage": 5.5 } }
local KILL_KEY = "disabled_moves"      -- JSON config: [ "sable_downburst" ]

local base: Moves = require(MoveData.Moves)
local errs = MoveValidator.validate(base)
if #errs > 0 then
	error("[MoveRegistry] base data invalid:\n" .. table.concat(errs, "\n")) -- CI should have caught it
end
base = deepFreeze(base)

local Registry = {
	current = base,
	version = "base",
	disabled = {} :: { [string]: boolean },
}

local function publish(moves: Moves, rawJson: string, version: string)
	Registry.current = moves
	Registry.version = version
	-- Clients rebuild the same table with MoveOverrides.apply for prediction.
	MoveData:SetAttribute("OverridesJson", rawJson)
	MoveData:SetAttribute("DataVersion", version)
end

local function applySnapshot(snap: ConfigSnapshot)
	-- Kill switches first, independent of whether the numeric overrides are valid.
	local kill = snap:GetValue(KILL_KEY)
	local disabled = {}
	if typeof(kill) == "table" then
		for _, id in kill do
			if typeof(id) == "string" then disabled[id] = true end
		end
	end
	Registry.disabled = disabled
	MoveData:SetAttribute("DisabledJson", HttpService:JSONEncode(kill or {}))

	local raw = snap:GetValue(KEY)
	local json = if typeof(raw) == "string" then raw else "{}"
	-- JSON configs may come back already decoded; check what GetValue returns for a JSON config.
	local overrides: any = if typeof(raw) == "table" then raw else nil
	if overrides == nil then
		local ok, decoded = pcall(HttpService.JSONDecode, HttpService, json)
		overrides = if ok and typeof(decoded) == "table" then decoded else nil
	else
		json = HttpService:JSONEncode(overrides)
	end
	if overrides == nil then
		warn("[MoveRegistry] move_overrides is not valid JSON; keeping current data")
		return
	end
	local moves, problems = MoveOverrides.apply(base, overrides)
	if not moves then
		warn("[MoveRegistry] overrides rejected:\n" .. table.concat(problems, "\n"))
		return
	end
	publish(moves, json, string.sub(HttpService:GenerateGUID(false), 1, 8))
end

task.spawn(function()
	local ok, snap = pcall(function()
		return ConfigService:GetConfigAsync()
	end)
	if not ok then
		warn("[MoveRegistry] configs unavailable; running base data") -- never block combat
		return
	end
	applySnapshot(snap)
	snap.UpdateAvailable:Connect(function()
		-- Refresh policy: kill switches matter now; numbers apply to casts started after this.
		pcall(function()
			snap:Refresh()
		end)
		applySnapshot(snap)
	end)
end)

return Registry
```

Policy notes:
- **When to apply.** Roblox's own example is to refresh between rounds in competitive games so stats don't change mid-match. **[Docs]** An open-world Deepwoken-style server has no rounds. Kill switches apply immediately. Numbers apply to **new casts**, and a duel in progress sees at most one mid-fight change. If that matters, delay the swap until no player is combat-tagged, with a cap (say 60 s). **[Ours]**
- **What may be overridden.** Only numbers, only existing fields, always validated. Flags and kill switches are separate keys with their own parsing. Don't allow structural changes (new hits, new tags) live; ship those in a publish.
- **Size.** A JSON config holds up to 100,000 characters. **[Docs]** Overrides should be tiny; if they're not, it's a patch.
- **Version on telemetry.** Log `Registry.version` on every combat analytics event, so balance data from before and after a hotfix doesn't mix ([[Power Budget and Kit Balancing]]). **[LihFolk]**
- **Clients.** `ConfigService` errors on the client **[Docs]**, so the server forwards only the override JSON, never the whole snapshot (it could leak unreleased flags **[LihFolk]**). An attribute string is the simplest carrier. A RemoteEvent works too.
- The doc on `GetValue` for a JSON config wasn't explicit about whether it returns a string or a decoded table. The sketch handles both. Check it in Studio. **[Unverified]**

### Publishing configs from a script (Open Cloud, Beta) [Docs]

Base host `apis.roblox.com`, prefix `/creator-configs-public-api/v1/configs/universes/{universeId}/repositories/{repository}`:

| Method | Path suffix | Does |
|---|---|---|
| GET | (none) | Published values |
| GET | `/full` | Values with metadata |
| GET / PATCH | `/draft` | Read / partially update the draft (staged values) |
| PUT | `/draft:overwrite` | Replace the whole draft |
| DELETE | `/draft` | Reset the draft |
| POST | `/publish` | Publish the draft |
| GET | `/revisions` | History |
| POST | `/revisions/{revisionId}/restore` | Stage a revert |

Auth methods listed: API key, OAuth 2.0, cookie, HttpService. The page names no scopes, so check the API-key permission list when you create the key. A balance tool can PATCH the draft with `move_overrides`, then a human presses Publish in Creator Hub or Studio (**File > Open Configs**). Keep the human step for combat numbers. The **History** view shows author, time, message and before/after values, and **Restore** stages an old value. **[Docs]**

## 4. Studio dev panel with attributes [UNTESTED]

Fastest loop while playtesting: one `Configuration` per move under `ServerStorage/MoveTuning`, one attribute per tunable path. Edit them in the Properties window on the **server** view during a playtest.

```lua
--!strict
-- ServerScriptService/Combat/MoveTuningPanel.server.luau  (UNTESTED; Studio only)
local RunService = game:GetService("RunService")
if not RunService:IsStudio() then return end

local ServerStorage = game:GetService("ServerStorage")
local HttpService = game:GetService("HttpService")
local Registry = require(script.Parent.MoveRegistry)
local MoveOverrides = require(game:GetService("ReplicatedStorage").Combat.MoveData.MoveOverrides)

local TUNABLE = { "cooldown", "startup", "recovery_hit", "recovery_block", "recovery_whiff",
	"hits_1_at", "hits_1_damage", "hits_1_posture", "hits_1_hitstun", "hits_1_blockstun" }

local root = Instance.new("Folder")
root.Name = "MoveTuning"
root.Parent = ServerStorage

local base = Registry.current
local function rebuild()
	local overrides: { [string]: { [string]: number } } = {}
	for _, cfg in root:GetChildren() do
		for name, value in cfg:GetAttributes() do
			if typeof(value) == "number" then
				overrides[cfg.Name] = overrides[cfg.Name] or {}
				overrides[cfg.Name][name] = value
			end
		end
	end
	local moves, errs = MoveOverrides.apply(base, overrides)
	if moves then
		Registry.current = moves
		print("[Tuning] applied:", HttpService:JSONEncode(overrides)) -- paste into the sheet later
	else
		warn("[Tuning] rejected:\n" .. table.concat(errs, "\n"))
	end
end

for id, def in base do
	local cfg = Instance.new("Configuration")
	cfg.Name = id
	for _, path in TUNABLE do
		local node: any = def
		for part in string.gmatch(path, "[^_]+") do
			node = if type(node) == "table" then node[tonumber(part) or part] else nil
		end
		if typeof(node) == "number" then
			cfg:SetAttribute(path, node)
		end
	end
	cfg.AttributeChanged:Connect(rebuild)
	cfg.Parent = root
end
```

- Attribute names are commonly limited to letters, digits and underscores (100 characters max, no `RBX` prefix), which is why paths use `_`. The current docs pages don't state this, so expect `SetAttribute` to error if a name breaks the rule. **[Unverified]**
- The client's copy isn't updated by this panel. For feel testing in Play Solo that's usually fine. For prediction tests, call the registry's `publish` instead of setting `current` directly.
- Pair it with the dummy readouts in [[Training Dummies for Combat Testing]]: change hitstun, watch the true-combo gap turn green.

## 5. Hot-reloading a data module (clone-require)

`require` caches per module instance, so editing the source and requiring again returns the old table. The LihFolk pattern: clone the ModuleScript **beside the original** (so relative requires still resolve), require the clone, then destroy it. **[LihFolk]**

```lua
-- Command bar or plugin (UNTESTED here): read the current source of Moves without the require cache.
local folder = game.ReplicatedStorage.Combat.MoveData
local probe = folder.Moves:Clone()
probe.Name = "Moves_Probe"
probe.Parent = folder                 -- same folder, so require("./MoveTypes") inside still resolves
local ok, fresh = pcall(require, probe)
probe:Destroy()
print(ok, ok and #require(folder.MoveValidator).validate(fresh) or fresh)
```

Use it in Edit mode for tools: validate a module you just regenerated, dump it to JSON, or diff it against the sheet. Whether a script edit made **during** a playtest reaches the running server DataModel depends on Studio's playtest editing behaviour, which wasn't checked here. For in-play tuning use the attribute panel. **[Unverified]**

## Common mistakes
- Mutating `Registry.current.x.damage` from the command bar. In-flight casts, clients and telemetry all disagree.
- Applying a partial patch when one field is bad. Overrides are all-or-nothing.
- Live re-timing of startup or hit times. The animation still shows the old timing; ship those in a publish.
- Treating **staged** config values as live. Only your team in Studio sees them until you publish. **[Docs]**
- Calling `ConfigService` from a LocalScript (it errors), or sending clients the whole snapshot.
- Refreshing the snapshot and forgetting to replicate the new numbers to clients, so prediction drifts.
- Overrides that live for months. Fold them into the sheet each patch.
- Blocking server start on `GetConfigAsync`. Run on base data and apply overrides when they arrive.
- No version on analytics events, so a hotfix's effect can't be measured.
- Dev panel code that isn't gated by `RunService:IsStudio()`.

## Checklist
- [ ] One pure `MoveOverrides.apply`, validated, all-or-nothing, numbers only.
- [ ] Registry swaps frozen tables and bumps a version; casts capture their move once.
- [ ] Experience configs `move_overrides` (JSON) and `disabled_moves` created; refresh policy written down.
- [ ] Overrides and version replicated to clients; clients run the same `apply`.
- [ ] Version logged on combat telemetry.
- [ ] Studio attribute panel gated to Studio; output pasted back into the sheet.
- [ ] Override audit each patch: fold in or delete.

## Sources
- Roblox docs: [Experience configs](https://create.roblox.com/docs/production/configs) (value types, 100,000-character strings/JSON, 1,000 configs, staging, publish timings, snapshots and `Refresh`, `SetTestingValue`, server only) · [Open Cloud: Configs](https://create.roblox.com/docs/cloud/reference/features/configs) (Beta draft/publish/revisions endpoints) · [ConfigService](https://create.roblox.com/docs/reference/engine/classes/ConfigService)
- [Luau library: table.clone / table.freeze](https://luau.org/library)
- LihFolk Vault V2: Global State and Live Config (refresh policy, client leakage, testing values); Data and Config Pipeline - Spreadsheets to Game (clone-require, kill switches); Feature Flags and Staged Rollouts
- Run log: `MoveOverrides.spec.luau` under Lune 0.10.5, 2026-11-05, 3/3 passed

Related: [[Move Data Schema]] · [[Validating Move Data at Startup]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Power Budget and Kit Balancing]] · [[Training Dummies for Combat Testing]] · [[Combat Systems MOC]]
