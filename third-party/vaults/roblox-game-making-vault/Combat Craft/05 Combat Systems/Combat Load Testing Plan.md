---
tags: [combat, performance, load-testing, soak, bots, multi-client, studio, network, qa, roblox]
source_confidence: medium-low (Studio multi-client limits and StudioTestService members from the Roblox docs, checked 2026-11-05; load and soak method from LihFolk; thresholds from the vault budget note; scripts untested)
updated: 2026-11-05
---
# Combat Load Testing Plan

> [!tldr]
> - **You can't point bot clients at Roblox servers.** Platform automation isn't offered to creators, and third-party multi-client bots on live servers are a Terms of Use risk (LihFolk). Load comes from four places: **server-side synthetic fighters** (NPCs through the real combat path), **Studio Server & Clients** (up to 8 clients on one PC), **human playtests** in a private server (20+ people, real phones), and a **soft launch** behind flags.
> - **Synthetic fighters are the workhorse.** 24 NPC fighters calling the same `CombatService.tryStartMove` as players ([[One Combat Path for Players and NPCs]]) load the server's hit queries, applyHit, status ticks, broadcasts and VFX hints exactly as players would. They skip only client input and ownership. Never let them touch DataStores.
> - **Write pass thresholds before the test**, from [[Combat Performance Budget at 20+ Players]]: heartbeat ≥ 58 Hz, `Combat.*` ≤ 3 ms average per frame, ≤ 10 kbps of combat traffic per client, memory flat at the same game state from hour 1 to hour 4, and phones at a steady 30+ fps for 15 minutes.
> - **Measure per system, not just totals:** an A/B on `Stats.DataSendKbps` (toggle one system), an instrumented remote layer (estimated kbps per remote) and MicroProfiler labels ([[Profiling Combat with the MicroProfiler]]).
> - **Soak with churn.** Players joining and leaving expose per-player leaks. Run on a *published* private server for several hours. Studio servers don't behave like production servers.

Labels: **[Docs]** · **[LihFolk]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Test ladder

| Stage | Load source | Scale | Finds | Gate to next |
|---|---|---|---|---|
| 0. Unit | Pure data and validator tests ([[Validating Move Data at Startup]]) | – | Bad move data | All pass |
| 1. Synthetic brawl (Studio, then published test place) | 24 NPC fighters in the real pipeline | Server CPU, broadcasts, memory | Server hot spots, fan-out, leaks in combat state | Thresholds A |
| 2. Multi-client Studio | Server & Clients, 4–8 clients, plus the synthetic brawl; network simulation at 100 and 250 ms | Replication, client VFX/audio under crowd load, latency feel | Client-side culling bugs, desync | Thresholds B |
| 3. Human playtest | Private server, 20–30 testers, at least 5 on mid phones, a mix of devices | Real devices, real latency, thermal | Phone frame time, thermal drop, input fairness | Thresholds C |
| 4. Soak | Published private server, 3–6 h, testers rotating (rejoin every 20–40 min) plus synthetic fighters filling gaps | Time | Leaks, climbing heartbeat cost | Same-state memory within 10% |
| 5. Soft launch | Real players, features behind flags ([[Live Tuning and Balance Configs]]) | Real | Everything else | Crash rate < 2–3%, heartbeat holds |

Studio facts **[Docs]**: Server & Clients runs up to **8** clients ("usually 1–2 is sufficient"). Each session opens its own window, and End Session in any window closes all of them. `StudioTestService` has `ExecuteMultiplayerTestAsync(numPlayers, args)` (Plugin security, yields), `AddPlayers(numPlayers)`, `GetTestArgs()`, `EndTest(value)` and `LeaveTest()`, so a plugin can script repeatable multi-client runs. Eight clients on one PC share its CPU and GPU, so client frame times there are worse than real. Use them for correctness and *relative* cost.

## 2. Synthetic fighters (strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/QA/BrawlBots.server.luau  (UNTESTED sketch; test places only)
-- Spawns N NPC fighters that use the real combat entry point. Enabled only by a place attribute.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

if Workspace:GetAttribute("QA_Brawl") ~= true then
	return -- never runs unless the test place sets this attribute
end

local CombatService = require(game:GetService("ServerScriptService").Combat.CombatService)

local BOT_COUNT = 24
local ACTIONS_PER_SEC = 2.5 -- roughly a busy real player
local ARENA_RADIUS = 60
local MOVES = { "M1", "M1", "M1", "M1", "Heavy", "Skill1", "Skill2", "Block", "Dash" }

local template = ServerStorage:WaitForChild("QA"):WaitForChild("BotFighter") :: Model -- same R6 rig as players
local bots: { Model } = {}

for i = 1, BOT_COUNT do
	local bot = template:Clone()
	bot.Name = "QA_Bot_" .. i -- one-time names at spawn are fine; not a hot path
	local angle = (i / BOT_COUNT) * math.pi * 2
	bot:PivotTo(CFrame.new(math.cos(angle) * ARENA_RADIUS, 5, math.sin(angle) * ARENA_RADIUS))
	bot:SetAttribute("QA_Bot", true) -- the save layer and leaderboards must ignore these
	bot.Parent = Workspace
	table.insert(bots, bot)
end

local function nearestEnemy(bot: Model): Model?
	local root = bot.PrimaryPart
	if not root then return nil end
	local best: Model?, bestD = nil, math.huge
	for _, other in bots do
		local r = other.PrimaryPart
		if other ~= bot and r then
			local d = (r.Position - root.Position).Magnitude
			if d < bestD then best, bestD = other, d end
		end
	end
	return best
end

local acc = 0
RunService.Heartbeat:Connect(function(dt: number)
	acc += dt * BOT_COUNT * ACTIONS_PER_SEC
	while acc >= 1 do
		acc -= 1
		local bot = bots[math.random(1, #bots)]
		local target = nearestEnemy(bot)
		local humanoid = bot:FindFirstChildOfClass("Humanoid")
		if target and target.PrimaryPart and humanoid and humanoid.Health > 0 then
			humanoid:MoveTo(target.PrimaryPart.Position) -- close distance; cheap and good enough for load
			local moveId = MOVES[math.random(1, #MOVES)]
			-- Same rules as players: state, cooldowns, stamina, hit query, applyHit, broadcasts.
			CombatService.tryStartMove(bot, moveId, { aim = target.PrimaryPart.Position })
		end
	end
end)

Players.PlayerAdded:Connect(function(p)
	print("[QA_Brawl] active with", BOT_COUNT, "bots; joined:", p.Name)
end)
```

Notes:
- Bots respawn through the same death flow as NPCs; refill their health like dummies to keep the load constant.
- Their VFX and sound hints go to real clients, so stage 2 also tests client crowd load.
- They skip client ownership and knockback. Run stage 3 with humans to cover that ([[Training Dummies for Combat Testing]], section 5).
- Synthetic actors never write to DataStores: stub the save layer when `QA_Brawl` is set **[LihFolk]**.

## 3. What to sample

Every 30–60 s on the server, as one JSON line in the server log (F9 → Log → Server) or sent to telemetry **[LihFolk]**:

| Field | Source |
|---|---|
| players, bots | `#Players:GetPlayers()`, bot count |
| heartbeatHz (avg, worst ms) | Rolling `Heartbeat` dt buffer (the [[Profiling Combat with the MicroProfiler]] overlay pattern) |
| memMb, luaHeapMb, animationMb | `Stats:GetTotalMemoryUsageMb()`, `Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.LuaHeap)` and `.Animation` |
| instances | `Stats.InstanceCount` |
| sendKbps (total and per player) | `Stats.DataSendKbps` |
| hitQueries/s, parts per query | `Prof.read("hitQueries")`, `Prof.read("hitQueryParts")` |
| combat msgs/s, est. kbps per remote | Instrumented remote layer (top 5) |
| custom counters | Live status effects, pooled vs in-use VFX, combat records, rewind buffer size |

On clients (stage 2–3), log every 10 s: average and worst frame time, `Stats.SceneDrawcallCount`, the governor's VFX tier, the particle estimate and live voices.

**Per-system attribution [LihFolk]:** hold the game in a fixed state, read `DataSendKbps` for 30 s, toggle one system (for example cosmetic hints off), and read again. The difference divided by the client count is that system's cost per player.

## 4. Pass thresholds (write before testing)

| Set | Metric | Pass |
|---|---|---|
| A (synthetic, server) | Heartbeat Steps Per Sec | ≥ 58 average, no frame > 33 ms in a 60-frame dump |
| | `Combat.*` labels per frame | ≤ 3 ms average, ≤ 6 ms peak |
| | Hit queries | ≤ 4/frame average; ≤ 50 parts returned per query |
| | `stepWorldThrottled` | Never present |
| | Server memory | < 50% of `6.25 GiB + 100 MiB × players` **[Docs]** |
| B (multi-client) | Combat S→C per client | ≤ 10 kbps in a brawl; no remote over 900 bytes unreliable |
| | Client-side culling | Far fights produce no hints beyond 150 studs |
| | Latency | Parry and hit feel acceptable at 100 and 250 ms simulated |
| C (humans, devices) | Mid phone | Steady ≥ 30 fps over a 15-minute brawl; drop ≤ 20% from minute 2 to minute 15 (thermal) |
| | PC | ≥ 60 fps in an 8-player brawl |
| | Data ping vs network ping | Data ping ≤ network ping + 50 ms in fights |
| Soak | Same-state memory and instances | Hour 4 within 10% of hour 1 |
| | Heartbeat cost | Not climbing with flat memory (that would mean growing lists) |

## 5. Reading results

| Shape | Meaning **[LihFolk]** | Next step |
|---|---|---|
| Memory rises then flattens | Warm-up | Check that the plateau is inside budget |
| Saw-tooth with a climbing baseline | Something survives each fight or round | Luau heap snapshots; bisect with flags |
| Climb proportional to joins | Per-player state not cleared on `PlayerRemoving` | Audit per-player tables (combat records, rate limiters) |
| `InstanceCount` climbs | Effects, sounds or debris never destroyed | Check pools and debris lifetimes |
| Heartbeat climbs, memory flat | A list iterated every frame keeps growing, or connections stack up | MicroProfiler Timers: find the growing label |
| Send kbps climbs, players flat | More and more replicated state | Attribute writes, values left in ReplicatedStorage |

## 6. Human playtest script (stage 3, 45 minutes)

1. 0–5 min: everyone joins; device list recorded (phone model, OS).
2. 5–20 min: free brawl in one arena. All phones keep the debug overlay on (gated by UserId on the server).
3. 20–25 min: "ult storm": everyone fires ultimates within 10 s, three times.
4. 25–35 min: split into 3 fights far apart (tests culling).
5. 35–40 min: rejoin wave: half the players leave and rejoin.
6. 40–45 min: survey: "Did any hit feel late? Any stutter? Did your phone get hot?"
7. The host records a server MicroProfiler dump during steps 2 and 3, and a phone capture during step 3.

## Common mistakes
- Third-party bot clients on Roblox servers.
- Testing with 2 clients and shipping 24-player servers.
- Synthetic actors writing real data or appearing on leaderboards.
- Soaking in Studio, or soaking without churn.
- Deciding thresholds after seeing the graphs.
- Sampling only total memory; no per-category or custom counters.
- Judging phone performance in the Device Simulator (it runs on your PC's hardware).
- 60-second phone tests that miss thermal throttling.

## Checklist
- [ ] `QA_Brawl` synthetic fighters run through `tryStartMove`; save layer stubbed for bots.
- [ ] Sampler logs heartbeat, memory by tag, instances, kbps, queries and custom counters.
- [ ] Instrumented remote layer reports the top 5 remotes by estimated kbps.
- [ ] Thresholds A/B/C written before each test.
- [ ] Multi-client run at 0, 100 and 250 ms simulated latency.
- [ ] 45-minute human playtest with 5+ mid phones and a server dump.
- [ ] 3–6 h soak with churn on a published private server; same-state comparison.
- [ ] Results recorded per release in the project notes.

## Sources
- Roblox docs: [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) (Server & Clients up to 8 clients; StudioTestService can run up to 8 and add players) · [StudioTestService](https://create.roblox.com/docs/reference/engine/classes/StudioTestService) (member list checked 2026-11-05) · [Stats](https://create.roblox.com/docs/reference/engine/classes/Stats) · [Identify performance issues](https://create.roblox.com/docs/performance-optimization/identify)
- Android Developers: [Best practices for ADPF](https://developer.android.com/games/optimize/adpf/best-practices-adpf) (test sustained play for 15+ minutes)
- LihFolk Vault V2: Load and Soak Testing Servers - Long Sessions and Many Clients (load sources, synthetic load pattern, sampler, curve shapes, pass criteria); Network Bandwidth Budgets and Measuring Them (A/B on DataSendKbps, instrumented remotes); Developer Console and Stats; Mobile and Low-End Optimization (15-minute phone soak)

Related: [[Combat Performance Budget at 20+ Players]] · [[Profiling Combat with the MicroProfiler]] · [[Training Dummies for Combat Testing]] · [[Combat Systems MOC]]
