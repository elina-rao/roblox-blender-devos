---
tags: [combat-animation, tools/animation, animation-editor, curve-editor, ik, markers, r6, roblox]
source_confidence: high for documented features (Roblox docs, Oct–Nov 2026); medium for IK details (current docs do not describe the Manage IK window); rule of thumb for combat advice
updated: 2026-11-05
---
# Roblox Animation Editor for Combat

> [!tldr]
> - The built-in **Animation Editor** (Roblox's 2026 posts call it the **Animation Clip Editor**) is free, always current with the engine, and writes exactly what the Animator plays. It is the reference for "what does Roblox actually support".
> - Default is **30 fps** (seconds:frames display). Change it in the timeline menu › **Frame Rate** to 60 to match the vault's timing tables.
> - **Easing styles**: Linear, Constant, CubicV2, Elastic, Bounce, with In/Out/InOut. That is the whole KeyframeSequence vocabulary every tool must export to.
> - **Curve Editor** converts the clip to a **CurveAnimation** (a format change, not a view). Choose **Quaternions** first if you want the motion kept exactly; **Euler is irreversible**.
> - **Animation events** (Show Animation Events › Edit Animation Events, name + optional parameter string) become markers read with `GetMarkerReachedSignal`. Hit and VFX timing should live here or in an equivalent tool marker.
> - Weak spots for combat: one rig at a time, no camera, no VFX preview, basic IK, slow posing on R6 (users ask for better local rotation).

## What it is good for in your project
- **Final fixes on any clip** from any tool: priority, loop, trimming, marker names, `End` keyframe, deleting stray leg poses.
- **Importing** FBX/glTF clips onto a rig ([[Blender to Roblox R6 Animation Pipeline]]).
- **Facial animation** (FACS) and **video capture** for R15 (not R6, see below).
- Learning: what you see here is closest to runtime behaviour.

## Interface essentials (Roblox docs)
- **⋯ menu**: Save / Save As, Import, Publish to Roblox, Set Animation Priority (Core … Action4), Optimize Keyframes.
- **Track list** with **Manage IK** button and add-track menu.
- **Timeline** menu: Timeline Unit, **Frame Rate**, show/hide Animation Events. Default length 1 s; type a new end time to extend.
- **Looping** button. Looping does not blend last key into first; duplicate the first key at the end.
- Right-click a key: Easing Style and Direction; Rename Key Keyframe (name the last one exactly `End` for default-animation replacements).
- **Save** writes a KeyframeSequence to ServerStorage (`RBX_ANIMSAVES`). Saved is not published, and ServerStorage does not replicate.

## Curve Editor
- Click the icon at the top-left of the timeline; confirm the conversion to CurveAnimation.
- **Before converting**, settings (gear) › **Default Rotation Type**: Quaternions keep the motion exactly; **Euler** (the default) can change motion near gimbal lock and **cannot be converted back**. Euler order is selectable (XYZ … ZYX); changing it on existing tracks changes the motion.
- Interpolation per key: **Linear** (default), **Constant**, **Cubic** (only mode with tangents). Euler keys have tangents on both sides; quaternion segments run 0→1 with start/end tangents. **Set Tangent to Zero** flattens one.
- **Generate Curve › Bounce/Elastic** replaces the in-between keys with a generated curve.
- Combat use: an overshoot-and-settle on a strike's follow-through from one key with a pulled tangent; an ease out of an anime hold without CubicV2's dead stop.
- Caution (LihFolk): if your runtime or tools read KeyframeSequences (custom players, bake tools, Styl import), converting breaks them. Styl can also export Curve, but the vault marks that publish/play path as untested ([[Styl Exporting and Publishing]]).

## Keyframe optimisation
- Automatic on curve promotion and facial animation: three or more equal consecutive keys reduce to the ends; tracks with only default values are deleted.
- **⋯ › Optimize Keyframes**: slider for the target key count; preview but no edits while open.
- Risks (LihFolk): contact holds removed (foot slide, soft impacts), long spans that flip, and a deliberately-keyed rest joint deleted so a lower layer shows through. Re-check contacts after optimising.

## IK in the editor
- Roblox docs (current) only say that **Manage IK** opens a window. Older docs and community descriptions mention Body Part vs Full Body modes, pinning parts, and respecting constraints (unverified on current builds).
- **R6 has no elbows or knees**, so any IK on R6 is just aiming a whole limb. It is a posing aid at best ([[Styl Limitations and Gotchas]] says the same about Styl's R6 IK).
- IK output is saved as FK rotations; between keys the hand drifts off the target. Add keys through contacts or use runtime `IKControl`.
- The `IKControl` docs page is about runtime IK, not the editor, and its examples use R15 rig attachments.

## Animation events (markers)
1. Timeline settings › **Show Animation Events**.
2. Scrub to the frame, open the event track, **Edit Animation Events**, add an event with a name and optional **Parameter** string.
3. Save. Copy/paste events to reuse them.
4. In code: `track:GetMarkerReachedSignal("Hit"):Connect(function(param) ... end)`. The parameter arrives as a string.

Use the project's marker vocabulary ([[Markers for Hitboxes and VFX]]). Remember the server does not get marker timing it can trust; markers drive client VFX and feel, the server uses its own timer ([[Hitbox Design]]).

## Importing and capture
- **Import** from FBX or glTF: Rig Scale, Rest Pose Source, Rig Type (R15 / Custom), Track Selection (August 2026). Details in [[Blender to Roblox R6 Animation Pipeline]].
- **Animation capture from video** (beta, File › Beta Features › Live Animation Creator): **R15 only**, one person, under 15 s, one stable shot, `.mp4/.mov`. Not usable for R6 directly; see [[Mocap and Retargeting for R6]].

## R6 combat workflow in the editor (rule of thumb)
1. Set Frame Rate to 60, length to the clip's planned frames ([[Combat Animation Timing]]).
2. Key the RootJoint (Torso) first for the line of action, then arms, then head ([[Posing and Silhouette on R6]]).
3. Set Constant on holds and anime snaps, CubicV2 Out into contacts ([[Anime Holds and Limited Animation on R6]]).
4. Leave leg tracks empty on upper-body variants.
5. Add events: `Hit`, `VFX_*`, `End`.
6. Set priority, loop off, publish under the group.

## Common mistakes
- Leaving the timeline at 30 fps and then reading 60 fps frame tables.
- Converting to curves with Euler on a shoulder-heavy swing (gimbal wobble, cannot go back).
- Running Optimize Keyframes and not re-checking the hit pose.
- Expecting the saved KeyframeSequence to play in a live server without publishing.
- Making a loop without duplicating the first key at the end.
- Using video capture for R6 (it is R15-only).

## Checklist
- [ ] Frame rate 60; length trimmed.
- [ ] Easing only from the five supported styles; holds Constant.
- [ ] Events named to code; parameter strings documented.
- [ ] Rotation type chosen before any Curve Editor use (or stay on KeyframeSequence).
- [ ] Priority set; `End` key named if replacing a default animation.
- [ ] Published under the group; ID recorded; live-server test.

## Sources
- Roblox docs, Animation Editor (30 fps default, menus, easing, priorities, looping, optimisation, publishing): https://create.roblox.com/docs/animation/editor
- Roblox docs, Curve Editor: https://create.roblox.com/docs/animation/curve-editor
- Roblox docs, Animation events: https://create.roblox.com/docs/animation/events
- Roblox docs, Inverse kinematics (IKControl, runtime): https://create.roblox.com/docs/animation/inverse-kinematics
- Roblox docs, Animation capture: https://create.roblox.com/docs/animation/capture
- DevForum, "Animation Import Improvements" (Aug 2026): https://devforum.roblox.com/t/animation-import-improvements/4775593
- LihFolk Vault V2 (read only): Animation Editor Advanced; Animation Editor Workflow
- Related: [[Animation Tools Compared - Styl Moon Blender Editor]], [[Combat Animation MOC]]
