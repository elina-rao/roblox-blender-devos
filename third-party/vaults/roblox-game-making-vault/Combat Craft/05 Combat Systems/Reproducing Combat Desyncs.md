---
tags: [combat, qa, desync, networking, network-simulator, logging, server-time, deterministic, seeds, studiotestservice, debugging]
source_confidence: medium (Network Simulator, NetworkSettings, StudioTestService and GetServerTimeNow facts from the Roblox docs, checked 2026-11-05; IncomingReplicationLag description from the docs reference and a Roblox DevForum post; method from LihFolk's desync and debugging notes; trace and seed code is an UNTESTED strict Luau sketch, the seeded generator ran under Lune)
updated: 2026-11-05
---
# Reproducing Combat Desyncs

> [!tldr]
> - A desync bug isn't reproduced until you can show **both pictures side by side**: the server's log row and the victim's (or attacker's) screen, **on one clock**. That clock is `Workspace:GetServerTimeNow()`, logged on both sides.
> - **Give every action an id**: `(fighter slot, action seq)`. The client logs it at input, the server at receive, hit, reject and state change, and every client when it plays the replicated effect. Join the logs on the id, and the delay at each hop shows where the pictures split.
> - **Make the latency repeatable.** Use Studio's **Network Simulator** (Beta; per-direction latency, jitter and loss, scriptable through `NetworkSettings`) with saved 0/100/250 ms profiles. The older `NetworkSettings.IncomingReplicationLag` delays all incoming messages by a number of seconds. Then use **Team Test** for real internet paths.
> - **Remove randomness.** Any random number in combat (knockback spread, crit, AI choice, VFX scatter) comes from `Random.new(seed)`, where the seed is derived from a logged match seed and the action id. The same log then replays the same numbers.
> - **Script the repro.** A dummy in `Record / Replay` mode, or a `StudioTestService` multi-client run, turns "sometimes" into "8 out of 10 at 250 ms". That figure is your before-and-after measure for the fix.

Labels: **[Docs]** · **[DevForum]** · **[LihFolk]** · **[Ours]** · **[Ran]** under Lune · **[Unverified]**.

## 1. Method (reproduce → isolate → bisect)

1. **Write the two truths.** "Victim's screen: dash finished at t ≈ 12.40, then hit. Server: hit applied at 12.43 with rewind 0.21 s, target position from 12.22." If you can't write both, collect logs first (section 3).
2. **Name the kind**: missing, stale, divergent or out of order ([[Combat Bug Taxonomy and Triage]]). **[LihFolk]**
3. **Reproduce at fixed latency** (section 2), starting with the reporter's ping. Count hits out of 10 tries.
4. **Isolate.** Turn systems off one at a time with debug flags: client prediction, rewind, hit-stop, the knockback monitor, VFX hints. The desync that disappears names the system.
5. **Bisect builds** if it is a regression: the last good build to the first bad one, comparing data snapshots first ([[Spreadsheet to Luau Move Data Pipeline]]).
6. **Fix, then re-count** at the same latency. "8/10 → 0/10 at 250 ms" goes in the bug and the patch note.

## 2. Making latency repeatable

### Network Simulator (current, Beta) **[Docs]**

- Enable it: File → Beta Features → *New Device Simulator*, restart Studio, turn on Device Simulator from the **Test** menu, then open the **Network** pill above the viewport.
- Settings: **Inbound** and **Outbound**, each with latency and jitter (0–1000 ms, 0.1 ms steps) and packet loss (0.00–0.50 %, which means half of one percent at most).
- Presets: Ideal Fiber (8 ms each way, the default), Wired Broadband, Home Wi-Fi, Standard Mobile (4G/LTE), Bad Connection (3G: 150 ms in / 180 ms out, 70/90 ms jitter, 0.5 % loss). A preset is only staged until you press **Apply**. **Save** keeps custom presets across places. Applied values are lost on a full Studio restart.
- Script it: `NetworkSettings.InboundNetworkMinDelayMs`, `InboundNetworkJitterMs`, `InboundNetworkLossPercent` and the `Outbound…` versions (Plugin security, not replicated). The simulator shares these with the Network tab in Studio Settings.
- It only affects Studio playtests, and its values add to real conditions in Team Test.

Saved profiles for combat **[Ours]**:

| Profile | Inbound | Outbound | Use |
|---|---|---|---|
| `CC-0` | 0 / 0 / 0 | 0 / 0 / 0 | Pure logic baseline |
| `CC-100` | 50 ms / 5 ms / 0 | 50 ms / 5 ms / 0 | Typical player |
| `CC-250` | 125 ms / 20 ms / 0.1 % | 125 ms / 20 ms / 0.1 % | Worst supported; rewind cap and parry grace |
| `CC-Jitter` | 60 ms / 60 ms / 0.3 % | 60 ms / 60 ms / 0.3 % | Order bugs: unreliable hints overtaking outcomes |

Jitter, not average latency, finds the out-of-order class. Run `CC-Jitter` for anything that mixes reliable outcomes with unreliable cosmetics ([[Replicating VFX and Sounds]]).

### Legacy `IncomingReplicationLag`

`NetworkSettings.IncomingReplicationLag` (seconds) simulates extra replication lag by **delaying all incoming messages** **[Docs reference text]**. A Roblox DevForum post on the new simulator contrasts the two: the Network Simulator applies conditions to each packet, while the old setting delays everything uniformly **[DevForum]**. It is still useful for a quick one-number test, but it has no jitter or loss, and older vault notes that say "incoming replication lag" now mean the Network Simulator profiles above.

### Real paths
- **Team Test** puts real internet between testers; simulator values add on top. **[Docs]**
- A **published test place** with a tester abroad, or on a phone using mobile data, catches what the simulator can't: engine-side interpolation at real distances, real loss bursts (the simulator's loss is constant, not bursty, per the DevForum post) and real device frame times.

## 3. Logging with server timestamps

### What to log (one compact row per event) **[Ours]**

| Where | Event | Fields |
|---|---|---|
| Attacker client | `in` input accepted locally | slot, seq, move, `GetServerTimeNow()`, local predicted state |
| Server | `rx` action received | slot, seq, move, server time, clamped ping, state, token |
| Server | `hit` / `rej` | slot, seq, hit index, victim slot, outcome or reject reason, rewind seconds, victim position used |
| Server | `st` state change | slot, new state, `stateUntil`, `stunUntil`, token |
| Every client | `fx` replicated effect played | slot, seq, kind, server time at play, server time the hint was stamped |
| Victim client | `kb` knockback applied | slot, seq, server time at apply, root position before and after |

Use slots (1..n per server) in logs, not names or UserIds, so logs can be shared and pasted into the tracker ([[In-game Bug Reports with Combat Logs]]).

### Trace module (strict Luau, UNTESTED in Roblox)

```lua
--!strict
-- ReplicatedStorage/Combat/Debug/CombatTrace.luau  (UNTESTED sketch)
-- Same module on server and client. Writes to a ring buffer; prints only when tracing is on.
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local Ring = require(script.Parent.CombatRing) -- the ring buffer from In-game Bug Reports with Combat Logs

local SIDE = if RunService:IsServer() then "S" else "C"
local ring = Ring.new(256)
local printing = false -- toggled by a gated debug command, never on by default in live servers

local Trace = {}

function Trace.setPrinting(on: boolean)
	printing = on
end

-- kind: "in" | "rx" | "hit" | "rej" | "st" | "fx" | "kb"
function Trace.log(kind: string, slot: number, seq: number, move: string?, value: number?, code: string?)
	local t = Workspace:GetServerTimeNow()
	Ring.push(ring, { t = t, k = kind, m = move, who = slot, q = seq, v = value, s = code })
	if printing then
		-- one parseable line: side, time, kind, slot:seq, move, value, code
		print(string.format("[CT] %s %.3f %s %d:%d %s %s %s",
			SIDE, t, kind, slot, seq, move or "-", if value then string.format("%.3f", value) else "-", code or "-"))
	end
end

function Trace.snapshot()
	return Ring.snapshot(ring)
end

return Trace
```

Notes:
- `GetServerTimeNow()` errors on a client that isn't connected, so don't call `Trace.log` from code that runs before the client joins. **[Docs]**
- `print` costs time and log space. Keep printing off by default; the ring always records, and the report button ships the ring.
- `who` here is the fighter slot. The report service re-maps slots so the reporter is always 0 before anything leaves the server.

### Joining the logs
Copy the server log (Developer Console → Log → Server, or the Output window in Studio) and each client's Output into one file. Sort by time and group by `slot:seq`. Per action you get `in → rx → hit → fx(attacker) → fx(victim) → kb`. The gaps show the hops:

| Gap | Normal (at `CC-100`) | If much bigger |
|---|---|---|
| `in → rx` | ≈ one-way + server frame (≈ 60 ms) | Remote queue, throttle, reliable stream starved by a per-frame remote |
| `rx → hit` | ≈ startup minus latency lead | Timer vs marker drift ([[Hit Timing - Markers vs Timers]]) |
| `hit → fx(victim)` | ≈ one-way (≈ 50 ms) | Hint dropped or delayed; reliable outcome waiting behind loss |
| `hit → kb` | ≈ one-way | Victim client ignoring knockback ([[Detecting Clients That Ignore Knockback]]) |

## 4. Deterministic seeds

Roblox characters and physics are not deterministic across machines, so full lockstep replay isn't available. You can still make **your own** randomness repeatable. **[LihFolk, Ours]**

```lua
--!strict
-- Server: one match seed, logged at start; each action derives its own generator.
local HttpService = game:GetService("HttpService")

local MATCH_SEED = tonumber(string.sub(string.gsub(HttpService:GenerateGUID(false), "%D", ""), 1, 9)) or 1
print("[CT] match seed", MATCH_SEED) -- in the server log and in every bug report

local function actionRandom(slot: number, seq: number): Random
	-- Same inputs give the same sequence on any server. 2^31 keeps the seed an exact integer.
	return Random.new((MATCH_SEED * 1000003 + slot * 7919 + seq) % 2147483647)
end
```

- Use `actionRandom` for knockback spread, crit rolls, AI choices and anything else in the outcome. Never use `math.random` there. Cosmetic VFX scatter can stay unseeded.
- To replay: set `MATCH_SEED` from the report, run the recorded action list (move id + time offset) through the dummy's `Record / Replay` mode or scripted `tryStartMove` calls. The rules then produce the same rolls. Physics and replication will still differ, so compare outcomes, not exact positions.
- Under Lune, tests use an injected xorshift generator, because Roblox's `Random` isn't available there. The fuzzer in [[Automated Combat Tests]] uses one, and its seeds reproduce exactly between runs. **[Ran]**

## 5. Scripted multi-client repros

`StudioTestService` (Studio only; does nothing in a published experience) **[Docs]**:

| Member | Use |
|---|---|
| `ExecuteMultiplayerTestAsync(numPlayers, args)` | Plugin security, yields. Starts a server with clients (up to 8 per the testing-modes page) and returns the value passed to `EndTest` |
| `GetTestArgs()` | Read `args` inside the test (server script) |
| `AddPlayers(numPlayers)` | Add clients mid-test (late-joiner desyncs) |
| `EndTest(value)` | End from the server with a result |
| `LeaveTest()` / `CanLeaveTest()` | Make a client disconnect mid-fight |
| `ExecutePlayModeAsync(args)`, `ExecuteRunModeAsync(args)` | Plugin security, yields. Single-player play and run modes |

The reference pages have almost no prose; only the samples show how it's meant to be used (a 4-player test whose server ends with `"Success!"`). Treat everything beyond the signatures as **[Unverified]** until you've run it.

Sketch of a repro scenario (UNTESTED):
- A plugin button sets the `CC-250` profile through `NetworkSettings` and calls `ExecuteMultiplayerTestAsync(2, { scenario = "stun_interrupt", tries = 10 })`.
- A server script in the test place reads `GetTestArgs()`, waits for 2 players, makes slot 1 start `sable_gale_step` and slot 2 hit slot 1 during Startup, ten times. It counts `hit` rows from slot 1 that arrive after slot 1's `st Hitstun` row, then calls `EndTest({ phantom = count, tries = 10 })`.
- Real client input isn't simulated here; the server drives both fighters through `tryStartMove`. This tests the server's rules under real replication. Client prediction still needs a human.

## 6. Common desync repros (cheat sheet)

| Symptom | Repro set-up | Usually |
|---|---|---|
| Hit after dodge | `CC-250`, victim dashes at the attacker's startup end | Rewind cap or i-frame start at server receive time |
| Parry "didn't count" | `CC-100`, human parry on the second client against the dummy's Record/Replay string | Window measured from the wrong time; grace missing ([[Ping and Parry Fairness]]) |
| Air combo drops only vs players | `CC-100`, second client as victim | Victim trails by ping; air hitbox too tight ([[Launchers and Air Combo System]]) |
| Knockback late or missing | `CC-Jitter`, log `kb` | Outcome sent unreliably, or applied by the server on a client-owned body |
| Effects in the wrong order | `CC-Jitter` | Cosmetic hint overtaking the reliable outcome; drop stale hints |
| Late joiner sees a stuck stun bar | `AddPlayers(1)` mid-fight | State sent as events instead of attributes (LihFolk's "state vs events") |

## Common mistakes
- Testing desyncs at 0 ms, or with "Ideal Fiber" thinking it is zero.
- Logs with `os.clock()` or `tick()` on each machine, so nothing lines up. Use `GetServerTimeNow()` on both sides.
- No action id, so you can't tell which `hit` belongs to which input.
- `math.random` in outcome code, so the same log replays different knockback.
- Expecting physics positions to replay exactly. Compare outcomes and timings.
- Debugging one side only. Always look at both. **[LihFolk]**
- Leaving trace printing on in live servers.
- Trusting `StudioTestService` behaviour beyond its signatures without running it.

## Checklist
- [ ] Saved Network Simulator profiles: `CC-0`, `CC-100`, `CC-250`, `CC-Jitter`.
- [ ] Every action has `(slot, seq)`; trace rows on client input, server receive, hit, reject, state change, effect play and knockback.
- [ ] All trace times from `GetServerTimeNow()`.
- [ ] Match seed logged; outcome randomness from `actionRandom(slot, seq)`.
- [ ] Repro counts written as "n/10 at profile X" before and after the fix.
- [ ] One scripted `StudioTestService` scenario per recurring desync class (once verified).

## Sources
- Roblox docs (checked 2026-11-05): [Network Simulator](https://create.roblox.com/docs/studio/network-simulator) · [NetworkSettings](https://create.roblox.com/docs/reference/engine/classes/NetworkSettings) · [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) · [StudioTestService](https://create.roblox.com/docs/reference/engine/classes/StudioTestService) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow) · [Random](https://create.roblox.com/docs/reference/engine/datatypes/Random)
- DevForum: [Expanding Network Simulation in Studio](https://devforum.roblox.com/t/expanding-network-simulation-in-studio/4665487) (per-packet simulation vs the legacy setting; loss capped at 0.5 %) · [Studio Beta: New Device Simulator toolbar and Network Simulator](https://devforum.roblox.com/t/studio-beta-new-device-simulator-toolbar-and-network-simulator/4861695)
- LihFolk Vault V2: Debugging Client-Server Desync (four kinds, inspector, `GetServerTimeNow` on both sides); The Debugging Method - Reproduce Isolate Bisect; Automated Testing with TestEZ and Jest-Lua (StudioTestService treated as unverified)

Related: [[Network Feel and Latency Budgets]] · [[Server Validation and Lag Compensation]] · [[Training Dummies for Combat Testing]] · [[Combat QA Test Matrix]] · [[Combat Systems MOC]]
