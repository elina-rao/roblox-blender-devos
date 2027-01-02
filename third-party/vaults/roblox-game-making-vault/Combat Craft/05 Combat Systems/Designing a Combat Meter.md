---
tags: [combat, meter, resources, ultimate, comeback, snowball, decay, design, luau, lune, anti-exploit, attributes]
source_confidence: medium (design maths and gain shapes are ours; comparison numbers from [[Meter Systems Across Games]]; pure Luau module ran in Lune 0.10.5 with 27 passing checks and a 3-shape simulation on 2026-11-05, not type-checked; the Roblox server wrapper is untested)
updated: 2026-11-05
---
# Designing a Combat Meter

> [!tldr]
> - Decide the **politics first**: who should reach the meter first, the winner (snowball), the loser (comeback) or both at about the same time (climax clock)? Fill sources decide it. In our 3-shape simulation of an even duel, **dealt-only** gave the leader a full bar at opening 4 and the trailer never; **1:1 dealt/taken** filled both at opening 5; **taken-weighted 0.8/1.2 with a ×(1 + HP deficit) catch-up** filled the trailer at opening 4 and the leader at opening 6.
> - Our default for a Deepwoken-paced duel game: **climax meter** at `dealt 0.8 + taken 1.2 points per 1% HP`, catch-up `1 + 1.0 × deficit`, parry +8, block +2, perfect dodge +4, kill fills it; **per-event cap 25, 40 per 2 s window**; decays 5/s after 8 s quiet; becomes a timer when activated; no gain while active.
> - **Meter must never buy**: an unblockable *and* undodgeable hit, a kill from neutral, damage while invulnerable, an escape that also kills, a lockout of the opponent's defence longer than a combo, or a refill of itself. Every purchase needs a counter (block, punish on block, interrupt, can't KO).
> - **Roblox:** the meter lives in a server table; clients see it through **attributes** (`Meter`, `MeterActiveUntil`) written at most ~10 times a second; gain is only called from the server's own hit resolution, never from a remote; activation is a no-argument, rate-limited request. Pure rules module below ran in Lune.

Canonical name: the activation remote is `Intent` verb Ult; see [[Combat Network Protocol]].

Labels: **[Computed]** our arithmetic or the Lune run · **[Ours]** design choice · **[FG]/[Wiki]** see [[Meter Systems Across Games]] · **[Docs]** Roblox docs via the read-only LihFolk vault.

## 1. Pick the meter's job

| Job | Fill from | Spend on | Example | Our use |
|---|---|---|---|---|
| **Spend meter** (pieces) | Attacking, approaching, passive regen | Enhanced skills, defensive specials | SF6 Drive, GGST Tension, Deepwoken Ether | Ether-like mana for skills ([[Cooldowns Stamina and Resources]]) |
| **Climax meter** (fill once) | Damage dealt and taken, parries | Awakening / ultimate | TSB, JJS, Overwatch | Awakening ([[Ultimate and Awakening Meters]]) |
| **Escape meter** | Damage taken, faster when low | Burst | JJS evasive, GGST Burst, Deepwoken Tempo → Vent | Burst ([[Combo Breakers and Bursts]]) |
| **Outnumbered meter** | Defence while outnumbered | Parry-all + buff | For Honor Revenge | Resolve ([[Team Fights and Outnumbered Combat]]) |
| **Liability meter** | Blocking | Nothing (raises damage taken) | GGST R.I.S.C. | Already covered by posture ([[Block Parry and Posture]]) |

Rule **[Ours]**: no two meters fill from the same event at full rate. If burst and awakening both fill from damage taken, a single combo fills both and the loser gets two tools at once. Our split: burst = taken-heavy, awakening = mixed with a dealt share, Resolve = defence only and only when outnumbered.

## 2. Gain maths

**Points per event.**
`gain = base(source) × (1 + c × deficit)`, where `deficit = max(0, otherHP − selfHP)` in 0..1 and `base` is `k_dealt × %HP dealt`, `k_taken × %HP taken`, or a flat value for block/parry/dodge/kill. Then `min(gain, perEventCap)` and the rolling window cap.

**Where should the bar fill?** Pick the fraction of a fight at which the climax should arrive, then solve.
- Our pace ([[Power Budget and Kit Balancing]]): OTK 3–4, duel TTK 20–30 s. In a close duel the loser takes 100% and the winner about 50% before the kill, so each player sees about **150% HP of dealt + taken** in a fight **[Computed]**.
- Each player's points over a fight are `k_dealt × dealt + k_taken × taken`. With dealt + taken ≈ 150 per player, a climax at about 65% of the fight needs `k_avg × 0.65 × 150 ≈ 100` → **average of k_dealt and k_taken ≈ 1.0** (sum ≈ 2.0). With 0.8 / 1.2 the winner (100 dealt, 50 taken) ends on 140 points and the loser (50 dealt, 100 taken) on 160, so both fill before the kill and the loser first **[Computed]**. The simulation confirms the bar fills at openings 4–6 of a 6-opening fight.
- Battlegrounds pace (TSB/JJS, half the TTK, many opponents): fill it from one kill's worth of damage, or across lives as JJS does (286 damage dealt is almost three players' HP).

**Flat sources.** Parry +8, block +2, perfect dodge +4 **[Ours]**. A parry is worth about the same as taking 7% HP, so a defender who parries well charges without bleeding. For Honor orders the same way (parry > block > dodge > damage) **[Wiki]**.

**Passive gain.** Overwatch's 5 points/s is a floor that guarantees an ult eventually. Leave it at 0 for duels (no ult for standing still) and consider 0.5–1/s for big FFA servers where some players never land a hit.

## 3. Comeback vs snowball

Simulation **[Computed, Lune]**: equal fighters, each landed combo = 20% HP, leader wins openings W W L W L W. Values are leader/trailer meter after each opening (max 100, caps off).

| Shape | 1 | 2 | 3 | 4 | 5 | 6 | First full |
|---|---|---|---|---|---|---|---|
| A. Dealt-only, 2.0/% (JJS awakening shape) | 40/0 | 80/0 | 80/40 | **100**/40 | 100/80 | 100/80 | Leader at 4; trailer never |
| B. Symmetric 1.0/1.0 | 20/20 | 40/40 | 60/60 | 80/80 | **100/100** | — | Both at 5 |
| C. 0.8 dealt / 1.2 taken + catch-up 1.0 | 16/24 | 32/53 | 56/75 | 72/**100** | 96/100 | **100**/100 | Trailer at 4, leader at 6 |

Reading it:
- **A is a snowball**: the player already winning gets the transformation, and the loser's only answer is to not lose. It fits a 25-player brawl where a "winner" changes every fight; it's wrong for duels.
- **B is a clock**: fair, but both awaken together and the awakenings cancel out.
- **C is a soft comeback**: the trailer gets one window to turn it around, and the leader still gets theirs two openings later. This is our default.
- Too much comeback is also bad: if catch-up is so strong that losing two openings on purpose is the best way to get an awakening, players will sandbag. Watch for it in telemetry: awakening win rate by HP at activation ([[Build Meta Management and Telemetry]]). Keep `c ≤ 1.0` and the trailer's lead to about two openings.

Other comeback levers, from strongest to mildest: free escapes (burst), damage buffs at low HP (Tekken Rage +10%), faster meter at low HP (GGST Burst, JJS evasive), defender-side meter share (SF6 70%). Use the mild ones on the climax meter and the strong ones only on escape meters.

## 4. Decay and banking

| Rule | Value [Ours] | Why |
|---|---|---|
| Decay delay | 8 s after the last meter event | Longer than one neutral phase (5 s), so it never decays mid-fight |
| Decay rate | 5/s | A full bar empties in 20 s once the fight is over |
| Full bar | Doesn't decay once full? **Decision**: it does, but only in open world after leaving combat tag ([[Combat Tagging and Combat Logging]]) | Stops walking into the next fight already awakened |
| Ranked rounds | Reset to 0 each round, or carry like SF6/GGST | SF6 Super and GGST Burst carry over rounds, which is a strategic choice: spend to win this round or bank it |
| Death | Battlegrounds: keep (TSB per guide); duel: reset | Keeping on death is itself a comeback for the loser of the last life |

Deepwoken's Tempo (1% per 0.6 s, so the bar empties in ~60 s **[Computed]**) is a good reference for a meter that should not carry from one fight to the next but survives a short chase.

## 5. Anti-loop and anti-farm rules

| Abuse | Rule | Source of idea |
|---|---|---|
| Spend → gain → spend loops | No gain while active; ult damage builds nothing; −90% gain for 3 s after any spend | Overwatch, GGST Tension Penalty |
| Multi-hit moves fill the bar in one go | Per-event cap 25, 40 per 2 s window | [Ours] |
| Farming a friend or an alt | Gain only from hostile players; per-victim diminishing returns (after 100 points from one victim in 60 s, ×0.25); no gain from training dummies outside training mode | [Ours]; see [[Training Dummies for Combat Testing]] |
| Farming NPCs for PvP meter | NPC damage gives ×0.25 or a separate PvE meter | [Ours] |
| Meter on whiff | Only confirmed hits, blocks, parries, dodges | SF6 states "no meter on whiff" |
| Running away with a full bar | Decay after leaving combat; GGST-style penalty is overkill for us | GGST Negative Penalty |

## 6. What meter should never buy

| Never | Why | What to do instead |
|---|---|---|
| A hit that is **unblockable, undodgeable and unparryable** | No counterplay = the bar is a kill timer | Make ults blockable, or unblockable but dodgeable with a long tell ([[Ultimate Move Staging]]) |
| A **kill from neutral** | One correct guess shouldn't end a duel | Ults must hit-confirm or start a cinematic only after a confirmed hit; cap ult damage at ≤30% HP at our pace ([[Power Budget and Kit Balancing]]) |
| **Damage while fully invulnerable** | No way to interact | Protect the intro only; real moves have normal hurtboxes ([[Invincibility Types]]) |
| An **escape that also kills** | Escapes must stay escapes | Burst damage is 0 or can't KO (Tekken Heat Burst, SF6 Drive Reversal) |
| Long **defence lockouts** on the opponent | "You can't block for 5 s" is an unbeatable move in disguise | Short guard-crush on a confirmed hit only |
| **Stacked** armor + damage buff + heal + stun immunity | Each alone is fine; together they remove all answers | Pick two per awakening; For Honor's Revenge keeps guard-break vulnerability |
| A **refill of itself** | Infinite awakening | No gain while active |
| Anything bought with **Robux** | Pay-to-win in PvP | Cosmetic awakening VFX only ([[Monetisation in Roblox Combat Games]]) |

## 7. Pure meter module (ran in Lune)

Ran in Lune 0.10.5 on 2026-11-05: 27 checks pass (gains, catch-up, per-event and window caps, NaN/inf/negative rejection, decay delay and rate, activation as timer, no gain while active, spend). Not type-checked (no luau-analyze on PATH). Time is injected so the same file runs in Lune and in game.

```lua
--!strict
-- Meter.luau: pure meter rules (no Roblox services). The server owns one State per fighter
-- and passes the server clock in. Time is seconds (workspace:GetServerTimeNow() in game).

export type Source = "dealt" | "taken" | "blocked" | "parried" | "perfectDodge" | "kill" | "passive"

export type Config = {
	max: number,
	-- points per 1% of max HP for damage sources; flat points for the rest
	perPct: { dealt: number, taken: number },
	flat: { blocked: number, parried: number, perfectDodge: number, kill: number },
	passivePerSec: number,
	-- comeback: gain x (1 + catchUp * hpDeficit), deficit = max(0, otherHp - selfHp) in 0..1
	catchUp: number,
	-- anti-farm caps
	maxPerEvent: number,
	maxPerWindow: number,
	window: number,
	-- decay after a quiet period (0 = never decays)
	decayDelay: number,
	decayPerSec: number,
	-- while active the meter is a timer: drains to 0 over the duration, no gain
	activeDuration: number,
}

export type State = {
	value: number,
	lastEventAt: number,
	lastTickAt: number,
	windowStart: number,
	windowGain: number,
	activeUntil: number,
}

export type Context = { now: number, selfHp: number, otherHp: number } -- HP as fractions 0..1

local Meter = {}

function Meter.newState(now: number): State
	return { value = 0, lastEventAt = now, lastTickAt = now, windowStart = now, windowGain = 0, activeUntil = 0 }
end

function Meter.isActive(s: State, now: number): boolean
	return now < s.activeUntil
end

local function finite(x: number): boolean
	return x == x and x ~= math.huge and x ~= -math.huge
end

-- Returns points actually added. `amount` is % of max HP for dealt/taken, ignored otherwise.
function Meter.gain(s: State, cfg: Config, source: Source, amount: number, ctx: Context): number
	if Meter.isActive(s, ctx.now) then
		return 0
	end
	if not finite(amount) or amount < 0 then
		return 0
	end
	local base: number
	if source == "dealt" or source == "taken" then
		base = amount * cfg.perPct[source]
	elseif source == "passive" then
		base = amount * cfg.passivePerSec -- amount = seconds
	else
		base = (cfg.flat :: any)[source] or 0
	end
	local deficit = math.clamp(ctx.otherHp - ctx.selfHp, 0, 1)
	local add = base * (1 + cfg.catchUp * deficit)
	-- per-event and rolling-window caps (kills are exempt so a kill can still fill the bar)
	if source ~= "kill" then
		add = math.min(add, cfg.maxPerEvent)
		if ctx.now - s.windowStart >= cfg.window then
			s.windowStart = ctx.now
			s.windowGain = 0
		end
		add = math.min(add, math.max(0, cfg.maxPerWindow - s.windowGain))
		s.windowGain += add
	end
	local before = s.value
	s.value = math.min(cfg.max, s.value + add)
	if source ~= "passive" then
		s.lastEventAt = ctx.now
	end
	return s.value - before
end

-- Call on a fixed tick (e.g. every 0.25 s). Applies decay or the active drain.
function Meter.tick(s: State, cfg: Config, now: number)
	local dt = math.max(0, now - s.lastTickAt)
	s.lastTickAt = now
	if s.activeUntil > 0 then
		if now >= s.activeUntil then
			s.activeUntil = 0
			s.value = 0
			s.lastEventAt = now
		else
			s.value = cfg.max * (s.activeUntil - now) / cfg.activeDuration
		end
		return
	end
	if cfg.decayPerSec > 0 and now - s.lastEventAt >= cfg.decayDelay then
		s.value = math.max(0, s.value - cfg.decayPerSec * dt)
	end
end

function Meter.canSpend(s: State, cost: number, now: number): boolean
	return not Meter.isActive(s, now) and s.value >= cost
end

function Meter.spend(s: State, cost: number, now: number): boolean
	if not Meter.canSpend(s, cost, now) then
		return false
	end
	s.value -= cost
	s.lastEventAt = now
	return true
end

-- Awakening-style activation: needs a full bar, then the bar becomes the timer.
function Meter.activate(s: State, cfg: Config, now: number): boolean
	if Meter.isActive(s, now) or s.value < cfg.max then
		return false
	end
	s.activeUntil = now + cfg.activeDuration
	return true
end

return Meter
```

Test excerpt (the full file also prints the simulation table above):

```lua
local c, s = cfg(), Meter.newState(0)
check("dealt 10% = 8", near(Meter.gain(s, c, "dealt", 10, even(0)), 8))
check("catch-up x1.4", near(Meter.gain(Meter.newState(0), c, "dealt", 10,
	{ now = 0, selfHp = 0.4, otherHp = 0.8 }), 8 * 1.4))
check("per-event cap 25", near(Meter.gain(s, c, "taken", 50, even(0)), 25))
check("NaN rejected", Meter.gain(s, c, "dealt", 0 / 0, even(0)) == 0)
```

## 8. Roblox wiring (UNTESTED sketch)

```lua
--!strict
-- ServerScriptService/Combat/MeterService.luau  (UNTESTED; wraps the pure module)
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Meter = require(ReplicatedStorage.Combat.Meter)
local CFG: Meter.Config = require(ReplicatedStorage.Combat.MeterConfig)

local states: { [Player]: Meter.State } = {}
local lastSent: { [Player]: number } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function publish(plr: Player)
	local s, char = states[plr], plr.Character
	if not s or not char then return end
	local v = math.floor(s.value + 0.5)
	if lastSent[plr] ~= v then
		lastSent[plr] = v
		char:SetAttribute("Meter", v)
	end
	char:SetAttribute("MeterActiveUntil", s.activeUntil) -- client draws the timer locally
end

local MeterService = {}

-- Called only by the server's applyHit after damage is final.
function MeterService.onHit(attacker: Player, victim: Player, pct: number, attackerHp: number, victimHp: number)
	local a, v, t = states[attacker], states[victim], now()
	if a then Meter.gain(a, CFG, "dealt", pct, { now = t, selfHp = attackerHp, otherHp = victimHp }) end
	if v then Meter.gain(v, CFG, "taken", pct, { now = t, selfHp = victimHp, otherHp = attackerHp }) end
end

function MeterService.tryActivate(plr: Player): boolean
	local s = states[plr]
	if not s then return false end
	-- caller already rate-limited the remote and checked combat state (not stunned, not grabbed)
	local ok = Meter.activate(s, CFG, now())
	if ok then publish(plr) end
	return ok
end

Players.PlayerAdded:Connect(function(plr)
	states[plr] = Meter.newState(now())
end)
Players.PlayerRemoving:Connect(function(plr)
	states[plr] = nil
	lastSent[plr] = nil
end)

task.spawn(function()
	while true do
		task.wait(0.1) -- ~10 Hz is plenty for a bar; the client tweens between values
		local t = now()
		for plr, s in states do
			Meter.tick(s, CFG, t)
			publish(plr)
		end
	end
end)

return MeterService
```

Notes:
- Attributes are typed values that replicate from server to client like properties; a client can set them locally, but the server's next write overwrites it, and attributes on characters are readable by every client (exploiters included) **[Docs, via LihFolk "Instances Attributes and Tags"]**. That's fine here: enemy meter is meant to be visible.
- Write only when the rounded value changes. While active, send `MeterActiveUntil` once and let the client compute `(activeUntil − GetServerTimeNow()) / duration`; don't stream the drain.
- Players can already be in the game before this script connects `PlayerAdded` (common in Studio tests); also loop `Players:GetPlayers()` once at start in real code.
- Key by `Player` if the meter survives death (battlegrounds), by character if it resets.

## Common mistakes
- A `RemoteEvent` like `AddMeter(amount)` or meter computed on the client "for responsiveness". The client only ever requests activation.
- Gain from client-reported damage numbers. Use the damage your own server applied.
- Meter that fills from whiffs or from hitting allies, alts or dummies.
- Two meters filled by the same event at full rate.
- Dealt-only climax meter in a duel game (snowball, shape A).
- Catch-up so strong that losing on purpose is optimal.
- No cap per event: one multi-hit ult or a 10-hit flurry fills the next ult.
- Writing the attribute every Heartbeat (bandwidth) or every gain event during a flurry.
- An ultimate with no counter at all, justified by "they had to earn the meter".

## Checklist
- [ ] Meter job written down (spend, climax, escape, outnumbered); no two meters fill from the same event at full rate.
- [ ] Gain constants solved from the target fill point (average of `k_dealt` and `k_taken` ≈ 1.0 at our pace) and simulated.
- [ ] Catch-up `c ≤ 1.0`; telemetry on activation HP and awakening win rate.
- [ ] Per-event cap, window cap, no gain while active, spend penalty.
- [ ] Anti-farm: hostile players only, per-victim diminishing returns, dummies give 0 outside training.
- [ ] Decay delay longer than one neutral phase.
- [ ] Every meter purchase passes the "never buy" table.
- [ ] Server table + attributes ≤10 Hz; activation remote rate-limited with no arguments.
- [ ] Unit tests for the pure module in CI ([[Automated Combat Tests]]).

## Sources
- Comparison numbers: [[Meter Systems Across Games]] (SuperCombo SF6 Gauges, Dustloop GGST Mechanics, Wavu Heat/Rage, For Honor Wiki Revenge, Overwatch Wiki Ultimate ability, JJS/Deepwoken wikis)
- LihFolk Vault V2: Instances Attributes and Tags (attribute types, replication, overwrite and visibility rules); Genre Playbook - Battlegrounds and Arena Fighters (ultimate meter server-side, charged by damage dealt and taken); Case Study - The Strongest Battlegrounds (avoid timer ultimates; earn them in combat)
- [Roblox docs: Attributes](https://create.roblox.com/docs/scripting/attributes) · [Roblox docs: Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- Lune run: Meter.luau + test.luau, 2026-11-05, 27/27 checks

Related: [[Ultimate and Awakening Meters]] · [[Cooldowns Stamina and Resources]] · [[Combo Breakers and Bursts]] · [[Anti-Exploit for Combat]] · [[Live Tuning and Balance Configs]] · [[Cooldown and Status Display]] · [[Combat Systems MOC]]
