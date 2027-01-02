---
tags: [breakdown, ui, hud, deepwoken, tsb, jjs, type-soul, fighting-games, sekiro, elden-ring, comparison]
source_confidence: medium-low (Roblox games from wikis, guides and earlier footage breakdowns; fighting-game details from community wikis via search summaries, some pages blocked; items marked "memory" are unverified recollection)
updated: 2026-11-05
---
# Combat HUDs Compared

> [!tldr]
> - **Roblox PvP games run light HUDs.** Deepwoken uses segmented vertical bars bottom-left, a defensive cooldown row and almost no numbers. TSB and JJS use a small centred bottom bar with four ability slots plus a meter. Type Soul has a medium-weight long hotbar. The loud ones (Blox Fruits, GPO) are grind-RPGs, not read-and-punish fighters.
> - **Fighting games show both players' full state at the top**: health with a recoverable segment (Tekken 8 grey, SF4 grey, SFxT yellow, Darkstalkers white), meters underneath (Tekken 8 Heat, SF6 Drive, GGST R.I.S.C. and Tension), a combo counter and callout text.
> - **Sekiro made guard pressure a visible second bar** that flashes orange near a break and red when low health is slowing its recovery. **Elden Ring hides stance completely**. Both work. Visible posture suits PvP, where both players need to read it.
> - **Take for your game**: Deepwoken's per-verb cooldown icons and segmented bars, Sekiro's centre-growing posture bar with warning states, fighting-game two-tone health and a duel layout, TSB's meter that becomes a timer. **Leave**: big damage numbers by default, enemy bars through walls, hidden posture in PvP.

## 1. Roblox reference games

| Game | Own vitals | Enemy info | Cooldowns | Numbers / counters | Distinctive | Confidence |
|---|---|---|---|---|---|---|
| **Deepwoken** | Vertical bars bottom-left (health with 5×20% segments and death-stakes skins, ether, tempo with a Vent notch at 40, survival bars); posture bar that glows red in shaky block; armour durability | Read from body language: shaky arms, red hyperarmor highlight, yellow daze stars; no big enemy bars in open world (observed) | Defensive icons (roll, parry, block, feint, resonance), critical cooldown on the weapon slot, named text list of other cooldowns | Almost none | "In danger" combat tag top-centre; audio carries parry and telegraph reads | Wiki + footage, M ([[Deepwoken Combat Audio and UI Cues]]) |
| **TSB** | Small health bar bottom | Little beyond the characters | Ability slots at the bottom | Small | Awakening meter fills from damage dealt, kept on death, and has drained as a timer while active since Sept 2023 | Footage + guide, M-L ([[The Strongest Battlegrounds Combat Breakdown]]) |
| **JJS** | Small centred bottom bar | Little | 4-slot ability row with labels | Small | Awakening meter; Black Flash timing hit has its own flash and sound | Footage + guides, M-L ([[Jujutsu Shenanigans Combat Breakdown]]) |
| **Type Soul** | Health, posture and reiatsu are core stats (accessories and clans modify them) | Not verified | Long hotbar | Few | Soul Style meter; dark-core VFX keep the screen readable | Wiki + guides, L for layout ([[Type Soul Combat Breakdown]]) |
| **Blox Fruits** | Heavy HUD | Bars plus bounty-at-risk text | Skill bar | Large stacked numbers and combo total | Stakes UI ("In Combat", bounty at risk) | Footage + wiki, M ([[Blox Fruits PvP Breakdown]]) |
| **GPO** | Heavy HUD | Bars | Move list | "N HIT" counter + numbers | Hit counter that teaches combos but counts through gaps | Footage + wiki, M ([[Grand Piece Online Combat Breakdown]]) |

## 2. Fighting games

| Game | Health | Meters | Other | Source |
|---|---|---|---|---|
| **Street Fighter 6** | Vitality gauges at the top; a Fandom page says the health meter turns yellow at low health (game version unclear) | Drive Gauge under health (6 segments, greys out in Burnout: memory); Super Art gauge at the bottom (memory) | Combo counter; "Punish Counter" callout text (memory) | SuperCombo SF6 HUD page (blocked; search summary), Fandom |
| **Tekken 8** | 180 HP each; **recoverable segment** left by some blocked specials and air combos, healed by landing a Heat Engager or Heat Dash | **Heat gauge** (blue) under health; about 10 s, once per round | Rage when low (memory) | esports.gg, Sportskeeda, Dexerto guides |
| **Guilty Gear Strive** | Life gauge at the top | **R.I.S.C.** thin bar under Burst: fills when you block, drains when unhit, and boosts damage you take when high; Tension gauge at the bottom | Counter-hit callouts (memory) | Dustloop (blocked), Gfinity, Upcomer summaries |
| **SF4 / SFxT / Darkstalkers 3 / DNF Duel** | Two-tone health: SF4 grey recoverable (lost if hit while recovering); SFxT transparent yellow; Darkstalkers white recoverable vs red permanent; DNF Duel white from blocked and normal hits | — | — | SuperCombo, Dustloop (search summaries) |

**What fighting games teach**: everything at the top, symmetric, so both players read the same state. Meters sit directly under health so one glance covers both. A two-tone bar is a mechanic, not decoration.

## 3. Action games

| Game | Guard / stance display | Health | Notes | Source |
|---|---|---|---|---|
| **Sekiro** | **Posture bar** for player and enemies; flashes **orange** near breaking and **red** when vitality damage is limiting regen; regen depends on vitality (100% above 75% HP down to 1% below 25%); perilous attacks flash a **red kanji** and can't be blocked | Player bottom-left (memory); enemy bars shown with the enemy, posture at the top during bosses (guides) | Bar grows from the centre outward (memory). Deathblow markers above boss health (memory) | Fextralife Posture, gamewith, Ludo guide |
| **Elden Ring** | **No stance bar.** Stance is a hidden meter (about 15–65 for normal enemies, 80–120 for bosses per guides) that drains when not hit | HP/FP/stamina top-left; boss bar at the bottom with a running damage number (memory) | Players read stagger from animation. Works in PvE, where only one side needs the info | Fextralife and wiki.gg Stance (search summaries) |

## 4. Patterns across all of them

1. **Two bars per fighter when guarding matters**: health plus a guard meter (Sekiro posture, Deepwoken posture, GGST R.I.S.C., SF6 Drive). Hidden guard meters (Elden Ring) only work when one side is AI.
2. **Warning states beat raw fill**: Sekiro's orange and red flashes, Deepwoken's shaky-block glow and SF6's low-health colour all say "act now", not just "low".
3. **Recoverable damage is always a distinct tone** and is tied to a clear rule (block, tag, Heat).
4. **Meters that become timers** (TSB awakening, Tekken Heat) answer "how long is my power-up left?" without extra UI.
5. **Numbers scale with genre loudness**, not with skill: fighting games show combo counts and damage in training, Souls games show boss damage subtly, and battlegrounds games stay small.
6. **The roblox games lean on body language and sound** because overhead UI for 25 players would be clutter and costs frame time (see [[Health and Posture Bars - Implementation]] section 5).

## 5. Take / leave for your project

| Take | From | Our note |
|---|---|---|
| Per-verb defensive cooldown icons | Deepwoken | [[Cooldown and Status Display]] |
| Segmented bars (5×20%) with a delayed damage chunk | Deepwoken + action games | [[Health and Posture Bars - Implementation]] |
| Posture grows from the centre, orange near break, red shaky pulse | Sekiro + Deepwoken | [[Health and Posture Bars - Implementation]] |
| Threshold notch on the tempo meter; meter becomes a timer | Deepwoken, TSB | [[Cooldown and Status Display]] |
| Duel layout: target bars at the top, symmetric | Fighting games | [[Combat HUD Design]] |
| Callout text only for state changes (PARRIED, GUARD BREAK, COUNTER) | Fighting games | [[Damage Numbers and Hit Indicators]] |
| Combo counter that resets on a gap | Fighting games (and fixing GPO's flaw) | [[Damage Numbers and Hit Indicators]] |
| Telegraph glyph at startup | Deepwoken, Sekiro kanji | [[Deepwoken Combat Audio and UI Cues]] |

| Leave | Why |
|---|---|
| Big damage numbers on by default | Clutter, hides tells (Blox Fruits, GPO) |
| Hidden posture | PvP needs both players to read guard state |
| Enemy overhead bars through walls | Information leak |
| Recoverable-looking chunks without a recovery mechanic | Reads as a broken promise |
| Long hotbars on touch | Thumb space ([[Mobile Combat Button Layout]]) |

## Common mistakes (when borrowing)
- Copying the fighting-game top bars into a 25-player open world: you can only show one target there.
- Copying Elden Ring's hidden stance into PvP, so guard breaks feel random ([[Deepwoken Combat Breakdown]] lists this as a mistake).
- Copying Deepwoken's minimalism without its audio and body-language cues, which leaves players blind.
- Treating a reference screenshot as current. HUDs change with updates, so re-check after big patches.

## Checklist
- [ ] Every borrowed element has a source game and a reason in the take list.
- [ ] Guard meter visible to both players in PvP.
- [ ] Warning states for near-break and low health.
- [ ] Duel layout tested separately from the open-world layout.
- [ ] Re-verify the "memory" rows when footage tools are available.

## Sources
- Deepwoken Wiki: [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (GUI), via [[Deepwoken Combat Audio and UI Cues]]
- [RBLXGUIDE: TSB Awakening guide](https://rblxguide.com/games/the-strongest-battlegrounds/updates/awakening-guide) (meter values, timer change, Sept 2023)
- Type Soul stats: [Pro Game Guides: Type Soul clans](https://progameguides.com/roblox/type-soul-clans-explained/), [DroidGamers: Type Soul accessories](https://www.droidgamers.com/guides/type-soul-accessories/)
- Fighting games (search summaries; several wiki pages blocked by bot protection on 2026-11-05): [SuperCombo SF6 HUD](https://srk.shib.live/w/Street_Fighter_6/HUD), [Street Fighter Wiki: Health Meter](https://streetfighter.fandom.com/wiki/Health_Meter), [SF4 White Damage](https://srk.shib.live/w/Street_Fighter_IV/Game_Systems/White_Damage), [SFxT HUD](https://srk.shib.live/w/Street_Fighter_X_Tekken/HUD), [Darkstalkers 3 HUD](https://srk.shib.live/w/Darkstalkers_3/HUD), [Dustloop DNF Duel HUD](https://www.dustloop.com/w/DNFD/HUD), [esports.gg: Health in Tekken 8](https://esports.gg/guides/tekken-8/health-in-tekken-8-explained), [Sportskeeda: Tekken 8 mechanics](https://sportskeeda.com/esports/tekken-8-gameplay-mechanics-new-heat-system-rage-arts-recoverable-gauge-explained), [Dexerto: Tekken 8 Heat](https://www.dexerto.com/tekken/tekken-8-heat-system-explained-2231285/), [Dustloop GGST Gauges](https://dustloop.com/w/GGST/Gauges), [Gfinity: GGST R.I.S.C.](https://www.gfinityesports.com/guilty-gear-strive/guilty-gear-strive-what-is-the-risc-gauge/), [Upcomer: GGST starter guide](https://upcomer.com/guilty-gear-strive-starter-guide/)
- Sekiro: [Fextralife Posture](https://sekiroshadowsdietwice.wiki.fextralife.com/Posture), [gamewith Sekiro guide](https://gamewith.net/sekiro/article/show/8483), [Ludo: Sekiro UI explained](https://www.ludo.guide/guide/sekiro-shadows-die-twice/getting-started/user-interface-ui-explained)
- Elden Ring: [Fextralife Stance](https://eldenring.wiki.fextralife.com/Stance), [wiki.gg Stance](https://eldenring.wiki.gg/wiki/Stance)
- Game UI Database / interfaceingame.com: the Sekiro page lists HUD screenshots (boss fight, in game) but the images didn't come through in text; not used for claims

Related: [[Reference Game Comparison]] · [[What Top Combat Games Share]] · [[Combat HUD Design]] · [[Game Breakdowns MOC]]
