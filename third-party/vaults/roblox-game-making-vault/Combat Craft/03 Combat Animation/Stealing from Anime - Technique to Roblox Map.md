---
tags: [combat-animation, anime, sakuga, styl, vfx-forge, camera, impact-frames, smears, stepped-keys, roblox, r6]
source_confidence: medium (anime techniques from the library sources; Styl and Forge features from this vault's plugin notes; Roblox APIs from the docs as summarised in this vault; the Luau sketch is untested)
updated: 2026-11-05
---
# Stealing from Anime - Technique to Roblox Map

> [!tldr]
> - The synthesis of the [[Anime Fight Scene Library]]: the **14 techniques that recur** across 22 famous fights, ranked by how often they appear, and how to build each on R6 with **Styl**, **VFX Forge** and **camera code**.
> - Top five, in order of payoff for an anime PvP game: **(1) wide-spaced smear + held contact pose**, **(2) 1-3 impact frames on hit-confirmed finishers**, **(3) simplified-shape debris and smoke** (Yutapon cubes, spherical smoke), **(4) timing that switches between stepped and smooth inside one move**, **(5) orbit and three-cut camera moves around a clash**.
> - The rule that ties them together: **stepped and held for committed beats, smooth for anything the player still controls**. Bodies may step; the camera, capes and VFX keep moving (Spider-Verse, Kill la Kill).
> - Every screen-level effect is **local** (attacker, victim, nearby), respects the reduce-flashing and shake settings, and never touches server timing.

Labels: **[Library]** seen in the scene list · **[Vault]** from another note here · **[Rule of thumb]** · **[Untested]**.

## 1. Recurring techniques, ranked

Count = how many of the 22 library scenes show the technique in their documented notes or clip tags **[Library]**. Smears and debris appear in tags on almost every scene, so the ranking also weighs how much each one changes the feel.

| Rank | Technique | Scenes (examples) | Where in a kit |
|---|---|---|---|
| 1 | Smear on the fastest frame, then a held contact pose | 20+ (S01, S04, S10, S21) | Heavies, finishers, ult strikes |
| 2 | Impact frames (B&W, inverted, silhouette) | 8+ (S04, S07, S08, S09, S15) | Hit-confirmed finishers and ults only |
| 3 | Simplified-shape debris (cubes) and smoke (spheres, puffs) | 15+ (S04, S06, S07, S11, S16) | Slams, heavies, wall hits |
| 4 | Stepped/smooth timing switches inside one move | S16, S17, S20, S21 | Ultimates, awakenings, taunts |
| 5 | Orbit, rotation and fake-orbit cuts around a clash | S07, S08, S12, S15, S19 | Clashes, grabs, ult cinematics |
| 6 | A long hold or calm beat next to chaos | S04, S08, S15, S17 | Ult climax, awakening reveal |
| 7 | Zigzag lightning and beams | S03, S04, S09 | Lightning element, auras |
| 8 | Element ribbons with outlines (water, fire) | S12, S22 | Element kits |
| 9 | Off-model stretch / victim deformation | S01, S02, S05, S06 | Comedic or brutal finishers |
| 10 | Lighting or grade switch for the action beat | S08, S15 | Ult start, domains |
| 11 | Environment swap / animated destruction | S08, S11 | Domains, top-tier ults |
| 12 | Push toward the lens (perspective punch) | S15, S16 | Ult strike, Obari-style finisher |
| 13 | Music drop to SFX only | S03 | Finishers |
| 14 | Real martial style per element | S22 | Kit identity, footwork |

## 2. Technique to implementation map

| Technique | Styl (animation) | VFX Forge / VFX | Camera code / Roblox API | Cost |
|---|---|---|---|---|
| **Smear + held contact** | One stretched key on the release frame, **Constant** in and out; contact pose held 6-20 frames with tiny drift ([[Styl Easing and Graph Editor]]) | Mesh VFX smear crescent: `Start` thin, `End` wide, `EffectDuration` 0.05-0.08 s ([[VFX Forge Mesh VFX]], [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]]) | Hit-stop via `AnimationTrack:AdjustSpeed` then catch up ([[Hit-Stop and Impact Frames]]) | Low |
| **Impact frames** | A held, high-contrast pose during the frames | Forge **Screen Effect** part for line overlays (check the 1.4.5 bug in [[VFX Forge Gotchas and Version Differences]]) | `ColorCorrectionEffect` Saturation -1 / Contrast ±, `Highlight` black/white swaps, 1-3 rendered frames, tween back ~0.3 s ([[Impact Frames and Screen Effects]]) | Low; gate by setting |
| **Yutapon-cube debris** | Victim lands on the debris marker | Forge `Shockwave` attachment → `Debris` folder with a **cube** template Part; `Rings` for the crater ([[VFX Forge Shockwaves Shake and Screen Effects]]); Styl VFX Creator also has debris and craters ([[Styl VFX, Sound Events and Markers]]) | Server sends `(position, normal, tier)`; client builds from a pool ([[Ground Debris and Craters]]) | Medium; cap count |
| **Spherical / puff smoke** | - | Mesh VFX spheres with a two-tone cel texture, scale up and fade; or flipbook puffs pushed along the strike direction | - | Low-medium |
| **Kutsuna zigzag lightning** | Aura loop with irregular (dropped) keys | Beams with zigzag texture, `TextureSpeed` high, short life; Forge v2 `LightningBolt` ([[VFX Forge Beams Beziers and Lightning]]) | Re-roll beam attachments every 2-3 frames | Low |
| **Stepped ↔ smooth switch** | Mix **Constant** keys (every 5 frames = twos, 7-8 = threes) and smooth keys in one clip; export Baked or Curve so eases survive ([[Styl Exporting and Publishing]]) | VFX keep smooth timing | Optional runtime stepping (section 3) | Free |
| **Orbit / three-cut fake orbit** | Pose the subject to read from 3 angles | - | Camera sequencer keys relative to a frozen anchor; `cut` keys 20-30° apart, 0.1-0.15 s each ([[Cinematic Camera for Ultimates]]); or a Styl camera track ([[Styl Camera Tracks and Shake]]) | Free |
| **Long hold / calm beat** | Hold 0.5-1.5 s inside a locked cinematic; animate only cape/head | Aura and specks keep moving; PointLight sweep | Slow push-in, FOV 40-50 | Free |
| **Element ribbon with outline** | Strike arcs that the ribbon can follow | Beam crescent or ribbon mesh with flat body + dark edge; scrolling texture ([[Slash and Arc VFX]], [[Scrolling Textures for Beams and Meshes]]) | - | Low-medium |
| **Victim deformation** | Victim clip: over-rotated Neck, squashed pose for 1-2 drawings | Optional face decal swap | - | Free; finishers only |
| **Lighting/grade switch** | - | Moving PointLight on the fighters | `ColorCorrectionEffect` Contrast up, Brightness down for the ult; restore on end ([[Lighting for Combat Readability]]) | Free |
| **Environment swap / destruction** | - | Forge rock `Lines` and debris; client-side breakable chunks ([[Wall Breaks and Map Damage VFX]]) | Hide the swap behind a 1-1.5 s flood or wipe; restore after ([[Ultimate VFX Escalation]]) | High; top-tier only |
| **Push toward the lens** | RootJoint twist so the fist or blade points at the camera; last 3 frames move toward the lens ([[Posing and Silhouette on R6]]) | Radial speed lines centred on the fist | FOV narrow (35-45), camera close, small forward dolly | Free |
| **Music drop** | - | - | Duck the music bus to silence for the climax ([[Combat Mix and Priority]]) | Free |
| **Martial style per element** | Separate stance, footwork and kick sets per element ([[Fists and Martial Arts]]) | Trail on the striking limb during the active window | Wides that frame both fighters | Animation time |

## 3. Runtime stepping for cinematics (sketch)

> [!warning] Untested sketch
> Written against the documented `AnimationTrack` API (`AdjustSpeed`, `TimePosition`, `Length`) and `RunService.RenderStepped`. Not run in Studio. Prefer authoring Constant keys in Styl; use this only to step an existing smooth clip during a local cinematic. Client-only, never on the server.

```lua
--!strict
local RunService = game:GetService("RunService")

-- Plays `track` stepped at `drawingsPerSecond` (12 = on twos, 8 = on threes at 24 fps).
-- Returns a stop function. The track's own speed is set to 0 and restored at the end.
local function playStepped(track: AnimationTrack, drawingsPerSecond: number): () -> ()
	local elapsed = 0
	local step = 1 / drawingsPerSecond
	track:Play(0) -- no fade: a fade would smear the first held drawing
	track:AdjustSpeed(0)
	local conn: RBXScriptConnection
	local function stop()
		if conn then conn:Disconnect() end
		if track.IsPlaying then track:AdjustSpeed(1) end
	end
	conn = RunService.RenderStepped:Connect(function(dt: number)
		elapsed += dt
		local stepped = math.floor(elapsed / step) * step
		if stepped >= track.Length then
			track.TimePosition = track.Length
			stop()
			return
		end
		track.TimePosition = stepped
	end)
	return stop
end

return playStepped
```

Notes **[Rule of thumb]**:
- **Unverified:** whether `GetMarkerReachedSignal` fires when `TimePosition` is set directly (a seek) is not confirmed; seeks may skip markers. Test it, or fire cinematic VFX from the same stepped clock (compare `stepped` against your marker times). Either way, keep markers on key poses, not between them.
- Keep the camera sequencer, capes and VFX on real time. Only the body steps (Spider-Verse rule).
- Gameplay timing (hitboxes, damage) stays on the server's clock ([[Server-side Animation Markers and Clip Timing]]).

## 4. Recipes: three steals per move type

| Move type | Animation steal | VFX steal | Camera steal | From |
|---|---|---|---|---|
| Heavy punch | Distorted coil, smear, held contact | Spherical smoke along the path, cube debris | Trauma kick + 2-frame still | S06, S04 |
| Sword clash | Both blades bounce back | Sparks + dust at feet | Low close, cut to wide on knockback | S14, S18 |
| Element clash | Recoil on both fighters | Two-element collision, hot core | Three-cut fake orbit | S07 |
| Teleport / swap | Snap between poses, no in-between | Afterimage at the old spot | Hard cut on the clap SFX | S09, S21 |
| Grapple / mobility | Body along the arc tangent | Wind streaks + trail | Camera rides the arc, FOV by speed | S19 |
| Ultimate strike | Threes wind-up, ones strike, long hold | Kanada flare, impact frames, colour burn | Low hero shot, push to lens, wide aftermath | S15, S16 |
| Domain / awakening | Calm walk, slowed | Flood wipe, environment swap, grade change | Slow 360° orbit | S08, S11 |
| Finisher | Victim deformation 1-2 frames | Black lightning, inverted frame | Music drop, hold | S02, S09, S03 |

## Common mistakes

- Stepping M1s, blocks or dashes. Players feel it as lag ([[Anime Holds and Limited Animation on R6]]).
- Stepping the camera along with the body. The camera stays smooth.
- Exporting Styl clips as "Keys only", which turns eases into Linear and can break Constant/smooth mixes. Use Baked or Curve.
- Debris as dense particle clouds. Cubes and spheres from a pool are cheaper and read better.
- Impact frames for every client in the server, or with no reduce-flashing option ([[Combat Controls Accessibility and Device Fairness]]).
- Destruction that is not restored, or that happens on the server.
- Stealing a technique from a scene without converting 24 fps timing.

## Checklist

- [ ] Each move lists its reference scene and its three steals.
- [ ] Stepped keys only after the commit point; smooth when control returns.
- [ ] Hit and VFX markers sit on key poses.
- [ ] Debris and smoke use pooled shapes; counts capped per graphics tier ([[Graphics Quality and VFX Scaling]]).
- [ ] Screen effects are local, short, and respect flash and shake settings.
- [ ] Cinematic lighting, grade and camera are restored on end, death and interrupt.

## Related

[[Anime Fight Scene Library]] · [[Anime Fight Scene Library - TV Series]] · [[Anime Fight Scene Library - Films and Studio Styles]] · [[Sakuga Techniques Glossary for Game Animators]] · [[Anime Fight Cinematography]] · [[Ultimate Move Staging]] · [[Cinematic Camera for Ultimates]] · [[Impact Frames and Screen Effects]] · [[Combat Animation MOC]]

## Sources

- The scene sources listed in [[Anime Fight Scene Library]], [[Anime Fight Scene Library - TV Series]] and [[Anime Fight Scene Library - Films and Studio Styles]].
- CG Spectrum on Spider-Verse stepping, smears and echoes: https://cgspectrum.com/blog/spider-man-into-the-spider-verse-how-they-got-that-mind-blowing-look
- Animetudes on neo-Kanada timing and effects: https://animetudes.com/2021/07/02/gainax-and-the-neo-kanada-renaissance/
- Sakugabooru tag wiki (Yutapon cubes, Kutsuna lightning, impact frames): https://www.sakugabooru.com/wiki/show?title=yutapon_cubes
- Roblox Creator Docs: AnimationTrack https://create.roblox.com/docs/reference/engine/classes/AnimationTrack ; ColorCorrectionEffect https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect ; Highlight https://create.roblox.com/docs/reference/engine/classes/Highlight
- Vault plugin notes: [[Styl Easing and Graph Editor]], [[Styl Camera Tracks and Shake]], [[VFX Forge Mesh VFX]], [[VFX Forge Shockwaves Shake and Screen Effects]], [[VFX Forge Beams Beziers and Lightning]].
