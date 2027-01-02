---
tags: [moc, breakdown, reference-games, index]
source_confidence: medium-low
updated: 2026-11-05
---
# Game Breakdowns MOC

> [!tldr]
> - Breakdowns of the Roblox combat games your project references, plus a comparison table, the shared traits, and a method for doing your own breakdowns.
> - Most details are observed in footage or community-sourced; check each label. Re-verify after major game updates.

## Synthesis

- [[What Top Combat Games Share]]: ten traits the best ones have in common.
- [[Reference Game Comparison]]: side-by-side tables and a take/leave list.
- [[How to Break Down a Combat Game]]: footage method and template.
- [[Frame-Stepping Method for Combat Footage]]: repeatable yt-dlp + ffmpeg frame-count recipe, spark detector, and pitfalls (VFR, 30/24 fps uploads, slow-mo b-roll, input lag).

## Read-and-punish combat

- [[Deepwoken Combat Breakdown]]: feints, parries, posture, commitment. Deep dives: [[Deepwoken Mechanics Reference]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Deepwoken Dodge Roll and Tempo]] · [[Deepwoken Mantra Casting Animation]] · [[Deepwoken Mantra VFX Language]] · [[Deepwoken Combat Audio and UI Cues]].
- [[Deepwoken Bosses Breakdown]]: Duke Erisia, Primadon, Ferryman, Chaser and the Enforcer from the wiki: HP scaling, phases, signature mechanics, answer tags and parryable share, boss talents, cross-boss take/leave list.
- [[Deepwoken Builds and Progression]]: Power 1–20 and the 330-point budget, 75/100 attribute caps, weapon and mantra scaling formulas, talents, oaths, traits, Shrine of Ego and Order respecs, two lives and wipes, Echoes (PvE-only account power), Chime banding; take/leave list. Systems side: [[Progression vs Skill in PvP]].
- [[Type Soul Combat Breakdown]]: flashstep speed, ranked 1v1, black-core VFX.
- [[Races in Deepwoken Type Soul Blox Fruits and GPO]]: Deepwoken aspects (bonuses, innate talents, roll rates, Vow of Iron traits), Type Soul clans (1/3/96% tiers, size clans), Blox Fruits races V1–V4, GPO races and race styles, Shindo Life bloodlines (guides); take/leave. Systems side: [[Races and Passive Traits in PvP]].

## Battlegrounds brawlers

- [[The Strongest Battlegrounds Combat Breakdown]]: variant M1 enders, evasive, dash tech.
- [[Jujutsu Shenanigans Combat Breakdown]]: timing hits, awakening, world destruction.
- [[TSB Awakenings and JJS Domains Shot Breakdown]]: frame-stepped shots and timings of TSB awakenings/ults and JJS domain intros.

## Move studies

Single moves studied end to end (sources, frame data, counterplay, animation, VFX, SFX, camera, UI) and turned into a MoveDef, Styl plan, Forge plan, SFX list and QA card. Fill-in version: [[Move Study Template]].

- [[Move Study - Flowing Water]]: TSB Hero Hunter's lunge into a locked 10-strike flurry; hit-confirmed branch as two records, flurry as one scaling step, pushback-on-block trap; wiki is from 2024 and no frame data exists.
- [[Move Study - Fire Blade]]: Deepwoken Flamecharm weapon-coat slam; 0.7 s windup (0.65 s in the last dated patch), burn, level-5 orange guard break, feint bait; patch timeline 2023–2026; status and Ether need schema 2.

## Cross-game topics

- [[Grabs in TSB JJS and Deepwoken]]: TSB Skill Builder grab model, JJS status grabs, Deepwoken carry/grip, take/leave list.
- [[Movement in Deepwoken TSB and JJS]]: Deepwoken momentum, roll, air dash, slide-jump, 2 wall-jumps, climb, air counter and movement talents; JJS auto-parkour, dash distances and cooldowns, HP-scaled wall hops, anti-run; TSB dash tech (hook, counter, loop, twisted, wall combo); take/leave list.
- [[Air Combos in TSB JJS and Deepwoken]]: TSB uppercut/downslam enders and dash tech, JJS Skill Builder air combos, Deepwoken uppercut verb with anti-air i-frames, take/leave list.
- [[Mobile Controls in TSB JJS Deepwoken and Blox Fruits]]: Deepwoken console map and deadzones (wiki), TSB/JJS/Blox Fruits touch and pad claims (guide-sourced, conflicting), take/leave list.
- [[Kit Structures in TSB JJS and Deepwoken]]: TSB 4 skills + passive + awakening (Garou, Saitama), JJS 4 skills + Special + variants + property tags (Vessel), Deepwoken typed mantra slots, levels, modifiers, sparks and scaling formula; take/leave list.
- [[Stances in For Honor Nioh Ghost and Deepwoken]]: For Honor guard (parry 300-100 ms, feint 400 ms) and hero stance types, Nioh high/mid/low trade-offs and Ki dodge costs, Ghost stance-vs-enemy-type with heavies-only changes, Deepwoken 1H/2H (+10% posture) and fist styles (8 s), Absolver deck graph, Type Soul shikai/bankai, Sekiro and Elden Ring arts; take/leave list. Systems side: [[Stance Systems Design]] · [[Weapon Arts and Criticals]].
- [[Counters in TSB JJS and Deepwoken]]: TSB Prey's Peril, Split Second Counter, Death Counter, Death Blow and bypass lists; JJS counter x attack-type table, windows 0.35-1.1 s, free-on-success; Deepwoken Punishment, Prediction, Unbidden, Equalizer, Illusory Counter, Payback; take/leave list.
- [[Elements in Deepwoken Genshin and DOS2]]: Deepwoken attunement identities, statuses and talent-gated hybrids (Flashboil steam, Twisted Puppets, Conductor rod), Genshin aura/trigger/gauge/ICD/priority model, DOS2 surfaces, armour-gated statuses and CC immunities, Magicka opposites; side-by-side table, take/leave list, gaps. Design side: [[Elemental Mechanics Design]] · [[Elemental Reactions as Data]].
- [[Enchants in Deepwoken Elden Ring and Destiny]]: Deepwoken blessings and curses (weapon hit counters, equipment chance-when-hit, PvE/PvP splits, soulbinding), Elden Ring affinities as sidegrades and buildup, Destiny random perks, one-exotic rule and power off in Crucible, PoE affix model, Blox Fruits flat enchants and Reaper stacking; take/leave list, gaps. Systems side: [[Weapon Enchants and Modifiers]] · [[On-hit Procs Deterministic vs Random]].
- [[Armor in Souls For Honor SF6 and Roblox Games]]: Souls poise vs hyperarmor, For Honor uninterruptible stance and Revenge (2024 gank fix), SF6 Drive Impact 2-hit armor and its answers, Smash super/damage armor and 9% clanks, Deepwoken hyperarmor vs true hyperarmor, TSB/JJS armor as kit identity and typed armor; take/leave list. Systems side: [[Armor Types and Hyperarmor]] · [[Clashes Trades and Attack Priority]] · [[Invincibility Types]].
- [[Meters in TSB JJS and Deepwoken]]: TSB awakening bar (guide numbers, timer while active), JJS dealt-only awakening (~286) plus taken-fed evasive bar, Deepwoken Ether and Tempo with no ultimate; take/leave list. Systems side: [[Meter Systems Across Games]] · [[Designing a Combat Meter]] · [[Ultimate and Awakening Meters]].
- [[Combat HUDs Compared]]: Deepwoken, TSB, JJS, Type Soul vs SF6, Tekken 8, GGST, Sekiro posture and Elden Ring hidden stance; take/leave list.
- [[Map Destruction in TSB and JJS]]: TSB dressing (sinking rock rings, wall dust) vs JJS cube-chunk voxel destruction that briefly reshapes the map, what the VoxBreaker and Shatterbox clones reveal, copy/skip list, open questions.
- [[PvE in Deepwoken GPO Blox Fruits and Type Soul]]: Deepwoken mobs as a fundamentals check (mob table, Depths yield and stakes, Layer 2 access, Depths Trial and Trial of One ladders, PvE stat channel), GPO kit bosses, Impel Down/Colosseum/Whole Cake and the Sea Serpent leak, Blox Fruits quest mobs, raids and events, Type Soul quest boards, Hollow evolution and PvP raids; take/leave list, gaps. Systems side: [[PvE Loop That Trains PvP]] · [[Mob Archetypes for Combat Games]] · [[Dungeons Raids and Encounter Pacing]].
- [[Maps in TSB JJS Deepwoken and For Honor]]: TSB props as wall-combo walls, JJS destructible city with towers, train hazard and void-edge duel maps, Deepwoken Chime arena pools and death circle, For Honor hazard-free dedicated arenas vs ledge camping on hazard maps, Mordhau small arenas, Tekken/Strive/Soulcalibur/Smash stage rules; take/leave list, gaps. Design side: [[PvP Arena Design for Melee]] · [[Walls Ledges and Hazards in Combat]].
- [[Ranked in Roblox Combat Games]]: Deepwoken Chime of Conflict (Power-banded, position tiers), Type Soul ranked (power rewards, instant pops), TSB ranked (Elo tiers, duo = higher rank, strict queue, 3v3 Elo); take/leave list, gaps. Systems side: [[Rating Systems for PvP]] · [[Cross-Server Matchmaking on Roblox]].
- [[Competitive Support in Roblox Combat Games]]: Deepwoken Chime (Gladiator challenge, Chime-only conditions, server-enforced bounds, public ranked match log, removed skulls), TSB Private Server+ toggles and ranked rules, JJS free private servers, Custom Servers, Roulette/Creator Clash presets and DPS cap; patch-note styles compared; take/leave, gaps. Systems side: [[Custom Servers and Tournament Mode]] · [[Writing Combat Patch Notes]].
- [[Monetisation in Roblox Combat Games]]: TSB/JJS cosmetic + convenience + private-server passes (Early Access the only combat pass), Deepwoken slots, stat-bearing aspect rerolls and paid death escape, Blox Fruits perm fruits, drop passes and random rerolls/scrolls, GPO emotes, Rivals bundles; how the community judges each offer; paid-random-item notes; take/leave list, gaps.
- [[Avatars in Roblox Combat Games]]: rig settings from the public games API (TSB, JJS, Type Soul, Arsenal R6; Deepwoken, Rivals, Blox Fruits R15), TSB kill-gated accessories/capes/auras, Deepwoken game-built characters keeping Roblox hair, Arsenal's R6 morph for hitboxes, tiny/invisible bundle history, Avatar Settings reactions; take/leave list, gaps.
- [[Accessibility in Fighting and Action Games]]: GAG and XAG requirements for combat in one table; SF6 sound accessibility for blind players and Modern/Dynamic controls, MK1 audio description and cue presets, TLOU2 presets and combat cues, Forza CVD presets and Blind Driving Assists, Fortnite sound ring, Killer Instinct panning; take/leave list. Design side: [[Accessibility Settings Menu for Combat Games]].

## Burst-combo RPG PvP

- [[Blox Fruits PvP Breakdown]]: big numbers, burst combos, bounty stakes.
- [[Grand Piece Online Combat Breakdown]]: hit counter, the daze debate.
- [[Guilds and Crews in Roblox Combat Games]]: Deepwoken guilds, bases (room costs), banners and War Mode; GPO crews and island captures; Blox Fruits crews; EVE and Rust lessons; take/leave list, gaps. Systems side: [[Guild System Architecture]] · [[Territory Wars and Sieges]] · [[Bounties Flags and Safe Zones]].

## Sibling maps

- [[Game Feel MOC]] · [[Styl Animator MOC]] · [[VFX Forge MOC]]
- Related concepts: [[Combat Animation Timing]] · [[Anime Impact VFX Anatomy]] · [[Hitbox Design]]

## Sources

Each note lists its own sources (footage and guide videos watched November 2026, community guides, Roblox public stats via the read-only LihFolk Vault V2 teardowns).
