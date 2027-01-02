---
tags: [combat, races, clans, bloodlines, passives, traits, balance, pvp, readability, r6, design, deepwoken, lune]
source_confidence: medium-low (reference-game numbers from the Deepwoken, Blox Fruits, GPO and Type Soul Fandom wikis via MediaWiki API on 2026-11-05 and a Shindo Life guide; the trait budget, the six example races and every target are ours; the race duel numbers come from a Lune 0.10.5 Monte Carlo that uses the real RaceHooks module, with stated assumptions)
updated: 2026-11-05
---
# Races and Passive Traits in PvP

> [!tldr]
> - A race passive is **permanent, always-on power the player usually didn't choose**. That makes it the most dangerous stat in a PvP game: it never comes off, it can't be outplayed in the moment, and if it's random it's luck.
> - The reference games sit on a scale. **Deepwoken** (+5 attribute points out of 330, mostly utility talents) and **GPO** (+10% HP or stamina at most) are near harmless. **Type Soul** clans (+25 HP, +15 posture and a passive at 1% to 4% odds) and **Blox Fruits** V3/V4 (65% damage reduction for 5 s, up to 60% more damage, transformations) are big. **Shindo Life** bloodlines are most of a character's kit, with guides calling them about 70% of a player's power.
> - Our rule: **a race may shift a fair duel by at most ±2 percentage points of win rate** (power ratio E ≤ 1.05, break-even opening share ≤ 0.512). In the Lune duel model our six example races land between **0.500 and 0.519** against a no-race baseline, so a player who wins 60% of openings still beats any of them about 70% of the time.
> - **Budget 5 trait points per race**, 1 point ≈ 1% damage or EHP in the average fight. Spend it on **utility, situational and conditional** effects, add a **downside** to buy up to 3 more points, cap any single condition at **+10%**, and keep race numbers **inside one OTK breakpoint**.
> - **Show the race on the head**, where the R6 silhouette has free space, and make it readable at fighting distance **if the passive changes how the opponent should play**. No tails, wings or glows that compete with telegraphs.
> - **Ranked: race numbers off.** Template or fixed stats already erase stat changes. Also switch off hit hooks, and keep only cosmetic features and out-of-combat utility ([[Normalised PvP Modes]]). Code: [[Race Data and Passives - Server Implementation]]. Rerolls and policy: [[Rerolls Gacha and Policy for Race Systems]]. Reference games: [[Races in Deepwoken Type Soul Blox Fruits and GPO]].

Labels: **[Wiki]** Fandom wiki via API 2026-11-05 · **[Guide]** third-party guide · **[Measured]** our Lune run · **[Derived]** our arithmetic · **[Rule of thumb]** ours.

## 1. How much can a passive matter?

Use the opening-race model from [[Progression vs Skill in PvP]]. If race B has a power ratio E over race A, A breaks even only when it wins about `E ÷ (1 + E)` of the openings.

| Race edge (damage or EHP, always on) | E | A needs this share of openings | Feels like |
|---|---|---|---|
| +2% | 1.02 | 0.505 | Invisible next to skill |
| +5% (our ceiling) | 1.05 | 0.512 | Noticed only in telemetry |
| +10% | 1.10 | 0.524 | "X race is a bit better": the meta starts to form |
| +20% (Blox Fruits-style flat bonus) | 1.20 | 0.545 | Mandatory for anyone serious |
| +10% damage **and** +10% EHP | 1.21 | 0.548 | Same: E multiplies |
| Bloodline that is most of the kit | n/a | not comparable | Rolling decides the fight |

Breakpoints matter more than percentages. With our 28% route (OTK 4), damage has to reach ×1.19 before a race removes a whole opening (`0.28 × 1.19 × 3 ≥ 1`) **[Derived]**. A race at +5% can't do that alone, but race plus gear plus a buff can. Check the stack, not the race.

**Bursty passives are worse than their average.** Blox Fruits Shark V3 is 65% less damage for 5 s every 34.5 s **[Wiki]**. Averaged over time that is about 9% EHP, but during the window it nearly halves the attacker's damage, and the user chooses when. Price a cooldown passive by its **peak**, not its uptime.

## 2. The trait budget [Rule of thumb]

Each race gets **5 points**. A point is about **1% damage or 1% EHP in an average fight**, or the utility equivalent from [[Power Budget and Kit Balancing]].

| Effect type | Cost | Example | Notes |
|---|---|---|---|
| Out-of-combat utility (climb, glide, fall damage, hunger, map tools) | 0–1 | Deepwoken Gremor compass, Tiran glider | Free in PvP if it switches off under a combat tag ([[Combat Tagging and Combat Logging]]) |
| Social or economic (reputation, shop discount, crew damage between allies) | 0–1 | Deepwoken Canor −35% damage to and from allies | Team-only effects matter in team fights; check friendly-fire rules ([[Friendly Fire and AoE Rules]]) |
| Flat always-on stat | 1 per 1% | GPO Fishman +10% HP | The most dangerous kind; keep it ≤ 2% |
| Situational (back hits, one element, low HP, night) | value × how often the situation happens | Chrysid −50% back-hit damage (Vow of Iron) | Cap the in-situation peak at +10% for us |
| Conditional resource (breakable armour, first hit, refill at rest) | value × the share of a fight it lasts | Vesperian 5% natural armour that wears down | Front-loaded: weaker in long fights |
| Active on cooldown | price the peak | Blox Fruits V3 abilities, Deepwoken Drakkard 80% DR for 5 s every 3 min | Don't give races actives in a duel-first game; if you must, keep them out of ranked |
| Rule-changing (rewinds, flight, invisibility, wall pings) | can't be priced in points | Deepwoken Levit 5 s rewind, Kiron pings through invisibility, Heliodar 15 s flight | Counterplay tools, not numbers; review case by case |
| Downside | gives back up to 3 points | Etrean Molt: shorter own buffs | The cleanest balance lever: the race chooses a playstyle |

Rules:
1. **Utility before combat.** Out-of-combat utility costs nearly nothing in PvP and still gives a race flavour.
2. **Every combat number has a condition or a cost.** No unconditional +X% damage.
3. **One situational peak, at most +10%.**
4. **No race may be the best at the most common fight.** If 70% of fights are 1v1 melee in the open, no race gets a 1v1 melee bonus that applies all the time.
5. **Two races may share a stat, never a whole playstyle.** Sidegrades differ by *when* they're good, not by how good.
6. **Race power stays flat across levels.** Blox Fruits V2→V4 and Type Soul's True variants turn race into a progression ladder. Our races don't level up; levelling belongs to builds ([[Deepwoken Builds and Progression]]).

## 3. Six example races [Measured where marked]

Base fighter: 300 HP, 20 posture, route 84 damage (28%), OTK 4. The data table and hooks are in [[Race Data and Passives - Server Implementation]].

| Race | Head feature | Passive (in combat) | Downside | Out of combat | Points | Win rate vs no race, equal skill **[Measured]** |
|---|---|---|---|---|---|---|
| **Korr** | Ram horns | +10% max posture | −5% posture regen | — | 3 + 2 | 0.500 (posture not modelled) |
| **Sylph** | Long swept ears | −5% dash cooldown | — | +25% climb speed | 4 + 1 | 0.500 (movement not modelled) |
| **Ashen** | Ember crest (matte, no glow) | −20% incoming Burn, Chill and Poison duration | −10% duration on own buffs | — | 3 + 2 | 0.516 vs fire users, 0.501 vs others |
| **Mire** | Head fins | −20% back-hit damage, +2% HP | — | — | 5 | 0.519 (assumes 15% of routes land from behind) |
| **Vesk** | Bone mask | 150 HP shell with 6% physical DR, refills out of combat | −2% walk speed | — | 4 + 1 | 0.509 |
| **Talon** | Head feathers | +8% damage on the first combo against each target | — | Glider, −50% fall damage | 3 + 2 | 0.502 |

Pair matrix at equal skill **[Measured]**, row's win rate (100k duels each, standard error about 0.002):

| | Mire | Vesk | Talon |
|---|---|---|---|
| Mire | 0.499 | 0.512 | 0.513 |
| Vesk | 0.486 | 0.502 | 0.502 |
| Talon | 0.488 | 0.498 | 0.501 |

What the run says:
- The **break-even opening share** against the strongest race (Mire) is **0.511**, and against Vesk **0.504**. A clearly better player (0.60 of openings) beats Vesk **70.5%** of the time, about the same as with no races at all.
- **Talon is weaker than its points suggest.** An opener bonus is one combo out of about four in an OTK-4 fight. Either raise it (+15% on the first combo) or accept it as a utility race. This is exactly what telemetry should catch ([[Build Meta Management and Telemetry]]).
- **Mire depends on how often backs are hit.** In team fights back hits go up and Mire gets stronger. Re-check situational races per mode, as in [[Team Fights and Outnumbered Combat]].
- Korr and Sylph can't be checked in this model (posture and movement aren't simulated). Test them with bots on posture-heavy and chase scenarios ([[PvP Practice Bots]]).

Model assumptions: openings alternate with probability p, each route is 4 hits with ±20% variance, burn adds 12 damage per route for fire users, 15% of routes hit the back, and HP doesn't regenerate. Code: `duel.luau` in [[Race Data and Passives - Server Implementation]].

## 4. Avoiding a mandatory meta race

| Cause | Reference case | Fix |
|---|---|---|
| A flat number on the main fight stat | Blox Fruits Human V4 rage meter up to +150% damage | Conditions and costs; no flat damage |
| A rare race that is simply better | Type Soul mythical clans (1%) with the biggest HP and posture; Deepwoken Vow of Iron Drakkard (0.79%) with 80% DR | Rarity is cosmetic only; Deepwoken's wiki says rarity doesn't make an aspect better in Pathfinder, keep it that way |
| One stat is worth more than the others | Deepwoken Khan (equip 3 points early) and Adret (+3 points per Power-up) are point-savers that every tight build wants | Value build-enabling effects higher; or give every race a build enabler of similar size |
| Races that unlock unique kits | GPO race fighting styles (Fishman Karate, Electro, Vampire); Shindo bloodlines | Kits are progression, not race; unlock them by quest for anyone |
| Hidden size changes | Type Soul common clans that make the character 15–20% bigger or smaller | Body size never changes the hurtbox; visual only, inside ±10% ([[Character Customisation for Combat Games]]) |
| Snowballing passives | Type Soul Zaraki: more damage the longer you fight, longer combat tags | Effects that decay or reset per engagement |

**Telemetry triggers** (see [[Build Meta Management and Telemetry]] for the Wilson intervals):
- Race win rate in **rating-matched** duels outside 48–52% with a confident interval: flag.
- Pick rate of any race above **1.5 ×** its fair share where races are chosen (not rolled): flag.
- Reroll counts: if players reroll away from a race much more than its share, it's perceived as weak even if it isn't. Answer with patch notes and a tooltip, not only numbers ([[Writing Combat Patch Notes]]).

## 5. Visual identity on R6 without breaking readability

From [[R6 Silhouette and Readability]] and [[Character Customisation for Combat Games]]:

| Rule | Why |
|---|---|
| Race features go on the **head**: horns, ears, crests, fins, masks, feathers | Head-top is the free silhouette slot; it never hides the attacking arm |
| Stay inside **+1.5 studs above, +0.75 to the sides** | Bigger features read as a bigger target than the hurtbox |
| No tails, wings or back fins over about 1 stud (Blox Fruits Shark fin, Angel wings, GPO Skypian wings are the warnings) | They hide arm swings from behind and look like weapons |
| **No glow and no reserved hues** on features | Glowing horns read as hyperarmor or a charge ([[Status Effect VFX Language]]). Deepwoken Heliodar's glowing wings and pendant would fail this |
| Body colour variants inside the value clamp (0.12 to 0.95) | No race is harder to see on a dark map |
| Body-type and clan size changes are **mesh only**; the hurtbox stays the R6 box | Type Soul's ±15–20% clan sizes are what to avoid |
| Features are game items: `CanQuery = false`, tagged `GameItem` | They can never become hurtboxes ([[Avatar Filtering for Fair Combat]]) |
| **Roster test**: all races black-filled at 30 studs, each head shape distinct | If you can't tell races apart, you can't read the passive |
| Helmets don't hide race features (Deepwoken Felinor ears pass through headgear) | Gear must not erase information the opponent needs |

**Read the race when the passive changes the opponent's plan.** Mire (back hits worth less) and Vesk (front-loaded armour) change how you should attack, so their head shapes must read at 20–30 studs, and Vesk's shell break needs a small, non-telegraph cue (a crack sound and chip particles in a neutral colour). Talon's glider doesn't change a duel, so its feathers can be subtle. Pair each race's shape with a distinct silhouette so colour-blind players can still tell them apart ([[Colour-blind Safe Combat]]).

## 6. Races in each mode

| Mode | Race numbers | Hit hooks | Out-of-combat utility | Features |
|---|---|---|---|---|
| Open world | On | On | On | On |
| Casual arena (compress, keep 0.25) | Compressed with the rest | On | Off (arena) | On |
| Ranked (template or fixed) | **Off** | **Off** | Off | On (identity) |
| Events and party modes | Designer's choice | Designer's choice | Designer's choice | On |

GPO's Battle Royale already does this: it strips race perks with items and fruits and resets stats **[Wiki, via [[Grand Piece Online Combat Breakdown]]]**. Deepwoken's Chime of Conflict only bands by Power and keeps aspects on **[Wiki, via [[Normalised PvP Modes]]]**.

## Common mistakes

- Unconditional +X% damage or HP on a race, especially one that is random.
- Rare races that are better races. Rarity should buy looks, not power.
- Pricing a cooldown passive by its average uptime instead of its peak.
- Letting race scale with level (V2→V4 ladders), which turns race into the main progression.
- Size-changing races or clans that change the hurtbox, or visuals that don't match it.
- Wings, tails and back fins on R6 PvP characters; glowing features in telegraph colours.
- Race features the opponent can't see when the passive changes how to fight that player.
- Leaving race hit hooks on in ranked after the stat template already removed race stats.
- Balancing races in percentages without checking the full stack (race + gear + buffs) against OTK breakpoints.
- Race-locked unique kits, which make the race choice a kit choice.

## Checklist

- [ ] Every race has 5 trait points or fewer, with any downside written down.
- [ ] No unconditional combat number above 2%; no situational peak above +10%.
- [ ] Race numbers can't cross an OTK breakpoint alone, and the race + gear + buff stack is checked.
- [ ] Duel model or bot runs show every race within 48–52% against every other at equal skill.
- [ ] Rarity, if any, changes only cosmetics.
- [ ] Features on the head, inside the envelope, no glow, game items; roster test passed at 30 studs.
- [ ] Races whose passive changes the opponent's plan are readable at 20–30 studs.
- [ ] Mode table decided: ranked turns race numbers and hooks off.
- [ ] Race win rates (rating-matched) and pick or reroll rates tracked per patch.

## Sources

- Deepwoken Wiki via MediaWiki API (2026-11-05): [Aspects](https://deepwoken.fandom.com/wiki/Aspects) (renamed from races, +3/+2 bonuses, 150 Robux reroll, rarity not better, cap change February 2026), [Canor](https://deepwoken.fandom.com/wiki/Canor), [Vesperian](https://deepwoken.fandom.com/wiki/Vesperian), [Chrysid](https://deepwoken.fandom.com/wiki/Chrysid), [Khan](https://deepwoken.fandom.com/wiki/Khan), [Adret](https://deepwoken.fandom.com/wiki/Adret), [Drakkard](https://deepwoken.fandom.com/wiki/Drakkard), [Levit](https://deepwoken.fandom.com/wiki/Levit), [Kiron](https://deepwoken.fandom.com/wiki/Kiron), [Heliodar](https://deepwoken.fandom.com/wiki/Heliodar), [Felinor](https://deepwoken.fandom.com/wiki/Felinor)
- Blox Fruits Wiki via MediaWiki API (2026-11-05): [Races](https://blox-fruits.fandom.com/wiki/Races), [Human](https://blox-fruits.fandom.com/wiki/Human), [Shark](https://blox-fruits.fandom.com/wiki/Shark), [Angel](https://blox-fruits.fandom.com/wiki/Angel), [Race Awakening](https://blox-fruits.fandom.com/wiki/Race_Awakening)
- GPO Wiki via MediaWiki API (2026-11-05): [Races](https://grand-piece-online.fandom.com/wiki/Races)
- Type Soul Wiki via MediaWiki API (2026-11-05): [Shinigami](https://type.fandom.com/wiki/Shinigami) (clan odds and buffs), [Quincy](https://type.fandom.com/wiki/Quincy)
- bloxmeta.gg, Shindo Life bloodline guide (updated 2026-04-14; guide claims, low confidence): https://bloxmeta.gg/games/shindo-life/guides/bloodline-guide
- Duel model: ours, `duel.luau` with `RaceHooks.luau` and `RaceStats.luau`, Lune 0.10.5, 100k duels per cell
- Roster test and head-envelope numbers: [[Character Customisation for Combat Games]] and [[R6 Silhouette and Readability]] (which cite LihFolk's silhouette notes)

Related: [[Progression vs Skill in PvP]] · [[Normalised PvP Modes]] · [[Character Customisation for Combat Games]] · [[R6 Silhouette and Readability]] · [[Power Budget and Kit Balancing]] · [[Elemental Mechanics Design]] · [[Build Meta Management and Telemetry]] · [[Rerolls Gacha and Policy for Race Systems]] · [[Race Data and Passives - Server Implementation]] · [[Races in Deepwoken Type Soul Blox Fruits and GPO]] · [[Combat Systems MOC]]
