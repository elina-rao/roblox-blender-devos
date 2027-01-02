---
tags: [combat-animation, heavy, critical, ability, telegraph, deepwoken, battlegrounds]
source_confidence: medium (design reasoning well sourced; Deepwoken/TSB specifics are community, unverified)
updated: 2026-11-04
---
# Heavy and Critical Attacks

> [!tldr]
> - Heavies, criticals and abilities trade **speed for payoff**. Their power is sold by a **long, distinct wind-up** and a **long, punishable recovery**.
> - The wind-up must be **visually different from M1s within the first 6 to 8 frames**, or opponents can't react and parry. That is the core of Deepwoken-style reads.
> - Startup **18 to 45 f** depending on payoff; the telegraph portion that is readable should be **24 f or more** after latency (rule of thumb).
> - Use **holds**: a 4 to 12 f coil hold at the peak of the wind-up (charge flash or VFX here), a 3 to 6 f contact hold before the runtime hit-stop, and a heavy settle.
> - Abilities are where R6 anime style shines: big **root travel**, **camera-facing foreshortening**, stepped holds, and VFX doing the bending.

## Move classes

| Class | Example | Startup | Recovery | Visual signature (rule of thumb) |
|---|---|---|---|---|
| Heavy M2 / guard break | Two-hand overhead | 18 to 30 f | 24 to 40 f | Weapon raised above the head line, torso pitched back 15 to 30 degrees |
| Critical (weapon crit, Deepwoken-style) | Spin cut, thrust, launcher | 24 to 45 f | 30 to 45 f | Unique silhouette per weapon type; often a glint or flash on the hold |
| Uptilt / launcher | Rising uppercut | 12 to 20 f | 20 to 30 f | Crouch (torso drop) then full extension upward |
| Downslam | Overhead hammer from air | 10 to 18 f | 20 to 35 f | Both arms high, then slam; ground VFX |
| Ability strike | Dash punch, beam, grab | 12 to 30 f | 20 to 40 f | Character-specific; travel or charge |
| Ultimate / cinematic | Awakening finisher | Multi-phase | Long | Action4, camera work, multiple holds |

Deepwoken community notes (unverified): M1 + M2 feints weapon actions; some mantras and criticals give the user auto-parry frames, which hides whether they're attacking. Feints reportedly carry a long end lag. Design implication for animation: a **feint must visibly abort** (snap to a recoil or stance pose in 4 to 8 f) so both players understand what happened.

## Anatomy of a heavy

1. **Commit pop (f1 to f3):** the pose jumps to a clearly different shape from any M1. Examples: weapon goes high, torso drops, a step back.
2. **Build (f4 to peak):** slow-in toward the coil. Raise and turn further. Torso yaw 40 to 70 degrees away is fine on heavies.
3. **Coil hold (4 to 12 f):** a moving hold at peak tension. Put the charge VFX, glint and sound here. This is the "tell".
4. **Strike (2 to 4 f):** accelerate hard. Allow a slightly longer active window (3 to 6 f).
5. **Contact hold (3 to 6 f):** body fully committed; ground impact for slams.
6. **Heavy settle (20 to 40 f):** weapon dragged or embedded, torso doubled over, slow recovery to stance. This is the punish window, and it reads as weight. New Frame Plus notes that extending recovery instead of wind-up conveys exertion and builds risk and reward.

## Criticals and abilities on R6

- **Root travel sells the move.** Dash punches cover 8 to 30 studs in 6 to 15 f. Do it with velocity or CFrame on the HumanoidRootPart, not by animating the RootJoint (see [[Root Motion vs Velocity in Roblox]]).
- **Foreshortening:** turn the strike toward the camera. In battlegrounds the attacker's camera is behind, so cinematic abilities often twist the character so the punch reads three-quarter.
- **Stepped holds:** anime abilities hold a pose for 6 to 20 f, then snap (see [[Anime Holds and Limited Animation on R6]]).
- **Separate clips for phases:** charge loop, release, and a hit-confirm follow-up as separate clips. Then the gameplay can branch (whiff versus hit) without baked assumptions.
- **Hit-confirmed cinematics:** play the long finisher only after the server confirms the first hit. The whiff gets a short recovery clip instead.

## Ability telegraph checklist versus M1

| Question | M1 | Heavy / crit |
|---|---|---|
| Reactable on sight? | No | Yes: 24 f or more readable startup |
| Unique wind-up silhouette? | Shared per weapon | Unique per move |
| VFX on wind-up? | Usually none | Glint, charge, aura |
| Sound on wind-up? | Swish at strike | Charge cue at the coil hold |
| Recovery punishable? | Short, cancellable | Long, locked |

## Common mistakes

- Heavy wind-up that starts like an M1, so it is unreactable and feels unfair.
- Baking the hit-confirm cinematic into the base clip, so whiffs play the whole cinematic.
- Animating the RootJoint forward 20 studs for a dash punch. The visuals leave the HumanoidRootPart and hitbox behind.
- Long wind-up **and** short recovery, which makes the move strictly better than M1s.
- Charge loops without a readable peak pose.

## Checklist

- [ ] Distinct silhouette from M1 by f6 to f8
- [ ] Coil hold with VFX and sound cue
- [ ] Readable startup of 24 f or more for reactable moves
- [ ] Whiff and hit branches separated
- [ ] Root travel via HRP velocity or CFrame
- [ ] Recovery long and visibly vulnerable

## Related
[[Combat Animation MOC]] · [[Combat Animation Timing]] · [[M1 Combo Chains]] · [[Weapon Swing Arcs]] · [[Anime Impact VFX Anatomy]] · [[Hit-Stop and Impact Frames]]

## Sources
- New Frame Plus, Anticipation (recovery as a substitute for wind-up; enemy tells; Sekiro tuning): https://www.youtube.com/watch?v=28s1Hv3Zqlo
- Class Creatives, "How Game of the Year Attack Animations are Created" (heavy attacks: longer anticipation, more risk; finishers as canned moments): https://www.youtube.com/watch?v=82Jt_lSp7Bc
- Deepwoken wiki, Controls (feint input): https://deepwoken.fandom.com/wiki/Controls
- SpidersDW, Deepwoken PvP mechanics digest (feint end lag, auto-parry frames): https://recapio.com/digest/top-5-pvp-mechanics-you-need-to-learn-deepwoken-by-spidersdw
- itemlevel, Deepwoken heavy weapon guide: https://itemlevel.net/deepwoken-heavy-weapon-guide-combos-instant-uppercut/
- "Making Abilities for my Battlegrounds Game" devlog (crit variants, animation, VFX and SFX layered per move): https://www.youtube.com/watch?v=ZGfGIxwx1w4
- DevForum, "Serious Punch Recreation, creation overview part 3": https://devforum.roblox.com/t/serious-punch-recreation-creation-overview-part-3/3630207
- LihFolk Vault V2: "Combat Animation Craft", "Teardown - Jujutsu Shenanigans"
