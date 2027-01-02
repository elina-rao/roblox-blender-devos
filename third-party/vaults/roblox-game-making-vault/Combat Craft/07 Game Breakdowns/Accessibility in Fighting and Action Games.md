---
tags: [breakdown, accessibility, fighting-games, sf6, mortal-kombat, last-of-us, forza, fortnite, killer-instinct, guidelines, blind, deaf, motor]
source_confidence: medium (official guideline pages and the PlayStation Blog read 2026-11-05; game features from Can I Play That?, press coverage and Epic's help page; no hands-on play; launch-era descriptions may differ from current patches)
updated: 2026-11-05
---
# Accessibility in Fighting and Action Games

> [!tldr]
> - **Guidelines first:** Game Accessibility Guidelines (GAG) and the Xbox Accessibility Guidelines (XAG) agree on the core for combat: remappable controls, alternatives to holding and mashing, no information by colour or sound alone, readable and customisable captions, flash limits, and motion settings.
> - **Street Fighter 6** proved that a fighting game can be played **by sound alone**: distance, attack height, health and gauge cues, each with its own volume, built with blind players (ePARA). Its weak point was no menu narration, which kept blind players away from the cues. It also simplifies **inputs** (Modern, Dynamic) without changing the decisions.
> - **Mortal Kombat 1** added screen-reader menus, audio-described fatalities and cutscenes, preset groups of extra audio cues, and unusually descriptive captions.
> - **The Last of Us Part II** set the action-game benchmark: 60+ options, **Vision/Hearing/Motor presets**, audio and vibration cues for incoming melee, hold/toggle for nearly everything, repeated presses → hold, shake and blur sliders, high-contrast mode. **Forza Motorsport** did "blind driving" as a *set of features, not a mode*. **Fortnite** turned sound into a direction ring.
> - **For a Roblox PvP game:** copy SF6's "learn the danger by ear" sound families, TLOU2's presets and toggles, MK1's caption quality, Fortnite's radar with a fairness cap, and Forza's "features, not a mode". Don't copy offline-only assists into ranked.

Labels: **[Guideline]** official text · **[Reported]** review or press · **[Official]** developer or platform post · **[Ours]** what we take.

## 1. The guidelines in one table

| Area | GAG (level) | XAG | What it means for us |
|---|---|---|---|
| Remapping | "Allow controls to be remapped / reconfigured" (basic) | — | IAS rebinding ([[Combat Controls Accessibility and Device Fairness]]) |
| Holding and mashing | "Avoid / provide alternatives to requiring buttons to be held down"; "Avoid repeated inputs" (intermediate) | — | Toggle block, hold-to-repeat M1, mash → hold |
| Simple controls | "Ensure controls are as simple as possible, or provide a simpler alternative" (basic) | — | One-button routes for techs |
| Colour | "Ensure no essential information is conveyed by a fixed colour alone" (basic) | 103: colour never alone; presets or free colour | [[Colour-blind Safe Combat]] |
| Sound | "Ensure no essential information is conveyed by sounds alone" (basic); "Use distinct sound / music design for all objects and events" (advanced) | 103: every critical cue in ≥ 2 senses | [[Audio and Visual Cue Redundancy]] |
| Captions | Subtitles for important speech (basic); customisable presentation, captions for significant background sounds (intermediate) | 104: speaker names, direction arrows, ≤ 40 chars, ≤ 2 lines, 200% scale, plate opacity 0–100%, preview, on by default | Caption lane |
| Text | Readable default font size (basic); adjustable font size (advanced) | 101: 18 px PC / 26 px console at 1080p, scale to 200% | `PreferredTextSize` + scale slider |
| Flashing | "Avoid flickering images and repetitive patterns" (basic) | 118: ~3 flashes/s, ~20% of screen, red flashes, stripe patterns; remove rather than warn | FlashGate ([[Photosensitivity and Motion Settings]]) |
| Motion | FOV adjustable; avoid camera/controller mismatch (intermediate) | 117: disable shake, bob, blur; FOV and camera sensitivity options | Comfort sliders |
| Learning | Interactive tutorials (basic); practice without failure; control reminders (intermediate) | — | Tutorial replay, training room |
| Settings | "Ensure that all settings are saved/remembered" (basic); profiles (advanced) | — | Server-saved overrides |
| Speed | "Include an option to adjust the game speed" (basic) | — | Training room only in PvP |

## 2. Game by game

### Street Fighter 6 (Capcom, 2023)

| Feature | Detail | Label |
|---|---|---|
| Sound accessibility cues | Distance to the opponent (beeps), attack height (separate cues for high, mid, low, cross-up), vitality and Super Art gauge levels, Drive gauge status, SA use | [Reported, CIPT] |
| Per-cue volume | Accessibility sound effects have their own volume controls, plus sliders down to footsteps and clothing | [Reported, CIPT] |
| Development | Worked with ePARA; blind players tested and advised, leading to new sound effects | [Reported, CIPT/Automaton] |
| Result | A blind player reached top rank using sound (press report) | [Reported, Dot Esports headline] |
| Controls | Classic, Modern (fewer buttons, assisted specials), Dynamic (automatic, few buttons) | [Reported, CIPT] |
| Limits | Dynamic only in offline Fighting Ground; no menu narration at launch; no sound captions; subtitle size fixed | [Reported, CIPT] |

**Take [Ours]:** a fixed sound vocabulary for game state (distance tick for lock-on duels, high/low variants), per-cue volume, and simplified *input* schemes allowed in PvP when they don't change timings. **Leave:** fully automatic play in ranked; shipping cues without an accessible way to reach the menu that turns them on.

The SF6 Modern-control damage trade-off for assisted specials is widely discussed in the community but not confirmed in the sources read here **[Unverified]**.

### Mortal Kombat 1 (NetherRealm, 2023)

| Feature | Detail | Label |
|---|---|---|
| Screen reader | Menus narrated | [Reported, CIPT news] |
| Audio description | Fatalities, cutscenes and menus described with a natural narrator; music lowered under narration | [Reported, CIPT review] |
| Extra audio cues | Four presets toggling additional gameplay cues, volume per cue; cues near interactive objects | [Reported, Inverse / WB support summary] |
| Captions | Detailed captions for background sounds, not generic labels | [Reported, CIPT review] |
| Motor | Mostly carried over from earlier games; "easy fatality" tokens are bought | [Reported, CIPT review] |
| Consultants | Blind consultants Carlos Vasquez and Brandon Cole | [Reported, CIPT] |

**Take:** caption *quality* (specific, short, meaningful), presets for extra cues, music ducking under narration. Our ult cinematics could get a one-line audio-described caption ("Garou flips the target and slams them into the ground").

### The Last of Us Part II (Naughty Dog, 2020)

| Feature | Detail | Label |
|---|---|---|
| Scale | 60+ options; Vision, Hearing and Motor presets that set bundles, then fine-tune | [Official, PlayStation Blog] |
| Combat cues | Audio and vibration cues for incoming melee, being aimed at, and landing hits | [Official] |
| Awareness indicators | HUD shows when enemies are about to spot you; can stay on during combat | [Official] |
| Hold vs toggle | Aim, sprint, listen mode, craft, bow, breath hold | [Official] |
| Repeated presses | Mash prompts and melee combos can become holds | [Official] |
| Camera | Shake and motion blur sliders | [Official] |
| Visuals | HUD scale; High Contrast Display mutes the environment and colours allies, enemies, items | [Official]; colour split per CIPT screenshots [Reported] |
| Enhanced listen mode | Scans for enemies and items with audio cues; range and scan time adjustable | [Reported] |
| Other | Lock-on aim, slow motion, skip puzzle, text-to-speech | [Official] |

**Take:** presets, combat audio cues for incoming melee, mash → hold, shake and blur sliders. A **high-contrast mode** is attractive for low vision, but in PvP it would recolour opponents for one player; offer it as a *telegraph outline boost* with identical timings instead **[Ours]**.

### Forza (Playground and Turn 10)

| Feature | Detail | Label |
|---|---|---|
| Forza Horizon 4: CVD presets | Deuteranopia, Protanopia, Tritanopia and High Contrast UI presets | [Guideline, XAG 103] |
| Forza Horizon 4: caption preview | Subtitle settings show a live preview | [Guideline, XAG 104] |
| Forza Horizon 5: sign language | ASL / BSL interpreter overlay for cinematics | [Guideline, XAG 104] |
| Forza Motorsport (2023): Blind Driving Assists | Pitched audio cues for track position, corner type, braking and shifting, track limits; screen narrator explains each cue with previews; about two years of work with Brandon Cole and blind testers | [Reported, Turn 10 forum post via press] |
| Design idea | "A set of features, rather than a mode"; acknowledged learning curve | [Reported] |

**Take:** previews for every cue and caption option; build accessibility as **independent features** that anyone can mix, not one "blind mode" with its own rules.

### Fortnite (Epic)

- **Visualize Sound Effects** draws a ring around the screen centre pointing at nearby gunshots, footsteps, chests, vehicles, heals and similar sounds **[Official, Epic help; guides]**.
- Guides recommend it to everyone without headphones, which shows the fairness edge: an accessibility feature that helps everyone becomes meta.

**Take:** the radar shape, limited to audible range; for ranked, decide one rule for all players ([[Audio and Visual Cue Redundancy]] section 3.2).

### Killer Instinct and Gears 5 (via XAG)

- Killer Instinct: attack, hit and block sounds properly stereo-panned so blind players track both fighters **[Guideline, XAG 103]**.
- Gears 5: subtitles and captions on by default at first launch, then the accessibility menu after the intro; speaker names with context ("on radio") **[Guideline, XAG 104]**.

## 3. What Roblox combat games do today

Nothing in the sources read suggests that TSB, JJS or Deepwoken ship captions, colour-blind presets or flash limits. Deepwoken's settings expose deadzones and similar controls ([[Mobile Controls in TSB JJS Deepwoken and Blox Fruits]]), and its readability comes from body language and sound ([[Deepwoken Combat Audio and UI Cues]]). That's a gap we can fill cheaply. **[Unverified: not checked in-game; re-check before claiming "first"]**

## 4. Take / leave for your project

| Take | From | Why |
|---|---|---|
| One sound family per answer; distance and height cues | SF6, Killer Instinct | Blind and low-vision play; also helps everyone in clutter |
| Presets that write normal options | TLOU2 | Fast setup, fully tweakable |
| Incoming-melee audio + rumble | TLOU2 | Off-screen hits in group fights |
| Mash → hold, toggle everything holdable | TLOU2, GAG | Motor access without changing timings |
| Caption quality and audio description of ults | MK1 | Deaf and blind players get the spectacle too |
| CVD presets + preview | Forza Horizon 4, XAG | Cheap if palettes are data |
| Features, not a mode | Forza Motorsport | Combinable, no separate rule set |
| Direction ring | Fortnite | Visual for audio; cap to audible range |

| Leave | Why |
|---|---|
| Automatic play in ranked (SF6 Dynamic) | Changes decisions, not just inputs |
| High-contrast recolouring of opponents in PvP | Changes the shared read; use outline boost |
| Slow motion and skip options in PvP | Training and PvE only |
| A warning screen instead of flash limits | XAG 118 says remove the triggers |
| Shipping audio cues behind an unnarrated menu | SF6's main criticism |

## Common mistakes (when copying these games)

- Copying a single-player feature (slow motion, skip, lock-on aim) straight into PvP.
- Copying SF6's cues without its vocabulary discipline (one sound per meaning).
- Treating "accessibility" as only colour-blind mode plus subtitles.
- Claiming a feature exists in a reference game from one guide; check the label.

## Checklist

- [ ] Each GAG basic item in section 1 has an owner note and status.
- [ ] Sound vocabulary written (SF6/KI model) before kits multiply.
- [ ] Presets, captions with preview, CVD presets, FlashGate, comfort sliders shipped together.
- [ ] Take/leave decisions reviewed with at least one blind, one deaf and one motor-impaired tester.

## Sources

- Game Accessibility Guidelines, full list: https://gameaccessibilityguidelines.com/full-list/
- Microsoft Xbox Accessibility Guidelines: 101 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 · 103 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103 · 104 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104 · 117 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117 · 118 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118
- Can I Play That?, SF6 takes the fight to blind accessibility: https://caniplaythat.com/?p=11891 ; SF6 accessibility review: https://caniplaythat.com/?p=12195
- Automaton, SF6 got help from fully blind players: https://automaton-media.com/en/news/20230502-18743/ ; Dot Esports, blind player reached top rank: https://dotesports.com/streaming/news/a-blind-player-reached-the-top-rank-in-street-fighter-6-just-by-using-sound
- Can I Play That?, Mortal Kombat 1 accessibility review: https://caniplaythat.com/?p=13457 ; MK1 accessibility details released: https://caniplaythat.com/2023/09/13/mortal-kombat-1-accessibility-details-released/ ; Inverse: https://www.inverse.com/gaming/mortal-kombat-1-accessibility
- PlayStation Blog, The Last of Us Part II accessibility features detailed: https://blog.playstation.com/2020/06/09/the-last-of-us-part-ii-accessibility-features-detailed ; PlayStation accessibility page: https://www.playstation.com/en-us/games/the-last-of-us-part-ii/accessibility/
- Engadget, Forza Motorsport audio cues for players with visual impairments: https://www.engadget.com/forza-motorsport-will-feature-audio-cues-to-help-players-with-visual-impairments-drive-180043633.html ; Forza forums, Meet the most accessible Forza Motorsport: https://forums.forza.net/t/meet-the-most-accessible-forza-motorsport-ever/597587
- Epic Games help, Visualize Sound Effects: https://www.epicgames.com/help/fortnite-battle-royale-c-202300000001636/a202300000009892

Related: [[Combat HUDs Compared]] · [[Reference Game Comparison]] · [[Accessibility Settings Menu for Combat Games]] · [[Audio and Visual Cue Redundancy]] · [[Game Breakdowns MOC]]
