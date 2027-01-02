---
tags: [game-feel, combat, juice, principles, pvp, r6]
source_confidence: medium
updated: 2026-11-04
---
# Game Feel Principles for Combat

> [!tldr]
> - Game feel is the gap between "the number went down" and "I hit them". It comes from three things working together: **responsive input**, **feedback on contact**, and **readable intent**.
> - In PvP, every feedback layer has two audiences: the attacker (did I connect?) and the victim (what hit me, can I act yet?). Design for both.
> - Scale feedback with how much a hit matters. Light hits get a tick; finishers get the whole stack. If every hit is huge, nothing is.
> - Feedback must fire on **confirmed contact**, never on the click. Juice on a whiff feels like a lie.
> - Feel is tuned by playtesting and frame-stepping footage, not by reading numbers. See [[Feel Refinement Process]].

## What "feel" is made of

| Layer | Question it answers for the player | Where it lives |
|---|---|---|
| Input response | "Did the game hear me?" | Animation starts on the press frame; see [[Combat Animation Timing]] |
| Anticipation | "What is about to happen?" | Wind-up poses, telegraph VFX |
| Contact | "Did it land, and how hard?" | [[Hit-Stop and Impact Frames]], [[Camera Shake]], [[Screen Effects]], [[Combat Sound Design]] |
| Consequence | "What changed?" | [[Knockback Feel]], stun, ragdoll, health and posture bars |
| Recovery | "When can I act again?" | End-lag poses, UI cooldowns |

Most bad combat on Roblox fails on the first and third rows: the swing starts a few frames after the click (server round trip or a long wind-up) and contact has no layered response, so hits look like two characters overlapping.

## Principles

**1. Respond within one frame of input.** Play the attacker's animation, a whoosh, and any wind-up on the client immediately. Hit detection can still be server-validated (see [[Hitbox Design]]); presentation should not wait for it. Vault rule of thumb: a pop and a sound within 100 ms of every input.

**2. Feedback is a stack, not a single effect.** One impact is: a pause on both bodies, a flash on the victim, a spark at the contact point, a camera kick, a layered sound, then knockback. Each layer is cheap; together they read as weight. The Breakout demo in the "Juice it or lose it" talk shows the same game going from lifeless to lively by stacking tweening, squash, sound, particles and shake one at a time.

**3. One strength value drives the stack.** Give every hit a single strength (or tier) and derive hit-stop length, trauma, flash intensity, sound layer count and knockback from it. Designers then tune one value per move and all layers stay proportional. Sakurai describes the same idea for Smash: hit-stop grows with damage, plus a per-move multiplier so a sweet spot feels much stronger than its damage alone would suggest.

**4. Contrast creates weight.** A heavy hit feels heavy only next to light ones. Keep light M1s small (short or no hit-stop, no shake) so the 4th hit and the critical can be loud. Rule of thumb: the first three M1s share one feedback level, the chain ender gets the next level up, abilities and crits above that, ultimates and kills at the top.

**5. Both bodies react.** Smash freezes attacker and victim together, shakes the victim strongly and the attacker slightly (Sakurai). Freezing only the victim makes the attacker's swing feel like it passed through air.

**6. Clarity beats spectacle in PvP.** The victim must be able to read the next attack. Short VFX lifetimes, value contrast and screen effects that clear within a few frames matter more than size. See [[Anime Impact VFX Anatomy]].

**7. Respect the player's body.** Shake, flashes and slow-mo cause nausea or discomfort for some players. Vlambeer had to add a shake toggle to Nuclear Throne after players got sick. Ship a shake slider and a flash toggle from day one.

**8. You stop noticing your own juice.** Jan Willem Nijman warns that designers get used to their own shake and keep adding more until fresh players feel sick. Fresh playtesters are the only reliable meter.

## Feedback ladder for an anime PvP game (rule of thumb starting point)

| Tier | Example | Hit-stop | Shake | Screen effect | Sound layers |
|---|---|---|---|---|---|
| 0 Light | M1 1 to 3 | 0 to 40 ms | none | victim flash only | 2 (impact + sweetener) |
| 1 Medium | M1 4 / chain ender, block break | 60 to 90 ms | small kick | flash + small spark | 3 |
| 2 Heavy | Ability hit, critical, parry | 90 to 150 ms | trauma 0.25 to 0.4 | flash, short color pulse | 3 to 4 + tail |
| 3 Climax | Ultimate, kill, perfect timing hit | 150 to 300 ms + slow-mo | trauma 0.5 to 0.8 | impact frames, color grade | full stack + silence beat |

All values are rule of thumb, to be tuned per game. Compare the vault's measured ladder (hit-stop 50 to 89 ms from one live game) in "Hit-Stop and Screen Shake Tuning by Numbers".

## Common mistakes

- Feedback fired on click instead of on confirmed hit, so whiffs flash and shake.
- Every hit shakes the camera. Shake becomes noise and players turn it off.
- Hit-stop on the victim only, or on the attacker only.
- Server-only animation start: the swing begins 80 to 200 ms after the click on a typical connection.
- Copying a reference game's VFX size without its restraint (short lifetimes, dark cores, clean maps).
- Tuning feel alone for weeks without fresh testers.

## Checklist

- [ ] Attacker animation and whoosh start on the input frame, client side.
- [ ] Every hit has a strength value; all feedback layers read from it.
- [ ] Light hits are visibly smaller than enders and abilities.
- [ ] Both bodies react on contact (pause, flash, flinch).
- [ ] Nothing in the stack fires on a whiff.
- [ ] Shake slider, flash toggle and reduced-motion option exist.
- [ ] Feel reviewed by a fresh tester this week.

## Related

[[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Combat Camera]] · [[Screen Effects]] · [[Combat Sound Design]] · [[Knockback Feel]] · [[Haptics and Rumble]] · [[Slow Motion and Time Effects]] · [[Feel Refinement Process]] · [[Polish Checklist]] · [[What Top Combat Games Share]] · [[Combat Animation Timing]] · [[Styl Animator MOC]] · [[VFX Forge MOC]] · [[Game Feel MOC]]

## Sources

- Martin Jonasson and Petri Purho, "Juice it or lose it" (talk): https://www.youtube.com/watch?v=Fy0aCDmgnxg
- Jan Willem Nijman, "The art of screenshake", INDIGO Classes 2013: https://www.youtube.com/watch?v=AJdEqssNZ-U
- Masahiro Sakurai, "Eight Hit Stop Techniques": https://www.youtube.com/watch?v=tycbMSjDDLg
- SugarPunch, "What Is Hitstop?": https://www.youtube.com/watch?v=s4HKw7Hqqd0
- Bugnet, "How to make combat feel good": https://bugnet.io/blog/how-to-make-combat-feel-good
- LihFolk Vault V2: "Game Feel and Juice", "Hit-Stop and Screen Shake Tuning by Numbers"
