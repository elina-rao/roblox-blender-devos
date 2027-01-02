---
tags: [home, practice, training, animation, vfx, styl, vfx-forge, workflow]
source_confidence: medium (synthesis of this vault's notes and checklists, plus paraphrased practice advice from animation schools and the Real Time VFX community; the plan itself is a rule-of-thumb schedule, not a tested curriculum)
updated: 2026-11-05
---
# Two-Week Practice Plan - Animation and VFX

> [!tldr]
> - 14 days, **2-3 hours a day**, for one Roblox developer learning **Styl Animator** and **VFX Forge** for R6 anime PvP combat. Week 1 is animation (classic drills moved onto R6, ending in a 3-hit M1 chain). Week 2 is VFX (one flash, then a stacked impact, a greyscale test, a slash), ending in a playable chain with impacts, hit-stop and sound.
> - Every day has the same shape: **15 min warm-up → read 2-4 notes (TL;DR first) → one focused exercise → a deliverable you can show → 20 min self-critique against a rubric → a two-line log**.
> - Days 6 and 11 are **reference-study days**: frame-step real footage with [[Frame-Stepping Method for Combat Footage]] and compare the numbers with your own work.
> - The rubrics come from [[Refinement Pass Checklist]], [[VFX Refinement Checklist]] and [[Polish Checklist]]. Score 0/1/2 per line and write down the lowest line. Tomorrow's warm-up fixes it.
> - Rules from the schools and the VFX community, paraphrased: **plan before you key**, **one new skill at a time**, **make versions and compare**, **stop watching tutorials and build**, **get outside critique**, and **work on a fixed daily schedule**.

Revised 2026-11-05: Day 4 jab contact moved from f8 to f11 (the 0.18 s M1 floor) and the heavy cross from f22 to f28 (0.47 s, heavy row 0.45–0.60 s and the 0.46 s on-sight floor in [[Choosing Parry and Feint Values for Roblox]]); Day 7 contact frames now 11 / 11 / 18, as in [[Styl Worked Example - 3-Hit R6 M1 Chain]].

## How each day runs

| Block | Time | What you do |
|---|---|---|
| Warm-up | 15 min | Pose drill: 5 R6 poses in 2-3 minutes each from your stance (wind-up, strike, block, hit, recoil). Check each as a black silhouette from the back and the side ([[Posing and Silhouette on R6]]). On VFX days, build one flash from scratch against a timer instead. |
| Read | 20-30 min | The listed notes, **TL;DR first**, then only the sections the exercise needs. Don't read ahead. |
| Plan | 10 min | Write the frame numbers (or layer list) before touching keys. Thumbnail the key poses or shoot 10 s of phone reference at 60 fps. |
| Exercise | 60-100 min | The day's drill. Make **two or three versions** when the day says so. |
| Critique | 20 min | Frame-step your own recording, score the rubric, pick the single worst line. |
| Log | 5 min | One line on what improved, one on the worst rubric line (template at the end). |

Keep every deliverable in one place (`Practice/DayNN_*`) so Day 14 can compare it against Day 1.

### Practice principles (paraphrased from the sources)

- **Plan first.** Animation Mentor's mentors keep coming back to planning (thumbnails, video reference, knowing which pose lands on which frame) before animating. Even rough planning makes the shot faster and better.
- **Reference is a guide, not an anchor.** Film yourself for the beat you need, block from it, then push the poses for anime and R6. One alumnus says leaning on reference too literally held his work back.
- **Simple drills first, one principle at a time.** The bouncing ball teaches more than it seems (arcs, easing, timing), and the pendulum teaches overlap. Schools use both before full-body mechanics, and heavier lifts and pushes come in later body-mechanics workshops (iAnimate's course outlines put weight shifts, pushes, pulls and lifts in the advanced workshops). The Animator's Survival Kit is usually read the same way: master one thing, then add the next.
- **Flip frames.** Stepping frame by frame with previous/next keys, like a flipbook, is one of the most repeated tips. In Styl, use the frame-jump keys and onion skin ([[Styl Keyframing and Timeline]], [[Styl Interface Tour]]).
- **For VFX, build and iterate, don't binge tutorials.** The Real Time VFX forum's advice: stop watching once you have the basics, recreate simple effects from games you like, make several versions and compare them, learn one new thing at a time, and post WIP for critique.
- **Block VFX timing in grey first.** VFX Apprentice's timing advice is to block the effect with simple grey shapes, retime it until the rhythm feels right, then add detail. Think of every effect as anticipation, impact and dissipation ([[VFX Timing and Layering]]).
- **Outside eyes.** The 11 Second Club works on monthly peer critique of short shots. Do the same at small scale: post Day 7 and Day 13 clips to the Styl Discord, the DevForum or the Real Time VFX WIP & Critique board.

## Rubrics (score 0 = fails, 1 = partly, 2 = passes)

**Animation rubric**, from [[Refinement Pass Checklist]] and [[Common Beginner Animation Mistakes]]:
1. Key poses read as silhouettes (back, side, front).
2. Something moves on frame 1; the wind-up pose arrives within the first few frames.
3. Startup, active and recovery match the frame spec you wrote down.
4. Contact segment accelerates in (no ease into contact); 1-3 f strike.
5. Clean arcs on fist, hand or blade tip (trace them frame by frame).
6. Torso leads the arm by 1-2 f, the arm overshoots, the head settles last.
7. Contact pose is crisp enough to freeze for hit-stop.
8. Follow-through carries the weight and ends near the stance.
9. No pops when frame-stepping at 60 fps; no skating.
10. Priority, keyed joints and markers are correct for the game.

**VFX rubric**, from [[VFX Refinement Checklist]] and [[VFX Principles for Combat]]:
1. Reads as a shape in a 1-second glance, with a clear direction.
2. Flash 1-3 frames; peak in the first ~25% of the life; lands on the contact frame.
3. Transparency holds then fades (no immediate linear fade).
4. White core, element body and saturated dark layer are all present.
5. Passes the greyscale test on a bright and a dark background.
6. Tier matches the move (M1 small, heavy bigger).
7. Each layer has one job; removing any layer makes it worse.
8. Does not cover the opponent for more than 1-3 frames; the tail clears before the next hit.
9. Inside budget ([[VFX Performance Budgets]]): an M1 hit at about 40 particles or fewer.
10. Fired from a marker, client-side, pooled or cloned and cleaned up.

**Feel rubric** (Days 13-14), from [[Polish Checklist]] sections 1, 2 and 4: responsiveness, contact feedback per tier, clarity for the opponent.

## Week 1: Animation (Styl Animator)

### Day 1: Setup, stance and a baseline
- **Read:** [[Styl Overview and Install]], [[Styl Interface Tour]], [[Styl Keyframing and Timeline]], [[Combat Idle and Stances]], [[Styl Hotkeys Reference]] (skim).
- **Exercise:** Add an R6 rig, learn K (key), V (auto-key), R/G (rotate/grab), Space (play) and the frame-jump keys. Build a combat stance (torso dropped 0.2-0.5 studs, yawed 15-35°, hands in guard) and save it to the pose library. Animate a low-amplitude idle loop.
- **Baseline:** set a 30-minute timer and animate one jab with no notes open; then build one hit flash in VFX Forge. Don't polish either. Day 14 repeats this.
- **Deliverable:** stance pose saved, a **90 f idle loop** that doesn't pop at the loop point, baseline jab and flash recorded.
- **Critique:** animation rubric lines 1 and 9 on the idle.

### Day 2: Bouncing ball → weight on the root
- **Read:** [[Styl Easing and Graph Editor]], [[Combat Animation Principles for R6]], [[Root Motion vs Velocity in Roblox]].
- **Exercise, part 1:** a sphere rigged with Rig selected prop ([[Styl Rigs and R6 Setup]]). Three bounces that lose height, at 60 fps. Block with Constant (stepped) keys, then spline and shape the curves in the graph editor (Tab): fast at contact, slow at the top. Try three easing versions and keep the best.
- **Exercise, part 2:** move the same idea onto R6. The RootJoint is your spine, hips and knees ([[Posing and Silhouette on R6]]): a small hop in place and a heavy landing, with the torso dropping 0.3-0.6 studs on impact, a 2-4 f compression hold, then recovering with overshoot. This drill keys the RootJoint on purpose; in game, big travel goes on the HumanoidRootPart in code.
- **Deliverable:** ball, 3 bounces in about 60 f; R6 land-and-settle in about 40 f.
- **Critique:** rubric lines 4, 5, 8. Does the curve show sharp contacts and soft tops?

### Day 3: Pendulum → overlap on the arms
- **Read:** [[Anticipation Contact Follow-through]], [[Refinement Pass Checklist]] (Pass 4), [[Styl Smart Bones, Physics and Cleanup]].
- **Exercise:** a 60 f loop where the torso yaws about ±30° side to side. R6 arms hang from the shoulders like pendulums: they **start 1-2 f after the torso, overshoot, and settle**. The neck counter-rotates and settles last. Do it by hand first, then make a copy and try Styl's Overlap chain tool. Compare the two side by side.
- **Deliverable:** hand-keyed overlap loop plus the tool version, recorded side by side.
- **Critique:** rubric line 6. Are any two parts starting and stopping on the same frame by accident?

### Day 4: Punch with anticipation
- **Read:** [[Combat Animation Timing]], [[Fists and Martial Arts]], [[Common Beginner Animation Mistakes]], [[Anticipation Contact Follow-through]] (again, now for the four phases).
- **Plan:** write the spec first. **Jab:** startup 11 f (contact on f11, the 0.18 s M1 floor), active 2 to 3 f, total about 30 f. **Heavy cross:** startup 28 f (0.47 s, inside the 0.45–0.60 s heavy row and above the 0.46 s on-sight floor) including a 6 f coil hold, contact on f28, total about 60 f.
- **Exercise:** stance → wind-up → strike → follow-through. Pop to the wind-up on frame 1. Hips turn before the shoulder, the shoulder before the fist. Use the Wind-up, Hit and Hold ease presets on the matching keys. Make the heavy's wind-up visibly different from the jab within 6-8 f ([[Heavy and Critical Attacks]]).
- **Deliverable:** jab and heavy at those frame counts, with a silhouette sheet of the four key poses of each.
- **Critique:** Refinement passes 1-3. Use the cut-to-black test: freeze just before contact and ask whether you can tell what's coming.
- **See also:** [[Styl Polish Walkthrough - Bad M1 to Good M1]] (passes 1-4 applied to a jab in Styl).

### Day 5: Heavy lift (weight and effort)
- **Read:** [[Styl Posing, IK and Welds]], [[Greatswords and Heavy Weapons]], [[Weapon Rigging on R6]].
- **Exercise:** the character lifts a heavy crate. Rig the crate as a prop, weld the hands to it with Alt+W from the grab frame on, and release later. Weight shows as **delay and effort**: a long crouch (RootJoint drop), a failed first pull or a pause, the body rising before the crate, the crate moving late and slowly, a stagger to rebalance. Then animate one greatsword lift into a carry pose, using the same rule (the body moves first, the blade lags).
- **Deliverable:** a 120-180 f lift and a short greatsword draw-to-stance.
- **Critique:** rubric lines 6 and 8. Where is the weight (which hip) on every key?

### Day 6: Reference study 1, M1 timing (lighter day)
- **Read:** [[Frame-Stepping Method for Combat Footage]], [[How to Break Down a Combat Game]], [[The Strongest Battlegrounds Combat Breakdown]], [[Deepwoken Combat Breakdown]].
- **Exercise:** download two or three 60 fps clips (check the real fps first), make frame-numbered sheets with ffmpeg, and count, on **three instances each**: first motion → contact, contact → next link's first motion, last hit → recovery end. Report ranges, not single values, and label them measured. Then shoot your own 60 fps phone reference of a jab-cross-hook.
- **Deliverable:** a timing table for three M1 chains (TSB, Deepwoken, one more), plus a paragraph comparing it with your Day 4 jab.
- **Critique:** were the numbers taken from on-screen events (spark to spark), or does input lag sit in the interval?

### Day 7: 3-hit M1 chain at given frame counts
- **Read:** [[Styl Worked Example - 3-Hit R6 M1 Chain]], [[M1 Combo Chains]], [[Markers for Hitboxes and VFX]], [[Styl VFX, Sound Events and Markers]], [[Styl Exporting and Publishing]], [[Animation Priorities Blending and Layering in Roblox]].
- **Exercise:** follow the worked example. Three fist M1s at 60 fps: **jab, hook, uppercut**, **contact frames 11, 11 and 18**, **lengths 30, 32 and 42 f**. Each starts and ends on the stance. Each gets `Hit`, `Swoosh` and `CanChain` markers. Alternate sides, fast-fast-big rhythm. Key only the joints you need (no Shift+K if it must layer over walking). Export **Baked, step 1**, publish, play in game at Action priority with short fades.
- **Deliverable:** the chain playing in a test place, recorded at 60 fps from the player camera and from a side view at 0.5x.
- **Critique:** the **full Refinement Pass Checklist** (all 8 passes) plus the six critique questions. Post the clip somewhere for outside feedback. Write the Week 1 summary: lowest three rubric lines across the week.
- **See also:** [[Styl Polish Walkthrough - Bad M1 to Good M1]] (all nine passes on one M1, with Styl keys per pass).
- **See also:** [[Styl Recipe Book]] (key-by-key plans for ten fist clips, from jab to hit reactions, with frames taken from the move data; its jab and cross keep every link on f11).

## Week 2: VFX (VFX Forge) and integration

### Day 8: One-layer flash
- **Read:** [[VFX Principles for Combat]], [[VFX Timing and Layering]], [[VFX Forge Overview]], [[VFX Forge Interface Tour]], [[Textures and Flipbooks]].
- **Exercise:** one layer only. A white flash on a ParticleEmitter fired with `Emit`: Lifetime about 0.05 s (1-3 frames at 60 fps), pops in at full size, `LightInfluence` 0. Make **five versions** (size, lifetime, shape texture, additive versus not) and preview each with R in Forge. If you can make out the flash's shape, it lasts too long ([[Anime Impact VFX Anatomy]]).
- **Deliverable:** five flash variants recorded and frame-stepped, one picked with a sentence on why.
- **Critique:** VFX rubric lines 1, 2, 3.

### Day 9: Stack it → punch impact with 5 layers
- **Read:** [[Workflow - Anime Punch Impact in VFX Forge]], [[Forge Worked Example - Full Punch Impact]], [[Shockwaves and Rings]], [[VFX Forge Curves and Presets]], [[VFX Forge Attribute Reference]] (lookup only).
- **Plan:** a layer list with one job each, and a timing chart in frames.
- **Exercise:** build `Punch_Impact_Light` as one template Model with **5 layers**: (1) flash, (2) star or spike burst, (3) shockwave ring (pop to about 30% on frame 1, ease out over 0.2-0.4 s), (4) directional sparks, (5) a dark or dust contrast layer. Stagger with `EmitDelay` 0-0.06 s. Keep the readable part under about 0.3 s. Order with `ZOffset`: flash in front, body near 0, dark layer behind. Remember the v1.4.5 traps in the worked example.
- **Deliverable:** the 5-layer template, previewed, recorded at 60 fps and at Retime ×0.5.
- **Critique:** VFX rubric lines 2, 7, 8. Delete any layer you can remove without the effect getting worse.

### Day 10: Value, greyscale test and tiers
- **Read:** [[Color and Value for Readable VFX]], [[Element Themes]], [[VFX Refinement Checklist]], [[Uploading and Testing VFX Textures in Roblox]].
- **Exercise:** add a `ColorCorrectionEffect` with Saturation -1 and view the Day 9 impact on your brightest and darkest map. Fix it until the white core, body and **saturated** dark layer all separate in grey. Compare `LightEmission` 1 and 0 on the body. Then use Forge's Retime and Resize to make `Punch_Impact_Heavy` (one more ring, smoke, longer body) instead of rebuilding.
- **Deliverable:** a light/heavy pair that passes the greyscale test on two maps; a screenshot sheet in colour and grey.
- **Critique:** VFX rubric lines 4, 5, 6.

### Day 11: Reference study 2, impact VFX timing (lighter day)
- **Read:** [[Frame-Stepping Method for Combat Footage]], [[Jujutsu Shenanigans Combat Breakdown]], [[TSB Awakenings and JJS Domains Shot Breakdown]], [[Hit-Stop and Impact Frames]], [[What Top Combat Games Share]].
- **Exercise:** frame-step M1 and heavy impacts in TSB and JJS. Count flash frames, body frames, when each layer starts, how long hit-stop holds, and when the tail clears. Draw a timing chart (frames × intensity). Then **recreate one simple impact** from the footage next to your Day 9 one; don't copy textures, only timing and layer structure ([[Free VFX Texture Sources and Licences]]).
- **Deliverable:** a VFX timing table for 3-4 impacts and a side-by-side recreation.
- **Critique:** which phase of your effect runs longer than the reference? Cut it by 30-50%.

### Day 12: Sword swing and slash arc
- **Read:** [[Weapon Swing Arcs]], [[Swords and Katanas]], [[Workflow - Slash Arc in VFX Forge]], [[Slash and Arc VFX]], [[Dash and Movement Trails]] (trail gating).
- **Exercise:** rig a sword with a Motor6D ([[Weapon Rigging on R6]]). Animate one sword M1: plan the **tip path** first, startup 8-12 f, key every 1-2 frames through the strike so the arc doesn't cut corners. Add `TrailStart` and `TrailEnd` markers. In Forge, build the slash: a thin trail (Lifetime 0.10-0.15 s, white head), a crescent Decal Mesh scaling up and turning 20-40° through the swing, and sparks along the arc.
- **Deliverable:** one sword M1 with a marker-gated trail and crescent, recorded from the player camera and from 40 studs away.
- **Critique:** animation rubric line 5 plus VFX rubric lines 1 and 8.

### Day 13: Integration (chain + impacts + feel)
- **Read:** [[VFX Forge Emitting Effects in Game]], [[Client-side VFX Replication Pattern]], [[Hit-Stop and Impact Frames]], [[Camera Shake]], [[Combat Sound Design]], [[VFX Performance Budgets]].
- **Exercise:** wire the Day 7 chain to the Day 9-10 impacts. On the `Hit` marker the client emits a predicted light impact on hits 1-2 and a heavy on hit 3. Add short hit-stop (about 0-40 ms for M1s, more for the finisher), a small rotational shake on the finisher only, and a layered whoosh plus impact sound with the peak on the contact frame. Keep damage on the server and treat this as a practice place, not shipping code ([[Combat Architecture Overview]]).
- **Deliverable:** a playable 3-hit chain with impacts, hit-stop, shake and sound, recorded at 60 fps.
- **Critique:** [[Polish Checklist]] sections 1, 2 and 4, then the VFX rubric line 9 (count particles).

### Day 14: Capstone, retest and review
- **Read:** [[Feel Refinement Process]], [[Polish Checklist]], and skim your logs.
- **Exercise:** one polish pass on the Day 13 chain, changing one thing at a time. Then **repeat the Day 1 baseline**: one jab and one flash in 30 minutes with no notes. Frame-step your own game footage with the Day 6 and Day 11 method and put your numbers in the same tables as the reference games.
- **Deliverable:** a 20-30 s clip (chain, heavy, sword slash), the Day 1 vs Day 14 baseline side by side, and a filled scorecard for all three rubrics.
- **Critique:** write down the three weakest rubric lines. They become the next two weeks: for example arcs and overlap ([[Combat Animation Principles for R6]]), hit reactions ([[Hit Reactions and Stun]]), or mesh VFX ([[Mesh VFX]], [[Blender Mesh VFX - Setup and Export to Roblox]]).

## Daily log template

```
Day NN (date) - time spent:
Deliverable: (file / clip)
Improved: (one line)
Worst rubric line: (rubric + line number, score)
Tomorrow's warm-up fixes: (one line)
```

## Common mistakes

- Reading every note before animating. Read the listed ones only, TL;DR first, and get to the exercise.
- Polishing spacing or VFX detail while the timing is still wrong ([[Refinement Pass Checklist]], [[VFX Refinement Checklist]]).
- Reviewing in the Studio viewport only. Record and frame-step in game at 60 fps.
- Fixing "weak" by adding layers. Cut long phases and add hit-stop and sound first.
- Skipping the reference days. They give you numbers to aim at instead of guesses.
- Measuring reference from 24 or 30 fps uploads ([[Frame-Stepping Method for Combat Footage]]).
- Shipping drill code. Days 2-5 key the RootJoint and Day 13 is a practice place; real moves follow [[Root Motion vs Velocity in Roblox]] and [[Client-side VFX Replication Pattern]].

## Checklist

- [ ] Every day has a recorded deliverable in `Practice/`.
- [ ] Every day has a rubric score and a log line.
- [ ] Days 6 and 11 produced tables with ranges from at least 3 instances.
- [ ] Day 7 and Day 13 clips were posted for outside critique.
- [ ] Day 14 baseline compared with Day 1.
- [ ] Next-two-weeks focus written from the three weakest lines.

## Related
[[Combat Craft Start Here]] · [[Glossary]] · [[Styl Animator MOC]] · [[VFX Forge MOC]] · [[Combat Animation MOC]] · [[Anime PvP VFX MOC]] · [[Game Feel MOC]] · [[Game Breakdowns MOC]]

## Sources
- This vault: the notes linked above, especially [[Refinement Pass Checklist]], [[VFX Refinement Checklist]], [[Polish Checklist]], [[Styl Worked Example - 3-Hit R6 M1 Chain]], [[Forge Worked Example - Full Punch Impact]] and [[Frame-Stepping Method for Combat Footage]].
- Animation Mentor, newsletter "Animation Tips & Tricks: Planning" (planning comes first): https://newsletters.animationmentor.com/newsletter/0705/feature_tipsTrick.html
- Animation Mentor blog, bouncing ball and pendulum overlap tutorials (Anthony Wong) and alumni tips on reference and frame flipping: https://www.animationmentor.com/?p=39193 · https://www.animationmentor.com/?p=39021 · https://animationmentor.com/?p=38982
- iAnimate workshop outlines (weight shifts, overlap; pushes, pulls and lifts in later workshops), via Angie Jones's course pages: https://www.thinkinganimation.com/angie-jones-ianimate-classes
- The Animator's Survival Kit (Richard Williams, 2001), overview: https://www.blinkist.com/en/books/the-animators-survival-kit-en
- 11 Second Club FAQ (monthly competition, WIP peer critique): https://11secondclub.com/FAQ
- VFX Apprentice, "The Soul of Effects: What is Timing in VFX?" (anticipation, impact, dissipation; block in grey and retime): https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx
- VFX Apprentice course guide (shape, colour, value, timing foundations): https://www.vfxapprentice.com/all-access-courses
- Real Time VFX, "Getting Started in Real Time VFX? Start Here!": https://realtimevfx.com/t/getting-started-in-real-time-vfx-start-here/3415
- Real Time VFX, "Learning R-VFX on the Internet | A Tutorial Rant" (build, recreate, version, critique): https://realtimevfx.com/t/learning-r-vfx-on-the-internet-a-tutorial-rant/4088
- 80.lv, "7 tips for animation beginners" (shoot your own reference, analyse others' work): https://80.lv/articles/7-tips-for-animation-beginners/
