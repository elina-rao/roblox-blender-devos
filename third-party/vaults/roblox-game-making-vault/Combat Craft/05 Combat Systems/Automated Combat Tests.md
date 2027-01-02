---
tags: [combat, qa, testing, automation, lune, jest-lua, testez, open-cloud, luau-execution, ci, fuzzing, studiotestservice]
source_confidence: medium (pure resolver, state core and fuzzer RAN under Lune 0.10.5 on 2026-11-05, 12/12 tests passed after the armor-kind migration; Open Cloud Luau Execution endpoints from the docs reference, limits from the docs as summarised by LihFolk (Oct 2026) plus the create-task quota page and a DevForum staff thread; Jest-Lua and TestEZ details from LihFolk citing the library docs; Studio and CI scripts are UNTESTED)
updated: 2026-11-05
---
# Automated Combat Tests

> [!tldr]
> - **Automate the rules, not the feel.** Resolve order (dodge → parry → block → armor → hit), trade and clash rules, frame-data invariants, combo routes and **stuck-state fuzzing** are pure functions of numbers and a clock, so they run under **Lune in milliseconds on every push**. Latency, animation, camera and device cells stay on the human test matrix ([[Combat QA Test Matrix]]).
> - **Inject the clock and the randomness.** A pure `StateCore` that takes `now` as an argument can be fuzzed with 5,000 seeded fights in about a third of a second (measured here). A seeded fuzzer found an injected "GuardBroken with no deadline" bug on seed 1.
> - **Three runners, three jobs.** **Lune**: pure modules, every push. **Studio** (TestEZ or Jest-Lua, plus `StudioTestService` multi-client runs from a plugin): engine-facing code, on a developer machine or a CI Studio. **Open Cloud Luau Execution**: engine specs on a Roblox server without a Studio machine, nightly or before release. Physics doesn't run there, and the task-create quota is about 5 per minute, so run the **whole suite in one task**.
> - **Table-driven matrices.** One row per situation (`{"parry before block", victim, hit, "Parried"}`). A bug report becomes a new row before the fix ([[Combat Bug Taxonomy and Triage]]).
> - **Test the tests.** Every gate has a "broken copy" case that must fail: injected bad move data for the validator ([[Validating Move Data at Startup]]), an injected untimed state for the fuzzer.

Revised 2026-11-05: the `Resolve` module and its spec now use the five armor kinds (Reduction, Hits, Threshold, Hyper, TrueHyper, plus ArmorBroken and throws skipping armor) instead of a single `armorUntil` flag, and were re-run under Lune (12/12), as found by [[Armor Types and Hyperarmor]].
Revised 2026-11-05: reaction-parry startup check changed from ≥ 0.45 s to ≥ 0.46 s (150 ms floor; 0.55 s starting value) per [[Choosing Parry and Feint Values for Roblox]].

Labels: **[Docs]** · **[LihFolk]** · **[Ran]** Lune 0.10.5, 2026-11-05 · **[Ours]** · **[DevForum]** · **[Unverified]**.

## 1. What to automate in a combat game

| Automate | Why | Where |
|---|---|---|
| Move data invariants (startup = first hit, windows ordered, cancels exist, NaN) | Typos ship silently | Lune + server boot ([[Validating Move Data at Startup]]) |
| Contact resolution matrix | The order of i-frames, parry, block, armor and hit decides fights | Lune (section 2) |
| Trade / clash / priority | "Random" trades are a top complaint | Lune |
| True-combo and on-block rules per route | Balance patches break routes | Lune over the move sheet's routes ([[Move Sheet Template]]) |
| Stuck states (every timed state has a deadline; Dead never acts) | The bug class players hate most | Lune fuzzer (section 3) |
| Scaling, hitstun decay, juggle caps (no infinites on listed routes) | Infinites | Lune: simulate the route with the scaling module |
| Remote validators (exploit inputs) | Exploits | Lune: feed NaN, huge numbers, wrong types ([[Anti-Exploit for Combat]]) |
| Report sanitizer, ring buffer | Privacy and size limits | Lune ([[In-game Bug Reports with Combat Logs]]) |
| Marker times vs data, assets load | Re-timed animations | Studio / server boot |
| Two-client scenarios (stun interrupt, late joiner) | Replication rules | `StudioTestService` (section 5), once verified |

| Don't automate (first) | Why |
|---|---|
| Hit-stop, shake, VFX timing, "does it feel heavy" | Changes weekly; a human sees it in seconds ([[Feel Refinement Process]]) |
| Knockback distances under physics | Not deterministic; physics doesn't run in Open Cloud tasks **[LihFolk, Docs]** |
| Camera and UI layout | Use the test cards |
| Real-latency parries | Two humans at simulated ping ([[Reproducing Combat Desyncs]]) |

## 2. Contact and exchange rules as pure functions [Ours, Ran]

```lua
--!strict
-- ReplicatedStorage/Combat/Rules/Resolve.luau: pure contact and exchange rules. No engine calls.
-- Armor uses the five kinds from Armor Types and Hyperarmor: Reduction, Hits, Threshold, Hyper, TrueHyper.
export type ArmorKind = "None" | "Reduction" | "Hits" | "Threshold" | "Hyper" | "TrueHyper"
export type Armor = { kind: ArmorKind, untilT: number, hitsLeft: number, damageLeft: number }
export type Victim = {
	dead: boolean, iframeUntil: number, parryUntil: number, blocking: boolean,
	posture: number, maxPosture: number, armor: Armor,
}
export type Hit = { now: number, front: boolean, damage: number, postureDmg: number, tags: { [string]: boolean } }
-- tags: Unblockable, Unparryable, GuardBreak, ArmorBreak, Throw
export type Outcome = "Ignored" | "Dodged" | "Parried" | "GuardBreak" | "Blocked" | "Armored" | "ArmorBroken" | "Hit"

local Resolve = {}
Resolve.NO_ARMOR = table.freeze({ kind = "None", untilT = 0, hitsLeft = 0, damageLeft = 0 }) :: Armor

local function copyArmor(a: Armor, hitsLeft: number, damageLeft: number): Armor
	return table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = hitsLeft, damageLeft = damageLeft })
end

-- (absorbs, newArmor). Reduction never absorbs (the caller applies dr); throws ignore every kind.
local function absorb(a: Armor, h: Hit): (boolean, Armor)
	if a.kind == "None" or a.kind == "Reduction" or h.now >= a.untilT or h.tags.Throw then return false, a end
	if a.kind == "TrueHyper" then return true, a end -- nothing breaks it; ultimates only
	if h.tags.ArmorBreak then return false, Resolve.NO_ARMOR end
	if a.kind == "Hyper" then return true, a end
	if a.kind == "Hits" then
		if a.hitsLeft >= 1 then return true, copyArmor(a, a.hitsLeft - 1, a.damageLeft) end
		return false, Resolve.NO_ARMOR
	end
	if h.damage <= a.damageLeft then return true, copyArmor(a, a.hitsLeft, a.damageLeft - h.damage) end -- Threshold
	return false, Resolve.NO_ARMOR
end

function Resolve.contact(v: Victim, h: Hit): (Outcome, number, Armor) -- outcome, new posture, new armor
	local a = v.armor
	if v.dead then return "Ignored", v.posture, a end
	if v.iframeUntil > h.now then return "Dodged", v.posture, a end
	if v.parryUntil > h.now and h.front and not h.tags.Unparryable then return "Parried", v.posture, a end
	if v.blocking and h.front and not h.tags.Unblockable then
		if h.tags.GuardBreak then return "GuardBreak", 0, a end
		local p = v.posture + h.postureDmg
		if p >= v.maxPosture then return "GuardBreak", 0, a end
		return "Blocked", p, a
	end
	local absorbs, newArmor = absorb(a, h)
	if absorbs then return "Armored", v.posture, newArmor end
	if a.kind ~= "None" and a.kind ~= "Reduction" and h.now < a.untilT and not h.tags.Throw then
		return "ArmorBroken", v.posture, newArmor -- armor was up, this hit broke through: normal stun
	end
	return "Hit", v.posture, newArmor
end

export type Swing = { at: number, priority: number }
export type Exchange = "AWins" | "BWins" | "Trade" | "Clash"
Resolve.CLASH_WINDOW = 0.05 -- seconds

function Resolve.exchange(a: Swing, b: Swing): Exchange
	if math.abs(a.at - b.at) <= Resolve.CLASH_WINDOW then
		if a.priority == b.priority then
			return if a.priority >= 2 then "Clash" else "Trade" -- heavies clash, M1s trade
		end
		return if a.priority > b.priority then "AWins" else "BWins"
	end
	return if a.at < b.at then "AWins" else "BWins" -- first hit interrupts via the action token
end

return Resolve
```

The game's `applyHit` calls `Resolve.contact` with values read from attributes and the server clock (`ArmorKind`, `ArmorUntil`, `ArmorHits`/`ArmorLeft` from [[Armor Types and Hyperarmor]]) and writes the returned armor record back, so the tested code **is** the shipped code. Damage reduction (`dr`) and counter-hit bonuses stay with the caller; the fuller `Priority.contact` in [[Clashes Trades and Attack Priority]] adds them. The trade rule (M1s trade, heavies clash, higher priority wins, otherwise first hit) is our pick from [[Input Buffering Cancels and Feints]]; change the rule, and the test rows change with it.

Table-driven spec (excerpt of the file that ran):

```lua
-- tests/combat.spec.luau (excerpt)  run: lune run tests/combat.spec.luau
local cases = {
	{ "clean hit", {}, { front = true }, "Hit" },
	{ "dodge beats everything", { iframeUntil = 11, parryUntil = 11, blocking = true }, { front = true }, "Dodged" },
	{ "parry before block", { parryUntil = 11, blocking = true }, { front = true }, "Parried" },
	{ "parry needs facing", { parryUntil = 11 }, { front = false }, "Hit" },
	{ "parry window closed exactly at hit time", { parryUntil = 10 }, { front = true }, "Hit" },
	{ "posture full breaks guard", { blocking = true, posture = 90 }, { front = true, postureDmg = 10 }, "GuardBreak" },
	{ "Unblockable can be parried", { parryUntil = 11 }, { front = true, tags = { Unblockable = true } }, "Parried" },
	{ "Unparryable falls to block", { parryUntil = 11, blocking = true }, { front = true, tags = { Unparryable = true } }, "Blocked" },
	{ "Hyper absorbs a hit", { armor = armor("Hyper") }, { front = true }, "Armored" },
	{ "Reduction still stuns", { armor = armor("Reduction") }, { front = true }, "Hit" },
	{ "ArmorBreak breaks Hyper", { armor = armor("Hyper") }, { front = true, tags = { ArmorBreak = true } }, "ArmorBroken" },
	{ "ArmorBreak does not break TrueHyper", { armor = armor("TrueHyper") }, { front = true, tags = { ArmorBreak = true } }, "Armored" },
	{ "throws ignore Hyper", { armor = armor("Hyper") }, { front = true, tags = { Throw = true } }, "Hit" },
	{ "armor ending exactly at hit time does not absorb", { armor = armor("Hyper", { untilT = 10 }) }, { front = true }, "Hit" },
	{ "dead ignores", { dead = true, blocking = true }, { front = true }, "Ignored" },
	-- ... 21 rows in the run; hit time is now = 10; armor(kind, over) builds a record lasting to t = 11
}
-- One test walks all rows, collects "name: want X, got Y" strings, and asserts the list is empty,
-- so a failure names every broken row at once.
```

A separate stateful test feeds each returned armor record into the next hit: 2-hit `Hits` armor goes Armored, Armored, ArmorBroken, and two 7-damage hits break 13-damage `Threshold` armor (and the input record is not mutated).

Run result: the 21-row contact matrix, the stateful armor test and the 4 exchange cases passed (re-run 2026-11-05 after the armor-kind migration; a broken copy with TrueHyper made breakable and Threshold never absorbing failed both armor tests, as it should). **[Ran]**

Boundary rows matter most: "window closed exactly at hit time" pins down `>` vs `>=`. Add one per window (parry, i-frames, armor, feint) ([[Block Parry and Posture]], [[Dodge Dash and I-frames]]).

## 3. Stuck-state fuzzer [Ours, Ran]

A pure copy of the state rules with an injected clock (`StateCore`: `new`, `tick(now)`, `set(state, now, duration?)`, `canDo(kind, now)`, `interrupt(state, duration, now)`, `kill`) mirrors [[Combat State Machine]]. The server's `CombatState` becomes a thin wrapper that passes `GetServerTimeNow()` and writes attributes.

The fuzzer plays 200 random events per fight (actions when allowed, block release, stuns of random length, rare deaths), with time advancing 0–0.3 s per step, then checks:

1. **During the fight:** every state except Idle, Blocking and Dead has a deadline (`stateUntil > 0`).
2. **Five seconds after the last deadline:** the fighter is Idle, Dead, or still Blocking because block is held.
3. **Dead never acts:** `canDo("M1")` is false for a dead fighter.

```lua
-- xorshift32: a seeded generator that gives the same numbers under Lune and Roblox
local function rng(seed: number)
	local x = seed % 4294967296
	if x == 0 then x = 2463534242 end
	return function(): number
		x = bit32.bxor(x, bit32.lshift(x, 13))
		x = bit32.bxor(x, bit32.rshift(x, 17))
		x = bit32.bxor(x, bit32.lshift(x, 5))
		return x / 4294967296
	end
end

test("fuzz 5000 seeded fights: no stuck states", function()
	for seed = 1, 5000 do
		local err = fuzzOnce(seed, false) -- returns "seed N: <what broke>" or nil
		assert(err == nil, err)
	end
end)

test("fuzzer catches an injected untimed GuardBroken", function()
	local first: string? = nil
	for seed = 1, 5000 do
		first = fuzzOnce(seed, true) -- buggy = sets GuardBroken without a deadline
		if first then break end
	end
	assert(first ~= nil, "fuzzer missed the injected bug")
end)
```

Run result **[Ran]**: 5,000 fights passed on the correct rules. With the injected bug, the fuzzer reported `seed 1: GuardBroken has no deadline at t=4.98`. The whole spec file (12 tests, including the fuzzer) took about 0.25–0.33 s of wall time on this machine, Lune start-up included.

Why a custom generator: Roblox's `Random` isn't available under Lune, and `math.random` isn't seeded per test. The failing seed printed in the message replays the exact fight. **[Ran]**

Extend the fuzzer as the state machine grows: grabs (both fighters locked; the escape always frees them), knock and carry, juggles (airborne state always ends at landing or at the cap), cinematics (camera lease always returns).

## 4. Studio runners: TestEZ and Jest-Lua

For code that needs the engine (attributes, `Animator`, `AnimationClipProvider`, real `Random`):

| | TestEZ | Jest-Lua |
|---|---|---|
| Status | Legacy, still works | Current, maintained (jsdotlua) |
| Set-up | Copy the module; no flags | Wally dev deps `jsdotlua/jest` and `jsdotlua/jest-globals`; needs the `FFlagEnableLoadModule` fast flag in `ClientAppSettings.json` **[LihFolk, citing library docs]** |
| Globals | `describe`/`it`/`expect` injected | **Nothing is global**: require them from JestGlobals in every spec |
| Run | `TestEZ.TestBootstrap:run({ roots })`, result has `failureCount` | `runCLI(root, options, projects):awaitStatus()`, result has `results.numFailedTests` |
| Open Cloud | Works (no flag needed) | **[Unverified]**: fast flags can't be set there |

Use the same table-driven rows: the Lune spec and a Studio spec can share one `cases` module. In Studio, add engine checks the pure tests can't do: `CombatState` writes the right attributes, `interrupt` increments the token, a pending hit with an old token is dropped by `applyHit`.

## 5. Multi-client tests with StudioTestService

`StudioTestService` works only in Studio **[Docs]**. A plugin calls `ExecuteMultiplayerTestAsync(numPlayers, args)` (Plugin security, yields; up to 8 clients per the testing-modes page). A server script in the place reads `GetTestArgs()`, runs a scenario, and calls `EndTest(value)`; the plugin receives that value. `AddPlayers(n)` adds late joiners; `LeaveTest()` disconnects a client.

Combat scenarios worth scripting (server drives both fighters through `tryStartMove`, so no input simulation is needed):

| Scenario | Pass condition |
|---|---|
| Stun interrupt | 0 hits from slot 1 after slot 1 entered Hitstun, in 10 tries |
| Trade | Same `Resolve.exchange` result on both clients' replicated state in 10 tries |
| Late joiner | A joiner added mid-stun sees `StunUntil` and `CombatState` equal to the server's |
| Leave mid-grab | Grab session ends; no welds left; the other fighter is free within 0.5 s |
| Death mid-move | No hit from a dead attacker; the respawned character starts Idle |

The reference pages have almost no prose; treat the flow as **[Unverified]** until it has run once in your Studio. Add the Network Simulator profile from [[Reproducing Combat Desyncs]] through `NetworkSettings` in the same plugin to run each scenario at 250 ms.

## 6. CI with Open Cloud Luau Execution

**What it is [Docs]:** an Open Cloud API that runs a Luau script in a place (or a specific place version) on a Roblox server and returns its result and logs. Endpoints (base `apis.roblox.com`, Stable):
- `POST /cloud/v2/universes/{universe}/places/{place}/luau-execution-session-tasks` (and the same under `/versions/{version}/`) creates a task.
- `GET .../luau-execution-sessions/{session}/tasks/{task}` reads its state; `GET .../tasks/{task}/logs` lists logs.
- `POST /cloud/v2/universes/{universe}/luau-execution-session-task-binary-inputs` uploads a binary input.

**Limits that shape the design:**

| Fact | Source | Consequence |
|---|---|---|
| Create quota: 5 per minute per API key owner (all keys of a user or group), 45 per minute per IP | Docs, create-task reference | One task runs the **whole** suite |
| At most 10 incomplete tasks per place | LihFolk, citing docs | Parallel CI jobs queue |
| Timeout configurable, up to 5 minutes (it was 30 s in the early beta) | DevForum staff thread, LihFolk | Keep the engine suite short |
| Script and return value up to 4 MB; logs kept to about 450 KB | LihFolk, citing docs | Return a compact summary |
| Physics doesn't run; scripts in the place don't start by themselves; data model changes aren't saved | LihFolk, citing docs | The runner `require`s what it needs; no knockback tests here |
| API key in `x-api-key`; scope `universe.place.luau-execution-session:write` to create | LihFolk, citing docs | CI secret with the minimum scope |
| Task state is polled until complete or failed | Docs | Polling loop with a timeout |

**Pipeline [Ours, UNTESTED]:**

1. **Every push:** `lune run tests/*.spec.luau` (validator, resolver, routes, fuzzer, sanitizer). Fails in seconds. Also the move-data exporter's stale-file check ([[Spreadsheet to Luau Move Data Pipeline]]).
2. **Nightly and before release:** build the place with Rojo → publish to a **separate test place** (never the live one) → create one Luau Execution task that runs TestEZ over the engine specs → poll → fail the job if `success` is false. Roblox publishes a sample repository for this flow; start from it (LihFolk).
3. **Before a season:** the `StudioTestService` scenarios on a developer machine, then the full human grid.

Runner script submitted as the task (UNTESTED; TestEZ field names follow its source, so check them against the version you vendor):

```lua
-- Submitted as the Open Cloud task script. TestEZ and the specs live in the test place.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TestEZ = require(ReplicatedStorage.DevPackages.TestEZ)

local results = TestEZ.TestBootstrap:run({ ReplicatedStorage.Combat.Tests }, TestEZ.Reporters.TextReporterQuiet)

local failures = {}
for _, err in results.errors do
	table.insert(failures, string.sub(tostring(err), 1, 500)) -- keep the return value small
end

return {
	success = results.failureCount == 0,
	failureCount = results.failureCount,
	successCount = results.successCount,
	failures = failures,
}
```

Never point these tasks at production data stores: the test place should belong to a test experience with its own data. **[LihFolk]**

## 7. Regression gates after balance changes

The balance regression flow ([[Combat QA Test Matrix]], section 5) uses these automated gates. Each is a Lune test over the generated move data:

| Gate | Rule | Fails or warns |
|---|---|---|
| Validator | All invariants ([[Validating Move Data at Startup]]) | Fails |
| True combos | For every listed route, victim stun minus the gap to the next hit ≥ 0.1 s | Fails |
| Starter on block | On-block advantage ≤ 0 for every Starter ([[Move Roles and Counterplay]]) | Fails |
| Reaction parry | Startup ≥ 0.46 s (the 150 ms floor; starting value 0.55 s) for moves tagged "parry on reaction" ([[Choosing Parry and Feint Values for Roblox]]) | Fails |
| No infinite on routes | Simulated route ends by the juggle cap or decay within N hits | Fails |
| Power budget | Kit within ±15 % ([[Power Budget and Kit Balancing]]) | Warns |
| Changed moves list | Snapshot diff printed in the job summary | Info |

## Common mistakes
- Tests that `require` modules touching `game`, so Lune can't run them and nobody runs the Studio suite.
- `os.clock()` or `math.random` inside rules, so tests can't control time or rolls.
- Asserting inside a loop, so the failure doesn't say which row broke. Collect messages and assert the list is empty.
- A fuzzer without a "broken copy" test, so nobody knows if it can catch anything.
- One Open Cloud task per spec, hitting the create quota.
- Physics or knockback assertions in Open Cloud tasks, where physics doesn't run.
- Open Cloud tasks pointed at the live place or live data stores.
- Automating feel checks that change weekly, then ignoring the red build.
- Letting flaky tests stay red. Quarantine with an owner and a date. **[LihFolk]**

## Checklist
- [ ] `Resolve`, `StateCore`, scaling and validators are pure modules used by the live server code.
- [ ] Table-driven contact matrix with boundary rows for every window.
- [ ] Stuck-state fuzzer (5,000 seeded fights) plus an injected-bug test.
- [ ] Balance gates run on every push; changed moves listed in the job summary.
- [ ] Engine specs in TestEZ (or Jest-Lua in a CI Studio) for attributes, tokens and markers.
- [ ] Nightly Open Cloud task against a separate test place, one task per run, compact result.
- [ ] `StudioTestService` scenarios for stun interrupt, trade, late joiner, leave mid-grab, death mid-move (after a first verified run).
- [ ] Every fixed combat bug adds a row or invariant.

## Sources
- Roblox docs (checked 2026-11-05): [Luau Execution (Open Cloud reference)](https://create.roblox.com/docs/cloud/reference/features/luau-execution) (endpoints) · [LuauExecutionSessionTask](https://create.roblox.com/docs/cloud/reference/LuauExecutionSessionTask) (create quota, task state) · [StudioTestService](https://create.roblox.com/docs/reference/engine/classes/StudioTestService) · [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)
- DevForum: [Open Cloud Engine API for Executing Luau (beta thread)](https://devforum.roblox.com/t/beta-open-cloud-engine-api-for-executing-luau/3172185) · [Allow setting a timeout for Luau execution tasks](https://devforum.roblox.com/t/allow-setting-a-timeout-for-open-cloud-luau-execution-tasks/3420987/2) (timeout up to 300 s)
- [Jest-Lua (GitHub)](https://github.com/jsdotlua/jest-lua) · [Lune](https://lune-org.github.io/docs)
- LihFolk Vault V2: Automated Testing with TestEZ and Jest-Lua (what to test, injection, table-driven and invariant tests, runners table, Open Cloud limits table, TestEZ runner script, flaky tests); Testing Strategies and Frameworks; Code Pipeline - Rojo Git and CI
- Run log: `combat.spec.luau` (CombatRing, ReportSanitize, Resolve, StateCore and the fuzzer) under Lune 0.10.5 on 2026-11-05: 12/12 passed (after the armor-kind migration)

Related: [[Training Dummies for Combat Testing]] · [[Combat Load Testing Plan]] · [[One Combat Path for Players and NPCs]] · [[Combat Systems MOC]]
