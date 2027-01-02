---
tags: [combat, parry, ping, latency, fairness, combos, deepwoken, frame-data]
source_confidence: medium (latency arithmetic computed; Deepwoken ping compensation from official patch notes mirrored on the wiki, Feb 2024; human reaction figures are rule of thumb; code untested)
updated: 2026-11-05
---
# Ping and Parry Fairness

> [!tldr]
> - **Ping eats the defender's reaction time, not the attacker's.** The server starts the move when the attacker's request arrives and times the hit from that moment, so the attacker's one-way is already spent before the server clock starts. From there the defender sees the windup `defender one-way + buffer` late, and the parry needs another `defender one-way` to reach the server. At 100 ms that is about **0.20 s gone** before any human reaction, plus the capped attacker lead `L`. [Computed]
> - **Server rule (keep it):** the parry window opens at **server receive time** and runs `window + grace`. Grace = a base of about 0.05 s plus **half the defender's smoothed ping, capped** (total ≤ 0.1 s). Deepwoken does something similar: **up to +0.1 s of parry frames at high ping**, averaged so spikes don't count (Feb 2024 patch). [Patch]
> - **The attacker's latency lead takes from the defender.** Scheduling the server hit at `hitTime − attackerOneWay` makes high-ping attackers *faster* on the defender's screen. Cap the lead (≤ 0.06-0.1 s) and never rewind defensive timings.
> - **Combos get looser with ping, not tighter.** A true combo needs `hitstun ≥ gap to next hit + about 0.1 s`. At high attacker ping the server receives inputs late and bunched. Hitstun margin and server-side input banking keep honest strings true without letting victims mash out.
> - **Design consequence:** moves you want parried *on reaction* need about **0.40 s startup at 100 ms, 0.46 s at 150 ms and 0.56 s at 250 ms** (trained 0.25 s reaction). M1s can stay faster because they are parried on rhythm and read.

Revised 2026-11-05: removed the double-counted attacker one-way from the reaction budget (now `R_max = hitTime − L + grace − d − I`, because the server times hits from receive time on its own clock), with the clock assumption stated and the table and startup floors recomputed (0.46 s at 150 ms instead of ~0.54 s); question raised by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: checklist reaction-parry floor changed from "about 0.45 s" to 0.46 s at 150 ms (starting value 0.55 s), matching this note's own table.

Labels: **[Patch]** Deepwoken patch notes via the wiki · **[Computed]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Where the defender's time goes

Attacker RTT `a`, defender RTT `d`, replication/interpolation buffer `I` (unknown on Roblox, about 0.1 s assumed; see [[Network Feel and Latency Budgets]]), server latency lead `L` on the attacker's hit, human reaction `R`.

**Clock assumption (the vault's architecture):** the server starts the move at **receive time** `T` on its own clock and schedules the hit at `T + hitTime − L` ([[Server Validation and Lag Compensation]], [[Hit Timing - Markers vs Timers]]). The attacker's windup reaches viewers through the server either way (owner-played animation goes owner → server → viewers, arriving at the server about when the remote does), so the defender sees it at `T + d/2 + I`. Everything below is measured from `T`.

Time the defender has between the server's hit and the parry being needed: the parry must reach the server before `T + hitTime − L + grace`. It arrives at `T + d/2 + I + R + d/2`. So the largest reaction time that still parries:

`R_max = hitTime − L + grace − d − I`

The attacker's ping enters only through the lead `L` (capped at 0.06 s). An earlier version also subtracted `a/2`, which counted the attacker's one-way twice: once as the delay before `T` (which the server clock never sees) and once through `L`. That form is only right if the server timed hits from the attacker's **press** (a client timestamp), which this vault forbids. It overstated the needed startup by `a/2` (0.03–0.12 s); see [[Frame Advantage and Pressure in Roblox Combat]], which raised the question. If you ever replace receive-time scheduling with client timestamps or full attacker rewind of the hit time, put the `a/2` back.

| a | d | I | L | grace | Startup `hitTime` | R_max | Verdict |
|---|---|---|---|---|---|---|---|
| 0.05 | 0.05 | 0.10 | 0.025 | 0.075 | 0.30 | 0.20 s | M1: only on read/rhythm |
| 0.10 | 0.10 | 0.10 | 0.05 | 0.10 | 0.30 | 0.15 s | M1: only on read |
| 0.10 | 0.10 | 0.10 | 0.05 | 0.10 | 0.50 | 0.35 s | Heavy/crit: reactable |
| 0.20 | 0.20 | 0.10 | 0.06 | 0.10 | 0.50 | 0.24 s | Borderline for a high-ping defender |
| 0.20 | 0.05 | 0.10 | 0.06 | 0.075 | 0.50 | 0.37 s | Attacker's ping costs the defender only the capped lead `L` |
| 0.05 | 0.20 | 0.10 | 0.025 | 0.10 | 0.50 | 0.28 s | Defender's own ping counts twice (`d`, not `d/2`) |

Human visual reaction to an expected cue is about 0.2-0.25 s for a trained player (rule of thumb; well-known reaction-time ranges). The table says: **criticals and skills around 0.5 s startup are reactable at ordinary ping, and M1s at 0.3 s never are.** That matches Deepwoken's feel: M1 parries are rhythm and reads, crit parries are reactions. [Computed]

**The defender's own ping counts twice** (they see late *and* their answer travels). Ping-scaled grace exists for exactly this reason.

## 2. The parry rule set

1. **Open from receive time.** `parryUntil = receiveTime + window + grace(defender)`. Never from a client timestamp ([[Block Parry and Posture]]).
2. **Grace from smoothed ping.** Use an exponential moving average of `GetNetworkPing()` sampled every 0.5-1 s, ignore samples more than 2× the average (spikes), then `grace = clamp(0.05 + 0.5 · avgRTT, 0.05, 0.10)`. Deepwoken's documented cap is the same order (+0.1 s). [Patch + Rule of thumb]
3. **Same-moment ties go to the defender.** If the hit and the parry are processed in the same server step, resolve the parry first.
4. **Late-parry tolerance (optional, off by default).** Accept a parry that arrives up to about 0.05 s after the hit **only if** the hit's damage hasn't been applied yet (hold hit resolution for one frame). Turn it on only if playtests show "I parried and still got hit" at normal ping. Log every use.
5. **Whiff cost stays.** Grace widens the success window, not the spam window. The parry cooldown (about 1.0-1.2 s, reset on success) stays the same for everyone ([[Deepwoken Parry Feint and Posture Numbers]]).
6. **Feints must end before the defender's view of the hit frame.** A feint at `hitTime − 0.15 s` on the server is seen by the defender `d/2 + I` later, and their answer needs another `d/2` to get back. At 200 ms that lands *after* they committed. Lock feints out at least `0.15 s + capped latency` before the hit ([[Input Buffering Cancels and Feints]]).

## 3. Combos under ping

| Problem | Cause | Fix |
|---|---|---|
| String drops at high attacker ping | Inputs arrive late or bunched; the server sees a gap longer than hitstun | Hitstun ≥ gap + 0.1 s ([[Combat Systems MOC]] rule 6); server **banks** early inputs instead of refusing them |
| Victim escapes between hits on their own screen | Victim sees hits late, hitstun ends locally before the next hit replicates | Stun is a server-time deadline; the victim's client locks input until `StunUntil` in server time, not from local receipt |
| Air combos fall apart | Float curves start at different local times | Both owners run the curve from the server `t0` ([[Launchers and Air Combo System]]) |
| High-ping attacker lands "unreactable" hits | Uncapped latency lead or rewind | Cap `L` and rewind (0.25 s) |
| Low-ping players complain about "hit after I parried" vs high-ping attackers | Rewind used for parry decisions | Rewind decides *reach*, never parry timing |

## 4. Strict Luau sketch: smoothed ping and parry grace (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/PingModel.luau  (UNTESTED sketch, not run in Studio)
local Players = game:GetService("Players")

local SAMPLE_EVERY = 0.75
local ALPHA = 0.2          -- EMA weight per sample
local SPIKE_FACTOR = 2     -- ignore samples above 2x the current average
local MAX_RTT = 0.4        -- clamp: inflated ping buys at most this much

local avg: { [Player]: number } = {}

local PingModel = {}

function PingModel.rtt(player: Player): number
	return avg[player] or math.clamp(player:GetNetworkPing(), 0, MAX_RTT)
end

-- Grace added to the parry window for this defender (seconds).
function PingModel.parryGrace(player: Player): number
	return math.clamp(0.05 + 0.5 * PingModel.rtt(player), 0.05, 0.10)
end

-- Latency lead for server-scheduled hits by this attacker (seconds).
function PingModel.hitLead(player: Player): number
	return math.min(0.5 * PingModel.rtt(player), 0.06)
end

task.spawn(function()
	while true do
		task.wait(SAMPLE_EVERY)
		for _, player in Players:GetPlayers() do
			local sample = math.clamp(player:GetNetworkPing(), 0, MAX_RTT)
			local current = avg[player]
			if current == nil then
				avg[player] = sample
			elseif sample <= current * SPIKE_FACTOR + 0.02 then
				avg[player] = current + ALPHA * (sample - current)
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(player) avg[player] = nil end)

return PingModel
```

Use `PingModel.parryGrace(defender)` where [[Block Parry and Posture]] sets `parryUntil`, and `PingModel.hitLead(attacker)` in the server hit scheduler ([[Hit Timing - Markers vs Timers]]). Log `(defender RTT, grace, parried?)` to check that parry success rate doesn't rise with ping. If it does, the grace is too generous and ping-inflating (or a VPN) has become an advantage.

## 5. Fairness checks to run

- Parry success rate by RTT bucket (0-80, 80-150, 150-250, 250+ ms). The goal is a flat line, or a slight slope down with ping. A slope up means grace is too big.
- Combo-drop rate by attacker RTT. Should be flat up to 200 ms.
- "Hit after dodge/parry" reports with both players' RTTs attached (a debug overlay that shows server receive time vs hit time).
- Autoparry statistics stay separate: reaction times under about 0.12 s after the *server* startup begins, net of the defender's RTT, are suspicious ([[Anti-Exploit for Combat]]).

## Common mistakes
- Unsmoothed `GetNetworkPing()` per parry, so jitter makes the window flicker.
- Uncapped ping grace: a player who inflates their ping gets a giant window.
- Using the rewind result to decide whether a parry was in time.
- Feint lockout tuned at 0 ms in Studio.
- M1s designed to be parried on reaction, which at real ping is impossible, so players feel cheated.
- Victim's hitstun timed from local message receipt instead of the server deadline.

## Checklist
- [ ] Parry window from receive time + ping-scaled grace (≤ 0.1 s), smoothed and clamped.
- [ ] Ties resolved in the defender's favour; late-parry tolerance off until data says otherwise.
- [ ] Server hit latency lead capped (≤ 0.06 s).
- [ ] Feint lockout includes latency margin.
- [ ] Reaction-parry moves have startup ≥ 0.46 s at 150 ms (starting value 0.55 s); M1 parry is a rhythm/read skill by design.
- [ ] Parry success and combo drops logged by RTT bucket.

## Sources
- Deepwoken patch notes (23 Feb 2024, ping-based parry frames up to +0.1 s, averaged) as mirrored on the wiki; see [[Deepwoken Parry Feint and Posture Numbers]]
- [Roblox docs: Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- [Infil: fighting game netcode explainer](https://words.infil.net/w02-netcode-p4.html) (fixed small delay beats variable delay; remote moves appear partway into startup)
- [Gabriel Gambetta: Lag compensation](https://www.gabrielgambetta.com/lag-compensation.html) (the victim pays for favouring the attacker)
- [Edgegap summary of the Overwatch GDC 2017 netcode talk](https://edgegap.com/blog/game-backend-deep-dive-overwatch-2016-netcode-architecture-rollback) (shooter-favour cut off at high RTT)
- LihFolk Vault V2: Client Prediction and Reconciliation for Combat (cooldown tolerance 0.95x, banking measured); Markers and Events (server time = marker − 0.06 s)

Related: [[Network Feel and Latency Budgets]] · [[Block Parry and Posture]] · [[Server Validation and Lag Compensation]] · [[Combat Systems MOC]]
