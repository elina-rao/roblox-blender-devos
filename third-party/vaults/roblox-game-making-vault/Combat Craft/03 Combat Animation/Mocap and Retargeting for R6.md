---
tags: [combat-animation, mocap, retargeting, mixamo, cascadeur, blender, r6, pipeline]
source_confidence: medium-low (DevForum threads, Cascadeur help, Roblox capture docs; chain-collapse method is standard rig maths but untested on your project; licence points from LihFolk)
updated: 2026-11-05
---
# Mocap and Retargeting for R6

> [!tldr]
> - **Mocap and Mixamo map poorly to R6.** A human skeleton has around 20+ bones; R6 has **six joints and rigid one-piece limbs** (no elbows, knees, wrists or spine). Copying bone rotations by name either fails or gives a limb pointing where the *upper arm* points, not where the *hand* is.
> - If you retarget anyway, **collapse chains**: aim each R6 limb from shoulder (or hip) to the **wrist (or ankle)** position, and fold the spine, chest and pelvis into the **RootJoint** (Torso). Then thin keys and restyle. Expect it to look floaty and realistic, which is the opposite of the snappy anime look ([[Combat Animation Principles for R6]]).
> - Roblox's own **video Animation Capture is R15-only**. R15 → R6 conversion is lossy for the same reason.
> - Best use of mocap for this game: **timing and weight reference** for locomotion, idles and get-ups, not for attacks. Hand-key combat.
> - **Cascadeur** is the better "assisted" tool: AutoPosing (full-body pose from a few controllers) and AutoPhysics (ballistic arcs, balance) with a built-in **Export to Roblox** command for R6/R15 characters with its control rig. Good for jumps, flips, aerial slams, knockback arcs.
> - Check licences: using Mixamo motion inside your game is usually fine; republishing raw data (free models, packs) is not (LihFolk).

## Why R6 is a bad target for mocap
| Source has | R6 has | Effect of a naive copy |
|---|---|---|
| Upper arm, forearm, hand | One Arm part on the Shoulder joint | The arm follows the upper-arm angle; a punch with a bent elbow ends with the R6 fist pointing past the target |
| Thigh, shin, foot | One Leg part on the Hip joint | Crouches and kicks look stiff; feet slide or sink |
| Pelvis, 2–3 spine bones, chest, neck | Torso on the RootJoint, Head on the Neck | Twist and bend have nowhere to go unless summed into the RootJoint |
| Realistic proportions | Blocky, 2-stud-wide torso, arms at the torso's sides | Arms clip through the torso; hand contacts miss |
| Continuous noisy data at 30–120 fps | Clean poses read better | Jitter, no holds, mushy contacts |

A DevForum reply on R15 → R6 conversion sums it up: going down in joint count cannot be done without damaging the motion; pick one avatar type and author for it.

## Retargeting methods (best first)
1. **Use it as reference only.** Play the mocap or video beside the rig (Styl has a reference video box and onion skin, [[Styl Keyframing and Timeline]]) and key R6 poses by hand on the extremes. Fastest path to a good-looking result.
2. **Chain collapse in Blender** (Den_S add-on route, [[Blender to Roblox R6 Animation Pipeline]]):
   - Import the FBX (Mixamo: "Without Skin" is fine for motion) next to the rebuilt R6 armature or the R6 IK rig.
   - Match scale and facing, both in rest pose (Mixamo T-pose vs R6 arms down: use an absolute retarget or pose-match the rests, LihFolk).
   - Drive R6 limbs with **Damped Track / IK targets** at the source wrists and ankles, the Torso with a **Copy Rotation** from the chest blended with the pelvis, the Head from the head bone. On the R6 IK + FK rig, put its IK targets on the source wrists and ankles.
   - Bake to keys (Visual Keying), remove the constraints, export with the add-on.
3. **Bone-name mapping** (the add-on's "map keyframes by bone name" or copying tracks in the Dope Sheet): only works when the source already has R6-like names and one bone per limb. DevForum users report Mixamo mapping failing; one workaround was copying location and rotation channels by hand.
4. **Animation Capture → R15 → R6**: capture on R15 (one person, under 15 s, stable shot), then convert with a script using the same chain-collapse logic. Lossy; reference-grade only.

## Cleanup after any retarget
- **Hip travel off**: zero the HumanoidRootPart travel; keep a little Torso bob only. Move the root in code ([[Root Motion vs Velocity in Roblox]]).
- **Filter jitter** but **protect contact frames**; never smooth through a hit frame (LihFolk).
- **Thin keys**: Styl's import reduces baked frames to clean keys within about half a degree ([[Styl Limitations and Gotchas]]), or use Optimize Keyframes ([[Roblox Animation Editor for Combat]]).
- **Restyle**: push anticipation, add holds and snaps ([[Anticipation Contact Follow-through]], [[Anime Holds and Limited Animation on R6]]). Raw mocap timing is too even for PvP readability.
- **Remove tiny limb translations** left by retargeting; any arm translation over about 0.05 studs reads as a detached shoulder (LihFolk).

## Cascadeur for physics-assisted posing
- **AutoPosing**: move a few controllers and the rest of the body adjusts to a plausible full-body pose. It needs the standard Cascadeur rig, which the **Quick Rigging Tool** creates; custom rigs work only if built to the same structure.
- **AutoPhysics / Physics Corrector**: makes the centre of mass follow a **ballistic arc** in the air and corrects rotation so flips land believably; the corrector uses rotation as well as translation. Settings include a ballistic-trajectory constraint weight and iterations for ballistic rotation (default 3). For a jump with a sword, use the combined centre of mass.
- **Export to Roblox** (Commands menu): select the timeline interval and one control-rig object, choose with or without mesh (try both). It bakes the interval to a key per frame, removes the control rig and sets the root scale to 1. It only works on Roblox characters that have a generated Cascadeur control rig.
- **Into Studio**: insert a matching R6/R15 rig (Avatar › Rig Builder), Animation Editor › ⋯ › Import the FBX, publish. Add **one extra key at the end** because the importer tends to drop the last pose.
- R6 caveat: AutoPosing assumes elbows and knees, so its "natural" bends collapse to straight limbs on R6. Use Cascadeur for **body trajectory, timing and balance** (aerials, knockdowns, ragdoll-like falls, [[Uppercut Slam and Aerial Animations on R6]]), then stylise.

## Licences (summary from LihFolk)
- Mixamo: free with an Adobe account; using the motion in your game is generally allowed; do not redistribute raw animations as packs or free models.
- CMU mocap: the original notice allows commercial products, but some FBX conversions are CC BY-NC. Convert the original data yourself.
- Log source, licence and asset ID for every external clip.

## Common mistakes
- Copying Mixamo bone rotations straight onto R6 and wondering why punches miss.
- Retargeting between different rest poses with a delta copy (arms held 40° off).
- Leaving the pelvis travel in the clip.
- Shipping capture output unedited: floaty, slow anticipation, mushy contacts.
- Expecting Cascadeur's elbow and knee bends to survive on R6.
- Uploading Mixamo clips as a public pack.

## Checklist
- [ ] Decided: reference only, or retarget? (Attacks: reference only.)
- [ ] Rest poses matched; scale and facing checked.
- [ ] Limbs aimed at wrists/ankles; spine folded into the RootJoint.
- [ ] Root travel removed; jitter filtered; contacts protected.
- [ ] Keys thinned; anticipation, holds and snaps added.
- [ ] Last frame present after FBX import.
- [ ] Licence logged.

## Sources
- DevForum, "How can I use Mixamo animations on R6 rigs?": https://devforum.roblox.com/t/how-can-i-use-mixamo-animations-on-r6-rigs/1315821
- DevForum, "R15 Animations to R6 script help": https://devforum.roblox.com/t/r15-animations-to-r6-script-help/1316249
- DevForum, Den_S Blender rig exporter thread (FBX import, bone-name mapping, Mixamo workaround): https://devforum.roblox.com/t/blender-rig-exporter-animation-importer/34729
- Roblox docs, Animation capture (R15 only, requirements): https://create.roblox.com/docs/animation/capture
- Cascadeur help: Export to Roblox Studio https://cascadeur.com/help/category/280 · AutoPosing https://cascadeur.com/help/autoposing · AutoPhysics settings https://cascadeur.com/help/autophysics_settings · Physics Corrector https://cascadeur.com/help/category/200
- LihFolk Vault V2 (read only): Retargeting Animations Between Rigs; Animation Capture and Mocap; Free Mocap and Mixamo Licensing for Roblox
- Related: [[Animation Tools Compared - Styl Moon Blender Editor]], [[Combat Animation MOC]]
