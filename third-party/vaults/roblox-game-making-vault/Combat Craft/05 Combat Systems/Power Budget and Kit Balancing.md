---
tags: [combat, balancing, kit-design, power-budget, ttk, telemetry, frame-data, design]
source_confidence: medium-low (TSB/JJS damage and cooldowns from Fandom wikis read 2026-11-05, ratios computed here; the budget formula and its weights are our own rule of thumb, not any studio's published method; telemetry thresholds from the LihFolk playbook)
updated: 2026-11-05
---
# Power Budget and Kit Balancing

> [!tldr]
> - Balance kits on **three numbers**: **openings to kill** (OTK: how many clean combos kill), **duel time to kill** (TTK), and a **per-move power budget** that scales with cooldown and risk.
> - Targets for a Deepwoken-paced R6 game: full route **25–35% HP** after scaling → **OTK 3–4** without ultimate, **2–3** with it; duel TTK **20–30 s** between equal players. A battlegrounds pace (TSB/JJS) is about twice as fast.
> - TSB and JJS skills land at roughly **1.0–1.5% max HP of raw damage per second of cooldown** for damage moves and **0.5–0.7** for counters (computed from wiki values). Damage per cooldown second is a fast first check.
> - Budget formula (ours): `P = D × R + 0.5 × F + T` must be within **±15%** of `B = r × CD × S`. D = damage, R = reliability, F = guaranteed follow-up, T = tag points, CD = cooldown, S = risk multiplier. Each kit's four skills should total within **±10%** of every other kit.
> - Riot calls this idea a "power budget" in community talk but publishes no formula; treat ours as a spreadsheet tool, then trust playtests and telemetry.
> - Tuning loop: sheet → budget check → dummy routes at 0/150/250 ms → round-robin duels → telemetry (pick rate, duel win rate, damage share per move) → **change one number per move per patch**, nerf the outlier move, not the kit.

Revised 2026-11-05: **armor in startup priced** ([[Kit Showcase]] #5): Hits ×1 +2 (+1 per extra hit, cap +4), Threshold +3 up to 12 damage and +4 above (it then beats every M1 string, like Hyper); the sketch prices armor from a record (`kind`, `hits`, `threshold`, `phase`). Torva's Rampart (Threshold 10) rises from +2 to +3: P 12.2 vs B 11.5 (+6.1%), Torva's kit 60.7 (+3.8% vs Sable); Lariat (Hits ×1) keeps +2. Re-run under Lune, every move still inside ±15%.

Revised 2026-11-05: M1 string row now points at the per-class string table in [[Combat Balancing Numbers]] (every class 8–12 % after scaling, greatsword 11–14 %). Route and OTK targets are unchanged: the route cap (25–35 %) covers the string, so a greatsword route spends more of it on M1s, and the bread-and-butter band (15–22 %) still fits a starter plus any class string (9–14 %).

Revised 2026-11-05: the budget sketch's `risk()` now uses the table's bands (0.85 above −0.23, 1.0 from −0.23 to −0.35, 1.15 at −0.35 or worse); it still had −0.25 / −0.10 ([[Kit Showcase]] #4).

Revised 2026-11-05: retired "super armor" wording replaced with the five armor kinds, as found by [[Armor Types and Hyperarmor]].
Revised 2026-11-05: risk-multiplier bands moved to the vault punish line (≤ −0.23 s on the last active frame, [[Combat Balancing Numbers]]): the old "mildly punishable −0.10 to −0.25" band was not punishable by a 0.18 s M1. Sable's S values are unchanged.

Labels: **[Wiki]** · **[Computed]** our arithmetic on wiki numbers · **[Rule of thumb]** · **[LihFolk]** LihFolk vault.

## 1. What TSB and JJS kits spend [Computed from Wiki]

TSB shows damage as % of max HP. JJS Vessel has 85 HP, so JJS damage is divided by 85.

| Kit | Move | Role | Damage (% HP) | CD (s) | % HP per CD second | Extra value |
|---|---|---|---|---|---|---|
| TSB Hero Hunter | M1 string | M1 | 14 (4 hits) | 2 | — | Higher launch on last hit |
| | Flowing Water | Starter | 24 | 17 | 1.41 | Armor on land |
| | Lethal Whirlwind Stream | Grab / ender | 18 (28 variant) | 20 | 0.90 (1.40) | Armor, launch |
| | Hunter's Grasp | Throw / positional | 10 + 12 on collision | 15 | 0.67–1.47 | Armor, wall value |
| | Prey's Peril | Counter | 21 | 17 | 1.24 | Reflects projectiles |
| TSB Strongest Hero | Normal Punch | Ender | 30 | 20 | 1.50 | Unblockable direct hit, ragdoll |
| | Consecutive Punches | Extender | 15 | 15 | 1.00 | Hits ragdolled players |
| | Shove | Utility | 7 | 10 | 0.70 | Unblockable, reflects projectiles |
| | Uppercut | Launcher | 15 | 20 | 0.75 | Unblockable, launch |
| JJS Vessel (85 HP) | Cursed Strikes | Starter | 20.6 | 14 | 1.47 | Bullet i-frames, saves M1 count |
| | Crushing Blow | Grab | 14.1 | 15 | 0.94 | Unblockable, launch |
| | Divergent Fist | Ender / anti-press | 11.8 (23.5 Black Flash on interrupt) | 18 | 0.65 (1.31) | Delayed second hit, timing variant |
| | Manji Kick | Counter | 10.0 | 20 | 0.50 | 0.6 s window, beats bullets too |

Takeaways:
1. **Damage moves sit near 1.0–1.5%/s; utility, launchers and counters near 0.5–0.9%/s.** The "missing" damage is paid for with tags: unblockable, armor, launch, turn steal.
2. **A TSB kit's four skills total about 55–75% HP raw.** One full kit rotation plus M1s is close to a kill, which is why TSB fights are short and swingy.
3. **Variants and timing hits double damage under a condition** (Lethal variant, Black Flash on interrupt). Conditional upside is a cheap way to add skill ceiling without raising the base budget.

## 2. Time-to-kill targets

| Metric | Deepwoken-paced (our default) | Battlegrounds-paced | How to measure |
|---|---|---|---|
| Full route damage after scaling | 25–35% HP | 35–55% HP | Dummy in Juggle mode ([[Training Dummies for Combat Testing]]) |
| Bread-and-butter route | 15–22% HP | 25–35% HP | Dummy |
| M1 string alone | 8–12% HP; greatsword 11–14% (slowest string; per-class table in [[Combat Balancing Numbers]]) | ~14% (TSB M1) | Dummy |
| Openings to kill (OTK), no ult | 3–4 | 2–3 | 100 ÷ route damage |
| OTK with ultimate | 2–3 | 1–2 | |
| Duel TTK, equal players | 20–30 s | 10–20 s | Internal duels, telemetry |
| Ultimate share of a kill | ≤ 30% HP | up to a kill (TSB ults can one-shot) | Sheet |

`Duel TTK ≈ OTK × (neutral time per opening + combo time)`. With 3.5 openings × (5 s neutral + 2.5 s combo) ≈ 26 s. If TTK runs long, shorten neutral (better starters, more mobility) before raising damage. The vault's earlier "12–20 s" target in [[Combat Balancing Numbers]] is the battlegrounds pace; pick one per game mode and write it down.

The LihFolk TTK note (written for shooters) warns that very short TTKs magnify latency: players die before their screen shows the attacker. In melee the same logic says **no single opening should kill** outside an ultimate.

## 3. The per-move budget [Rule of thumb, ours]

```
P (power)  = D × R + 0.5 × F + T
B (budget) = r × CD × S
Pass when |P − B| ≤ 0.15 × B
```

| Term | Meaning | Values |
|---|---|---|
| D | Raw damage, % max HP (sum of hits) | from the sheet |
| R | Reliability | 1.0 blockable melee · 1.15 unblockable or tracking · 0.85 slow projectile or easy-to-sidestep · 0.9 needs a condition (wall, airborne) |
| F | Guaranteed follow-up damage it enables, after scaling | e.g. a starter that links 3 M1s ≈ 7 |
| T | Tag points | Armor ([[Armor Types and Hyperarmor]]), see the armor rows below · i-frames +4 · guard break +4 · launch +2 · knockdown +1 · mobility +1.5 per 10 studs · counter (turn steal) +8 · status effect +1 to +3 · projectile reach +1 per 10 studs past 15 · reflects projectiles +2 |
| T (armor) | Armor tag points, by kind and phase | **In startup:** Hyper +4 · Hits ×1 +2, +1 per extra hit, never above +4 · Threshold up to 12 (one M1 string or less) +3, above 12 +4 (priced as Hyper). **On land / after the hit:** Hits or Threshold +2. Reduction (`dr` < 1) is not priced on its own; it rides on the window it belongs to |
| r | Points per cooldown second | **1.0** for our pace (TSB/JJS sit near 1.5–2 once tags are counted) |
| CD | Cooldown, s | |
| S | Risk multiplier | 0.85 not punishable by the fastest M1 (above −0.23 s on the last active frame) · 1.0 punishable (−0.23 to −0.35 s) **or combo-only** · 1.15 heavily punishable (≤ −0.35 s) or whiff recovery ≥ 0.6 s |

Worked on Sable (full sheet in [[Move Sheet Template]]):

| Move | D | R | F | T | P | CD | S | B | Δ |
|---|---|---|---|---|---|---|---|---|---|
| Gale Step (starter) | 6 | 1.0 | 7 | mobility 14 studs +2.1 | 11.6 | 11 | 1.15 | 12.7 | −8% ✔ |
| Cyclone Chain (extender) | 10.5 | 1.0 | 2.7 | launch +2 | 13.9 | 15 | 1.0 (combo-only) | 15.0 | −8% ✔ |
| Downburst (ender) | 12 | 1.0 | 0 | guard break +4, knockdown +1 | 17.0 | 16 | 1.15 | 18.4 | −8% ✔ |
| Still Air (counter) | 8 | 1.0 | 0 | counter +8 | 16.0 | 15 | 1.15 | 17.3 | −7% ✔ |
| **Kit total** | | | | | **58.5** | | | | |

Rules:
- **Kit totals within ±10%** across kits (here ~58). A kit far above is a "do everything" kit ([[Ability Kit Design Principles]]).
- **Ultimates are outside the budget.** They are paid by meter and staging ([[Ultimate Move Staging]]); cap their damage instead (≤30% at our pace).
- **Passives cost 3–6 points**, taken from the skills (Sable's dash refund costs ~4, which is why her kit sits ~4 under others).
- **Variants and timing hits**: price the base move; allow the conditional version up to +50% P if its condition is hard (JJS Black Flash on interrupt).
- The weights are guesses. Recalibrate `r` and the tags after the first telemetry week by regressing damage share against P.

### Budget check (untested sketch)

```lua
--!strict
-- tests/KitBudget.spec.luau  (UNTESTED sketch; MoveData rows follow the Move Sheet Template)
local MoveData = require(game:GetService("ReplicatedStorage").Combat.MoveData)

local R_PER_SEC = 1.0
local TAGS = { iframes = 4, guardBreak = 4, launch = 2, knockdown = 1, counter = 8, reflect = 2 }

-- m.armor = { kind = "Hyper" | "Hits" | "Threshold", hits = n?, threshold = n?, phase = "Startup" | "OnLand" }
local function armorPoints(a): number
	if a == nil then return 0 end
	if a.phase == "OnLand" then return 2 end -- Hits or Threshold after the hit
	if a.kind == "Hyper" then return 4 end
	if a.kind == "Hits" then return math.min(4, 2 + ((a.hits or 1) - 1)) end
	if a.kind == "Threshold" then return if (a.threshold or 0) > 12 then 4 else 3 end
	return 0
end

local function risk(m): number
	if m.comboOnly then return 1.0 end
	if m.onBlock <= -0.35 or m.whiffRecovery >= 0.6 then return 1.15 end -- heavily punishable
	if m.onBlock > -0.23 then return 0.85 end -- not punishable by the fastest M1
	return 1.0 -- punishable: -0.23 to -0.35
end

for kitId, kit in MoveData.Kits do
	local total = 0
	for _, m in kit.skills do
		local t = (m.mobilityStuds or 0) / 10 * 1.5 + (m.statusPoints or 0) + armorPoints(m.armor)
		for tag, pts in TAGS do
			if m.tags[tag] then t += pts end
		end
		local p = m.damage * (m.reliability or 1) + 0.5 * (m.followUp or 0) + t
		local b = R_PER_SEC * m.cooldown * risk(m)
		assert(math.abs(p - b) <= 0.15 * b, ("%s/%s P=%.1f B=%.1f"):format(kitId, m.id, p, b))
		total += p
	end
	print(kitId, "kit total", total) -- compare across kits (±10%)
end
```

## 4. Tuning loop

1. **Sheet first.** Every move row filled ([[Move Sheet Template]]); export to the data module ([[Ability Framework]]).
2. **Budget check** (script above) and frame tests (true-combo gaps, punishable heavies) from [[Combat Balancing Numbers]].
3. **Dummy routes** at 0, 150 and 250 ms: route damage, drops, gaps. If a route drops at 150 ms, raise hitstun, don't shorten startups.
4. **Round-robin duels**: every kit pair, at least 10 games per pair, mixed ping. Fill a **matchup matrix**; flag any cell outside 40/60.
5. **Telemetry** (LihFolk playbook): pick rate, duel win rate, damage per minute, kill share, top killer per kit. Add per move: damage share, use rate, whiff rate, blocked rate, counter success rate. A kit above about **55% duel win rate with high pick rate** needs attention.
6. **Patch**: change one number per move, nerf the outlier move not the whole kit, prefer buffing a weak kit's strength over erasing its weakness (Blizzard). Changes of ~5% are hard to feel (Blizzard designers); move in 10–20% steps on the number that matters.
7. **Mind perception.** Blizzard notes perceived balance can matter more than numerical balance. A move that *feels* unfair (no tell, no punish) gets fixed even if its win rate is fine.

## 5. Balancing many kits

- **Shared baseline**: same HP, same M1 frame data band, same dash, same parry for every kit. Kits differ in skills only (TSB and JJS both keep a shared M1 grammar) [Wiki].
- **Archetype bands**: allow per-archetype deltas on purpose, e.g. grapplers +10% route damage and −1 mobility point; zoners −20% route damage and +range. Write the deltas in the sheet so they aren't "drift".
- **New-kit rule**: a new kit launches at or slightly below the median kit total. Power creep across releases is how mobility crept in League (Riot's 2021 trimming pass).
- **Re-check old kits** when the shared baseline changes (HP, scaling, dash cooldown). Raising HP 20% moves every OTK (LihFolk TTK note).

## Common mistakes

- Balancing by damage only; tags (unblockable, armor, i-frames) are where TSB-style kits hide power.
- No OTK target, so one combo kills after a buff to an extender.
- Treating the budget formula as truth instead of a first pass.
- Comparing kits only in duels when the game is a 15-player FFA (and the reverse).
- Nerfing the whole kit when one move is the outlier.
- Tiny 5% changes nobody can feel, repeated for months.
- Ultimates priced inside the skill budget, so kits with strong ults get weak skills.

## Checklist

- [ ] Pace chosen (Deepwoken or battlegrounds); OTK and TTK targets written.
- [ ] Every move has P and B; all within ±15%.
- [ ] Kit totals within ±10%; archetype deltas documented.
- [ ] Ultimate damage capped separately.
- [ ] Routes measured on the dummy at 0/150/250 ms.
- [ ] Matchup matrix and telemetry events in place before launch.
- [ ] Patch notes record one change per move per patch.

## Sources

- Wikis via MediaWiki API (2026-11-05): [TSB Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [TSB The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [JJS Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel)
- Blizzard: [Inside Overwatch: Balance Design and the Experimental Card](https://overwatch.blizzard.com/en-us/news/23652236) (fun first, small changes hard to feel, perception)
- Riot (Scruffy): [Quick Gameplay Thoughts: May 28](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-28/) (mobility creep and trimming)
- "Power budget" as a term: community threads such as [Can someone from Riot explain Power Budgets?](https://archive.runeterra.net/na/skin-champion-concepts/XlrFhIKw) (no official formula found)
- [SuperJump: How Damage Scaling Holds Fighting Games Together](https://superjumpmagazine.com/how-damage-scaling-holds-fighting-games-together)
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters (balance in a live fighter); Time-to-Kill Math and a Weapon Balance Sheet

Related: [[Ability Kit Design Principles]] · [[Move Roles and Counterplay]] · [[Move Sheet Template]] · [[Combat Balancing Numbers]] · [[Combo Scaling Resets and Air Combos]] · [[Combat Systems MOC]]
