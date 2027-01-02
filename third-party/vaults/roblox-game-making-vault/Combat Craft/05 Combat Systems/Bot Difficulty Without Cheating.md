---
tags: [combat, ai, bots, difficulty, fairness, practice, telemetry, rating, design]
source_confidence: medium-low (SF6 level structure and pressure gauge from written coverage of Capcom's CEDEC 2024 talk; KI Shadow behaviour from a Game Developer write-up; tier numbers are our starting values, run through the Lune spec in PvP Practice Bots but never playtested; calibration method adapted from the vault's rating notes)
updated: 2026-11-05
---
# Bot Difficulty Without Cheating

> [!tldr]
> - **Difficulty is a parameter table, never a stat table.** Tiers change reaction speed, accuracy, how sharply the bot picks options, how much it exploits habits, how greedy it is when minus, and which tactics it owns. Damage, HP, frame data, cooldowns, parry windows and perception delay stay **exactly** the player's.
> - **Copy SF6's two axes:** *tactics* (which "cards" and "decks" a level may use; level 1 barely uses specials, level 5 adds feints and mind games, level 8 keeps spacing and punishes) and *execution* (a skill value that rises with level, lowered further by a **pressure gauge** that makes low levels fumble inputs). Capcom's level 7 even has advanced tactics with unstable execution, so it misjudges and misinputs [Article].
> - **Four tiers to start:** Rookie, Regular, Veteran, Master (table in section 2). Each tier also sets a **mistake budget**: dropped combos, late punishes, a share of top-option-but-not-quite choices (KI's Shadow picks a lower-ranked option now and then on purpose [Article]).
> - **Within a match, change nothing visible.** Rubber-banding a labelled tier is a lie. Between matches, suggest the next tier (2 wins → offer up; 3 losses → offer down) and let the player choose.
> - **Calibrate with data:** give each tier a hidden rating from its results against humans (Glicko-2 from [[Rating Systems for PvP]]). Target win rates per audience (for example new players beat Rookie ~70% of the time) and tune parameters until the measured rating gaps match.

Labels: **[Article]** written coverage of a talk or system · **[Ran]** under Lune · **[Computed]** · **[Ours]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Allowed knobs and forbidden cheats

| Knob | Allowed? | Why |
|---|---|---|
| Reaction median, spread, floor | Yes | Humans differ here |
| Accuracy (chance a correct read is executed) | Yes | Execution skill; SF6 "ability to execute" [Article] |
| Softmax temperature (how often it picks the best option) | Yes | Decision quality |
| Exploit weight and habit decay | Yes | How well it conditions you |
| Greed when even or minus | Yes | A human habit (abare) that teaches frame traps |
| Tactic set (which moves, feints, grabs, combo routes it knows) | Yes | SF6 decks per level [Article] |
| Combo drop chance, punish-late chance | Yes | Visible, learnable mistakes |
| Pressure sensitivity | Yes | SF6: input accuracy falls as pressure rises, more at low levels [Article] |
| Perception delay below a human's | **No** | Effectively a lower ping than any opponent; becomes "psychic" |
| Reading pressed inputs before the move is visible | **No** | Classic CPU complaint; violates the readable-tell rule ([[PvP Practice Bots]]) |
| Extra HP, damage, posture, armor | **No** | Teaches wrong trades; not a skill |
| Faster startup, shorter recovery, no cooldowns | **No** | Breaks the frame data the player is learning |
| Wider parry windows or i-frames | **No** | Same |
| Rubber-banding inside a labelled match | **No** | Hidden handicap; players feel it and stop trusting tiers |

Exception: **drill bots** in the training room may break rules on purpose (a bot that only parries, a bot that always rolls after a blocked string). They are labelled as drills, not as difficulty tiers ([[Training Dummies for Combat Testing]]).

## 2. Starting tier table [Ours]

| Parameter | Rookie | Regular | Veteran | Master |
|---|---|---|---|---|
| Reaction median / spread / floor (s) | 0.42 / 0.30 / 0.25 | 0.32 / 0.25 / 0.20 | 0.26 / 0.20 / 0.18 | 0.22 / 0.18 / 0.16 |
| Perception delay (s) | 0.15 | 0.15 | 0.15 | 0.15 |
| Accuracy | 0.60 | 0.80 | 0.90 | 0.95 |
| Temperature | 4.0 | 2.0 | 1.0 | 0.6 |
| Exploit weight / habit decay | 0 / 0.05 | 0.4 / 0.08 | 0.7 / 0.10 | 0.9 / 0.12 |
| Greed when not plus | 45% | 25% | 12% | 6% |
| Tactics | M1 strings, block, single skills; no feints, no grabs | + grab, + parry, + basic routes | + feints, delays, roll-catch, wake-up pressure | + full routes, spacing traps, whiff punishes |
| Combo drop chance | 30% | 15% | 6% | 2% |
| Pressure effect on accuracy (at max pressure) | −0.25 | −0.15 | −0.08 | −0.04 |

Computed behaviour of these numbers (from the Lune run in [[PvP Practice Bots]]): reaction-in-time to a 0.5 s tell is 13% / 40% / 76% / 96%; to a 0.3 s M1 it is 0% at every tier [Computed, Ran]. So Master is not "faster than humans", it is a consistent, sharp, well-read human.

**Pressure gauge** (SF6-style) [Ours]: `pressure = clamp(0.5 × (1 − hp/maxHp) + 0.3 × comboedRecently + 0.2 × postureFill, 0, 1)`, then `effectiveAccuracy = accuracy − pressureEffect × pressure`. Low tiers crack at low HP; high tiers barely change. Players read that as "it panicked", which is fine and human.

## 3. Mistakes that teach

The best mistakes are ones the player can learn to punish:

| Mistake | Tier it fits | What it teaches |
|---|---|---|
| Mashes after a blocked string (greed) | Rookie, Regular | Frame traps, staying plus |
| Same answer every time after a blocked string (no adaptation) | Rookie | Read and punish a habit |
| Repeats a pattern until countered, then changes (SF6 "versus role") | Regular, Veteran | That the opponent adapts, so the player must too [Article] |
| Drops the last hit of a route | Rookie-Veteran | Combo-break windows and spacing after a drop |
| Throws a slow heavy at the edge of range | Rookie, Regular | Whiff punishing ([[Spacing Footsies and Whiff Punishing]]) |
| Parries early on a delay | Regular | Delay strikes beat early parries |
| Rolls on wake-up too often | Regular, Veteran | Roll-catch and meaty timing ([[Wake-up Pressure and Okizeme]]) |

SF6's single-player role is a good model for training: the CPU deliberately shows attacks at the edge of their range, takes some hits, and demonstrates harder sequences step by step [Article]. Our Rookie tier and the tutorial bot ([[Combat Onboarding and Tutorials]]) should do the same.

Mistakes that **don't** teach: random idle standing, walking off ledges, attacking empty air far from the player. They make the bot look broken, not human.

## 4. Calibration

1. **Self-play sanity:** run tier vs tier in Studio with seeded RNG (the brain is deterministic). Each tier should beat the one below clearly (for example > 70%). If not, the knobs are too close.
2. **Human ratings:** in bot matches, record results against the human's hidden rating. Fit one Glicko-2 rating per tier, treating the tier as a player ([[Rating Systems for PvP]]). Never let bot matches touch the human's ranked rating.
3. **Targets:** pick the audience per tier (Rookie: first-week players; Master: top 10% of ranked). Tune until each tier's fitted rating lands near its audience's median.
4. **Re-check after balance patches.** A patch that changes startup values changes what the bot can react to; re-run the reaction table.
5. **Telemetry fields:** tier, player rating band, result, match length, damage taken by cause, the player's parry and roll rates. Keep them in a separate event stream from real matches ([[Build Meta Management and Telemetry]]).

Tier suggestions between matches: after 2 wins in a row, offer the next tier; after 3 losses in a row, offer the previous one. Always a choice, never automatic [Ours].

## 5. Honesty rules
- The tier name and `[BOT]` label are shown before and during the match.
- The tier is fixed for the match; the bot does not get easier when the player is losing or harder when winning.
- The bot uses the same stat policy as the mode (normalised modes give the bot the same template, [[Normalised PvP Modes]]).
- Drill bots are named as drills and never appear in queues.

## Common mistakes
- "Hard" = more damage. Players learn to avoid trading, then lose to humans who trade.
- Lower perception delay for higher tiers: the Master bot becomes a reaction machine on 0.35 s moves.
- One accuracy for everything: real players are clean on simple inputs and messy on long routes. Scale drop chance by route length.
- Tiers that differ in only one knob: players can't feel a 0.04 s reaction change, but they feel tactics and reads.
- Hidden rubber-banding in labelled tiers.
- Calibrating only against developers, who are better than the audience.
- Mixing bot matches into balance or ranked statistics.

## Checklist
- [ ] Tier table lives in data; no tier touches stats, frame data or perception.
- [ ] Each tier has a tactic set, accuracy, temperature, exploit, greed and combo-drop values.
- [ ] Pressure gauge lowers accuracy, more for low tiers.
- [ ] Mistakes chosen from the "teaches" table.
- [ ] Tier fixed per match; suggestions between matches only.
- [ ] Self-play ladder check and per-tier Glicko-2 fit from human results.
- [ ] Reaction table re-run after every startup change.

## Sources
- Builds on [[PvP Practice Bots]] (the tier table here is the spec's), [[Offense Theory for 3D Melee]], [[Rating Systems for PvP]], [[Progression vs Skill in PvP]]
- [AUTOMATON: SF6's CPU is designed to feel pressured like a human and make input mistakes (2024-08-27)](https://automaton-media.com/en/news/street-fighter-6s-cpu-is-designed-to-feel-pressured-just-like-a-human-and-make-input-mistakes/) (execution ability rises with level; pressure gauge; level 6 vs level 7)
- [GameBusiness.jp CEDEC 2024 report (2024-09-06, Japanese)](https://www.gamebusiness.jp/article/2024/09/06/23466.html) (levels 1/3/5/8; teaching and versus roles; repeats patterns until countered)
- [Game Developer: The Killer Groove, the Shadow AI of Killer Instinct (2017)](https://www.gamedeveloper.com/programming/the-killer-groove-the-shadow-ai-of-killer-instinct) (occasional lower-ranked choices; switching strategy after being punished)
- [GameSpot: SF6's max-level AI gives pros a run for their money](https://www.gamespot.com/articles/street-fighter-6-max-level-ai-is-giving-pros-a-run-for-their-money/1100-6513662/) (level 8 reputation)
- [Game Developer: Intelligent Mistakes, How to Incorporate Stupidity Into Your AI Code](https://www.gamedeveloper.com/programming/intelligent-mistakes-how-to-incorporate-stupidity-into-your-ai-code)
- LihFolk Vault V2: AI Difficulty Tuning - Reaction Time, Aim Error and Fair Misses (difficulty table moving levers together; no reaction below ~0.15 s)

Related: [[First Match and New-Player Protection]] · [[Training Dummies for Combat Testing]] · [[Combat Systems MOC]]
