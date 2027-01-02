---
tags: [breakdown, air-combo, uppercut, downslam, aerial, tsb, jjs, deepwoken, reference-games]
source_confidence: low-medium (community guides, tutorial videos and wiki pages watched/read November 2026; nothing frame-measured here; re-check after game updates)
updated: 2026-11-05
---
# Air Combos in TSB JJS and Deepwoken

> [!tldr]
> - **TSB:** air play hangs off the **M1 enders**. 3 M1s then hold jump on the 4th = **mini uppercut** (launcher); 3 M1s then jump + click = **downslam** (ground bounce, crater). Extensions come from **movement tech**: the "uppercut dash" is a looping forward dash that ends under the floating victim for a follow-up hit. The **evasive / ragdoll cancel** is the counter, which is why "true" routes (slams inside existing stun) matter. [Community, tutorial captions]
> - **JJS:** same battlegrounds structure (M1 string with an uppercut variant, evasive/ragdoll escape). Its **Skill Builder** lets players build custom air combos; creators report about **0.6 s** of victim air time after an uppercut and that air moves need **much bigger hitboxes** to work on real (laggy) players than on dummies. [Video]
> - **Deepwoken:** uppercut is a **verb**, not an ender: Ctrl + M1, the user crouches and launches **themselves and the target**, with **i-frames against aerial attacks**. Aerial M1 is a separate move (moves forward, swings down). Heavy weapons can slam an airborne target with the flourish for a long stun. Uppercuts also serve as **mixups** (different timing from M1s) and as a counter to an opponent's aerial. [Wiki, guides]
> - What to take: launcher as an M1 variant (TSB) for battlegrounds pacing **and** an uppercut verb with anti-air i-frames (Deepwoken) for read-based duels; a clear counter (evasive on cooldown); one slam ender with a crater. What to leave: execution-heavy camera tech as the only way to extend.

Labels: **[Observed]** footage · **[Community]** guides and wikis · **[Video]** tutorial creator statements · **[Unverified]**.

## The Strongest Battlegrounds

| Element | How it works | Label |
|---|---|---|
| Mini uppercut | 3 M1s, hold space (jump) on the 4th | Tutorial captions ([[The Strongest Battlegrounds Combat Breakdown]]) |
| Downslam | 3 M1s, then jump and click | Tutorial captions |
| True downslam | 2 M1s, jump, land the 3rd M1 in the air, then downslam; comes out of the 3rd hit's stun so the target can't ragdoll cancel | Community (Bloxodes) |
| Double downslam | Downslam, punch string, jump-click again before the target recovers | Community |
| Uppercut dash | After the mini uppercut, forward dash in a loop (out and back) so you end below the target and hit it from underneath; the target lands with little knockback, leaving room for a side-dash extension | Video, community |
| Uppercut dash timing | Delay the dash slightly: start it when the uppercut's white ring effect appears; dashing too early misses. Easier under about 140 ms ping | Video |
| Uppercut flick / jump / headwalk | Variants: loop dash to catch a floating target; jump then uppercut to use ground moves in the air; walk onto the target's head before the uppercut to combo from above | Community |
| Escape | Evasive (Q while ragdolled), long cooldown; guides say to launch only after the opponent spent it | Community |
| Wake-up | Tech exists for dashing on the exact frame a target rises from ragdoll | Community |

Design reading: TSB keeps the **air game short and movement-driven**. The launch is small (a mini uppercut), air time is brief, and skill comes from dash tech and camera control, not from long aerial strings. The slam is the spectacle (crater debris). Read alongside [[Grabs in TSB JJS and Deepwoken]] for how its ragdoll cancel shapes every combo.

## Jujutsu Shenanigans

| Element | How it works | Label |
|---|---|---|
| Uppercut ender | Part of the custom M1 presets in Skill Builder; the community builds "uppercut → up-tilt dash → aerial move" chains | Video |
| Air time | About 0.6 s that the enemy is airborne after the uppercut; creators set their follow-up windows to match | Video |
| Keeping level | Creator gives the attacker slightly more vertical velocity than the victim (100 vs 90 in the builder's units) so the victim ends in front | Video |
| Hitboxes | Air hitboxes made much larger (about 10 wide × 20 tall, angled 20 degrees down) because on real players the victim lags below the attacker | Video |
| Escape | Ragdoll escape by dashing at the right moment; miss it and you eat the combo | Unverified ([[Jujutsu Shenanigans Combat Breakdown]]) |

Design reading: JJS confirms the networking problem. What works on a dummy (server-owned, no latency) fails on a player whose body arrives late. Big air hitboxes and a small velocity advantage for the attacker are the practical fix ([[Launchers and Air Combo System]]).

## Deepwoken

| Element | How it works | Label |
|---|---|---|
| Uppercut input | Ctrl + M1 (also listed with M2) | Wiki ([[Deepwoken Mechanics Reference]]) |
| Uppercut effect | Crouch, then launch self and the hit target into the air; grants immunity frames against aerial attacks | Wiki |
| Aerial M1 | M1 while airborne: moves forward in the air while attacking downward | Wiki |
| Heavy weapon slam | Flourish on an airborne opponent slams them down with a long stun; route: uppercut → flourish → M1 | Community (itemlevel guide) |
| Counting | Feints and uppercuts count as M1s toward the flourish | Community |
| Uses | Mixups (different speed from M1s, heavy weapons especially); i-frame counter to an opponent's aerial into a hit-confirmed air follow-up; movement (sliding further with agility or on ice) | Video (Deepwoken PvP School) |
| Air combos with mantras | Uppercut into an air-launching mantra (Rising Wind is the common example) is a standard combo sequence; hitstun prevents rolling/blocking, which these mantras exploit | Video (combo guide) |
| Parry interaction | Aerials and uppercuts reportedly bypass parry-stun turn priority | Unverified ([[Deepwoken Mechanics Reference]]) |

Design reading: Deepwoken treats air as a **read**: the uppercut is a commitment with its own timing, a defensive tool against aerials, and a launcher into mantra air combos. There's no long juggle system; air time is a short window for one or two follow-ups. This fits a Deepwoken-style game better than battlegrounds-length juggles.

## Comparison

| | TSB | JJS | Deepwoken |
|---|---|---|---|
| Launcher | M1 ender variant (hold jump) | M1 variant / Skill Builder | Separate verb (Ctrl+M1) |
| Attacker follows | Dash tech / jump | Builder dash or auto | Launches self too |
| Air length | Short | ~0.6 s windows, chainable | Short, 1-2 follow-ups |
| Slam | Downslam ender, crater | Builder moves | Heavy flourish slam |
| Counter | Evasive / ragdoll cancel | Ragdoll escape | Uppercut i-frames vs aerials, parry, roll |
| Skill expression | Movement and camera tech | Builder creativity, timing | Mixups and reads |

## For your game (take / leave)

**Take**
- An uppercut with a **crouch tell** and **anti-air i-frames** (Deepwoken) so air play is a read, not a free extender.
- Launcher available as an **M1 variant** for battlegrounds pacing, gated by the juggle limit ([[Launchers and Air Combo System]]).
- One **slam ender** per combo with a big crater and a ground bounce once ([[Ground Slams Bounces and OTG]]).
- An **evasive on a long cooldown** as the universal counter, with deliberate rules about which moves it can cancel.
- Generous air hitboxes and a small lift advantage for the attacker (JJS lesson).

**Leave**
- Extensions that require frame-perfect camera loops as the only way to continue a combo; keep them as optional expert routes.
- Unlimited mantra air loops: cap with juggle points like everything else.

## Common mistakes when copying these games
- Copying TSB's ender inputs without its evasive: the air game becomes a guaranteed death combo.
- Copying Deepwoken's uppercut without its i-frame rule: it loses its defensive role and becomes just another launcher.
- Testing air combos only on server-owned dummies (JJS creators' warning).
- Treating community tech names as mechanics specs; they describe player behaviour, not engine rules.

## Checklist
- [ ] Decide: launcher as ender variant, verb, or both.
- [ ] Decide the counter (evasive, i-frames, parry) and what it can cancel.
- [ ] Air length target per game mode (battlegrounds vs duel).
- [ ] Test with two real clients at 100-250 ms, not dummies.

## Sources
- [YouTube: How to MASTER UPPERCUT DASH in TSB](https://www.youtube.com/watch?v=KICWkiluWSg)
- [Bloxodes: TSB techniques](https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques) (community)
- [YouTube: How To Make Air Combos (JJS Skill Builder)](https://www.youtube.com/watch?v=52Ido0H4tJw)
- [YouTube: Deepwoken PvP School - How to properly use uppercuts](https://www.youtube.com/watch?v=cpRiBJNeZ2I)
- [YouTube: Deepwoken ultimate combo guide (1/2)](https://www.youtube.com/watch?v=Srzsy81_A88)
- [Deepwoken Wiki: Controls](https://deepwoken.fandom.com/wiki/Controls) · [itemlevel: Deepwoken heavy weapon guide](https://itemlevel.net/deepwoken-heavy-weapon-guide-combos-instant-uppercut/)
- Vault notes: [[The Strongest Battlegrounds Combat Breakdown]], [[Jujutsu Shenanigans Combat Breakdown]], [[Deepwoken Mechanics Reference]]

Related: [[Launchers and Air Combo System]] · [[Ground Slams Bounces and OTG]] · [[Air Combo Camera and Feel]] · [[Game Breakdowns MOC]]
