---
tags: [combat-animation, tools/animation, moon-animator, plugin, vfx-timing, camera, export, r6, roblox]
source_confidence: medium-low (no official documentation; community DevForum guides and threads from several plugin versions; Moonlite runtime docs via search summary; menu names drift)
updated: 2026-11-05
---
# Moon Animator 2 Workflow

> [!tldr]
> - **Moon Animator 2** (by xSIXx, paid, Creator Store) is the long-standing standard Studio animator in battlegrounds dev. Its big idea: **one timeline that can key any instance** (rigs, parts, the camera, lights, GUI and arbitrary properties), so it is strong for cutscenes, multi-rig choreography and VFX timing.
> - **Only rig (Motor6D) motion becomes a Roblox animation.** **Export Rigs** writes a KeyframeSequence per rig into the rig's `AnimSaves`; you then right-click › Save to Roblox. Camera, CFrame, scale and property tracks **do not export as clips**: they need a script or a runtime player (for example the community **Moonlite** player) reading Moon's save.
> - Moon's project save is a **StringValue (plus folders) in `ServerStorage.MoonAnimator2Saves`**, the ".xsixx" file format. It is not playable. Back it up; it is your editable source.
> - For an R6 PvP game: use Moon for **ults and grabs with camera**, and treat its VFX/particle keys as **preview only**. In game, drive VFX from **named markers** ([[Markers for Hitboxes and VFX]]).

## Components (community guide)
| Launcher | Use |
|---|---|
| Moon Animator | The timeline |
| File Explorer | Opens, renames and organises Moon files |
| Character Inserter | Test characters (pick R6). Better: animate a clone of your real game character |
| Easy Weld | Welds and joins parts; used to attach a weapon handle to a hand with a Motor6D so it can be animated |

## Core workflow
1. **New file**: File › New Animation, name it.
2. **Add items**: click **+**, select a model or instance, confirm. Add every rig, prop and the camera you need. **Rigs must have different names** or the second will not add (common report for two-rig scenes, [[Paired Grab Animations]]).
3. **Key rigs**: select a joint and rotate it; auto-key records the change. Add manual keys for holds. Joint keys are automatic; **CFrame and camera tracks need manual keys**.
4. **Easing**: per keyframe (select key, pick style and direction). Moon offers more styles than Roblox's `PoseEasingStyle` (Linear, Constant, CubicV2, Elastic, Bounce). On export, styles the enum cannot express have to be approximated or baked. Check the exported poses (LihFolk, unverified detail).
5. **Timeline tools**: Animation Settings (length, loop), Edit Item (enable a marker track or property tracks), Group/Ungroup keys, **Mirror** (left/right swap), **Looper**, **Time Stretch** (retime a selection), **Wiggler** (wave noise between two keys, handy for shake).
6. **Markers**: Edit Item › enable the marker track, then add markers at the frame (the guide's shortcut is Numpad *). Markers and keyframe events carry into the exported KeyframeSequence and fire `GetMarkerReachedSignal` in game.
7. **Camera**: add the camera as an item and key its CFrame and FOV. There is also a subtitles track (constant easing). The guide suggests FOV of about 20–50 for cinematic shots.
8. **Save** (Moon file) often. **Export Rigs** when the clip is ready.

## Exporting
| What | How | Result |
|---|---|---|
| Rig animation | **Export Rigs** (older builds: Export All) | A KeyframeSequence in `<Rig>.AnimSaves` (older builds wrote to `ServerStorage.MoonAnimatorExport`) |
| Publish | Right-click the KeyframeSequence › **Save to Roblox** (wording varies: "Export to Roblox") | An asset ID. Pick the group as creator for a group game |
| Camera | Camera exports as a **folder of CFrame values, one per frame**, relative to a reference part (60 fps by default per DevForum) | Needs a script: `Camera.CFrame = ref.CFrame * frame.Value`, or convert to keys ([[Cinematic Camera for Ultimates]]) |
| Part CFrame, scale, other properties | Not exportable as a clip | Script it, or play the Moon save with a runtime player |
| Moon save | Automatic on Save | StringValue + folders in `ServerStorage.MoonAnimator2Saves` |

Workarounds from DevForum:
- To animate a prop as a clip, give it an `AnimationController` + `Animator` and Motor6D joints so Moon treats it as a rig.
- Export Rigs doing nothing on a model you move as a whole usually means **no root part to reference**. Add a root part and joint everything to it.
- One team that needed scale and other tweened values shipped the **Moon save** (moved out of ServerStorage) and wrote their own player that normalises positions relative to a model.
- **Moonlite** (community, by a third party) is a lightweight runtime player for Moon 2 sequences. Its docs say the save must be moved out of ServerStorage to play on clients. Check which track types it supports before relying on it (docs could not be fetched today).

## Strengths for VFX timing
- **Keys properties of any instance** on the same timeline as the rig: Transparency, Color, Size, light Brightness, Beam width, particle settings. You can line up a slash mesh fade with the swing frame by eye, with the camera in place.
- Multi-rig plus camera plus props in one scene gives you exact frame relationships for ults ([[Ultimate Animation Workflow]]).
- Wiggler and Time Stretch make quick camera shake and retiming.

The catch: **those property keys only exist inside Moon** unless you ship a runtime player. A DevForum thread reports a ParticleEmitter `Emit()` key that fired only after the animation ended instead of on its frame, with no resolution. The answers in particle threads all say the same thing: **put a named marker on the frame and emit from code** on `GetMarkerReachedSignal`. Some teams generate a module that maps marker names to effect functions. Use Moon's VFX keys as a timing sketch, then copy the frame numbers into markers. Third-party VFX timeline plugins (for example "Arc") also claim Moon project sync; unverified.

## Pitfalls
- **Assuming the camera or VFX is in the published animation.** Only Motor6D poses, priority, loop and markers are.
- **Unofficial "free Moon" builds** (modified copies on GitHub) need local install and patching. A plugin has full access to your place; this is a security risk and unfair to the author (LihFolk). Buy the official listing.
- **Character Inserter rig ≠ game rig.** Clips bind by joint name; translations are in studs. Animate a clone of your actual R6 character with weapon welds as in game ([[Weapon Rigging on R6]]).
- **Deleting limbs to stop them animating** also stops the clip from keying them. For upper-body clips, leave leg tracks unkeyed instead ([[Animation Priorities Blending and Layering in Roblox]]).
- **Per-frame camera playback that assumes 60 fps** drifts on other frame rates. Sample by time.
- **Moon 1 files** do not open cleanly in Moon 2.
- **Frame rate**: Moon's default timeline fps is not documented in sources found today (unverified). Check Animation Settings and keep 60 fps to match the vault's timing tables ([[Combat Animation Timing]]).
- **Clip size**: exported clips with eased curves may be baked dense. Thin before shipping large libraries.

## Common mistakes
- Shipping a Moon-only property track and seeing nothing in game.
- Two dummies both named "Dummy" in a grab scene.
- Emitting particles from Moon keys in game instead of markers.
- Publishing to a personal account for a group game.
- Not backing up `MoonAnimator2Saves` (it lives in the place; a bad save or a deleted folder loses every editable source).

## Checklist
- [ ] Official Moon Animator 2 from the Creator Store.
- [ ] Rigs are clones of the game's R6 character, uniquely named, weapons jointed with Motor6D.
- [ ] Timeline at 60 fps; length trimmed; loop off for attacks.
- [ ] Markers named to match the game's handlers (`Hit`, `VFX_*`, `End`).
- [ ] Export Rigs → AnimSaves → Save to Roblox under the group; IDs recorded.
- [ ] Camera and property tracks either converted to keys for a sequencer or played by a tested runtime player.
- [ ] Moon saves backed up outside the place (Save to File).
- [ ] Tested in a live server.

## Sources
- DevForum, "Getting Started with Moon Animator 2 - [Unofficial]" (components, keying, timeline tools, markers, camera, pitfalls): https://devforum.roblox.com/t/getting-started-with-moon-animator-2-unofficial/476330
- DevForum, "How to Export Using Moon Animator 2" (Save → AnimSaves → publish): https://devforum.roblox.com/t/how-to-export-using-moon-animator-2/2092413
- DevForum threads on saves exported as StringValues and Export Rigs/Export All: https://devforum.roblox.com/t/moon-animator-wont-export-to-keyframevalue-files-and-i-have-no-idea-how-to-use-these-stringvalues-and-folders/2864527 · https://devforum.roblox.com/t/how-to-export-moon-animator-animation-to-roblox-animation/1996677
- DevForum, camera exports as CFrame folders: https://devforum.roblox.com/t/how-do-i-export-camera-animations-in-moon-animation-suite/772850 · https://devforum.roblox.com/t/camera-animations-for-cutscenes-and-gameplay/1181691
- DevForum, particle emit timing and marker workaround: https://devforum.roblox.com/t/moon-animator-particle-emit-doesnt-work-properly/2228038 · https://devforum.roblox.com/t/moonanimator2-playing-particles-in-game/4020012
- Moonlite runtime player (npm @rbxts/moonlite; page returned 403, facts from search summary): https://www.npmjs.com/package/@rbxts/moonlite
- DevForum, "Arc | A VFX Animation Plugin": https://devforum.roblox.com/t/arc-a-vfx-animation-plugin/4903133
- LihFolk Vault V2 (read only): Moon Animator and Third-Party Tools
- Related: [[Animation Tools Compared - Styl Moon Blender Editor]], [[Combat Animation MOC]]
