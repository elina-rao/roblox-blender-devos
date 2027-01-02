---
tags: [moc, combat-animation, r6, index]
source_confidence: n/a (index note)
updated: 2026-11-05
---
# Combat Animation MOC

> [!tldr]
> - This section covers **combat animation craft for R6** in the Deepwoken / Strongest Battlegrounds / Jujutsu Shenanigans / Type Soul style: M1 chains, heavies and crits, defence, hit reactions, ragdolls, weapons, stances, and the Roblox plumbing (priorities, root travel, markers).
> - Start with **Principles → Timing → Posing**, then build moves, then wire them into Roblox, then polish.
> - Numbers are labelled **Measured**, **Documented**, **Rule of thumb** or **Unverified**. Frame counts are at **60 fps** unless stated otherwise.

## 1. Foundations
- [[Combat Animation Principles for R6]]: what matters, ranked for PvP; what R6 lacks and how to compensate
- [[Combat Animation Timing]]: startup / active / recovery tables, the combo stun rule, ease choices
- [[Posing and Silhouette on R6]]: RootJoint as spine, line of action, joint detachment, silhouette tests
- [[R6 Silhouette and Readability]]: the R6 slab shape, on-screen size by distance, friend/foe → state → weapon → identity read order, what avatars (back items, shoulder pets, packages, auras) do to readability and hitbox honesty, the honesty envelope, lineup and black-fill tests
- [[Anticipation Contact Follow-through]]: the four phases and how to build each one
- [[Anime Holds and Limited Animation on R6]]: stepped keys and holds for the anime look

## 2. Moves
- [[Combat Idle and Stances]]: origin pose, carry layer, combat locomotion
- [[Animating Stances and Transitions on R6]]: per-stance clip list, high/mid/low silhouettes by weapon height and torso drop, hub vs direct transitions, 12-18 f transition anatomy, linear fades and the 0.3 s end fade, stance-changing enders, transformation entries, client stance animator (untested)
- [[M1 Combo Chains]]: 4-hit chains, link poses, branches, export workflow
- [[Heavy and Critical Attacks]]: telegraphs, coil holds, whiff and hit branches
- [[Weapon Swing Arcs]]: tip paths, torso-shoulder-grip chain, trails and sampling
- [[Block Parry and Dodge Animations]]: guard, parry clips, dashes
- [[Animating Counter Moves on R6]]: enter / wait / trigger / whiff clip set, waiting-pose rules vs block, cut-to-catch snap and hit-stop, who plays what under latency, shrinking-ring activation VFX, catch SFX, client stance watcher (untested)
- [[Animating Movement Tech on R6]]: slide, slide-jump, wall-run, wall-kick, climb, ledge and momentum clips, priorities, poses, timing, blending with locomotion, R6 RootJoint procedural lean (untested)
- [[Hit Reactions and Stun]]: reaction ladder, directional flinches, stun loops
- [[Ragdoll and Get-up]]: launch, physics, face-up and face-down get-ups
- [[Directional Hit Reactions on R6]]: direction × strength clip sets, dot-product selection, clip counts, variants, selector (untested)
- [[Procedural Flinch Layer]]: spring kicks on Motor6D.Transform in PreSimulation, C0 conjugation, hip counter-rotation (untested)
- [[Procedural Secondary Motion on R6]]: capes, scarves, hair, sashes and sheaths that swing; client-only verlet/spring chains to Bones or BulkMoveTo parts vs physical constraints (Massless trap), GlobalWind, R6 back-plane anti-clipping, LOD, calm factor so cloth never hides telegraphs (strict Luau, untested)
- [[Capes Hair and Sheaths - Setup Options]]: per-item recipes (skinned cape bone grid, coat tails, scarf, stiff hair, part-chain sashes, C0 spring sheath), R6 mount points, outfit attribute to client build, constraint prototypes and why they're temporary
- [[Knockdown Get-up and Wake-up Options]]: flinch / stagger / knockdown / ragdoll thresholds, poise vs hyperarmor, wake-up menu, rise i-frames
- [[Death and Execution Animations]]: death clip vs ragdoll vs hybrid, Roblox death plumbing, paired server-timed executions, For Honor and Deepwoken lessons
- [[Uppercut Slam and Aerial Animations on R6]]: attacker and victim air clip sets, uppercut crouch tell, airborne posing, slam impact and bounce, Fall-animation override
- [[Paired Grab Animations]]: two rigs in one scene (Moon, Styl), the authored offset, clip sections, release offset, export
- [[Deepwoken Mantra Casting Animation]]: ability-cast archetypes, windup bands, feint-safe startups, perfect-cast cue
- [[Ultimate Animation Workflow]]: attacker, victim and camera in one scene; camera rig; export and synced playback
- [[Anime Fight Cinematography]]: angles, holds, cuts, smears, speed lines and composition for ultimate shots

## Anime reference library
- [[Anime Fight Scene Library]]: 22 famous animated fights in one table (show, episode, key animators, techniques, what to steal), plus how to use it
- [[Anime Fight Scene Library - TV Series]]: S01-S13 in detail (Naruto, One-Punch Man, Mob Psycho, MHA, Jujutsu Kaisen, Demon Slayer, Chainsaw Man)
- [[Anime Fight Scene Library - Films and Studio Styles]]: S14-S22 in detail (Sword of the Stranger, Broly, Gurren Lagann, Kill la Kill, Fate/Zero, Attack on Titan, Reze, Spider-Verse, Avatar/Korra)
- [[Sakuga Techniques Glossary for Game Animators]]: ~35 production terms (twos/threes, smears, Yutapon cubes, Kutsuna lightning, Obari punch) with R6 translations and 24 → 60 fps conversion
- [[Stealing from Anime - Technique to Roblox Map]]: the 14 recurring techniques ranked, mapped to Styl, VFX Forge and camera code; runtime stepping sketch (untested)

## Weapons
- [[Weapon Classes Overview]]: speed vs damage vs reach vs posture table, Deepwoken light/medium/heavy stats and scaling, TSB and JJS styles
- [[Fists and Martial Arts]]: fast, hard-to-read strings, kicks for silhouette, blunt impacts
- [[Swords and Katanas]]: the 1x reference class, cut chains, katana vs sword feel
- [[Greatswords and Heavy Weapons]]: weight as delay plus effort, hyperarmor, posture pressure
- [[Daggers and Dual-wield]]: flurries, alternating hands, rapiers and twinblades
- [[Spears Polearms and Scythes]]: thrusts vs sweeps, lunges, scythe hooks, R6 two-handed grips
- [[Weapon Rigging on R6]]: Motor6D grip, BodyAttach layout, attach script (untested), grip lock
- [[Scythe Move Sets]]: Zasalamel step containment and pull-ins, Elden Ring Reaper anti-block, Type Soul scythe status, 4-hit chain and hook-and-drag critical template
- [[Two-handed Grips on R6]]: why the off-hand gap happens, reach-sphere grip design, release and regrip, Left Shoulder arm-point correction (untested)
- [[Ranged Weapons in Melee Games]]: Deepwoken guns, bows and greatcannons, Mordhau bows, For Honor and GPO lessons, balance levers, R6 shot animation timings
- [[Shields and Off-hand Weapons]]: Deepwoken shields and parrying dagger, Mordhau and Elden Ring shields, For Honor guard break, shield data table, Left Arm layering rule

## 3. Roblox plumbing
- [[Animation Priorities Blending and Layering in Roblox]]: priority ladder, fades, upper-body copies
- [[Root Motion vs Velocity in Roblox]]: animate the pose, move the root in code
- [[Markers for Hitboxes and VFX]]: marker vocabulary, server timing, pitfalls

## Animation tools and pipelines
- [[Animation Tools Compared - Styl Moon Blender Editor]]: feature table (Styl as source of truth) and when to use which tool
- [[Moon Animator 2 Workflow]]: timeline, any-property keys, Export Rigs, saves, camera and VFX-key pitfalls
- [[Blender to Roblox R6 Animation Pipeline]]: Blender Animations add-on and R6 IK + FK rig, FBX/glTF import, 3D Importer, fps, scale, root motion
- [[Roblox Animation Editor for Combat]]: built-in editor, curve editor, IK, animation events, capture
- [[Mocap and Retargeting for R6]]: why mocap and Mixamo fit rigid R6 limbs poorly, chain collapse, Cascadeur AutoPosing and AutoPhysics

## 4. Polish
- [[Refinement Pass Checklist]]: eight passes plus critique questions
- [[Common Beginner Animation Mistakes]]: a pre-review scan

## Suggested learning path
1. Read Principles, Timing and Anticipation Contact Follow-through.
2. Build a stance, then a 4-hit fist M1 chain. Review it with the Refinement Pass Checklist.
3. Add block, parry, dash and two flinches. Test M1 stun against the link gap.
4. Add one heavy and one critical with distinct telegraphs.
5. Add a weapon class (katana): new stance, new chain, trails.
6. Add a ragdoll finisher and get-ups. Then an ability with stepped anime holds.

## Neighbouring sections
- [[Styl Animator MOC]]: tooling and animator workflow
- [[Hit-Stop and Impact Frames]]: runtime freeze, shake, impact frames
- [[Hitbox Design]]: hitbox shapes, timing, validation
- [[Anime Impact VFX Anatomy]]: smears, slashes, impact flashes

## Sources
Key external sources for this section:
- New Frame Plus (Smash Link breakdown, Anticipation, Guilty Gear Xrd/DBFZ)
- Masahiro Sakurai's attack-motion breakdown and GDC 2008 Brawl talk
- Mariel Cartwright, GDC Animation Bootcamp (Skullgirls)
- Junya C. Motomura, GDC 2015 (Guilty Gear Xrd)
- Jonathan Cooper, *Game Anim* (five fundamentals)
- Roblox Creator Docs (AnimationPriority, Animation events, LinearVelocity)
- LihFolk Vault V2 (Combat Animation Craft, Hit Reactions Stagger and Hit-Stop, Timing Spacing and Frame Charts, TSB and JJS teardowns)
