---
tags: [combat, balancing, progression, pvp, power-gap, stats, design, maths]
source_confidence: medium-low (the opening-race model and every target in it are ours, run in Lune 0.10.5; Deepwoken numbers from the wiki via MediaWiki API on 2026-11-05; Blox Fruits and GPO numbers from vault breakdowns; Elden Ring ranges from Fextralife and community guides)
updated: 2026-11-05
---
# Progression vs Skill in PvP

> [!tldr]
> - Treat a duel as a **race of openings**. Each opening goes to the better player with probability `p` (their **opening share**). A wins once they land `OTK_A` openings before B lands `OTK_B`.
> - Turn stats into one number, the **power ratio** `E = (B's damage ÷ A's damage) × (B's EHP ÷ A's EHP)`. The weaker player breaks even at an opening share of about **`p* = E ÷ (1 + E)`**. So **E = 1.5 needs 60% of openings, E = 2.25 needs 69%, and E = 4 needs 80%**. Measured in Lune: with ±20% route variance, a symmetric +20% gap gives p* 0.58, +50% gives 0.67, and +100% gives 0.81.
> - Openings to kill is a whole number. **Gaps that don't change OTK cost nothing** (+0–10% here). A gap that crosses an OTK breakpoint jumps (+15% → +20% moved the exact p* from 0.56 to 0.64). Balance around breakpoints, not percentages.
> - Short TTK magnifies skill **less**. At an opening share of 0.60 a player wins 71% of OTK-4 duels but only 60% of one-opening duels. Long routes and posture make skill count.
> - Our targets (rule of thumb): open world **E ≤ 1.5** between a mid-level and a max-level character (a clearly better player, at 60% of openings, still breaks even). Banded ranked **E ≤ 1.15**. Normalised ranked **E = 1**. Never let gear or rank rewards push E past 2 between active players.
> - Deepwoken's raw numbers grow slowly: +4 HP per Power (224 → 300) and linear weapon scaling. Most of its power gap comes from **talents, mantras and gear breadth, not stat sizes**. Blox Fruits does the opposite: bounty buffs give **25% less damage taken** at 30 M vs 2.5 M, which alone is E ≈ 1.33.

Labels: **[Wiki]** · **[Measured]** (Lune run) · **[Derived]** our arithmetic · **[Rule of thumb]** ours.

## 1. The opening-race model [Measured]

Assumptions: each neutral exchange produces one opening; the winner deals one route of damage; HP doesn't regenerate mid-fight. That ignores trades, comebacks and posture, but it is good enough to compare designs.

```
P(A wins) = Σ_{k=0}^{OTK_B−1} C(OTK_A−1+k, k) · p^OTK_A · (1−p)^k
OTK_A = ceil(EHP_B ÷ (route × dmg_A)),  OTK_B = ceil(EHP_A ÷ (route × dmg_B))
```

```lua
--!strict
-- PowerGap.luau (core; ran in Lune 0.10.5 with asserts for symmetric and edge cases)
local PowerGap = {}

local function choose(n: number, k: number): number
	local r = 1
	for i = 1, k do r = r * (n - k + i) / i end
	return r
end

function PowerGap.raceWin(p: number, nA: number, nB: number): number
	local q, total = 1 - p, 0
	for k = 0, nB - 1 do
		total += choose(nA - 1 + k, k) * p ^ nA * q ^ k
	end
	return total
end

function PowerGap.otk(route: number, dmgMult: number, ehpMult: number): number
	return math.ceil(1 / (route * dmgMult / ehpMult) - 1e-9)
end

-- Opening share A needs to break even against B's edge (bisection).
function PowerGap.breakEven(route: number, dmgEdge: number, ehpEdge: number): number
	local lo, hi = 0, 1
	for _ = 1, 50 do
		local mid = (lo + hi) / 2
		local nA = PowerGap.otk(route, 1, 1 + ehpEdge)
		local nB = PowerGap.otk(route, 1 + dmgEdge, 1)
		if PowerGap.raceWin(mid, nA, nB) >= 0.5 then hi = mid else lo = mid end
	end
	return hi
end

return PowerGap
```

**Equal stats: how much does skill show?** Route = 28% HP, so OTK = 4 ([[Power Budget and Kit Balancing]]):

| Opening share p | OTK 4 | OTK 3 | OTK 2 | OTK 1 |
|---|---|---|---|---|
| 0.55 | 0.61 | 0.59 | 0.58 | 0.55 |
| 0.60 | **0.71** | 0.68 | 0.65 | 0.60 |
| 0.65 | 0.80 | 0.77 | 0.72 | 0.65 |
| 0.70 | 0.87 | 0.84 | 0.78 | 0.70 |

Lesson: **longer races amplify small skill edges**, the same way best-of-7 favours the better team more than best-of-1. The Deepwoken pace (OTK 3–4) is the skill-friendly choice. One-shot ultimates and OTK 1–2 hand wins to variance.

**Stronger opponent: what opening share do you need?** B gets +g damage **and** +g EHP (route 28%):

| g (each side) | E = (1+g)² | OTK_A / OTK_B | p* exact | p* with ±20% route variance (Monte Carlo) |
|---|---|---|---|---|
| 0 | 1.00 | 4 / 4 | 0.50 | 0.49 |
| 0.05 | 1.10 | 4 / 4 | 0.50 | 0.50 |
| 0.10 | 1.21 | 4 / 4 | 0.50 | 0.52 |
| 0.15 | 1.32 | 5 / 4 | 0.56 | 0.55 |
| 0.20 | 1.44 | 5 / 3 | 0.64 | 0.58 |
| 0.30 | 1.69 | 5 / 3 | 0.64 | 0.61 |
| 0.50 | 2.25 | 6 / 3 | 0.68 | 0.67 |
| 1.00 | 4.00 | 8 / 2 | 0.82 | 0.81 |

Monte Carlo win rate of the skilled player A (20k sims, ±20% route variance):

| p \ g | 0 | 0.10 | 0.20 | 0.30 | 0.50 |
|---|---|---|---|---|---|
| 0.55 | 0.61 | 0.55 | 0.41 | 0.32 | 0.23 |
| 0.60 | 0.72 | 0.65 | 0.52 | 0.43 | 0.33 |
| 0.65 | 0.80 | 0.74 | 0.63 | 0.54 | 0.42 |

The variance column follows `E ÷ (1+E)` closely: A needs E times as many openings as B, so A must win them E:1. **Use that closed form for quick sheet maths, and the exact table to find breakpoints.**

### What is a "skilled" opening share?

- 0.55: slightly better (one tier apart in ranked).
- 0.60: clearly better (wins ~70% of equal duels at OTK 4). This is our reference "skilled player".
- 0.65–0.70: much better (wins 80–87%). Rare outside smurfs ([[Ranked Integrity - Smurfs Leavers Boosting]]).

Calibrate this from your own data: an Elo gap gives an expected match win rate ([[Rating Systems for PvP]]), and you can invert the table to get an opening share.

## 2. Power-gap targets [Rule of thumb]

| Context | Max E between opponents | Means | How |
|---|---|---|---|
| Normalised ranked / tournament | 1.00 | Pure skill | Fixed or template stats ([[Normalised PvP Modes]]) |
| Banded ranked / casual arena | ≤ 1.15 | A 0.55 player still beats the top of the band | Match within a level band; compress stats |
| Open world, mid vs max character | ≤ 1.5 | A 0.60 player breaks even | Soft caps, small per-level growth ([[Stat Soft Caps and Diminishing Returns]]) |
| Open world, fresh vs max | ≤ 2.5–3 | Fresh players lose, but can escape | Escape tools, new-player protection ([[First Match and New-Player Protection]]) |
| Anything involving paid power | Don't | — | Cosmetic only |

**Write E down per pair of progression states** (fresh, mid, max, max + best gear) and re-check it every patch. Compute E from the stat sheet:

```
E = (dmg_B / dmg_A) × (EHP_B / EHP_A)
EHP = HP ÷ (1 − mitigation)
```

Utility power (extra mantras, a second dash, i-frames) isn't in E. Price it with the per-move budget ([[Power Budget and Kit Balancing]]) and **count it as an equivalent damage share**: a kit with 15% more budget points ≈ +15% on the damage side.

### Worked example: Deepwoken Power 15 vs Power 20 (the Chime band) [Derived from Wiki]

- HP: 224 + 4 per Power → **280 vs 300** (+7%). Vitality traits add +10 HP per point (max 6). Trait points come at even Powers, 12 at most, so P15 has about 7 and P20 has 12. Assume +30 vs +60 HP → **310 vs 360 (+16%)**.
- Points: 15 per Power. 330 at P20, about 255 at P15.
- Weapon damage is linear in investment: `Base × (1 + 0.75 × Σ(stat × scaling) ÷ 1000 × (1 + 0.065 × Proficiency))`. With one scaling of 5, weapon 60 vs 80 → ×1.225 vs ×1.30 (**+6%**). With Proficiency 3 vs 6 the gap is about **+10%**.
- Raw E ≈ 1.10 × 1.16 ≈ **1.28** before talents and gear. That lands just past an OTK breakpoint in our model, at p* ≈ 0.55–0.56. Talent count (more cards at P20), mantra levels and gear add on top. This is **unmeasured** in game.
- Takeaway: Deepwoken keeps the number gap small and puts power into breadth, which is easier to answer with skill (you can parry a mantra; you can't parry +30% HP).

### Worked example: Blox Fruits bounty [Wiki, via vault]

25.3% less damage taken at 30 M bounty → EHP ×1.34 → E ≈ 1.34 from bounty alone, before aura (up to ~30% DR). A 2.5 M player then needs ~57% of openings, and much more with aura. That's why the vault rates bounty buffs "snowball winners" ([[Blox Fruits PvP Breakdown]]).

## 3. Levers that keep E low without killing progression

1. **Horizontal over vertical.** Level-ups grant options (new moves, talents, a stance) instead of bigger numbers. Deepwoken's talent cards, Elden Ring's weapon variety.
2. **Soft caps and diminishing returns** on raw stats, so max characters aren't far ahead of mid ones ([[Stat Soft Caps and Diminishing Returns]]).
3. **Point budget, not unlimited stats.** Deepwoken caps a character at 330 points with a 75 soft cap per attribute, so a "max" character still has to choose.
4. **Breakpoint awareness.** Keep growth inside one OTK step between nearby levels. Check OTK at fresh/mid/max with your sheet.
5. **Progress into PvE, not PvP.** Deepwoken's Echo upgrades buff **mob** damage and armour, not player damage ([[Deepwoken Builds and Progression]]). Power vs NPCs can grow freely.
6. **Mode policy.** Open world uses full stats; arenas compress or normalise ([[Normalised PvP Modes]]).
7. **Matchmaking bands.** Elden Ring's summon range (level × 0.9 to level × 1.1 + 20, plus the highest weapon upgrade ever held, per Fextralife) and Deepwoken's ±5 Power are bands, not equalisers.

## 4. Power creep over updates

- Each content update tends to add a new top item or talent a little above the old one, and E between "returning" and "current" players grows with every update.
- **Rules:** a new item launches at the current top tier's budget, not above it. Replace by sidegrade (different tags, same budget). Re-check E for fresh → max after every update, because creep widens that gap first.
- **Release valves:** periodic wipes or seasons (Deepwoken wipes characters on permadeath; seasonal leagues in other ARPGs reset everyone), compression passes (Deepwoken compressed Power 60 → 20 in Verse 2 and raised points per Power from 5 to 15, per the wiki), and normalised modes where creep doesn't matter.
- Track creep with telemetry: median damage per opening and median EHP of max-level players, per patch ([[Build Meta Management and Telemetry]]).

## Common mistakes

- Balancing progression in percentages without checking OTK breakpoints. +12% can do nothing while +18% removes a whole opening.
- Letting damage and defence both scale per level. E multiplies, so +20% and +20% is E = 1.44, not 1.2.
- Ranked rewards that add power (Type Soul pattern, [[Ranked in Roblox Combat Games]]).
- One-opening kills: they make skill matter less, not more.
- Ignoring utility power (extra dashes, i-frames) because it isn't a stat.
- Copying a grind RPG's vertical scaling into a duel-first game.

## Checklist

- [ ] OTK at fresh, mid, max and max + best gear computed from the sheet.
- [ ] E written for each pair; open-world mid vs max ≤ 1.5.
- [ ] Ranked mode uses a band (E ≤ 1.15) or normalisation (E = 1).
- [ ] Per-level growth stays inside one OTK step between neighbours.
- [ ] New gear launches at top-tier budget, not above it.
- [ ] Creep metrics logged per patch.

## Sources

- Deepwoken Wiki via `api.php?action=parse` (2026-11-05): [Power](https://deepwoken.fandom.com/wiki/Power) (15 points per Power, max 20, +4 HP per Power, 224 → 300, 60 → 20 compression) · [Attributes](https://deepwoken.fandom.com/wiki/Attributes) (75 soft cap, 330 points) · [Traits](https://deepwoken.fandom.com/wiki/Traits) (12 points, Vitality +10 HP, Proficiency +6.5% scaling) · [Weapons](https://deepwoken.fandom.com/wiki/Weapons) (scaled damage formula)
- [Fextralife: Elden Ring Summon Range Calculator](https://eldenring.wiki.fextralife.com/Summon+Range+Calculator) (level × 0.9 to × 1.1 + 20); weapon-upgrade matchmaking from Steam community threads (community, unverified)
- Blox Fruits bounty numbers: [[Blox Fruits PvP Breakdown]] (Blox Fruits wiki)
- Model and tables: ours, `PowerGap.luau` run in Lune 0.10.5 (exact race formula plus a 20k-run Monte Carlo)
- LihFolk Vault V2: Damage Formula Pipeline - Armor, Resistances, Crits and Order of Operations (EHP from hyperbolic armour)

Related: [[Stat Soft Caps and Diminishing Returns]] · [[Normalised PvP Modes]] · [[Build Meta Management and Telemetry]] · [[Deepwoken Builds and Progression]] · [[Power Budget and Kit Balancing]] · [[Combat Balancing Numbers]] · [[Combat Systems MOC]]
