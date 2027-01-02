---
tags: [combat, balancing, stats, soft-cap, diminishing-returns, armor, luau, lune, progression]
source_confidence: medium (Deepwoken formulas from the wiki via MediaWiki API 2026-11-05, Elden Ring breakpoints from Fextralife, armour curves from the LihFolk vault; StatCurve.luau ran in Lune 0.10.5 and reproduces two Deepwoken wiki resistance examples; curve choices for your game are rules of thumb)
updated: 2026-11-05
---
# Stat Soft Caps and Diminishing Returns

> [!tldr]
> - A **soft cap** is a point where each extra stat point gives less. A **hard cap** is where it gives nothing. Both keep max characters close to mid ones, which keeps the power ratio E low ([[Progression vs Skill in PvP]]).
> - Five shapes cover nearly everything: **piecewise linear** (Deepwoken Fortitude: 0.5 HP per point to 50, then 0.25), **breakpoints** (Elden Ring Vigor 40/60), **hyperbolic** `a ÷ (K + a)` for mitigation, **saturating** `max × (1 − e^(−x/s))` for bonuses, and a **soft-then-hard clamp** (Deepwoken posture multipliers: soft 1.5x with the excess halved, hard 1.75x).
> - Stacking rule: **additive inside a group, multiplicative between groups**, then a cap. Deepwoken resistances work this way (equipment adds, outfit and talents multiply). It stops any single source from reaching 100%.
> - **Hyperbolic armour has a constant marginal effective HP**: with K = 100, every 100 armour adds one more base HP worth of EHP (EHP ×2 at 100, ×3 at 200). That makes it easy to put in a spreadsheet. Percent reduction near its cap explodes instead (90% → 95% halves damage taken).
> - Deepwoken also caps **budgets**, not just curves: 330 points per character, a 75 soft cap per attribute (100 after an "unbound" quest), PEN capped at 50%, 12 trait points with at most 6 per trait. A budget cap forces choice, so "max level" still means a build.
> - `StatCurve.luau` (below) ran in Lune with 17 assertions, including the wiki's 52% and 63.12% resistance examples.

Labels: **[Wiki]** · **[Fextralife]** · **[LihFolk]** · **[Measured]** (Lune) · **[Rule of thumb]**.

## 1. Curve catalogue

| Shape | Formula | Feel | Use for | Example |
|---|---|---|---|---|
| Linear | `v = a × x` | Every point equal | Small ranges, weapon scaling inside a point budget | Deepwoken weapon scaling is linear in investment [Wiki] |
| Piecewise linear | slope drops at knees | Clear "stop here" signal | HP, posture, any stat players min-max | Deepwoken FTD: 0.5 HP per point to 50, 0.25 after; 100 FTD = 37.5 HP [Wiki] |
| Breakpoints (S-curve) | slope rises, then falls | Rewards reaching a target | Main build stats | Elden Ring Vigor soft caps 40 / 60, Mind 50 / 60, Endurance 15 / 30 / 50, damage stats 18 / 50 / 60 / 80 by weapon; hard cap 99 [Fextralife] |
| Hyperbolic | `m = a ÷ (K + a)` | Never reaches 100%; EHP linear | Armour, mitigation, resistances | LihFolk armour curve [LihFolk] |
| Saturating exponential | `max × (1 − e^(−x/s))` | Fast early, flat late | Movement speed, cooldown reduction, crit | Ours |
| Soft then hard clamp | `soft + (v − soft) × 0.5`, min with hard | Keeps stacking possible but weak | Multiplier stacks | Deepwoken posture-damage multiplier: soft 1.5x, excess halved, hard 1.75x; damage taken never below 0.5x ([[Deepwoken Mechanics Reference]]) |
| Budget cap | Σ points ≤ N | Forces trade-offs | Whole build | Deepwoken 330 points, 75 per attribute [Wiki] |

### Marginal value tables [Measured]

| FTD points | HP from FTD | | Armour (K = 100) | Mitigation | EHP multiplier |
|---|---|---|---|---|---|
| 10 | 5 | | 25 | 20% | 1.25 |
| 25 | 12.5 | | 50 | 33% | 1.50 |
| 50 | 25 | | 100 | 50% | 2.00 |
| 75 | 31.25 | | 200 | 67% | 3.00 |
| 100 | 37.5 | | 400 | 80% | 5.00 |

Note how small Deepwoken's Fortitude HP is: 37.5 HP at 100 FTD on a 300 HP character is +12.5%. FTD is taken for talents and requirements more than for raw HP.

## 2. Stacking: where caps really fail

Single curves rarely break games; **stacks** do. Deepwoken's damage reduction formula [Wiki]:

```
reduction = 1 − (1 − outfitGeneral) × (1 − outfitSpecific)
              × (1 − Σ equipmentResists) × (1 − other1) × (1 − other2) ...
```

- Equipment resists **add** (one group); outfit, talents and buffs **multiply** (separate groups). Multiplying `(1 − r)` terms gives diminishing returns automatically: two 50% sources give 75%, not 100%.
- Penetration is applied to the armour part: 50% PEN vs 50% armour = 25% resisted. PEN caps at 50% unless a talent lifts the cap.
- The wiki's example 2 (30% physical outfit, 10% blunt, 10+16+3 equipment, 3% talent, 15% Orbital Ice) gives **63.12%**. Our module reproduces it.

Rules for your game [Rule of thumb]:
1. **One additive bucket per source type** (gear, talents, buffs). Bucket results multiply.
2. **Cap the final mitigation** (we use 75% in PvP; LihFolk suggests capping resistances around 75%).
3. **Damage multipliers get the same treatment**: additive inside "increased", multiplicative for "more" sources, few "more" sources (LihFolk damage pipeline order).
4. Keep **true or typeless damage** rare: it ignores the whole stack.

## 3. Choosing curves for an anime PvP game [Rule of thumb]

| Stat | Curve | Numbers to start from | Why |
|---|---|---|---|
| Max HP | Piecewise, knee at 60% of max investment, slope halves | Max character ≤ +20% HP over a mid one | Keeps E small |
| Damage (weapon or style) | Linear inside a point budget | ≤ +25% from zero to full investment | Budget does the limiting |
| Armour / damage reduction | Hyperbolic, K = 100; final cap 75% (PvP) | Typical PvP 20–35% | Linear EHP, safe sheet maths |
| Posture max | Piecewise; shields add flat | ≤ +30% | Guard breaks must stay reachable ([[Block Parry and Posture]]) |
| Cooldown reduction | Saturating, max 20%, scale 50 points | 10% at mid | Fast cooldowns break the per-move budget |
| Movement speed | Saturating, max +15% | | Speed is the most oppressive PvP stat |
| Parry or i-frame windows | **No stat scaling**, or tiny and talent-only | Deepwoken: +20% parry frames from a beginner talent | Timing skill shouldn't be bought |

## 4. StatCurve module [Measured]

```lua
--!strict
-- StatCurve: pure functions for stat curves. No Roblox APIs, so it runs in Lune and in Studio.
-- ReplicatedStorage/Combat/StatCurve (server computes; client may preview)
local StatCurve = {}

export type Segment = { upTo: number, perPoint: number } -- points up to `upTo` give `perPoint` each

-- Piecewise-linear soft caps: segments sorted by upTo; points past the last segment give 0.
function StatCurve.piecewise(points: number, segments: { Segment }): number
	local total, prev = 0, 0
	for _, seg in segments do
		if points <= prev then break end
		local span = math.min(points, seg.upTo) - prev
		total += span * seg.perPoint
		prev = seg.upTo
	end
	return total
end

-- Hyperbolic mitigation: share of damage removed by `armor`. 0 at 0, 0.5 at armor = k, never reaches 1.
function StatCurve.hyperbolic(armor: number, k: number): number
	local a = math.max(armor, 0)
	return a / (k + a)
end

-- Saturating bonus: approaches `maxBonus`; reaches ~63% of it at x = scale.
function StatCurve.saturating(x: number, maxBonus: number, scale: number): number
	return maxBonus * (1 - math.exp(-math.max(x, 0) / scale))
end

-- Soft cap with a reduced tail above `soft` and a hard ceiling.
function StatCurve.softHard(value: number, soft: number, hard: number, tailRate: number?): number
	if value <= soft then return value end
	return math.min(soft + (value - soft) * (tailRate or 0.5), hard)
end

-- Resist stacking: additive inside a group, multiplicative between groups, then capped.
function StatCurve.stackResists(groups: { { number } }, cap: number): number
	local through = 1
	for _, group in groups do
		local sum = 0
		for _, r in group do sum += r end
		through *= 1 - math.clamp(sum, 0, 1)
	end
	return math.min(1 - through, cap)
end

-- Effective HP against a given mitigation.
function StatCurve.effectiveHp(hp: number, mitigation: number): number
	return hp / (1 - math.clamp(mitigation, 0, 0.95))
end

return table.freeze(StatCurve)
```

Test file (ran in Lune 0.10.5, all passed):

```lua
local C = require("./StatCurve")
local function near(a, b, msg, tol)
	assert(math.abs(a - b) < (tol or 1e-6), msg .. (" got %.6f want %.6f"):format(a, b))
end
local ftd = { { upTo = 50, perPoint = 0.5 }, { upTo = 100, perPoint = 0.25 } }
near(C.piecewise(100, ftd), 37.5, "ftd100")              -- wiki: 100 FTD = 37.5 HP
near(C.piecewise(50, ftd), 25, "ftd50")
near(C.piecewise(120, ftd), 37.5, "past last segment")
near(C.effectiveHp(100, C.hyperbolic(100, 100)), 200, "ehp doubles")
near(C.effectiveHp(100, C.hyperbolic(200, 100)), 300, "ehp linear in armor")
near(C.softHard(1.9, 1.5, 1.75), 1.7, "tail halved")
near(C.softHard(3.0, 1.5, 1.75), 1.75, "hard cap")
near(C.stackResists({ { 0.25 }, { 0.20 }, { 0.06, 0.10, 0.02, 0.02 } }, 0.95), 0.52, "wiki example 1")
near(C.stackResists({ { 0.30 }, { 0.10 }, { 0.10, 0.16, 0.03 }, { 0.03 }, { 0.15 } }, 0.95), 0.6312, "wiki example 2", 1e-4)
near(C.stackResists({ { 0.6 }, { 0.6 } }, 0.75), 0.75, "cap")
print("ALL STATCURVE TESTS PASSED")
```

The wiki rounds example 2 to four decimals (0.631201 exact), hence the looser tolerance.

Use it server-side when building the effective stat table for a match. Mode policies (full, compressed, fixed) sit on top ([[Normalised PvP Modes]]).

## Common mistakes

- Linear percentage reduction with a high cap: the last few points halve damage taken.
- Soft caps only on single stats while a multiplicative stack (gear × talents × buffs) has no final cap.
- Hidden soft caps with no UI. Show "reduced benefit past 50" on the stat screen, like Elden Ring's community charts do for players.
- Scaling defensive timing windows (parry frames, i-frames) with stats: that buys skill.
- Changing a curve without re-running OTK at fresh, mid and max ([[Progression vs Skill in PvP]]).
- Rounding at every step instead of once at the end (LihFolk damage pipeline).

## Checklist

- [ ] Every progression stat has a named curve and a max value in the sheet.
- [ ] Final mitigation and damage multipliers capped.
- [ ] Stacking groups documented (additive vs multiplicative).
- [ ] Point budget per character and per stat defined.
- [ ] Stat screen shows soft caps.
- [ ] StatCurve tests run in CI ([[Validating Move Data at Startup]]).

## Sources

- Deepwoken Wiki via MediaWiki API (2026-11-05): [Attributes](https://deepwoken.fandom.com/wiki/Attributes) (FTD HP curve, 75 / 100 caps, 330 points) · [Character Stats](https://deepwoken.fandom.com/wiki/Character_Stats) (damage reduction formula and examples) · [Weapons](https://deepwoken.fandom.com/wiki/Weapons) (PEN cap 50%, linear scaling) · [Traits](https://deepwoken.fandom.com/wiki/Traits) (12 points, 6 per trait) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (posture multiplier caps, via [[Deepwoken Mechanics Reference]])
- [Fextralife: Elden Ring Stats](https://eldenring.wiki.fextralife.com/Stats) (soft caps per stat, hard cap 99; the page's body and table disagree on some damage breakpoints)
- LihFolk Vault V2: Damage Formula Pipeline - Armor, Resistances, Crits and Order of Operations (hyperbolic armour, 75% resist cap, order of operations)
- Module and tests: ours, run in Lune 0.10.5 on 2026-11-05

Related: [[Progression vs Skill in PvP]] · [[Normalised PvP Modes]] · [[Deepwoken Builds and Progression]] · [[Combo Scaling Resets and Air Combos]] · [[Combat Systems MOC]]
