---
tags: [combat-animation, tools/animation, blender, pipeline, r6, import, export, roblox]
source_confidence: medium (Roblox docs and DevForum announcements for the importers; DevForum plugin and rig threads for the Blender route; LihFolk measured pitfalls; plugin menus change often)
updated: 2026-11-05
---
# Blender to Roblox R6 Animation Pipeline

> [!tldr]
> - Three routes get Blender motion onto an R6 character:
>   1. **Blender Animations plugin + add-on** (Den_S original, now mostly used as **Cautioned's fork**): export the R6 rig from Studio, rebuild it as an armature in Blender, animate, then send the clip back by clipboard, `.rbxanim` file or live sync. The Studio plugin builds the KeyframeSequence. **This is the normal route for R6 Motor6D rigs.**
>   2. **Animation Editor › Import from FBX/glTF** (the "Animation Clip Editor" importer, rebuilt and GA in March 2026, new options in August 2026): one clip onto a rig you already have.
>   3. **3D Importer** with animation: brings a whole skinned model plus its clips. Meant for custom/skinned rigs, not for R6 combat clips.
> - For R6, use a **community IK/FK rig** (Aeresei's "R6 IK + FK Blender Rig", built on highflowy's rig). IK lives only in Blender. What reaches Roblox is plain FK rotations on the six joints, **baked on every frame**.
> - The three things that break most often: **frame rate** (Blender defaults to 24 fps), **root motion** (the HumanoidRootPart must not move; travel goes on the Torso or into code) and **scale** (1 Blender unit = 1 stud on the plugin route; a stud is 0.28 m on the FBX route).
> - Blender's output is **dense, linear, baked keys**. Styl can import it and thin it to clean keys ([[Styl Limitations and Gotchas]]), which is a good way to keep polishing in Studio.

## When Blender is worth it for an R6 PvP game
- Hard body mechanics: flips, wall runs, multi-hit aerials, where real IK, constraints and the graph editor save hours.
- Two-character grabs and ultimates where you want constraints (Child Of) to hand the victim between hands. See [[Paired Grab Animations]] and [[Ultimate Animation Workflow]].
- Physics-assisted passes (Cascadeur or Blender rigid-body helpers), see [[Mocap and Retargeting for R6]].
- **Not** worth it for a 4-hit M1 chain on a six-joint rig. An in-Studio tool (Styl, Moon) is faster round-trip, and you can see the real game character, hitbox and VFX. See [[Animation Tools Compared - Styl Moon Blender Editor]].

## Route 1: Blender Animations plugin (recommended for R6)

### Pieces
| Piece | Where | What it does |
|---|---|---|
| Studio plugin | Creator Store ("Blender Animations", Cautioned's edition) | Exports the selected rig, imports animations (paste, bulk file import, live sync), uploads |
| Blender add-on | From the same author (DevForum thread) | Rebuilds the rig as an armature (`__Rig`), optional IK constraint generator, maps FBX or other armatures by bone name, exports the animation |
| R6 IK + FK rig (optional) | DevForum thread by Aeresei, v2.x | A ready R6 armature with IK/FK sliders, soft IK, torso influence, head follow, grab points for handles, tool/accessory import |

Den_S wrote the original plugin and add-on and has stopped maintaining it. DevForum users now point to Cautioned's fork as the maintained one. The fork's code location is unclear: a GitHub "Blender-Animations-Plugin" repo (revate) with live sync on port 31337 exists, but whether it is the same project is unverified.

### Steps (original thread, adjusted for the fork)
1. **Studio:** select your R6 character (use the game's real character or a Rig Builder R6 dummy with the same joint names), click **Export rig**. You get an `.obj` of the parts.
2. **Blender:** File › Import the `.obj`, open the add-on panel (N sidebar), click **Rebuild rig**. The armature it creates holds metadata the export needs, so do not rename or re-parent its bones.
   - Or open the community **R6 IK + FK rig** instead. Its rest pose matches Studio 1:1 (v2.2+).
3. **Scene setup:** set the scene frame rate to **60** (or 30) before keying, and set the frame start and end to the clip's length. The add-on uses the scene range for length and the fps value to turn frames into seconds.
4. **Animate** in Pose mode (LocRot keying set or auto-key). Use IK for planted feet and hands on the weapon, FK for swings. Keep the rig object at 0,0,0 and never move it in Object mode for gameplay clips.
5. **Export:** click **Export animation**. On the IK rig, export the **InternalArmature**, not `_PrimaryArmature`, or only the head moves.
   - Clipboard: Studio plugin › Import Animation › paste.
   - File: export to `.rbxanim`, then bulk-import in Studio.
   - Live sync (fork v2.0+): edits in Blender update the Studio rig.
6. **Studio:** the plugin builds a KeyframeSequence on the rig. Set priority and loop, trim, add markers ([[Markers for Hitboxes and VFX]]), then publish under the group ([[Animation Priorities Blending and Layering in Roblox]]).

### Known issues (DevForum)
- **Every bone gets a pose on every keyframe**, including bones you never touched. Those keys freeze the joints and block locomotion layering. Disable unwanted tracks in the editor, or delete their poses, before publishing upper-body clips.
- Clips exported from the IK rig cannot be cleanly re-imported back onto it. **Keep the `.blend` as the source**, not the Roblox clip.
- The plugin does not support skinned meshes or Bones. R6 Motor6D rigs are fine.
- Motor6Ds must be direct children of their Part0.
- Blender version support swings with each release (reports of breakage on 4.3; the IK rig post lists 4.2+ and also "3.6 and up"). Pin one Blender version for the team.
- An error mentioning `partnames[-index]` means the add-on is out of date.

## Route 2: Animation Editor import (FBX or glTF)
- In the Animation Editor (now called the **Animation Clip Editor** in Roblox posts), select the rig, then **⋯ › Import** from a file.
- Since March 2026 it shares code with the 3D Importer, accepts glTF as well as FBX, imports every clip in a file (switch with **Load**), and auto-saves clips to `ServerStorage/RBX_ANIMSAVES`. A beta bug that turned clips 180° was fixed.
- Since August 2026: **Rig Scale** (match studs, or a custom factor; a stud is 0.28 m), **Rest Pose Source** (which track gives the rest pose; before it was always frame 0 of track 1), **Rig Type** (R15 or Custom), and **Track Selection**. There is no R6 rig type in the list; R6 clips go through "Custom" or the plugin route.
- Cascadeur's Roblox guide warns that this importer often **drops the last frame's pose**. Add one extra key at the end before export.
- It is sensitive to bone orientation, extra bones (prop handles), mesh presence, and mesh names that match bone names.
- Blender FBX export settings commonly given: apply all transforms, **Apply Scalings: FBX Unit Scale**, **Add Leaf Bones off**, **Bake Animation on**, and NLA Strips / All Actions off so only the intended action goes out. Old advice to set the scene scale to 0.01 is outdated (third-party guide citing staff).

## Route 3: 3D Importer
Imports `.fbx` or `.gltf/.glb` meshes with rig and skin data. Rig Type options are R15, Custom or No Rig. Animations on imported models are saved to AnimSaves automatically (August 2026). LihFolk measured problems on GLB: a 180° turn and the root pose written at the top level, where it is never applied. Use this for skinned monsters or weapons, not for R6 player clips.

## Frame rate, scale and root motion

| Issue | What happens | Fix |
|---|---|---|
| **Frame rate** | Roblox stores key times in seconds. A clip keyed at Blender's default 24 fps but assumed to be 60 (or the reverse) plays slow or fast, and frame-based marker plans drift | Set the scene to 60 fps (the vault's standard, [[Combat Animation Timing]]) before keying. After import, check the clip length in seconds |
| **Baked density** | One key per joint per frame. Each Pose is an instance; big libraries bloat memory | Use the add-on's frame step 2 only for slow clips. Thin in Styl (import cleans baked keys to about half a degree) or with Optimize Keyframes, then re-check contacts |
| **Easing** | Blender's Bezier curves are not sent as easing. You get Linear keys on every frame | Fine for playback. If you want to keep editing in Studio, thin to keys and re-ease there |
| **Scale** | Plugin route: the `.obj` comes out in studs, so 1 Blender unit = 1 stud. FBX route: unit mismatch gives giant or tiny translations | Do not rescale the rebuilt rig. On FBX, use Rig Scale or FBX Unit Scale |
| **Root motion** | The HumanoidRootPart's own pose is never applied (top-level pose). The plugin moves HRP motion onto its children; the HRP should stay anchored and still | Keep travel out of the clip and move the root in code ([[Root Motion vs Velocity in Roblox]]). For cutscenes only, travel can live on the Torso (the R6 RootJoint) |
| **Object-mode moves** | Moving the whole rig object does not export and misaligns the clip | Animate the root bones, not the object |
| **180° turns in one span** | The Animator may rotate the wrong way between keys | Baked per-frame data avoids it; after thinning, keep any span under about 120° (LihFolk) |
| **Constraints and drivers** | Not exported as such | Bake (the add-on samples evaluated poses each frame, so IK is baked) |

## Common mistakes
- Keying at 24 fps, then planning hitbox markers in 60 fps frames.
- Exporting `_PrimaryArmature` from the IK rig (only the head moves).
- Shipping an upper-body attack exported with poses on the legs, so the run cycle stops during swings.
- Moving the rig in Object mode or keying the HumanoidRootPart for a gameplay clip that the server also moves.
- Treating the published clip as the source. The `.blend` is the source; re-import is lossy.
- Mixing add-on versions between teammates, or upgrading Blender mid-project.
- Using the 3D Importer for R6 player clips and fighting axis fixes.

## Checklist
- [ ] Blender version and add-on version pinned and written down.
- [ ] Rig exported from the game's real R6 character (same joint names), or the IK rig v2.2+ with matching rest pose.
- [ ] Scene at 60 fps, frame range equals clip length, rig object at the origin.
- [ ] No HumanoidRootPart travel in gameplay clips. Travel planned in code.
- [ ] InternalArmature exported (IK rig).
- [ ] Imported into Studio; untouched joints removed for partial-body clips.
- [ ] Clip thinned (optional), contacts re-checked, last frame present.
- [ ] Priority, loop, markers set; published under the group; tested in a live server.

## Sources
- DevForum, Den_S, "Blender rig exporter/animation importer" (original plugin and add-on, steps, limitations, later replies recommending Cautioned's fork): https://devforum.roblox.com/t/blender-rig-exporter-animation-importer/34729
- DevForum, Aeresei, "R6 IK + FK Blender Rig" (v2.x features, InternalArmature export, clipboard/file/live sync, known issues): https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v222/3586405
- GitHub, revate/Blender-Animations-Plugin README (live sync, port 31337): https://github.com/revate/Blender-Animations-Plugin
- DevForum, "[Studio Beta] Animation Clip Editor: Improved Importing and glTF Support" (Jan 2026, GA March 2026): https://devforum.roblox.com/t/studio-beta-animation-clip-editor-improved-importing-and-gltf-support/4260501
- DevForum, "Animation Import Improvements" (4 Aug 2026; Rig Scale, Rest Pose Source, Rig Type, Track Selection): https://devforum.roblox.com/t/animation-import-improvements/4775593
- Roblox docs, 3D Importer: https://create.roblox.com/docs/studio/importer · Animation Editor: https://create.roblox.com/docs/animation/editor
- Cascadeur help, "Export to Roblox Studio" (last-frame issue, importer sensitivities): https://cascadeur.com/help/category/280
- Nilo guides (third party, sells a competing tool) on FBX export settings: https://nilo.io/articles/roblox-studio-fbx-import-settings
- LihFolk Vault V2 (read only): Moon Animator and Third-Party Tools; Animation Data from Blender to Roblox; Animation Editor Advanced
- Related: [[Combat Animation MOC]]
