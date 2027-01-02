---
tags: [combat, pve, pvp, progression, mobs, dungeons, raids, open-world, skill-transfer, deepwoken, blox-fruits, gpo, type-soul, design]
source_confidence: medium (Deepwoken Depths, Depths Trial, Trial of One, Monsters and mob pages; Blox Fruits Raids and Enemies; GPO Impel Down, Colosseum and Sea Serpent; Type Soul Raids, Division Quest Board and Hollow pages, all from Fandom wikis through the MediaWiki API, read 2026-11-05; transfer rules, curriculum and numbers are our proposals [Ours] or rule of thumb; nothing measured in play)
updated: 2026-11-05
---
# PvE Loop That Trains PvP

> [!tldr]
> - **PvE is the practice field for PvP.** It should pay for time (XP, gear breadth, materials) and train the same verbs players need against humans: parry, block, dodge, feint reads, spacing, whiff punishing. The Deepwoken wiki calls monsters "a fundamentals check": if you can't beat a mob, you can't beat a boss or a player. That is the bar.
> - **Use one combat path.** Mobs attack through the same `tryStartMove`, parry windows (0.20 s + 0.05 to 0.10 s grace) and posture as players ([[One Combat Path for Players and NPCs]]). A mob that uses its own rules teaches its own game, not yours.
> - **Order the verbs as a curriculum.** Deepwoken's Depths Trial ladder is one: Mudskipper Knight, then Hollow Angel (feints), then Megalodaunt (posture pressure), then the Enforcer (fights like a player). Early mobs get slow, reactable tells (startup ≥ 0.46 s at 150 ms). Rhythm, feints and mix-ups come later.
> - **The usual transfer failures** are mobs that never punish whiffs (they teach spam), AoE-and-kite raids where the best play is to stay out of melee (the Blox Fruits raid tips: group mobs for AoE, dash constantly, sky-camp, use Buddha to out-heal), immunity to low-level mobs (Blox Fruits elemental immunity), and infinite stun on NPCs (Angel V4 King's Rule). Each one rewards a habit that loses PvP fights.
> - **Keep PvE power in its own channel.** Deepwoken puts PvE power on separate stats: Damage vs Monsters gear, the Diver's Ring (+5% vs Depths monsters), Echo upgrades that buff mob damage and armour only. GPO's Sea Serpent armour gives +75 HP and up to 10% damage reduction, which also counts in PvP. PvE-earned PvP stats must stay inside **E ≤ 1.5** ([[Progression vs Skill in PvP]]).
> - **Risk sets the reward.** Deepwoken's Depths pays more XP per kill and better chests from Corrupted mobs (2.5× HP, 1.5× damage), but dying there wipes the character, and the void escape threshold rises from 50% to 75% HP if you are PvP-tagged at Power 16+. Put the best PvE yield in places where PvP can happen, and make third-partying cost heat ([[Bounties Flags and Safe Zones]]).

Labels: **[Wiki]** Fandom wikis via `api.php` · **[Vault]** existing notes · **[LihFolk]** LihFolk vault · **[Rule of thumb]** · **[Ours]** our proposal, untested.

Companion notes: [[Mob Archetypes for Combat Games]] (who fights you), [[Dungeons Raids and Encounter Pacing]] (how fights are strung together), [[PvE in Deepwoken GPO Blox Fruits and Type Soul]] (the reference games).

## 1. The loop

| Tier | Example | Pays | Trains | PvP risk |
|---|---|---|---|---|
| Open-world mobs | Deepwoken Megalodaunts on Erisia; Blox Fruits quest mobs near quest givers | XP, money, common materials | Basic parry and block timing, spacing, one-vs-many | Wilds rules: flagged players only ([[Bounties Flags and Safe Zones]]) |
| Elites and events | Corrupted mobs in Scyphozia; Blox Fruits Pirate Raid (every 1 h 15 min) | Better chests, fruits, fragments | Same moves at higher stakes; group fights | Contested or open: everyone is there at once |
| Dungeons | Deepwoken Trial of One (Power 1 only, 9 challenges); GPO Impel Down (1 to 8 players) | Stat points, exclusive shop items | A planned run of verbs, one room per lesson | Usually none inside the instance |
| Raids and world bosses | Blox Fruits raids (5 islands, 4 players); GPO Colosseum (10 waves) | Awakenings, rare fruits, titles | Boss reads, telegraphs, group roles | Arena entry points are PvP hotspots |
| Faction raids | Type Soul raids every 30 min: Conquest, Art of the Soul, Gladiators | Raid points, faction shop | **PvP itself**, with an objective | The raid *is* PvP |
| PvP | Duels, ranked, open world, wars | Rating, bounty, territory | n/a | n/a |

Type Soul is a useful outlier. Its "raids" are faction-versus-faction PvP modes on a timer, so the scheduled event players gather for is the PvP. Our loop should do the same at the top: the best PvE rewards sit in **Contested** places, and the scheduled events end in a fight between players ([[Territory Wars and Sieges]]).

## 2. A verb curriculum

Each tier should add one verb. If a tier adds nothing, it is filler. If it adds three at once, players learn none of them.

| Stage | New verb | Mob shape that teaches it | Reference |
|---|---|---|---|
| 1 | Parry and block on reaction | Slow single swings, startup 0.5 to 0.7 s, big pose | Deepwoken Megalodaunt Slash, Mudskipper scratch |
| 2 | Don't turtle | Posture-heavy hits that break a block in 2 hits | Megalodaunt: "will commonly block break after two hits" [Wiki] |
| 3 | Don't press after a whiffed parry | High-hitstun strings | Mudskipper tip: if you whiff a parry, let the next hit land instead of retaliating [Wiki] |
| 4 | Count strings | Multi-hit strings with a late last hit | Thresher Rending Maul: 3 bites, the 3rd slightly delayed; the wiki says wait until all three are parried before attacking [Wiki] |
| 5 | Answer by type | Moves that need jump or dodge, not parry | Thresher Tail Sweep (jump), Megalodaunt Kick (dodge glyph, red circle) [Wiki] |
| 6 | Read feints | Duelist mobs that feint and then commit | Hollow Angel Feint; Enforcer: hold block against feints instead of fishing for parries [Wiki] |
| 7 | Out-trade posture | Enemies with high posture resistance you must parry-trade | All Angels have very high posture resistance [Wiki] |
| 8 | One against many | Packs that take turns | Mudskippers "only attack you one at a time" and swap in and out [Wiki] |
| 9 | Everything, against a player-like brain | Duelist mini-boss | Enforcer at the top of the Depths Trial ladder [Wiki] |

The **Depths Trial** in Deepwoken uses a difficulty score of `Power × 3 + drowns` to pick the opponent: nothing at score 1 to 14, then Mudskipper Knight, Hollow Angel, Megalodaunt, Enforcer, and two waves of top monsters at 80+ [Wiki]. It is a curriculum that also gets harder each time you fail. The **Trial of One** opens with a parry check ("Under the threat of death are you able to defend yourself?") before any monster [Wiki]. Putting a pure verb test first is a good pattern for any dungeon.

**Timing rules for mobs** [Ours, from vault values]:
- Moves meant to be parried **on reaction** need startup ≥ 0.40 s at 100 ms and **≥ 0.46 s at 150 ms** ([[Ping and Parry Fairness]]). Stage 1 to 3 mobs should only use these.
- Mob M1s can be faster (hit frame ≥ 11 f, 0.18 s), but then they are parried **on rhythm**. Give them a fixed, learnable rhythm in early stages, and vary it only from stage 6 on.
- Parry windows on mobs are the player windows: **0.20 s base + 0.05 to 0.10 s ping grace**, opened at server receive time ([[Choosing Parry and Feint Values for Roblox]]). Never widen them for PvE. A wider PvE window trains a timing that fails against humans.

## 3. What transfers, and what teaches bad habits

| Mob or raid behaviour | Habit it builds | PvP result | Fix [Ours] |
|---|---|---|---|
| Never punishes whiffs or failed parries | Spam M1, fish for parries | Gets whiff-punished every exchange ([[Spacing Footsies and Whiff Punishing]]) | Mobs from stage 3 on punish a whiffed parry or a missed heavy with a fast follow-up |
| Hyperarmour on every attack | Trade hits; ignore interrupts | Trades into humans who parry | Armour only on wind-ups that must not be stopped; fodder flinches ([[Armor Types and Hyperarmor]]) |
| Fixed rhythm forever | Parry by metronome | A human delays once and wins | Duelist mobs add a delayed variant with its own tell ([[Boss Combat Design]] 2.4) |
| AoE packs best cleared from range | Kite, stay out of melee | No neutral or close-range game | Packs include a gap-closer and a ranged punisher; melee yield higher than AoE yield |
| Dash spam and sky-camping make mobs miss (Blox Fruits raid tips [Wiki]) | Constant evasion | Dash spam gets read and punished | Mobs track to the dash end and punish air time; anti-air moves |
| Out-healing mob damage (awakened Buddha [Wiki]) | Face-tank | Dies to burst | Mob damage arrives in bursts that heals can't outpace; anti-heal on elites ([[Healing and Lifesteal in PvP]]) |
| Immunity to low-level mobs (Blox Fruits elemental and Blade immunity [Wiki]) | Ignore attacks entirely | Never learns defence | No immunity. Make low mobs die fast instead |
| Infinite stun on NPCs (Angel V4 King's Rule stuns raid NPCs indefinitely [Wiki]) | Win by one button | Nothing | Crowd-control diminishing returns apply to NPCs too ([[Crowd Control Diminishing Returns]]) |
| Mobs that queue politely (one at a time, always) | Fight packs one by one | Dies to a real 2v1 | Turn-taking with a 2-attacker cap, not 1, from stage 8 ([[Team Fights and Outnumbered Combat]]) |
| Fastest grind is non-combat (Type Soul Division 12: click hollows in a minigame until Semi-Grade 2 [Wiki]) | None | Players reach PvP untrained | The best XP per minute should come from fights at your tier, not chores |

Type Soul also shows the good version. Division 11's quest is to **spar with other players** (you must deal and take damage) [Wiki]. Some PvE quest boards can ask for practice PvP directly.

## 4. PvE-only builds and stats

Two failures sit on either side:
1. **PvE power leaks into PvP.** GPO's Sea Serpent drops Slayer's Armor (+75 HP, +1% damage reduction rising to 10% with level) and the Sea Serpent only spawns when you have bounty [Wiki]. A PvE farm becomes a PvP stat source. Count every PvE-earned stat into the power ratio E and keep the open-world gap at **E ≤ 1.5** ([[Progression vs Skill in PvP]]).
2. **PvE builds that fail in PvP.** If raids reward AoE clear and tankiness, players build for that and then lose every duel. They feel cheated by the game, not outplayed.

What works [Wiki + Ours]:
- **A separate PvE stat channel.** Deepwoken gives "Damage vs Monsters" only on the Megalodaunt Coat and Pathfinder Elite, plus the Diver's Ring (+5% vs Depths monsters) and the Drowned enchant (Damage vs Monsters, Monster Armor) [Wiki]. Its Echo meta-progression buffs mob damage and armour, not player damage ([[Deepwoken Builds and Progression]]). We copy this: a `vsMob` multiplier that the PvP pipeline ignores.
- **Cap the PvE channel.** Put `vsMob` damage on soft caps ([[Stat Soft Caps and Diminishing Returns]]) so it shortens mob fights a little and never replaces skill against mobs either.
- **Builds stay valid in both.** Raids should reward the same tools PvP rewards: single-target burst on the boss, parries that earn openings ([[Boss Combat Design]] 3), posture breaks.
- **Telemetry:** log each player's parry rate, whiff rate and dodge-per-minute in PvE and in PvP. A large gap between them means a tier teaches a different game. ([[Build Meta Management and Telemetry]])

## 5. Open-world PvE with PvP risk

Deepwoken's danger is the main reason its PvE matters: every mob fight in the open world can turn into a fight with a player.

| Rule | Deepwoken value | Source |
|---|---|---|
| Combat tag from mobs | PvE tag 30 s or until the mobs that hit you die; leaving below 60% HP while PvE-tagged kills you | [[Combat Tagging and Combat Logging]] |
| Depths yield | Monsters killed in the Depths give more XP; Corrupted ones (2.5× HP, 1.5× damage, faster) drop better chests | [Wiki] |
| Depths stakes | Death in the Depths sends you to Fragments of Self (revive or wipe) | [Wiki] |
| Void escape | Jump into the void above 50% HP to reach Layer 2; 75% if PvP-tagged at Power 20 (from Power 16); −5% per player tag, minimum 40% | [Wiki] |
| Sanity timer | About 40 minutes in Layer 1 before maximum insanity; at max insanity you die instantly when downed or below 10% HP | [Wiki] |
| Mobs as PvP terrain | The Mute regalia (Animal King) adds stealth against monsters, so mobs aggro onto players chasing you | [Wiki] |

Lessons:
- **Higher yield means higher stakes.** The Depths gives more XP to players who need it, in the place where failure costs the most. Copy the shape with milder stakes than a wipe.
- **The PvP-tag escape penalty is right.** Escaping a fight with a player costs more HP than escaping mobs. Our version: Sanctuary entry is blocked while tagged, PvE or PvP.
- **Third-partying is the main griefing pattern.** A player at 40% HP after a mob is free damage. Our heat rule [Ours]: killing a player who was **PvE-tagged and below 50% HP** when you opened the fight adds +1 heat, unless they hit you first. It stacks with the low-level and 3-on-1 rules in [[Bounties Flags and Safe Zones]].
- **Mobs should stay neutral in PvP.** Mobs target whoever aggroed them, never "the weaker player". Mob pulls used as a weapon are fine (Deepwoken allows it) if the puller has to take the aggro first.

## 6. Pacing the loop [Rule of thumb + Ours]

- **Time to first PvP.** New players have PvP forced off for 3 hours or level 10 ([[First Match and New-Player Protection]]). PvE has to teach stages 1 to 5 inside that time.
- **PvE share.** For a PvP-focused game, aim for PvE to feed PvP, not replace it: a 20 to 30 minute PvE loop (farm, dungeon, sell) that ends near a Contested area or a scheduled event.
- **Reward pacing.** Gear breadth (more options), not gear height (bigger numbers), after the midgame. Deepwoken's power gap comes mostly from talents, mantras and gear breadth, not stat size ([[Progression vs Skill in PvP]]).
- **Catch-up dungeons.** The Trial of One lets skilled players jump a new character through the early game ("designed to boost experienced players"), once per life, at Power 1 [Wiki]. Skill-gated catch-up respects players who already know the verbs.

## Common mistakes

- **Mobs on separate combat code.** Different parry windows, no posture, NPC-only stun rules. PvE then trains a different game.
- **A wider parry window "for PvE".** It builds timing that fails against humans.
- **Mobs that never punish.** The whole PvE game teaches spam.
- **Raids won by AoE, kiting and out-healing.** Raid habits become PvP losses.
- **PvE drops with PvP stats** (GPO Slayer's Armor), or PvE farming gated by bounty that then feeds PvP power.
- **Fastest XP from non-combat chores.** Players arrive in PvP without fundamentals.
- **Best PvE yield in safe zones.** Nobody ever meets anyone. Or the reverse: open-world PvE with no cost for third-party ganks.
- **Immunity or infinite crowd control against NPCs.** It removes the fight.

## Checklist

- [ ] Mobs use `tryStartMove`, player parry windows (0.20 s + grace), posture and crowd-control diminishing returns.
- [ ] A written verb curriculum: one new verb per tier; stages 1 to 3 use only reactable tells (≥ 0.46 s at 150 ms).
- [ ] From stage 3, mobs punish whiffed parries and missed heavies.
- [ ] Each raid's best strategy checked against PvP habits (no kite-only, AoE-only or out-heal-only answers).
- [ ] PvE stats in a `vsMob` channel the PvP pipeline ignores; any PvE-earned PvP stat counted in E ≤ 1.5.
- [ ] Highest PvE yield in Contested or risky places; third-party heat rule live.
- [ ] Telemetry compares parry, whiff and dodge rates between PvE and PvP per player.
- [ ] Fastest XP per minute comes from fights at your own tier.

## Sources

- Deepwoken Fandom wiki via the MediaWiki API (`action=parse&prop=wikitext`), read 2026-11-05: The Depths, First Layer, Second Layer, Cathedral of the Interstice (Depths Trial), Trial of One, Monsters, Enemies, Mudskipper, Megalodaunt, Thresher, Hollow Angel.
- Blox Fruits wiki: Raids, Enemies, Pirate Raid, Factory.
- Grand Piece Online wiki: Sea Serpent (Sea Beast), Impel Down Raid, Colosseum Raid, Bosses.
- Type Soul wiki: Raids, Division Quest Board, Hollow.
- Vault: [[Progression vs Skill in PvP]], [[Bounties Flags and Safe Zones]], [[Combat Tagging and Combat Logging]], [[Deepwoken Builds and Progression]], [[One Combat Path for Players and NPCs]], [[Boss Combat Design]], [[PvP Practice Bots]].
