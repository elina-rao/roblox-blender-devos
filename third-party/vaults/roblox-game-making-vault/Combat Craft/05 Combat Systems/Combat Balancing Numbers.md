---
tags: [combat, balancing, frame-data, numbers, design]
source_confidence: medium
updated: 2026-11-05
---
# Combat Balancing Numbers

> [!tldr]
> - Write frame data **in seconds** (Roblox has no fixed 60 fps simulation you can rely on): startup, active, recovery, hitstun, blockstun, and the derived **advantage on hit and on block**.
> - Fighting-game rule: `advantage = stun − (remaining active + recovery)`. Plus means you act first. Use a **latency margin of about 0.1 s** before calling something a "true combo" on Roblox.
> - Starting targets: M1 startup 0.18–0.25 s (hit frame ≥ 11 f), heavy 0.45–0.60 s, parry window 0.20 s + 0.05–0.10 s ping grace, dodge i-frames 0.25–0.35 s, guard-break stun about 1 s, combo reset about 1.2–1.5 s.
> - Keep all numbers in one data table or spreadsheet, and compare skills to M1 damage over the same time window.
> - The numbers below are **rules of thumb** from the vault's reference project, tutorials and genre conventions. Tune them with two-client latency tests.

Revised 2026-11-05: heavy row changed to recovery 0.55 / blockstun 0.25 (−0.30 s even on the last active frame) and the CI check now tests the last active frame; added blocked M1 string gaps (trap links 0.10 s, gap before the finisher 0.26 s, third-hit hitstun 0.65 / 0.68 s) and a jitter-band check. Both found by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: added dagger, greatsword and scythe blockstun and blocked-gap rows (dagger links trap 0.10 / finisher gap 0.25; greatsword and scythe links all clear gaps) so no class link sits in the jitter band; [[Frame Advantage and Pressure in Roblox Combat]] could not run this check for these classes.
Revised 2026-11-05: added spear rows (blockstun 0.20 s, link gap 0.45 s / 27 f and 0.50 s / 30 f into the finisher, so both blocked gaps are clear gaps: 0.25 and 0.38 s; hitstun 0.60 / 0.80 s), and kept `FastestM1Startup = 0.18` by moving the fastest frame columns in [[Weapon Classes Overview]] to 11 f (0.183 s, the first 60 fps frame at or after 0.18 s); every chain re-checked with 0.183 s and every verdict holds.
Revised 2026-11-05: TL;DR and defence table aligned with [[Choosing Parry and Feint Values for Roblox]] (parry window 0.20 s + 0.05–0.10 s grace instead of 0.18–0.26 s + 0.05; whiff cooldown 1.0 s; attacker parry stun 0.40 s instead of 0.5–1.0 s; feint lockout hit − 0.25 s instead of "60–80% of startup"; feint cooldown 1.5 s); M1 startup target now 0.18–0.25 s (was 0.15–0.22, below the 11 f floor); M1 hitbox given per reach tier (the old 5×5×6 box 3–4 ahead fell between the close and mid tiers).
Revised 2026-11-05: **M1 hitstun re-tuned for hitstun decay counted from the starter** (the rule in [[Stun Hitstun and Knockback]]: every landed hit counts, and every chain stays a true combo after one starter hit). Only hitstun changed: fists 0.45 / 0.48 / 0.71, sword 0.50 / 0.50 / 0.74, dagger 0.41 / 0.42 / 0.45 / 0.69, greatsword 0.82 / 0.88 / 1.07 (link 3 was 0.98, which already failed decay on a raw string), scythe 0.66 / 0.71 / 0.95, spear 0.61 / 0.65 / 0.86. **Fist M1 damage fixed at 2.5 / 2.5 / 3, finisher 4** (12 raw, 10.4 % scaled, inside the 8–12 % string target; the framework sample's 4 / 4 / 4 / 6 was 15.7 %). Fixes inconsistencies 2 and 9 in [[Kit Showcase]] and conflict 1 in [[Weapon Movesets - Full Data]].
Revised 2026-11-05: uppercut blockstun 0.25 → 0.10 (was listed −0.15 but computed −0.18 first / −0.10 meaty, inside the jitter band); running attack blockstun 0.30 → 0.25 (meaty −0.20 → −0.25); M1 finisher on-block value corrected to −0.23 / −0.15 and marked exempt; new Sweep row from [[Styl Recipe - Sweep]] (−0.33 / −0.25); the CI punish check now covers every non-M1 move instead of class Heavy only. Found by the Styl recipe pass ([[Styl Recipe Book]]).

Revised 2026-11-05: **M1 string damage budget decided for every class** (per-class table under "M1 strings on block"): dagger 2 / 2 / 2 / 2 / 3 (9.2 %), sword 2.5 / 2.5 / 3 / 4.5 (10.8 %), spear 3 / 3 / 3 / 4 (11.4 %), scythe 2.5 / 2.5 / 2.5 / 1.5 + 2.5 (9.9 %), all inside 8–12 %; greatsword 3.5 / 3.5 / 3.5 / 5 (13.6 %) with its own **11–14 %** band for the slowest string. **Chip range set to 0–15 % per class** (was 0–25 %, with 0–10 % in [[Block Parry and Posture]] and 0 % in [[Move Sheet Template]]). Running-attack row allows class timings that keep the punish rule (scythe). Conflicts 6, 9 and 13 in [[Weapon Movesets - Full Data]].

## Frame data vocabulary (fighting games)

| Term | Meaning |
|---|---|
| Startup | Time before the hitbox is live (fighting-game charts sometimes count the first active frame in startup; pick one convention) |
| Active | Time the hitbox is live |
| Recovery (endlag) | Time after active before you can act |
| Hitstun / blockstun | Time the defender can't act after being hit / blocking |
| Advantage on hit / block | Who acts first afterward; + = attacker |
| Counter-hit | Hitting during the opponent's startup; usually extra hitstun (+2 frames in SFV) |
| Frame trap | A gap after blockstun that is too short for the defender's fastest move |
| Meaty | Hitting late in the active window for extra advantage |
| Proration / scaling | Damage reduction deeper into a combo ([[Combo Scaling Resets and Air Combos]]) |

## Starting values for an R6 anime PvP game (rule of thumb)

### Attacks

| Move | Startup | Active | Recovery | Hitstun | Blockstun | Dmg | Posture (blocked) | On hit | On block |
|---|---|---|---|---|---|---|---|---|---|
| M1 (fists) | 0.18 | 0.05 | 0.15 | 0.45 / 0.48 / 0.71 (links 1 / 2 / 3) | 0.20 | 2.5 / 2.5 / 3 | 10 | ~+0.25 | ~0 |
| M1 (sword) | 0.22 | 0.06 | 0.20 | 0.50 / 0.50 / 0.74 | 0.22 | 2.5 / 2.5 / 3 | 12 | ~+0.24 | ~−0.04 |
| M1 finisher | 0.30 | 0.08 | 0.45 | knockback/ragdoll | 0.30 | 4 (fists); per class in the string table below (3–5) | 15 | spacing | −0.23 (first active frame) / −0.15 (last); pushback keeps it out of M1 range, so it is exempt from the punish check (class M1) |
| Heavy / critical | 0.45–0.60 | 0.10 | 0.55 | 0.8 | 0.25 | 10–14 | 30–40 or guard-break | + | −0.40 (first active frame) / −0.30 (last active frame): punishable either way |
| Uppercut | 0.25 | 0.08 | 0.35 | launch 0.9 | 0.10 | 5 | 15 | launch | −0.33 (first) / −0.25 (last): punishable either way |
| Running attack | 0.30 | 0.10 | 0.50 | 0.6 | 0.25 | 7 | 20 | + | −0.35 (first) / −0.25 (last): punishable either way. A class may use its own timing if it stays ≤ −0.23 on the last active frame: the scythe's low reap hits at 0.23 s with 0.40 s block recovery and 0.15 blockstun (−0.25) ([[Scythe Move Sets]]) |
| Sweep (low) | 0.30 | 0.08 | 0.45 | soft knockdown | 0.20 | 5–6 | 15 | knockdown | −0.33 (first) / −0.25 (last): punishable either way; beaten by a jump ([[Styl Recipe - Sweep]]) |
| Fast skill (jab) | 0.12–0.18 | — | 0.3 | 0.5 | — | 8 | 15 | + | − |
| Big skill / ult | 0.5–1.0 telegraphed | — | 0.6+ | hard stun / ragdoll | — | 15–30 | guard-break | — | very − |

**On block, test the worst case.** A move that connects on its **last** active frame (meaty) gains the whole active time: `adv = blockstun − recovery`. The heavy's old 0.45 recovery / 0.35 blockstun was −0.20 on the first active frame but only −0.10 meaty, so a 0.18 s M1 could not punish it ([[Frame Advantage and Pressure in Roblox Combat]]). Rule: `blockstun − recovery ≤ −(fastest M1 startup + 0.05)`, i.e. ≤ −0.23 s.

### M1 strings on block (trap or gap, never in between)

Gap between two blocked hits: `gap = minGap + hitTime(next) − (hitTime + blockstun)`. Against the fastest defender option (fists M1, 0.18 s), a step is a **trap** if `gap ≤ 0.12` and a **gap** if `gap ≥ 0.24`. Anything between is decided by network jitter.

| Chain step | hitTime → next | minGap | Blockstun | Gap on block | Verdict vs 0.18 s M1 |
|---|---|---|---|---|---|
| Fists 1→2, 2→3 | 0.18 → 0.18 | 0.30 | 0.20 | 0.10 | Trap by 0.08 (keeps pressure) |
| Fists 3→finisher | 0.18 → 0.30 | 0.34 | 0.20 | 0.26 | Gap by 0.08 (defender's turn before the finisher) |
| Sword 1→2, 2→3 | 0.22 → 0.22 | 0.32 | 0.22 | 0.10 | Trap by 0.08 |
| Sword 3→finisher | 0.22 → 0.30 | 0.40 | 0.22 | 0.26 | Gap by 0.08 |
| Dagger 1→2, 2→3, 3→4 | 0.18 → 0.18 | 0.25 | 0.15 | 0.10 | Trap by 0.08 (the dagger's glued-on pressure) |
| Dagger 4→finisher | 0.18 → 0.20 | 0.38 | 0.15 | 0.25 | Gap by 0.07 |
| Greatsword 1→2, 2→3 | 0.30 → 0.30 | 0.65 | 0.35 | 0.30 | Gap by 0.12 (every blocked greatsword link gives a turn) |
| Greatsword 3→finisher | 0.30 → 0.40 | 0.65 | 0.35 | 0.40 | Gap by 0.22 |
| Scythe 1→2, 2→3 | 0.23 → 0.23 | 0.50 | 0.24 | 0.26 | Gap by 0.08 |
| Scythe 3→finisher (spin) | 0.23 → 0.33 | 0.55 | 0.24 | 0.41 | Gap by 0.23 |
| Spear 1→2, 2→3 | 0.20 → 0.20 | 0.45 | 0.20 | 0.25 | Gap by 0.07 |
| Spear 3→finisher | 0.20 → 0.28 | 0.50 | 0.20 | 0.38 | Gap by 0.20 |

The trap links cancel the M1 recovery into the next link (recovery above is the whiff or end-of-chain value). On hit, step 3 needs `hitstun ≥ minGap − hitTime + 0.30 + 0.10`: **0.56 s for fists and 0.58 s for swords**. Hitstun decays ×0.93 per landed hit already in the combo, **the starter included**, and every chain must stay a true combo after one starter hit ([[Stun Hitstun and Knockback]]). So link *n* uses `hitstun[n] × 0.93^n`: the third hit keeps ×0.804 of its base, so give it **0.71 s (fists) and 0.74 s (swords)** (0.571 / 0.595). Links 1→2 and 2→3 need 0.40 / 0.42 s: fists 0.45 / 0.48 (0.419 / 0.415), swords 0.50 / 0.50 (0.465 / 0.433). Every value has at least +0.01 s over the rule; a raw string has one decay step less and passes with more. `MoveRegistry.validate` checks this ([[Starter Combat Framework]]).

**M1 string damage per class (decided 2026-11-05).** Target after ×0.92 combo scaling per landed hit (floor 0.40, first hit ×1.0): **8–12 % HP for every class except the greatsword, 11–14 %**. Fists are the [[Move Sheet Template]] set and the framework sample's; daggers and spears use the same values as the Wren and Oriel kit chains.

| Class | Damage per hit (links; finisher) | Raw | After scaling | Target | First press → last hit | % HP per second of string |
|---|---|---|---|---|---|---|
| Fists | 2.5 / 2.5 / 3; 4 | 12 | **10.45 %** | 8–12 % | 1.24 s | 8.4 |
| Dagger | 2 / 2 / 2 / 2; 3 | 11 | **9.24 %** | 8–12 % | 1.33 s | 6.9 |
| Sword | 2.5 / 2.5 / 3; 4.5 | 12.5 | **10.84 %** | 8–12 % | 1.34 s | 8.1 |
| Spear | 3 / 3 / 3; 4 | 13 | **11.41 %** | 8–12 % | 1.68 s | 6.8 |
| Scythe | 2.5 / 2.5 / 2.5; spin 1.5 + 2.5 | 11.5 | **9.88 %** | 8–12 % | 1.98 s | 5.0 |
| Greatsword | 3.5 / 3.5 / 3.5; 5 | 15.5 | **13.58 %** | **11–14 %** | 2.35 s | 5.8 |

Why the greatsword gets its own band: its string takes 2.35 s against 1.24–1.34 s for fists and swords, every blocked link gives the defender a turn (0.30–0.40 s gaps), and heavies take −15 % on aerials, so it lands fewer full strings per fight. At 8–12 % it would deal only 3.4–5.1 % HP per second of string, well under half the fists' 8.4, and its M1 would be pointless next to its heavy. At 13.6 % it is still the second-lowest class on HP per second (5.8), and its 13.6 % still fits inside every route target in [[Power Budget and Kit Balancing]] (full route 25–35 %, OTK 3–4): routes are capped as a whole, so a greatsword route spends more of its budget on the string. The dagger sits low on HP per second on purpose: its edge is 10 % chip, three trap links and bleed ([[Daggers and Dual-wield]]). If telemetry says daggers lack damage, raise the links to 2.5 (11.4 %), not the finisher. The scythe sells control, not damage ([[Scythe Move Sets]]). `weapons.spec.luau` checks every chain against this table ([[Weapon Movesets - Full Data]]).

**Dagger, greatsword, scythe and spear (added 2026-11-05, rule of thumb).** Same formulas, same ×0.93 decay counted from one starter hit. Daggers run a 5-hit chain (three trap links, then a gap before the finisher). Greatswords, scythes and spears run 4-hit chains whose blocked links are **all clear gaps**: they pay for width, posture and reach by giving the defender a turn on every blocked link (a fists M1 still has to be in range: tier-1 reach is 4.5–5.5 studs against the mid tier's 7.5–8.5).

| Class | hitTime (links / finisher) | minGap (links / into finisher) | Blockstun | Gap on block (links / finisher) | Hitstun per link (base; true combo after one starter hit) |
|---|---|---|---|---|---|
| Dagger | 0.18 / 0.20 | 0.25 (15 f) / 0.38 (23 f) | 0.15 | 0.10 trap / 0.25 gap | 0.41 / 0.42 / 0.45 / 0.69 (6-hit variant: 0.41 / 0.42 / 0.45 / 0.49 / 0.74) |
| Greatsword | 0.30 / 0.40 | 0.65 (39 f) / 0.65 (39 f) | 0.35 | 0.30 gap / 0.40 gap | 0.82 / 0.88 / 1.07 |
| Scythe | 0.23 / 0.33 | 0.50 (30 f) / 0.55 (33 f) | 0.24 | 0.26 gap / 0.41 gap | 0.66 / 0.71 / 0.95 |
| Spear | 0.20 (12 f) / 0.28 (17 f) | 0.45 (27 f) / 0.50 (30 f) | 0.20 | 0.25 gap / 0.38 gap | 0.61 / 0.65 / 0.86 |

Spears pay for the long reach tier (10.5–11.5 studs) on block: every blocked link gives the defender a turn, which a defender inside the tip can use. The 0.25 s link gap clears the fastest M1 by 0.07 s, the same margin as the dagger's finisher gap. A spear link gap under 0.45 s (27 f) would fall into the jitter band.

**Fastest M1 and the frame columns (reconciled 2026-11-05).** `FastestM1Startup = 0.18` s is the dagger and fists hit time. The startup columns in [[Weapon Classes Overview]] now start at **11 f**: that is the hit frame (inclusive convention), and 11 f = 0.183 s, the first 60 fps frame at or after 0.18 s. The old 4 to 8 f dagger and fist columns were faster than every check here assumed. Re-checked with 0.183 s, every trap and gap verdict above holds (the smallest margin is the dagger 4→finisher gap, by 0.063 s), and the heavy row is still punishable (−0.30 ≤ −0.233). If a class ever gets a hit under 11 f, lower `FastestM1Startup` and re-run every chain: the trap and gap thresholds move with it.

### Defence and movement

| Mechanic | Value | Notes |
|---|---|---|
| Parry window | 0.20 s base + 0.05–0.10 s ping grace (tuning range 0.16–0.30) | [[Choosing Parry and Feint Values for Roblox]]; LihFolk reference 0.26 s; Deepwoken unpublished (~0.2 s inferred) |
| Parry whiff cooldown | 1.0 s (range 0.8–1.4), reset on success | Deepwoken: 1.2 s |
| Parried attacker stagger | 0.40 s (range 0.30–0.60) in PvP, up to 2.2 s (PvE boss) | [[Choosing Parry and Feint Values for Roblox]]; Deepwoken ~0.4 s; LihFolk reference: 2.2 s vs enemies |
| Block damage (chip) | **0–15 %** of the hit's damage, set per class (fists 0, sword and spear 5, dagger and greatsword 10, scythe 15) in a class-level `guard.chipOnBlock`; never on parries or guard breaks | Decided 2026-11-05. The LihFolk reference 25 % and Deepwoken's Twinblade 30 % are single-weapon specials outside our range; at 25 % a blocked string costs a quarter of a landed one, which turns blocking into slow losing instead of a real option. Same range in [[Block Parry and Posture]] and [[Weapon Classes Overview]] |
| Max posture | 100 | |
| Posture regen | 1.2 s delay, 15/s | |
| Guard-break stun | 1.0–1.2 s | Deepwoken wiki: 1.05 s |
| Dodge i-frames | 0.25–0.35 s | Deepwoken base 0.3 s (wiki); 0.40 s vs server-owned attacks |
| Dash cooldown | 1.5–2.5 s, or 2 charges | |
| Dash speed / time | 60–80 studs/s for 0.2–0.25 s | ≈ 14–18 studs |
| Feint window | From startup until hit − 0.25 s (server clock); feint-able moves need startup ≥ 0.35 s | [[Choosing Parry and Feint Values for Roblox]] |
| Feint cooldown | 1.5 s (range 1.0–2.0), endlag 0.15 s | [[Choosing Parry and Feint Values for Roblox]] |
| Combo reset | 1.2–1.5 s | ArTheDev: 1.5 s |
| Input buffer | 0.10–0.20 s | Vault: one-press buffer |
| Stun immunity after hard CC | 1–2 s | Vault: 2 s after a 1.2 s freeze |
| Get-up i-frames | 0.5–1.0 s | |
| Combat tag | 15–30 s | |

### Reach and validation

| Value | Number |
|---|---|
| M1 hitbox | per reach tier: fists about 4.5×5×5 centred 3 ahead (far edge 5.5), swords about 6×5×7 centred 4–5 ahead (far edge 7.5–8.5) ([[Hitboxes vs Hurtboxes and Reach]]) |
| Validation slack | reach + body radius + 2–4 studs (log beyond reach + 2) |
| Rewind cap | 0.25 s |
| Position history | 1 s at 20–30 Hz |
| VFX broadcast radius | 250–350 studs (vault: 320) |

## Checks to automate

```lua
--!strict
-- tests/FrameData.spec.luau  (UNTESTED sketch, e.g. with Jest Lua or a simple assert runner)
local MoveData = require(game:GetService("ReplicatedStorage").Combat.MoveData)

local LATENCY_MARGIN = 0.10

local JITTER = 0.06        -- s; gaps closer than this to the fastest startup are decided by the network
local PUNISH_MARGIN = 0.05

for chainName, chain in MoveData.Chains do
	for i = 1, #chain - 1 do
		local a, b = chain[i], chain[i + 1]
		local needed = (a.minGap - a.hitTime) + b.hitTime + LATENCY_MARGIN
		assert(a.hitstun >= needed, ("%s step %d hitstun %.2f < %.2f needed"):format(chainName, i, a.hitstun, needed))
		-- blocked gap must be clearly a trap or clearly a gap, unless the step opts out
		local gap = a.minGap + b.hitTime - (a.hitTime + a.blockstun)
		local diff = MoveData.FastestM1Startup - gap
		assert(a.allowJitter or math.abs(diff) >= JITTER,
			("%s step %d blocked gap %.2f is in the jitter band"):format(chainName, i, gap))
	end
end

for id, move in MoveData.Moves do
	-- every non-M1 move (heavies, uppercut, running attack, sweep, skills) must be punishable by the fastest M1
	-- even when it connects on the LAST active frame; opt out only with guardBreak or an explicit safeOnBlock
	if move.class ~= "M1" and not move.guardBreak and not move.safeOnBlock then
		local advMeaty = move.blockstun - move.recovery -- worst case for the defender
		assert(advMeaty <= -(MoveData.FastestM1Startup + PUNISH_MARGIN), id .. " heavy is safe on block when meaty")
	end
end
```

## Balancing process
1. **Spreadsheet → data module** pipeline. Designers edit one source and export Luau.
2. **Time-to-kill target**, e.g. 12–20 s of neutral and combos for an even fight (battlegrounds pace; Deepwoken pace is 20–30 s, [[Power Budget and Kit Balancing]]). A full M1 string should deal about 8–12% HP after scaling (greatsword 11–14 %; per-class table above).
3. **Skill value check:** each skill's damage versus M1 damage in `max(0.45 × cooldown, 1.2 × animation)` seconds (vault reference used this as a floor test).
4. **Telemetry:** parry rate, guard-break rate, average combo length, top killers by move. Adjust outliers.
5. **Latency matrix:** test every chain at 50/150/250 ms. If combos drop at 150 ms, raise hitstun or shorten gaps.

## Common mistakes
- Numbers scattered across scripts.
- Frame data copied from 60 fps fighting games without converting or adding latency margins.
- Heavies safe on block, so there is no reason to parry. Checking only the first active frame hides this: a meaty heavy gains its whole active time.
- Blocked M1 gaps within 0.06 s of the fastest startup, so whether mashing beats the string is decided by jitter.
- A parry window larger than most move startups, so parry becomes reactable on everything.
- Ignoring combo damage scaling, so one confirm kills.

## Checklist
- [ ] Every move has startup/active/recovery/hitstun/blockstun/damage/posture.
- [ ] True-combo and punishability tests run in CI or Studio; punishability checked on the last active frame, blocked chain gaps outside the jitter band.
- [ ] Time-to-kill and skill-value targets written down.
- [ ] Telemetry events for parry, block, guard break, combos.

## Sources
- [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data)
- [Critical Points: Understanding Framedata - Combos, Traps and Turns](https://critpoints.net/2016/11/29/understanding-framedata-combos-traps-and-turns/)
- [SuperJump: How Damage Scaling Holds Fighting Games Together](https://superjumpmagazine.com/how-damage-scaling-holds-fighting-games-together)
- [Dustloop: Infinite Prevention and Combo Mechanics](https://dustloop.com/w/User:Slimegirl-scientist/Infinite_Prevention_and_Combo_Mechanics)
- LihFolk V2: Combat Systems Architecture, Hitboxes and Hit Detection, Locomotion and Melee Reference Numbers, Combat Combo Systems
- [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics), [Talents](https://deepwoken.fandom.com/wiki/Talents)
- [YouTube: ArTheDev - The Combat System Tutorial Everyone's Been Waiting For](https://www.youtube.com/watch?v=Pi8rQ9gGTKE)

Related: [[M1 Combo System]] · [[Stun Hitstun and Knockback]] · [[Combat Systems MOC]]
