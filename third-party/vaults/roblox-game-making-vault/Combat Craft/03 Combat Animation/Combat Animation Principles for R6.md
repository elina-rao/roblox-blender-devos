---
tags: [combat-animation, principles, r6, game-feel, readability]
source_confidence: medium-high (principles from established animation sources; R6 adaptations are community practice)
updated: 2026-11-04
---
# Combat Animation Principles for R6

> [!tldr]
> - **Feel beats looks.** For the player's own character, responsiveness wins every argument. Sell power with poses, follow-through, hit-stop and VFX, not with long wind-ups.
> - R6 has **six rigid parts and six joints** (RootJoint, Neck, two shoulders, two hips). You have no elbows, knees or spine, so power comes from **RootJoint twist and lean, big arm arcs, root travel, and smears or VFX** standing in for bends.
> - Every attack is **stance → wind-up → strike → follow-through**, and each of the four poses must be a strong silhouette on its own.
> - Readability is for the **other** player. They see your clip late and from any angle, so key poses must read from behind and from the side, at 30+ studs.
> - Contrast is the engine of impact: slow then fast, small then big, closed then open, hold then snap.

## The working principles, ranked for PvP

| # | Principle | Combat meaning | R6 translation |
|---|---|---|---|
| 1 | Feel | Input → visible change on frame 1 | Pop to a wind-up pose on f1 (Sakurai's pose skip) rather than easing out of stance |
| 2 | Anticipation | Shows what and where | Coil the torso away 20 to 40 degrees, cock the arm high and behind the head line |
| 3 | Timing and contrast | Slow load, fast strike | 2 to 6 f moving hold, then 1 to 3 f strike |
| 4 | Arcs | Strikes travel on curves, not lines | Shoulder rotation gives a natural arc. Add RootJoint yaw so the fist's path curves in world space |
| 5 | Follow-through and overlap | Momentum carries past the target | Torso lags the arm by 1 to 2 f into the strike and overshoots after. The head settles last |
| 6 | Exaggeration | Push past the "real" pose | Detach shoulders and hips (translate the joints) to fake elbow and knee extension |
| 7 | Staging and readability | Clear from every camera angle | Diagonal strike planes, silhouette tests from 4 angles |
| 8 | Weight | Heavier means more anticipation, more follow-through, more hit-stop | Lower the root, slow the settle, longer hold at contact |
| 9 | Fluidity (Cooper) | Transitions don't give the trick away | Chain links start on the previous link's end pose |
| 10 | Elegance (Cooper) | Reuse systems | Mirror M1s, share the stance, generic hit reactions |

Points 9 and 10 are two of Jonathan Cooper's "five fundamentals of game animation" (feel, fluidity, readability, context, elegance). They extend Disney's twelve principles for interactive work.

## What R6 takes away and how to give it back

| Missing | Consequence | Substitute |
|---|---|---|
| Elbows | Punches can't "extend" | Translate the shoulder joint forward 0.3 to 0.8 studs on the strike (shoulder detach). Use arm rotation from behind the head to forward. Add a short trail or speed lines |
| Knees | No crouch, no step | Lower the RootJoint (torso drops), rotate hips forward and back as if the knee were at the hip. A stance reads as low through torso drop plus leg splay |
| Spine | No chest twist separate from hips | The RootJoint **is** the spine: yaw, pitch and roll it. The Neck counter-rotates so the eyes stay on target |
| Wrists and fingers | No hand acting | The weapon's grip angle (via its Motor6D or a Tool grip) carries the wrist. Blade angle sells cuts |
| Deformation | No squash and stretch | Fake it with VFX: smear meshes, slash trails, afterimages, impact frames (see [[Anime Impact VFX Anatomy]]) |

## Contrast tools

- **Speed contrast:** wind-up 6 to 15 f, strike 1 to 3 f. Equal speeds read as a dance.
- **Shape contrast:** closed coil (arm near the body, torso turned away) to open extension (arm out, torso square or past square).
- **Hold contrast:** a 2 to 4 f moving hold at contact (with hit-stop added on top at runtime), then a fast overshoot.
- **Line of action change:** the wind-up leans one way, the strike the other. New Frame Plus singles out exactly this in Link's jab: a sharp change of line of action in one frame sells the swing.

## Readability for battlegrounds

- The attacker's camera sees the back. Keep strikes **diagonal** (high-outside to low-inside) so they read from behind.
- At 25-player servers, players see you from 30 to 60 studs. Poses need to work as thumbnail silhouettes. Test zoomed out.
- Startups under about 6 f are invisible to remote players because of latency. The strike pose plus trail plus sound must explain the hit by themselves.
- Give each move class a signature wind-up silhouette (see [[Heavy and Critical Attacks]]) so players learn tells.

## Common mistakes

- Treating R6 as "too limited" and switching rigs. Strong posing, arcs and timing carry R6. DevForum veterans repeatedly advise staying on R6 while learning.
- Easing out into contact, so the strike arrives slowly and looks soft.
- Torso and arm moving in perfect sync: no overlap, robotic.
- Animating from the side view only. Battlegrounds is played from behind.
- Making everything big. If every move has a giant wind-up, nothing feels big.

## Checklist

- [ ] Pose changes visibly on frame 1 after input
- [ ] Four key poses (stance, wind-up, strike, follow-through) read as silhouettes alone
- [ ] RootJoint twist and lean carry the power, not just the arm
- [ ] Strike accelerates into contact; deceleration after
- [ ] Torso lags 1 to 2 f behind the arm into the strike and overshoots after
- [ ] Reads from behind and the side at 40 studs
- [ ] VFX or trail covers the 1 to 3 strike frames

## Related
[[Combat Animation MOC]] · [[Posing and Silhouette on R6]] · [[Anticipation Contact Follow-through]] · [[Combat Animation Timing]] · [[Common Beginner Animation Mistakes]] · [[Styl Animator MOC]]

## Sources
- gameanim.com, combat animation (anticipation, apex, recoil; feel over aesthetics): https://www.gameanim.com/?p=115
- Video Game Animation Study, "The Five Fundamentals of Game Animation" (Jonathan Cooper's framework): https://www.youtube.com/watch?v=CrOGr8i575k
- New Frame Plus, Anticipation (12 Principles in games): https://www.youtube.com/watch?v=28s1Hv3Zqlo
- New Frame Plus, Smash Bros Link breakdown: https://www.youtube.com/watch?v=3kTYazhO3fs
- Masahiro Sakurai, attack-motion breakdown: https://www.youtube.com/watch?v=LewXWM7HDd8
- Game Developer, "Anticipation in games": https://gamedeveloper.com/design/anticipation-in-games
- DevForum, "How could I improve on the impact of these anims?": https://devforum.roblox.com/t/how-could-i-improve-on-the-impact-of-these-anims/1741255
- DevForum, "Advice for positioning R6 limbs while animating": https://devforum.roblox.com/t/advice-for-positoning-r6-limbs-while-animating/1533251
- LihFolk Vault V2: "Combat Animation Craft", "Principles of Animation for Games"
