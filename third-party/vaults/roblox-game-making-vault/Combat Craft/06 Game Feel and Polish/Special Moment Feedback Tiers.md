---
tags: [game-feel, feedback, counter-hit, parry, guard-break, ko, first-blood, combo, callouts, tiers, pvp, roblox]
source_confidence: medium-low (fighting-game behaviour from wikis, EventHubs, Infil and patch-note coverage; Sekiro from guides and player reports; JJS from community guides that disagree; the tier table and every number in it are rule of thumb, not playtested)
updated: 2026-11-05
---
# Special Moment Feedback Tiers

> [!tldr]
> - A **special moment** is a hit or state change that means more than its damage: a counter-hit, a perfect parry, a guard break, a KO, a clutch win. Each one gets a **preset** on top of the normal hit stack ([[Game Feel Principles for Combat]]). It never replaces that stack.
> - Sort moments into **five loudness tiers**: T0 hit stack only, T1 **Accent** (counter-hit, whiff punish, combo milestone), T2 **Callout** (perfect parry, guard break, punish counter, first blood), T3 **Spotlight** (knock, kill, round KO, clutch), T4 **Climax** (match-winning KO, a cinematic ult's film, a KO by any ult, clutch KO). The louder the tier, the rarer it must be: aim for T1 every few seconds, T2 a few times a fight, T3 once per fight, T4 once per match.
> - **Loudness is earned by difficulty or stakes**, never by frequency. SF6 tags counter-hits with text and a spark but saves the screen freeze for the 2-frame Perfect Parry. Smash saves its zoom-and-slowdown for slow, hard-to-land moves and likely game-ending hits.
> - **Who sees what is part of the preset.** Attacker and victim get the full preset. Onlookers get the world-space part (spark, 3D sound) and never get camera, hit-stop beyond the shared one, UI callouts or slow-mo. A preset never takes control from a third party.
> - **One moment at a time.** When two moments land in the same 0.3 s, the louder one plays and the other is dropped or merged. A global budget stops T3/T4 effects chaining in a brawl. Implementation: [[Combat Moment Event Bus]].

Revised 2026-11-05: reduced motion no longer halves extra hit-stop; hit-stop stays and only camera moves go (§5.7, [[Feel Preset Library]] conflict 8).

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

Revised 2026-11-05: T4 "ultimate finish" is now defined precisely (found by [[Ultimate Showcase]]). **Landed** = the server confirmed the ult's hit; **kill/KO** = the server applied lethal damage. A landed **cinematic** ult (taken-camera film) is T4 because the film already owns both cameras; a landed **non-cinematic** ult hit (beam tick, zone push) is T2 on the confirmed catch; an awakening or domain activation is T3; a **KO by any ult** is T4. Outside a film, a T4 KO takes only the victim's camera (and the killer's only when the match is over, [[KO and Finishing Blow Presentation]]). Values per row: [[Feel Preset Library]].

Labels: **[Wiki]** fan wiki or guide · **[Press]** news coverage · **[Docs]** Roblox docs · **[Rule of thumb]**.

## 1. What other games teach

| Game | Moment | What it does | Lesson for us |
|---|---|---|---|
| **Street Fighter 6** | Counter-hit | A "COUNTER" text on screen plus a distinct spark; extra hitstun **[Wiki/Press]** | Text plus spark is enough for a frequent reward |
| SF6 | Punish Counter (hit during recovery) | Its own text and spark; extra hitstun, drains the victim's Drive gauge; a throw on punish counter gives a hard knockdown **[Press, Steam guide]** | A second, louder accent for "you read their whiff" |
| SF6 | Perfect Parry (first 2 frames of Drive Parry) | **Screen freeze**, then a free punish. Since Season 3 the freeze only plays with the correct guard direction, and the punish combo is damage-scaled **[Patch-note coverage]** | The biggest defensive feedback goes to the hardest input. When it became too lethal, Capcom kept the freeze but cut the reward |
| SF6 | Drive Impact vs Drive Impact | A slow-motion exchange that reviewers called very satisfying **[Infil]** | Slow-mo for a rare, mutual "clash" moment |
| **Tekken 7/8** | Rage (low HP) | Red aura and a flashing bar around 20 to 25% HP, once per round, plus a damage boost and a Rage Art **[Wiki]** | Low HP can be a visible state both players see, if it is also a mechanic. See [[Low HP and Clutch Feedback]] |
| Tekken 7/8 | Round-ending hit | Slows the action when a round-winning hit is about to land; it can trigger when nothing connects **[Press]** | Tension feedback before the result. In laggy PvP, play it after the server confirms instead |
| **Smash Ultimate** | Special Zoom / Finish Zoom | Zoom to the impact, brief slowdown, blue (special) or red (finish) background, a fixed sound; nearly absent with more than two players **[Wiki]** | Shrink special-moment presentation in group fights |
| Smash Ultimate | Finish Zoom prediction | Predicts KOs from knockback and angle only, so it sometimes "promises" a KO that DI or a platform prevents **[Wiki]** | Never announce a KO the server has not applied |
| **Sekiro** | Deflect | A bright, high metallic clang and a big orange spark; a plain block is duller with less spark. Whether "perfect" sparks really mean tighter timing is disputed ([[Parry Systems Across Games - Numbers]]) **[Guides, player reports]** | Defensive success is told mainly by **sound and spark**, readable by both players |
| **JJS** | Black Flash | A timing-based bonus hit with its own flash and sound. Guides disagree on the input ([[Jujutsu Shenanigans Combat Breakdown]], [[Kit Structures in TSB JJS and Deepwoken]]) **[Wiki, unverified]** | Timing upgrades deserve their own signature look, distinct from crits |
| **Deepwoken** | Parry, posture break, knock | A large yellow parry spark and clash for both players; shaky-block warning; a knocked body then a grip/execute ([[Deepwoken Combat Audio and UI Cues]], [[Death and Execution Animations]]) | Our genre's baseline: restrained, sound-led, no big text |

## 2. The five tiers

| Tier | Name | Moments (default) | Frequency target | Feel goal |
|---|---|---|---|---|
| T0 | Hit stack | Normal hits, blocks | Constant | "That connected" |
| T1 | Accent | Counter-hit, whiff punish, combo milestone (5, 10, 15 true hits), parry (normal) | Every few seconds in a duel | "Nice read" without breaking rhythm |
| T2 | Callout | Perfect parry, guard break, punish counter, first blood (arena), Black-Flash-style timing hit | A few per fight | "That changed the fight" |
| T3 | Spotlight | Knock (Deepwoken-style down), kill/execute, round KO, clutch save, comeback swing | About once per fight | "Someone won this exchange" |
| T4 | Climax | Match-winning KO, **cinematic ult landed** (its film), **KO by any ult**, clutch KO (winner under 10% HP or outnumbered). A non-cinematic ult hit is T2; an awakening/domain activation is T3 | Once per match | "Remember this" |

Rules:
- **Promote, do not stack.** A counter-hit that also guard-breaks plays the T2 preset with a counter flavour, not T1 plus T2. A KO landed as a clutch is promoted from T3 to T4.
- **Tier by stakes and difficulty, not damage.** A 2-frame perfect parry beats a 40-damage heavy. A first blood in a 1v1 duel is meaningless; in an arena free-for-all it is a T2.
- **Contrast budget.** If playtesters see T2 every few seconds, either the moment is too easy (fix the system) or it is in the wrong tier (demote it).

## 3. Preset table (starting values)

All values are **[Rule of thumb]** starting points. "Shared hit-stop" is the normal [[Hit-Stop and Impact Frames]] pause on both bodies; "extra" is added on top of it for this moment only.

| Moment | Tier | Camera | Hit-stop | VFX | SFX | UI | Who sees it |
|---|---|---|---|---|---|---|---|
| Counter-hit | T1 | Small directional kick (attacker) | +20 to 30 ms | Bigger, coloured spark; victim flash tinted | Heavier impact layer + short bright sweetener | "COUNTER" small, attacker only, under 0.6 s | Attacker: all. Victim: spark, sound, flash. Onlookers: spark and 3D sound |
| Whiff punish | T1 | Small kick | +20 ms | Spark variant | Punish sweetener | "PUNISH" small, attacker | As counter-hit |
| Combo milestone | T1 | None | None | Counter number pops ([[Damage Numbers and Hit Indicators]]) | Rising tick (pitch up per milestone, capped) | Counter scale +5% | Attacker only |
| Parry (normal) | T1 | Kick for both | 60 to 90 ms total | Yellow spark ring at the weapons | Clash ring ([[Hit Sound Layering Recipes]]) | None, or "PARRIED" small | Both duelists; onlookers spark and sound |
| Perfect parry | T2 | Brief FOV pinch (−3°) both duelists | 120 to 180 ms total, then 0.15 to 0.25 s slow on the **parried** attacker's tracks | Gold spark burst, short flash on the parrier's weapon | Bright ring + sub thump; music ducks 4 dB for 300 ms | "PERFECT" both duelists | Duelists: all. Onlookers: spark and 3D sound |
| Guard break | T2 | Kick on the victim's screen, small trauma (0.25) | 120 ms | Posture bar shatter, crack VFX at the guard | Crack + glass-like tail | "GUARD BREAK" both | Duelists; onlookers spark and sound |
| Punish counter | T2 | Kick | +40 ms | Spark + brief world desaturate (attacker) | Heavy sweetener | "PUNISH COUNTER" attacker | Attacker full, victim spark/sound |
| First blood (arena) | T2 | None | None | None extra | Short stinger, 2D, killer and victim only; others get a quiet UI tick | Banner "FIRST BLOOD" for the killer; kill-feed line for others | Killer full; everyone else a feed line |
| Black-Flash-style timing hit | T2 | Short push-in | 150 ms | Signature colour inversion on the victim only (not full-screen) | Signature sound, the only one in the game | None (the look is the callout) | Duelists; onlookers see it in world space |
| Knock / kill / round KO | T3 | See [[KO and Finishing Blow Presentation]] | 150 to 250 ms | Victim flash, debris | Kill stinger, music drop | "K.O." / knock icon | Killer and victim; onlookers 3D sound only |
| Clutch save / comeback | T3 | None (never take camera mid-fight) | None extra | Subtle aura pulse on self | Low-HP filter lifts, rising swell | Small "CLUTCH" for self after the fight | Self only, plus spectators |
| Match KO / cinematic ult landed / KO by ult / clutch KO | T4 | Cinematic ult: the film's taken camera on attacker and victim. Any other T4 KO: victim taken death cam; killer additive only unless the match is over | 200 to 300 ms + slow-mo | Impact frames ([[Impact Frames and Screen Effects]]) | Silence beat then stinger | "K.O." large, results | Killer, victim, spectators; onlookers only world-space |

## 4. Who sees what

| Role | Gets | Never gets |
|---|---|---|
| **Attacker** (caused it) | Full preset, including reward UI | Information the victim's screen would not show (no hidden stats) |
| **Victim** | Readable result: sound, spark, flash, state text (PARRIED, GUARD BREAK), a camera kick that tells direction | Reward UI meant for the attacker (no "COUNTER" on the victim's screen; it reads as mockery and adds clutter) |
| **Onlooker in range** | World-space spark, 3D sound at about 0.7× ([[Combat Mix and Priority]]) | Camera moves, slow-mo, UI callouts, extra hit-stop on characters they are not fighting |
| **Onlooker out of range** | Nothing (server does not send it) | Anything; sending far events leaks fight locations and costs bandwidth |
| **Spectator** (dead, following someone) | The followed player's attacker or victim view, minus input | Anything their followed player could not see |
| **Team-mate** (team modes) | First blood, knock and kill as feed lines or a quiet tick | Full camera presets for a team-mate's kill |

The server decides the role and sends each player only the moments meant for them ([[Combat Moment Event Bus]]).

## 5. Loudness rules

1. **Escalate with new layers, not volume** ([[Combat Mix and Priority]]). A T2 adds a sub and a tail; a T4 adds silence before the sting.
2. **Silence is the loudest layer.** 100 to 300 ms of near-silence before a T4 sting makes it land harder than any extra decibel ([[Ultimate Move Staging]]).
3. **One owner per channel.** Only one preset owns camera FOV, grade, music duck and callout lane at a time. A new moment of a higher tier takes over; a lower one waits or drops.
4. **Global budget.** At most one T3+ camera or slow-mo effect per player every 3 to 4 s; T2 callouts at most one per 0.8 s, and new ones replace old ones in a single lane.
5. **Merge bursts.** Two moments inside 0.3 s become one, at the higher tier.
6. **Group fights shrink.** Following Smash, when three or more players are tagged into the same fight, cut extra hit-stop and slow-mo to zero and keep sounds and sparks.
7. **Comfort first.** Reduced motion removes camera moves and slow-mo; hit-stop stays at full length (it is timing, not camera motion); the flash toggle swaps flashes for colour-safe rings. The information (sound, spark, state text) stays.

## Common mistakes

- Giving counter-hits a T3 presentation. They happen many times a fight, so the screen never rests.
- Callout text on the victim's screen that rewards the attacker ("COUNTER!", "PERFECT!") instead of naming the state ("PARRIED").
- A slow-mo or zoom that promises a KO before the server applied it (the Smash Finish Zoom problem, worse with Roblox latency).
- Moments from other people's fights moving your camera or slowing your screen.
- Two presets fighting over FOV or colour grade, leaving the screen stuck tinted.
- Perfect-tier feedback so rewarding that players only ever go for it (SF6 had to scale the reward down in Season 3).
- No group-fight scaling: a five-player brawl becomes a strobe of callouts.
- A unique "signature" sound reused for several moments, so it stops meaning anything.

## Checklist

- [ ] Every moment type has a tier, a preset and a "who sees it" row.
- [ ] Moments fire only from server-confirmed results.
- [ ] Promotion rules: one preset per moment, the highest tier wins.
- [ ] One owner per channel (camera, grade, music duck, callout lane).
- [ ] Global T3+ budget and 0.3 s merge window.
- [ ] Group-fight scaling for three or more fighters.
- [ ] Reduced motion and flash toggle respected; state text and sound survive.
- [ ] Playtest: fresh players can name each moment by sound alone (blind test, [[Combat Mix and Priority]]).

## Related

[[Low HP and Clutch Feedback]] · [[KO and Finishing Blow Presentation]] · [[Combat Moment Event Bus]] · [[Adaptive Combat Music]] · [[Game Feel Principles for Combat]] · [[Hit-Stop and Impact Frames]] · [[Screen Effects]] · [[Slow Motion and Time Effects]] · [[Damage Numbers and Hit Indicators]] · [[Block Parry and Posture]] · [[Parry Systems Across Games - Numbers]] · [[Knockdown Get-up and Wake-up Options]] · [[Team Fights and Outnumbered Combat]] · [[Game Feel MOC]]

## Sources

- EventHubs, "A closer look at how Punish Counters in Street Fighter 6..." (2022, pre-release): https://www.eventhubs.com/news/2022/aug/20/street-fighter-6-punish-counter
- Steam discussion on SF6 punish counter vs counter-hit (community): https://steamcommunity.com/app/1364780/discussions/0/3837676281062812277
- EventHubs, Perfect Parry screen-freeze direction rule for Season 3 (2025): https://www.eventhubs.com/news/2025/may/11/perfect-parries-joystick-input-sf6
- Infil, SF6 review, battle system (Perfect Parry freeze, Drive Impact clash slow-mo, Burnout): https://words.infil.net/w04-sf6review-p2.html
- Tekken Rage (fan wiki mirror): https://breezewiki.discard.no/tekken/wiki/Rage
- EventHubs, Tekken 8 slow-down on potential round-winning hits (2024): https://www.eventhubs.com/news/2024/may/15/tekken-8-emotions-roller-coaster
- SmashWiki, Special Zoom and Finish Zoom: https://www.ssbwiki.com/Finish_Zoom
- Destructoid on Sakurai's first "Creating Games" lesson (stops and KO zoom create tension): https://www.destructoid.com/smash-boss-sakurais-big-surprise-is-a-new-youtube-channel/
- Sekiro deflect sound and spark (guides and player reports): https://www.ludo.guide/guide/sekiro-shadows-die-twice/core-mechanics/deflection, https://www.nexusmods.com/sekiro/mods/154?tab=posts
- Jiesang Song, "Improving the Combat 'Impact' of Action Games", Game Developer (2005): https://www.gamedeveloper.com/audio/improving-the-combat-impact-of-action-games
- LihFolk Vault V2: "Comfort Toggles - Flashes Damage Numbers and Hit-Stop", "Combat Sound Design and Feedback"
