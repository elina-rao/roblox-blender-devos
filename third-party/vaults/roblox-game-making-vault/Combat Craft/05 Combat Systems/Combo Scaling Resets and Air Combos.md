---
tags: [combat, combos, air-combo, scaling, anti-infinite, battlegrounds]
source_confidence: medium
updated: 2026-11-05
---
# Combo Scaling Resets and Air Combos

> [!tldr]
> - Track a **per-victim combo** on the server: hit count, start time, damage dealt, and the attacker. It ends when the victim goes about 1.0–1.5 s without being hit or touches the ground after a juggle.
> - **Damage scaling** (proration): each successive hit deals less (for example ×0.92 per hit, floor 40%). Optionally the starter sets an initial proration (light starters scale more).
> - **Hitstun decay** plus a **combo time/hit cap** prevent infinites. When the cap is reached, the victim gets short **combo immunity** (and is often knocked away).
> - **Decay counts every landed hit, starter included**, and every M1 chain must stay a true combo after up to one starter hit (decided 2026-11-05; [[Stun Hitstun and Knockback]]).
> - **Air combos:** a launcher puts the victim in `Airborne` with **gravity scaling** and a juggle limit. Each air hit adds a little float, with less float per hit. Ground bounce, wall bounce and slam end or extend the juggle once.
> - **Combo resets** (deliberately dropping and restarting to dodge scaling) are a skill-expression choice. Allow them, but make the "gap" escapable (block, parry, evasive).

Revised 2026-11-05: hitstun decay model decided: `STUN_DECAY` counts **every landed hit** in the victim's combo (the starter, M1s, skills, other attackers), exactly as `onHit` below already computes it, and M1 chains are tuned to stay true combos after **one starter hit** (the framework validator checks it). Full rule and reasoning: [[Stun Hitstun and Knockback]]. Fixes inconsistency 1 in [[Kit Showcase]].

## Per-victim combo record (untested)

```lua
--!strict
-- ServerScriptService/Combat/ComboTracker.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

local DROP_AFTER = 1.2      -- s without a hit -> combo over
local SCALE_PER_HIT = 0.92
local SCALE_FLOOR = 0.40
local STUN_DECAY = 0.93     -- per landed hit already in the combo; every hit counts, starters included
local STUN_FLOOR = 0.5
local MAX_DURATION = 5.0    -- s
local MAX_HITS = 14
local IMMUNE_AFTER = 1.0    -- s of combo immunity when capped

type Combo = { hits: number, started: number, last: number, damage: number, proration: number }
local combos: { [Model]: Combo } = {}

local ComboTracker = {}

-- Returns damageMult, hitstunMult, capped
function ComboTracker.onHit(victim: Model, starterProration: number?): (number, number, boolean)
	local now = Workspace:GetServerTimeNow()
	local c = combos[victim]
	if not c or now - c.last > DROP_AFTER then
		c = { hits = 0, started = now, last = now, damage = 0, proration = starterProration or 1 }
		combos[victim] = c
	end
	c.hits += 1
	c.last = now
	local dmgMult = math.max(SCALE_FLOOR, c.proration * SCALE_PER_HIT ^ (c.hits - 1))
	local stunMult = math.max(STUN_FLOOR, STUN_DECAY ^ (c.hits - 1))
	local capped = c.hits >= MAX_HITS or now - c.started >= MAX_DURATION
	if capped then
		victim:SetAttribute("ComboImmuneUntil", now + IMMUNE_AFTER)
		combos[victim] = nil
	end
	return dmgMult, stunMult, capped
end

function ComboTracker.isImmune(victim: Model): boolean
	return (victim:GetAttribute("ComboImmuneUntil") :: number? or 0) > Workspace:GetServerTimeNow()
end

function ComboTracker.endCombo(victim: Model)
	combos[victim] = nil
end

return ComboTracker
```

Call `onHit` inside `applyHit` after block/parry resolution and only for real hits. Multiply damage and hitstun by the returned values. If `capped`, convert the hit into a knockback finisher.

**Decay and the M1 design rule (2026-11-05).** The starter is hit 1 of the combo, so the first M1 after it already gets ×0.93. Size every M1 chain so it stays a true combo after **one** starter hit: link *n* needs `hitstun[n] × 0.93^n ≥ gap to the next hit + 0.10 s`. Exempting starters was rejected (per-move flags, per-attacker bookkeeping, and a move that skips the count becomes an infinite starter). The framework mirrors this tracker: `Tuning.HITSTUN_DECAY = 0.93`, `HITSTUN_FLOOR = 0.50`, `COMBO_RESET = 1.2`, `Resolve.hitstunScale`, and `MoveRegistry.validate(set, starterHits = 1)` ([[Starter Combat Framework]]). Class values are in [[M1 Combo System]].

## Air combos

| Rule | Typical |
|---|---|
| Launcher | Uppercut / M1 finisher variant: victim velocity up 35–50 studs/s, state `Airborne`, hitstun until landing |
| Attacker follow | Optional auto-jump or "follow-up" dash; attacker also airborne |
| Float per air hit | A small upward velocity (6–12) decaying ×0.8 per hit, so the juggle naturally ends |
| Gravity scaling | Victim gravity multiplier rises per hit (on their client via a VectorForce, or simply less float) |
| Juggle limit | 4–6 air hits, then the next hit forces a slam/knockdown |
| Slam / spike | Ends the juggle; knockdown + get-up i-frames |
| Air block | Usually no air blocking in battleground games; Deepwoken-style games limit aerial play |

Remember that the victim's client applies vertical velocity ([[Stun Hitstun and Knockback]]). Send launches as knockback messages and keep the values consistent so the attacker's prediction lines up.

## Combo resets and loops
- **Reset:** dropping a combo on purpose so scaling resets, then restarting with a mixup. The defender must get a real window (≥0.25 s with no stun) to block, parry or evade.
- **Loops:** a sequence that returns to its own starter (M1 string → skill → M1 string). Detect it through the hit cap and scaling. If one loop is dominant, give its skill a cooldown longer than the loop.
- **Evasive / burst:** the universal answer in battlegrounds. Give it a long cooldown, i-frames and pushback ([[Dodge Dash and I-frames]]).

## Common mistakes
- No scaling, so a single confirm kills ("touch of death").
- Hitstun constant through the combo, so infinite loops exist at good ping.
- Frame checks that start the decay at M1 1 and ignore the starter. The tracker counts the starter, so those routes drop at 150 ms.
- Combo end decided per attacker. Two attackers then share a victim with no scaling, and group lock happens. Key the record by **victim**.
- Juggle float increasing with attack speed buffs.
- Combo immunity that also blocks defensive actions.

## Checklist
- [ ] Combo record per victim, with drop timeout.
- [ ] Damage scaling with floor; optional starter proration.
- [ ] Hitstun decay counting every landed hit; hit and time caps with immunity.
- [ ] Every M1 chain a true combo after one starter hit (validator default).
- [ ] Air state with float decay and juggle limit; slam ends it.
- [ ] Reset gaps escapable; evasive available.

## Sources
- [SuperJump: How Damage Scaling Holds Fighting Games Together](https://superjumpmagazine.com/how-damage-scaling-holds-fighting-games-together)
- [Dustloop: Infinite Prevention and Combo Mechanics](https://dustloop.com/w/User:Slimegirl-scientist/Infinite_Prevention_and_Combo_Mechanics)
- [SRK Wiki: Combo Theory](https://srk.shib.live/w/Combo_Theory)
- [YomiHustle wiki: Combo Mechanics](https://wiki.gbl.gg/w/YomiHustle/Combo_Mechanics)
- LihFolk V2: Genre Playbook - Battlegrounds and Arena Fighters (hitstun decay, combo time cap, get-up invulnerability, breaker)
- [YouTube: ArTheDev - Don't Build Your Combat System Until You Watch This](https://www.youtube.com/watch?v=Aoc9HkGHu_8) (avoid endless stun)

Deep dives: [[Launchers and Air Combo System]] (state flow, numbers, float sketch) · [[Ground Slams Bounces and OTG]].

Related: [[M1 Combo System]] · [[Combat Balancing Numbers]] · [[Combat Systems MOC]]
