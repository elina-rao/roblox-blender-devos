---
tags: [combat-animation, timing, frame-data, startup, active, recovery, r6, reference-table]
source_confidence: medium (fighting-game and measured anchors are solid; Roblox battlegrounds numbers are community rule of thumb or unverified)
updated: 2026-11-05
---
# Combat Animation Timing

> [!tldr]
> - Think in **frames at 60 fps** and in three phases: **startup** (wind-up until the hit can land), **active** (the hit can land), **recovery** (vulnerable until you can act again). Write all three down before you key anything.
> - Keep two numbers apart: **first visible motion** (the pose pop that confirms the input, frame **1 to 3**, Sakurai's pose-skip) and the **hit frame**, which is what "startup" means in this vault. Our M1 hit frame is **at least 11 f** (0.183 s): fists and daggers 11, swords 12 to 15, finishers 16 to 20 ([[Weapon Classes Overview]]). Active **2 to 4 f**; the next link starts **15 to 24 f** after the previous one for light and medium classes (27 to 39 f for spears, scythes and greatswords). Battlegrounds M1s are often quoted at 6 to 12 f (rule of thumb); we use the slower floor so the server checks hold.
> - Heavies and criticals buy power with startup (**18 to 45 f**) and a long, punishable recovery. They are the moves opponents must be able to **see and react to**, so their startup should be at least about **24 to 30 f** once network delay is counted.
> - Victim stun must outlast the attacker's link interval, or the "combo" is not a true combo.
> - Hit-stop is **not** in the clip. It is added at runtime on confirmed hits (see [[Hit-Stop and Impact Frames]]).

Revised 2026-11-05: M1 rows now give the **hit frame** (at least 11 f, 0.183 s), as defined in [[Weapon Classes Overview]] and [[Combat Balancing Numbers]]; the old opener 5 to 9 f, middle 6 to 10 f, finisher 10 to 16 f and weapon 8 to 14 f were earlier contact frames. First visible motion (frame 1 to 3) is now its own row in the vocabulary.
Revised 2026-11-05: dodge row i-frames changed from 6–12 f to 15–21 f for rolls (0.25–0.35 s, [[Dodge Dash and I-frames]]); the active-window marker is named `Hit` (alias `HitStart`), as in [[Markers for Hitboxes and VFX]].

This is the reference note for numbers. Craft explanations live in [[Anticipation Contact Follow-through]], [[M1 Combo Chains]] and [[Heavy and Critical Attacks]].

## Vocabulary and counting

| Term | Meaning | Note |
|---|---|---|
| Startup | Frames from input until the first active frame | Fighting-game wikis usually **include** the first active frame in startup, so "5f startup" means it hits on frame 5. Older games count "true startup" (hits on frame 3 = 2f startup). Pick one convention and write it in your move data |
| First visible motion | The first frame where the pose changes after input | Frame 1 to 3: a pose pop or the start of the wind-up (Sakurai's pose-skip; the Smash Link jab pops on f1). It shows the input was accepted. It is **not** the startup |
| Hit frame | The first active frame, where the `Hit` marker sits | In this vault "startup" means the hit frame (inclusive convention). M1 floor **11 f = 0.183 s**, the first 60 fps frame at or after the 0.18 s `FastestM1Startup` |
| Active | Frames on which the hitbox exists | On Roblox this is the window between your `Hit` (alias `HitStart`) and `HitEnd` markers (see [[Markers for Hitboxes and VFX]]) |
| Recovery | Frames after active until the character can act | Split it in two: **locked** recovery, and a **cancel window** where dash, block or the next M1 may interrupt |
| Total | Startup + active + recovery − 1 (with the inclusive convention) | |
| Hitstun / blockstun | How long the victim cannot act after being hit or blocking | Gameplay value, but the victim's reaction clip has to cover it |
| Frame advantage | Victim's stun minus attacker's remaining frames | Positive means the attacker acts first |

Conversions: 1 f at 60 fps = 16.7 ms. The Roblox Animation Editor grid defaults to **30 fps** (Roblox docs), so "3 frames" in the editor is 6 frames here. Moon Animator projects are commonly set to 60 fps. Check your project setting before you share numbers.

## Measured and documented anchors

| Source | Move | Numbers | Label |
|---|---|---|---|
| Smash Bros (Link jab, frame-stepped in a New Frame Plus breakdown) | First jab | Frame 1 already pops toward the wind-up, key wind-up on f2, strike f6 to f8 (key on f7), blade stops about f12, back to standby about **f28**. More than half the move is follow-through | Measured (video frame-step, 60 fps game) |
| LihFolk reference project (sword set) | M1 chain | Time to hit 0.20 / 0.20 / 0.217 / 0.367 s (12 / 12 / 13 / 22 f); minimum gap between swings 0.42 s (25 f) | Measured, one live Roblox project |
| LihFolk reference project (staff) | M1 chain | Time to hit 0.40 / 0.38 / 0.62 s; gap 0.6 s | Measured |
| Fighting-game jab (Killer Instinct example in a community forum) | Jab | 4 / 3 / 4 (startup / active / recovery) | Community, illustrative |
| KOF XIII | Hitstun and blockstun | Light 14 / 12 f; heavy 20 / 18 f | Documented (SuperCombo wiki) |
| Touhou Hisoutensoku attack levels | Hitstun | Light 10, medium 17, heavy 24 f | Documented (community wiki) |
| Sekiro deflect | Parry window | About 12 f (0.2 s) from neutral | Single community measurement from animation data. Other claims (30 f) conflict |
| The Strongest Battlegrounds | Ragdoll get-up | About 0.5 s with no stun after rising | Community guide, unverified |

## Working frame table for an R6 PvP game (60 fps)

All rows are **rule of thumb** unless marked otherwise. Use them as a starting grid, then tune by feel and playtests.

| Move type | Startup | Active | Recovery (locked + cancel) | Total | Notes |
|---|---|---|---|---|---|
| M1 opener (fist, dagger) | 11 to 13 (hit frame) | 2 to 3 | 8 locked + 6 cancel | 26 to 29 | Something must move on f1; contact no earlier than 11 f |
| M1 middle links | 11 to 15 | 2 to 4 | 8 + 6 | 26 to 32 | Next link's wind-up = this link's follow-through |
| M1 finisher (4th or 5th) | 16 to 20 (dagger 12) | 3 to 5 | 18 to 30, rarely cancellable | 36 to 54 | 18 f = the 0.30 s server finisher hit; knockback or ragdoll; the end lag is the punish window |
| M1 with weapon (katana, sword) | 12 to 15 (spear 11 to 14) | 3 to 5 | 10 + 8 | 32 to 37 | Longer reach pays for a later hit frame |
| Heavy weapon M1 (greatsword) | 14 to 22 | 4 to 6 | 16 + 8 | 38 to 50 | Deepwoken-style heavy class |
| Heavy / M2 / uptilt / downslam | 18 to 30 | 3 to 6 | 24 to 40 | 45 to 75 | Readable silhouette change at startup |
| Critical (Deepwoken-style weapon crit) | 24 to 45 | 4 to 8 | 30 to 45 | 60 to 95 | Must be visually distinct from M1 within the first 6 to 8 f |
| Ability strike (skill on cooldown) | 12 to 30 | 3 to 10 | 20 to 40 | 40 to 80 | Telegraph scales with payoff |
| Ultimate or awakening cinematic | n/a | multi | n/a | 90 to 240 | Usually Action4, often with i-frames or a cutscene camera |
| Block raise | 2 to 4 to guard pose | n/a | 4 to 8 to drop | n/a | Guard must read on frame 1 to 2 |
| Parry (active guard) | 1 to 2 | 6 to 12 window | 15 to 30 if whiffed | 24 to 40 | Whiff penalty stops mashing |
| Dash or dodge | 1 to 2 | roll 15 to 21 i-frames (0.25 to 0.35 s, [[Dodge Dash and I-frames]]); side and back dashes 0 to 10; front dash none | 6 to 12 | 18 to 30 | Many battlegrounds dashes have **no** i-frames (unverified) |
| Feint (cancel an attack) | Allowed until 3 to 5 f before active | n/a | Deepwoken guides cite a long end lag on feints | n/a | Community guide, unverified |
| Light flinch (victim) | n/a | n/a | 12 to 24 | 12 to 24 | Snap in, 0 to 3 f fade |
| M1 stun (victim) | n/a | n/a | 30 to 48 | 0.5 to 0.8 s | Must exceed attacker link gap + network margin |
| Ragdoll | n/a | n/a | 60 to 120 | 1 to 2 s | Then get-up 18 to 30 f; 30 to 60 f invulnerability after |

### The timing rule that keeps combos honest

`victim M1 stun  >  attacker link gap + (one-way latency margin)`

Example: links every 24 f (0.4 s), with a 6 f (0.1 s) margin, means stun of at least 30 f (0.5 s). If stun is shorter, the victim can block between hits. If it is much longer (over 60 f), M1s become a lock. Add hitstun decay or a combo cap (see [[Hit Reactions and Stun]]).

### Readability floor for reactable moves

Human visual reaction is about 200 to 250 ms (rule of thumb), and on Roblox the bystander sees the clip start 50 to 200 ms late (LihFolk, rule of thumb). Anything meant to be **parried or dodged on reaction** needs a clear telegraph of about **0.4 to 0.5 s (24 to 30 f)** or more. Fast M1s are not meant to be reacted to. They are meant to be guessed or blocked in advance. Even our 11 f M1 hit frame (0.18 s) is below reaction time plus that replication delay, so remote players can't react to it: the **first-visible-motion pop, the strike and its trail** must read on their own.

## Ease choices per phase (rule of thumb)

| Segment | Ease | Why |
|---|---|---|
| Stance to wind-up key | Out (fast start, settle into the coil) or a pose pop on f1 | Shows input acceptance instantly (Sakurai's pose-skip idea) |
| Wind-up hold (moving hold) | Very small drift, linear or InOut over 2 to 6 f | Keeps the coil alive without stopping dead |
| Wind-up to contact | **In** or linear: accelerate **into** contact | Arriving at speed is what makes it hit hard. Easing **out** into contact looks soft |
| Contact to overshoot | Out | Decelerate **after** the hit |
| Overshoot to settle | Out or InOut, 6 to 16 f | Weight and readability |
| Settle to stance | InOut over 8 to 20 f, or blend out with the fade | Hands off cleanly to the next clip |

Roblox's Cubic ease is strong: Cubic Out covers about 42 % of a segment in its first sixth (LihFolk measurement). Add a breakdown key if you want a softer curve.

## Common mistakes

- Animating first and measuring frames afterwards. Agree S/A/R in the move spec first. Sakurai specifies four values for each attack: idle pose, attack pose, the frame the hit happens, and the total frames to cancel.
- Counting in the 30 fps editor grid and calling it 60 fps frames (off by 2x).
- Making the opener slow "for weight". The first hit sets the feel of the whole chain (Class Creatives breakdown).
- Victim stun shorter than the link interval, so M1 chains are escapable by accident.
- Changing `AdjustSpeed` for attack-speed buffs without dividing marker times by the speed.

## Checklist

- [ ] Every move has startup / active / recovery / cancel window written in data, in 60 fps frames
- [ ] Counting convention noted (inclusive startup)
- [ ] Startup = hit frame (M1s at 11 f or later); first visible motion on f1 to 3 and noted separately
- [ ] M1 stun > link gap + margin; combo cap or decay exists
- [ ] Reactable moves telegraph for 24 f or more
- [ ] Hit-stop excluded from clip timing
- [ ] Marker times match the table (see [[Markers for Hitboxes and VFX]])

## Related
[[Combat Animation MOC]] · [[Combat Animation Principles for R6]] · [[Hitbox Design]] · [[Hit-Stop and Impact Frames]] · [[Styl Animator MOC]]

## Sources
- New Frame Plus, "How to Animate a Smash Bros Attack // LINK" (frame-by-frame jab): https://www.youtube.com/watch?v=3kTYazhO3fs
- Masahiro Sakurai, attack-motion breakdown (Japanese; idle / wind-up / attack / follow-through, cancel frames, four values given to animators): https://www.youtube.com/watch?v=LewXWM7HDd8
- SuperCombo wiki, Frame Data: https://srk.shib.live/w/Frame_Data
- Dustloop, Using Frame Data: https://dustloop.com/w/Using_Frame_Data
- KOF XIII hitstun / blockstun: https://srk.shib.live/w/The_King_of_Fighters_XIII/Character_States/Hitstun_Blockstun_state
- Hisoutensoku attack levels: https://hisouten.koumakan.jp/wiki/Attack_levels
- Ultra-Combo forum, frame data thread (KI jab 4/3/4): https://forums.ultra-combo.com/t/could-someone-explain-frame-data-indetail/12956
- Nexus Mods article measuring a 12-frame deflect window: https://www.nexusmods.com/stellarblade/articles/199
- TSB techniques (0.5 s get-up no-stun, M1 stun longer than swing interval): https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques and https://rblxguide.com/games/the-strongest-battlegrounds/techs
- Class Creatives, "How Game of the Year Attack Animations are Created": https://www.youtube.com/watch?v=82Jt_lSp7Bc
- LihFolk Vault V2: "Combat Animation Craft", "Timing Spacing and Frame Charts"
