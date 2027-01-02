---
tags: [combat, data-driven, move-data, validation, testing, lune, jest-lua, testez, animationclipprovider, ci]
source_confidence: medium (validator and specs ran under Lune 0.10.5 on 2026-11-05; Roblox API facts from the docs and the vault's checked notes; Jest-Lua details from the LihFolk vault citing the library docs; the Studio boot code and the Jest spec are UNTESTED)
updated: 2026-11-05
---
# Validating Move Data at Startup

> [!tldr]
> - Check move data in **three layers**, cheapest first: **(1) export time** (CSV types, ranges, references, in Python, before a file is written), **(2) pure invariants** (the same Luau `MoveValidator` runs under **Lune in CI** and at **server start**), **(3) engine checks at server start** (marker times through `AnimationClipProvider`, asset ids exist and have the right type).
> - **What fails hard and what only warns:** pure-invariant failures fail CI, and in Studio they `error`. On a live server they **disable the broken move** rather than all of combat. Marker mismatches and asset-fetch failures only **warn**: the data stays authoritative and a web hiccup must never change hit timing.
> - The invariants that catch real bugs: `startup == hits[1].at`; hits sorted, marker names unique; feint closes before the first hit; every window has `from ≤ to`; cancel targets exist; tags known and not contradictory (Unblockable + GuardBreak); NaN/inf rejected; sanity ranges per field.
> - Under Lune, the validator passed the shipped data and caught all three injected bugs (re-timed startup, typo in a cancel target, NaN damage). It runs in milliseconds, so put it on every push.
> - Pure modules are the price of fast tests: no `game`, no `Vector3` in the data ([[Move Data Schema]]). Jest-Lua and TestEZ cover the engine-facing parts inside Studio.

Revised 2026-11-05: marker-vs-data rule written down: `at` stays in raw seconds (not snapped to 1/60 s), markers sit on ceil(at × 60), and the engine check accepts ±1 frame (`TOLERANCE = 1/60`, plus 1e-6 for float error); marker names are the row's `hits[i].marker` (`Hit`, `Hit1`, `Hit2`) with the hit index as Value ([[Markers for Hitboxes and VFX]], inconsistency 7 in [[Styl Weapon Recipe Book]]).

Labels: **[Docs]** · **[LihFolk]** · **[Ran]** executed under Lune here · **[Ours]** · **[Unverified]**.

## 1. The three layers

| Layer | Where it runs | Catches | On failure |
|---|---|---|---|
| Export | `tools/export_moves.py` on the CSV ([[Spreadsheet to Luau Move Data Pipeline]]) | Bad types, empty cells, out-of-range numbers, unknown tags, duplicate ids, hits for unknown moves, bad asset-id format | Nothing is written; exit code 1 |
| Pure invariants | `MoveValidator` under Lune (CI) **and** at server boot | Cross-field rules, re-timing drift, cancel graph, NaN from hand edits or overrides | CI red. Studio: `error`. Live: move disabled + alert |
| Engine | Server boot, in the background | Marker time ≠ data time, clip not loadable (permissions), asset id deleted or the wrong type | `warn` + analytics/log; never blocks combat |
| Client (dev builds) | Training room, `ContentProvider:PreloadAsync` with a callback | Sounds and textures that fail to fetch for players | Debug overlay |

Overrides from live tuning go through the **same** pure validator before they apply ([[Live Tuning and Balance Configs]]).

## 2. The pure validator [Ours, Ran under Lune]

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/MoveValidator.luau
-- Pure checks (no engine calls): runs under Lune in CI and at server start in Roblox.
local MoveTypes = require("./MoveTypes")
type MoveDef = MoveTypes.MoveDef

local EPS = 1e-6

-- Sanity ranges (rule of thumb for a Deepwoken-paced game; tune to your baseline).
local RANGES: { [string]: { number } } = {
	startup = { 0.05, 1.5 }, recovery = { 0, 2.5 }, cooldown = { 0, 120 }, maxRange = { 0, 200 },
	speed = { 0.25, 3 }, damage = { 0, 60 }, posture = { 0, 100 }, hitstun = { 0, 3 }, blockstun = { 0, 2 },
}

local MoveValidator = {}

local function finite(x: number): boolean
	return x == x and x > -math.huge and x < math.huge
end

function MoveValidator.validate(moves: { [string]: MoveDef }): { string }
	local errs: { string } = {}
	local function bad(id: string, msg: string)
		table.insert(errs, `{id}: {msg}`)
	end
	local function range(id: string, field: string, key: string, v: number)
		local r = RANGES[key]
		if not finite(v) then
			bad(id, `{field} is not a finite number`)
		elseif r and (v < r[1] or v > r[2]) then
			bad(id, `{field}={v} outside [{r[1]}, {r[2]}]`)
		end
	end

	for key, m in moves do
		local id = m.id
		if key ~= id then bad(key, `key does not match id {id}`) end
		if m.schema ~= MoveTypes.SCHEMA then bad(id, `schema {m.schema}, expected {MoveTypes.SCHEMA}`) end
		if not string.match(m.anim.id, "^rbxassetid://%d+$") then bad(id, "anim.id must be rbxassetid://<digits>") end
		range(id, "anim.speed", "speed", m.anim.speed)
		range(id, "startup", "startup", m.startup)
		range(id, "recovery.hit", "recovery", m.recovery.hit)
		range(id, "recovery.block", "recovery", m.recovery.block)
		range(id, "recovery.whiff", "recovery", m.recovery.whiff)
		range(id, "cooldown", "cooldown", m.cooldown)
		range(id, "maxRange", "maxRange", m.maxRange)

		local tagSet: { [string]: boolean } = {}
		for _, tag in m.tags do
			if not MoveTypes.TAGS[tag] then bad(id, `unknown tag {tag}`) end
			tagSet[tag] = true
		end
		if tagSet.Unblockable and tagSet.GuardBreak then bad(id, "Unblockable and GuardBreak together (pick one)") end
		if #m.hits == 0 and not tagSet.Grab then bad(id, "no hits") end

		local last = -math.huge
		local markers: { [string]: boolean } = {}
		for i, h in m.hits do
			local where = `hits[{i}]`
			if h.at < last then bad(id, `{where} not sorted by time`) end
			last = h.at
			if markers[h.marker] then bad(id, `{where} duplicate marker {h.marker}`) end
			markers[h.marker] = true
			range(id, `{where}.damage`, "damage", h.damage)
			range(id, `{where}.posture`, "posture", h.posture)
			range(id, `{where}.hitstun`, "hitstun", h.hitstun)
			range(id, `{where}.blockstun`, "blockstun", h.blockstun)
			if h.shape.kind == "Box" then
				local s = h.shape.size
				if not (s.x > 0 and s.y > 0 and s.z > 0) then bad(id, `{where} box size must be positive`) end
			elseif h.shape.radius <= 0 then
				bad(id, `{where} sphere radius must be positive`)
			end
		end
		if #m.hits > 0 and math.abs(m.hits[1].at - m.startup) > EPS then
			bad(id, `first hit at {m.hits[1].at} but startup is {m.startup}`)
		end

		local feint = m.windows.feint
		if tagSet.Feintable and not feint then bad(id, "Feintable without a feint window") end
		if feint and feint.to >= m.startup then bad(id, "feint window must close before the first hit") end
		for name, w in m.windows :: { [string]: MoveTypes.Window } do
			if w.from > w.to then bad(id, `window {name} has from > to`) end
		end
		if tagSet.HyperArmor and not m.windows.armor then bad(id, "HyperArmor without an armor window") end

		for _, c in m.cancels do
			if c.window.from > c.window.to then bad(id, "cancel window from > to") end
			for _, target in c.into do
				if not moves[target] then bad(id, `cancels into unknown move {target}`) end
			end
		end
	end
	table.sort(errs)
	return errs
end

return MoveValidator
```

(Compacted one-line `if`s for the note. The run copy had them expanded; the logic is the same.)

Add game rules on top as they appear: hitstun minus the gap to the next hit ≥ 0.1 s for true combos (the frame checks in [[Move Sheet Template]]), on-block advantage of every Starter ≤ 0 ([[Move Roles and Counterplay]]), and the kit power budget within ±15% ([[Power Budget and Kit Balancing]]). Keep balance *targets* as warnings, and keep *correctness* rules as errors.

## 3. Unit tests

### Lune (pure data, every push) [Ran]

```lua
--!strict
-- tests/MoveData.spec.luau   run: lune run tests/MoveData.spec.luau
local Moves = require("../src/shared/Combat/MoveData/Moves")
local MoveValidator = require("../src/shared/Combat/MoveData/MoveValidator")
local deepFreeze = require("../src/shared/Combat/MoveData/DeepFreeze")

local failures = 0
local function test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	print(if ok then `PASS {name}` else `FAIL {name}: {err}`)
	if not ok then failures += 1 end
end

local function deepCopy<T>(t: T): T
	if type(t) ~= "table" then return t end
	local out = {}
	for k, v in t :: any do out[k] = deepCopy(v) end
	return out :: any
end

test("shipped data passes validation", function()
	local errs = MoveValidator.validate(Moves)
	assert(#errs == 0, table.concat(errs, "\n"))
end)

test("validator catches broken data", function()
	local broken = deepCopy(Moves)
	broken.sable_gale_step.startup = 0.35                 -- re-timed without moving the hit
	broken.sable_gale_step.cancels[1].into = { "sable_typo" }
	broken.sable_downburst.hits[1].damage = 0 / 0         -- NaN
	local errs = MoveValidator.validate(broken)
	assert(#errs == 3, table.concat(errs, "\n"))
end)

test("deepFreeze makes nested tables read-only", function()
	local frozen = deepFreeze(deepCopy(Moves))
	local ok = pcall(function() (frozen.sable_cyclone.hits[2] :: any).damage = 99 end)
	assert(not ok, "write to a frozen table should error")
end)

if failures > 0 then error(`{failures} failed`) end  -- non-zero exit for CI
```

Run output on 2026-11-05 (paths flattened into one folder for the run): all tests passed; the broken copy reported `first hit at 0.3 but startup is 0.35`, `cancels into unknown move sable_typo` and `hits[1].damage is not a finite number`. **[Ran]**

Lune facts: it runs Luau outside Roblox; modules that touch `game` or Roblox datatypes don't run unless you provide them. That pressure is why the data is pure. **[LihFolk]** `@lune/roblox` can read and write place and model files (`deserializePlace`, `serializeModel`), which is useful for a CI step that checks a built place, but it is not a Roblox runtime. **[Docs]**

### Jest-Lua (inside Studio or a CI Studio) [UNTESTED]

```lua
-- ReplicatedStorage/Tests/MoveData.spec.luau  (UNTESTED; Jest-Lua 3.x style)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local JestGlobals = require(ReplicatedStorage.DevPackages.JestGlobals)
local describe, it, expect = JestGlobals.describe, JestGlobals.it, JestGlobals.expect

local MoveData = ReplicatedStorage.Combat.MoveData
local Moves = require(MoveData.Moves)
local MoveValidator = require(MoveData.MoveValidator)

describe("move data", function()
	it("has no validation errors", function()
		expect(MoveValidator.validate(Moves)).toEqual({}) -- prints the offending lines on failure
	end)
end)
```

Jest-Lua gotchas **[LihFolk, citing library docs]**: nothing is global (require `describe`/`it`/`expect` from JestGlobals in every spec); the runner needs the `FFlagEnableLoadModule` fast flag in `ClientAppSettings.json`; whether it runs under Open Cloud Luau Execution is unverified, so TestEZ or a tiny runner is the safer choice there. Assert `toEqual({})` on an error list instead of asserting inside a loop, so the failure names the move.

**TestEZ** is legacy but needs no flag. The same validator call works inside an `it` block.

## 4. Engine checks at server start [UNTESTED]

```lua
--!strict
-- ServerScriptService/Combat/MoveBootChecks.luau  (UNTESTED sketch, not run in Studio)
local MarketplaceService = game:GetService("MarketplaceService")
local RunService = game:GetService("RunService")
local MarkerAudit = require(script.Parent.MarkerAudit) -- from Server-side Animation Markers and Clip Timing
local MoveTypes = require(game:GetService("ReplicatedStorage").Combat.MoveData.MoveTypes)

local ANIMATION_ASSET_TYPE = Enum.AssetType.Animation.Value -- AssetTypeId is a number
local TOLERANCE = 1 / 60 + 1e-6 -- ±1 frame: data `at` is raw seconds, the marker sits on ceil(at * 60)

local Boot = {}

local function report(msg: string)
	if RunService:IsStudio() then
		warn(`[MoveBoot] {msg}`)
	else
		warn(`[MoveBoot] {msg}`) -- and send to your logging/analytics
	end
end

function Boot.run(moves: { [string]: MoveTypes.MoveDef })
	local seen: { [string]: boolean } = {}
	for id, def in moves do
		local assetId = def.anim.id
		task.spawn(function()
			-- 1. The asset exists and is an animation (not deleted, not a typo'd sound id).
			if not seen[assetId] then
				seen[assetId] = true
				local num = tonumber(string.match(assetId, "%d+"))
				local ok, info = pcall(function()
					return MarketplaceService:GetProductInfoAsync(num :: number, Enum.InfoType.Asset)
				end)
				if not ok then
					report(`{id}: product info failed for {assetId}`)
				elseif (info :: any).AssetTypeId ~= ANIMATION_ASSET_TYPE then
					report(`{id}: {assetId} is AssetTypeId {(info :: any).AssetTypeId}, not an animation`)
				end
			end
			-- 2. The clip is loadable by this experience, and markers match the data.
			local markers = MarkerAudit.read(assetId)
			if not markers then
				report(`{id}: clip not loadable (permissions or web error)`)
				return
			end
			for i, hit in def.hits do
				local times = markers[hit.marker]
				if not times then
					report(`{id}: hit {i} expects marker "{hit.marker}", clip has none`)
				else
					-- data times are at the base speed: marker / anim.speed
					local expected = times[1] / def.anim.speed
					if math.abs(expected - hit.at) > TOLERANCE then
						report(`{id}: hit {i} data {hit.at}s vs marker {expected}s`)
					end
				end
			end
		end)
	end
end

return Boot
```

Notes:
- `MarkerAudit.read` handles both `KeyframeSequence` (`Keyframe:GetMarkers()`, time from `Keyframe.Time`) and `CurveAnimation` (`MarkerCurve:GetMarkers()`). `GetAnimationClipAsync` yields and makes a web call, so cache it per asset and wrap it in `pcall` ([[Server-side Animation Markers and Clip Timing]]). **[Docs]**
- If a marker name repeats (`Hit`, `Hit`), match by index instead of `times[1]`.
- `GetProductInfoAsync` is the current name; `GetProductInfo` is deprecated. **[LihFolk, citing Docs]** It shows the asset exists and its type. It does **not** prove the experience may load it. The clip fetch in step 2 tests that.
- Tolerance of one 60 Hz frame, either side. Data `at` values are raw seconds (0.22 s), not frame / 60, and the marker sits on the first frame at or after them (f14 = 0.233 s), so a correct clip is 0 to 1 frame late. A mismatch over 1/60 s is a real re-time ([[Markers for Hitboxes and VFX]], marker time rule).
- Run this in a dev/staging server and in CI's Studio job. On live servers, sample it (one server in N) to spare web calls.

### Client-side asset check (dev builds)
`ContentProvider:PreloadAsync(ids, callback)` yields and calls the callback as each asset resolves with `(assetId, Enum.AssetFetchStatus)`. Use it in the training room to list every VFX texture and SFX id from the hook registry that fails. **[Docs]** The docs' samples are client-side. Server behaviour isn't documented, so run it on a client. **[Unverified]**

## 5. Boot order on the server [Ours]

1. `require` generated `Moves`.
2. `MoveValidator.validate`. In Studio, `error` on any line. Live: log, put failing ids in a `disabled` set (the runner refuses them), and continue.
3. `deepFreeze`, then `MoveRuntime.compile`, then publish as the registry's `current` table.
4. Apply live overrides if any (validated again; see [[Live Tuning and Balance Configs]]).
5. Spawn `MoveBootChecks.run` in the background. Combat is already open.

## Common mistakes
- Validating only in the game. Errors then show up as nil-index crashes mid-fight. Validate at export and in CI first.
- A web failure (clip fetch, product info) treated as a data error, so a Roblox outage disables moves. Engine checks warn only.
- Server start blocked on `GetAnimationClipAsync` for every move.
- Asserting inside loops, so the failure doesn't say which move. Collect messages and assert the list is empty.
- Tests that import modules touching `game`, so Lune can't run them and nobody runs the Studio suite.
- Comparing marker times without dividing by `anim.speed`.
- Validating base data but not overrides. A live JSON typo then ships NaN damage.
- Only checking that a sound or animation id is well-formed, never that it loads (permissions).

## Checklist
- [ ] Exporter fails on types, ranges, unknown tags, duplicate ids, orphan hits.
- [ ] `MoveValidator` runs under Lune on every push and at server boot.
- [ ] Spec includes a "broken copy" test so the validator itself is tested.
- [ ] Studio errors on validation failure; live disables only the broken move.
- [ ] Background marker and asset check with caching and a one-frame tolerance.
- [ ] Overrides go through the same validator.
- [ ] Client dev build lists hook assets that fail to fetch.

## Sources
- Roblox docs: [AnimationClipProvider](https://create.roblox.com/docs/reference/engine/classes/AnimationClipProvider) · [ContentProvider](https://create.roblox.com/docs/reference/engine/classes/ContentProvider) (PreloadAsync callback, AssetFetchFailed) · [MarketplaceService](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService)
- [Lune: roblox library](https://lune-org.github.io/docs/api-reference/roblox) (place and model serialization)
- [Jest-Lua (GitHub)](https://github.com/jsdotlua/jest-lua) (details via the LihFolk summary)
- LihFolk Vault V2: Automated Testing with TestEZ and Jest-Lua (invariant tests over config, Lune, Jest-Lua specifics); Data and Config Pipeline - Spreadsheets to Game (validate before the game); GetProductInfoAsync
- Run log: `MoveData.spec.luau` and `MoveOverrides.spec.luau` under Lune 0.10.5, 2026-11-05, 8/8 passed

Related: [[Move Data Schema]] · [[Hit Timing - Markers vs Timers]] · [[Server-side Animation Markers and Clip Timing]] · [[Training Dummies for Combat Testing]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Combat Systems MOC]]
