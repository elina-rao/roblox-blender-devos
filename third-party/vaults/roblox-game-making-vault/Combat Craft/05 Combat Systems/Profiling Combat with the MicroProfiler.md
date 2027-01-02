---
tags: [combat, performance, microprofiler, script-profiler, developer-console, memory, debug-profilebegin, heartbeat, roblox, tooling]
source_confidence: medium (tool behaviour, shortcuts and tag meanings from the Roblox docs as summarised by LihFolk and checked against the docs walkthrough on 2026-11-05; label scheme and recipes are the vault's own; code untested)
updated: 2026-11-05
---
# Profiling Combat with the MicroProfiler

> [!tldr]
> - **Three tools, three questions.** The MicroProfiler shows *where in the frame* time goes (engine jobs plus your labels). The Script Profiler shows *which functions* use CPU over minutes (sampling at 1 or 10 kHz). The Developer Console shows *memory by category, server tick rate and live errors* on any device, including the server of a live game **[Docs]**.
> - **Open it:** Ctrl+Alt+F6 (the docs walkthrough; the reference page says Ctrl+F6, so try both). Pause with Ctrl+P. On a phone, turn the MicroProfiler on in the Roblox settings menu and open the IP:port it shows in a desktop browser. For a live server: Developer Console (F9) → MicroProfiler → Server, up to 60 frames **[Docs]**.
> - **Label every combat system with constant strings:** `debug.profilebegin("Combat.HitQuery")` … `debug.profileend()`. Begin and end on the same thread, never across a yield, and protected against errors. No string concatenation in label names.
> - **Read 30–90 frames, then Timers mode.** One frame is an anecdote. A 0.05 ms label called 300 times per frame only stands out in Timers.
> - **Combat-specific alarms:** `stepWorldThrottled` on the server (physics overloaded), long `Present/waitUntilCompleted` on phones (GPU-bound, usually VFX overdraw), `updateInvalidatedFastClusters` over 4 ms (avatar rebuilds), `GC` spikes every few seconds (Clone/Destroy per hit) **[Docs via LihFolk]**.

Labels: **[Docs]** · **[LihFolk]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Opening the tools

| Tool | How | Notes |
|---|---|---|
| MicroProfiler (Studio, desktop) | Ctrl+Alt+F6 (⌘⌥F6); Ctrl+P pauses into detailed mode | The docs disagree on Ctrl+F6 vs Ctrl+Alt+F6 **[Docs]** |
| MicroProfiler (phone) | Settings → MicroProfiler On → open the shown address in a browser on the same network; add `/90` to the URL for 90 frames | Web UI: X-Ray (allocations), Export flame graphs, Combine & Compare two dumps **[Docs via LihFolk]** |
| MicroProfiler (live server) | F9 → MicroProfiler → Server tab → frames (max 60), delay (max 4 s) → Begin; the file path is printed | Needs edit permission **[Docs via LihFolk]** |
| Dumps | Dump menu → HTML in the Roblox logs folder (`%LOCALAPPDATA%\Roblox\logs`) | Diff a "before" and an "after" dump |
| Script Profiler | Studio (View tab) or the Developer Console. Client or Server; 1 kHz (default) or 10 kHz; 1, 5 or 10 minutes, or manual stop; live polling; JSON export (durations in µs) | 10 kHz is more precise but costs more; very short calls can still be missed **[Docs]** |
| Developer Console | F9, `/console` in chat, or Roblox menu → Settings | Memory, Luau heap, Log, Server Jobs, Server Stats **[Docs]** |
| Performance Summary | Ctrl+Shift+F5 | FPS overlay used in the docs walkthrough **[Docs]** |
| Performance Stats bar | Ctrl+Alt+F7 | Memory, CPU, GPU, network, ping **[Docs]** |
| Render stats / data ping | Shift+F2 / Shift+F3 (client) | Draw calls; per-client data ping **[Docs]** |
| Network simulation | Alt+S in Studio testing | Latency, jitter, loss **[Docs]** |

**Studio skews everything.** Server and client share one process in a solo test, and Studio adds its own cost. Use Studio to find *which label*. Measure *how much* on the desktop client, a phone and a live server **[Docs]**.

## 2. Reading the timeline

- **Frame bars:** height is frame time; 16.67 ms = 60 fps, 33.3 ms = 30 fps. Orange bars mean jobs (scripts, physics, animation) took longer than render. Blue means render dominated. Red means render dominated *and* the GPU wait went over 2.5 ms (GPU-bound) **[Docs via LihFolk]**. Trust frame time over colour.
- **Shapes:** uniformly tall bars = a constant per-frame cost. Rare spikes = bursts (GC, creation, first-use loads). Every other frame tall = a cadence scheduler.
- **Navigation:** drag to pan, scroll to zoom, right-click a label to zoom to its duration, left-click a label to graph it, Ctrl+F to search labels **[Docs via LihFolk]**.
- **Modes:** Timers (totals and call counts; sort by total), Counters (memory and instances over time), Groups/Threads (web), Hidden (graph only).

### Engine labels to recognise in a fight

| Label | Combat meaning |
|---|---|
| `RunService.Heartbeat` / `Simulation/gameStepped/RunService.Stepped` / `Render/PreRender/RunService.RenderStepped` | Your per-frame handlers: hit queries, rewind buffer, VFX steppers, camera |
| `WaitingHybridScriptJob` | Resuming threads (`task.wait`, `WaitForChild`). Many `task.delay` per hit show up here |
| `GC` | Garbage collection: per-hit tables, closures, Clone/Destroy |
| `stepAnimation` | Animators advancing tracks: grows with characters × playing tracks |
| `stepHumanoid` | Humanoid state: grows with characters and NPCs |
| **`stepWorldThrottled`** | Physics overloaded; only real-time assemblies simulated. Ragdolls and debris are the usual cause |
| `interpolateNetworkedAssemblies` | Smoothing other players' characters |
| `updateDynamicParts` | Beams, particle emitters, Humanoids |
| `updateInvalidatedFastClusters` | Avatar/skinned geometry rebuilds; over 4 ms suggests too many invalidations (welding or recolouring parts on hit) |
| `Id_Transparent` / `Present/waitUntilCompleted` | Transparent pass / GPU wait: VFX overdraw |
| `Replicator/ProcessPackets`, `Allocate Bandwidth and Run Senders` | Incoming / outgoing replication: a broadcast storm shows here |
| `UpdateUILayouts` | HUD bars or damage numbers writing `Size`/`Text` every frame |

## 3. Our label scheme

One label per combat system and phase. Constant strings, dotted names, so Ctrl+F `Combat.` finds them all.

| Side | Label | Wraps |
|---|---|---|
| Server | `Combat.Intent` | Remote handler: validate, rate limit, route |
| Server | `Combat.HitQuery` | `GetPartBoundsInBox`/casts plus dedupe |
| Server | `Combat.Rewind` | History lookup and target rewind |
| Server | `Combat.ApplyHit` | Resolve order: i-frames → parry → block → damage → stun |
| Server | `Combat.Broadcast` | Batching and `FireClient` calls |
| Server | `Combat.History` | Per-Heartbeat root CFrame ring buffer |
| Server | `Combat.Status` | Central status-effect tick |
| Client | `CombatFX.Hint` | Decode a hint and pick a template |
| Client | `CombatFX.Spawn` | Pool fetch plus `Emit` |
| Client | `CombatFX.Step` | Shared stepper for live effects |
| Client | `CombatUI.Bars` | Health and posture bars |
| Client | `CombatCam` | Shake and lock-on |

## 4. Profiling helpers (strict Luau, UNTESTED)

```lua
--!strict
-- ReplicatedStorage/Shared/Prof.luau  (UNTESTED sketch)
-- Balanced, error-safe MicroProfiler labels plus per-second counters.
-- Rules: constant label strings only; never yield inside fn.
local RunService = game:GetService("RunService")

local Prof = {}

local ENABLED = true -- labels are cheap at system granularity; keep them in shipped builds

function Prof.run(label: string, fn: () -> ())
	if not ENABLED then
		fn()
		return
	end
	debug.profilebegin(label)
	local ok, err = pcall(fn)
	debug.profileend() -- always closes, even if fn errored
	if not ok then
		error(err, 0)
	end
end

-- Counters: e.g. hit queries per second, readable from an attribute on the debug overlay.
local counts: { [string]: number } = {}
local perSecond: { [string]: number } = {}

function Prof.count(name: string, n: number?)
	counts[name] = (counts[name] or 0) + (n or 1)
end

function Prof.read(name: string): number
	return perSecond[name] or 0
end

local acc = 0
RunService.Heartbeat:Connect(function(dt: number)
	acc += dt
	if acc >= 1 then
		for name, c in counts do
			perSecond[name] = c / acc
		end
		table.clear(counts)
		acc = 0
	end
end)

return Prof
```

Using it in the hit path (server):

```lua
--!strict
-- Inside the server hit resolver (UNTESTED). Labels wrap whole phases, not each target.
local Workspace = game:GetService("Workspace")
local Prof = require(game:GetService("ReplicatedStorage").Shared.Prof)

local function queryBox(cf: CFrame, size: Vector3, params: OverlapParams): { BasePart }
	local parts: { BasePart } = {}
	Prof.run("Combat.HitQuery", function()
		parts = Workspace:GetPartBoundsInBox(cf, size, params)
	end)
	Prof.count("hitQueries")
	Prof.count("hitQueryParts", #parts) -- parts returned per query reveals bad filters
	return parts
end

return queryBox
```

Why `pcall` here and not per target: `pcall` has a small cost, so wrap once per phase **[LihFolk]**. If the closure allocation matters in a hot loop, call `debug.profilebegin`/`debug.profileend` directly around code that cannot error or yield.

**Parallel Luau:** work after `task.desynchronize()` shows on worker-thread rows, not under Heartbeat. Check the Threads view to see whether hit queries really spread out **[LihFolk]**.

## 5. Combat profiling recipes

**"The server lags during big fights."**
1. Developer Console → Server Jobs → Heartbeat → Steps Per Sec. Below about 55 sustained is a problem **[Docs]**.
2. Record a server MicroProfiler dump (60 frames) during the fight.
3. Look under Heartbeat for `Combat.*` labels, `stepWorldThrottled` (ragdolls and debris) and `Allocate Bandwidth and Run Senders` (broadcast storm).
4. Timers mode: sort by total. Compare `Combat.HitQuery` time with the `hitQueryParts` counter. Many parts per query means the filter includes map or debris.

**"Phones drop to 20 fps when ults go off."**
1. Phone MicroProfiler via the browser, 90 frames around the ult.
2. Red bars plus long `waitUntilCompleted` → GPU: overdraw from big transparent pieces ([[VFX Performance Budgets]]).
3. Orange bars plus `CombatFX.Spawn` → instance churn: pool templates; check for `GC`.

**"A hitch every few seconds in long fights."**
1. Pause on the tall bar. Look for `GC`, a burst of `updateInvalidParts`, or `Rebuild Z-order list` (damage numbers created and destroyed).
2. Use X-Ray (press C to switch between count and size) to find allocation hot spots.
3. Typical fix: pooled hit effects and damage numbers, reused tables for hit rows.

**"First use of a skill stutters."** Asset load or clone on that frame. Preload clips and VFX templates when the kit is equipped (`ContentProvider:PreloadAsync`), and cache tracks per Animator.

**"Ping feels high in fights but not idle."** Shift+F3 data ping vs network ping. Data ping far above network ping means replication queues are backed up → find the top talker ([[Combat Load Testing Plan]], instrumented remotes) **[Docs]**.

## 6. Script Profiler and memory

- **Script Profiler** for "which function": record 1 minute of a scripted 8-dummy brawl on the server at 1 kHz, then sort the Functions view by total. Use 10 kHz only for short captures. Export the JSON to compare before and after **[Docs]**.
- **Memory (Developer Console → Memory, client and server):** PlaceMemory matters most. For combat watch `LuaHeap` (leaked tables and connections), `Instances` (effects never destroyed), `Signals` (connections per hit or respawn), **`Animation`** (rising across equip/unequip = a track leak), `GraphicsParticles` and `GraphicsTexture` (VFX), and `Sounds` **[Docs via LihFolk]**.
- Script access: `Stats:GetTotalMemoryUsageMb()` and `Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.LuaHeap)`, plus `Stats.HeartbeatTime`, `Stats.DataSendKbps` and `Stats.InstanceCount`. The units of the non-Ms properties aren't stated on the reference page; check them before hard-coding thresholds **[Docs via LihFolk; Unverified units]**.
- **Healthy curve:** memory rises and then flattens. A saw-tooth with a flat baseline is fine. A climbing baseline is a leak ([[Combat Load Testing Plan]]).

## Common mistakes
- Labels built with string concatenation (`"Hit_" .. name`): GC churn and hundreds of unreadable labels.
- `task.wait` or a yielding call between `profilebegin` and `profileend`, so the label stays open across frames.
- An error inside a label with no `pcall`, leaving the label open.
- Profiling one frame, or only in solo Studio.
- Reading memory in Studio and trusting it.
- Confusing the Developer Console *Network* tool (HTTP calls) with replication traffic.
- Labels on every function, so the timeline is unreadable.
- Running the Script Profiler at 10 kHz for 10 minutes and blaming the game for the overhead.

## Checklist
- [ ] Every combat system has one constant-string `Combat.*` / `CombatFX.*` label; begin/end balanced, never across a yield.
- [ ] Counters for hit queries and parts per query, readable on the debug overlay.
- [ ] Server dump recorded during a full-lobby brawl; Steps Per Sec logged.
- [ ] Phone capture (browser UI) of an ult-heavy fight; GPU wait checked.
- [ ] Timers mode sorted by total; top 5 labels written down for each release.
- [ ] Memory baseline per category (client phone, server at full load) for each release.
- [ ] Before and after dumps compared for every optimisation.

## Sources
- Roblox docs: [Use the MicroProfiler (walkthrough)](https://create.roblox.com/docs/studio/microprofiler/use-microprofiler) (Ctrl+Alt+F6, Ctrl+P, Ctrl+Shift+F5, `debug.profilebegin` example; checked 2026-11-05) · [Identify performance issues](https://create.roblox.com/docs/performance-optimization/identify) · [Script Profiler](https://create.roblox.com/docs/studio/optimization/scriptprofiler) (1/10 kHz, durations, client/server, JSON export) · [Developer Console](https://create.roblox.com/docs/studio/developer-console) · [Stats](https://create.roblox.com/docs/reference/engine/classes/Stats)
- LihFolk Vault V2: MicroProfiler Guide (tag tables, frame colours, label rules, recipes); Developer Console and Stats (memory categories, `DeveloperMemoryTag`, overlays); Performance and Memory (animation track leaks)

Related: [[Combat Performance Budget at 20+ Players]] · [[Combat Load Testing Plan]] · [[VFX Performance Budgets]] · [[Combat Systems MOC]]
