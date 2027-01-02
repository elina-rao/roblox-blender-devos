---
tags: [vfx, post-processing, bloom, atmosphere, colorcorrection, sunrays, depth-of-field, lightemission, neon, roblox]
source_confidence: medium (effect behaviour from creator-docs YAML read 2026-11-05; bloom-above-1 and atmosphere-on-particles behaviour unverified; numbers rule of thumb)
updated: 2026-11-05
---
# Post-processing and VFX Interaction

> [!tldr]
> - **Bloom is the multiplier on every VFX decision.** It makes colours above `Threshold` glow. Additive particles (`LightEmission` 1) with `Brightness` above 1 and `LightInfluence` 0 push past the threshold, and so do Neon parts. Pick the bloom settings **first** and tune every effect against them.
> - Docs: Threshold 1 = only pure white blooms, 0 = everything blooms. LihFolk recommends 1.5 to 2 so only over-bright VFX glow, but the docs describe no value above 1. **Test it in Studio before you rely on it.**
> - **Multiple `BloomEffect` and `ColorCorrectionEffect` instances compose** (their effects stack) **[Docs]**. A world grade in `Lighting` and a hit-flash grade on the camera add together. They don't overwrite each other, but they can double up.
> - `Atmosphere` lowers contrast with distance and toward the sun (`Haze`, `Glare`). At 10 to 30 studs the fight barely changes, but heavy haze greys out far telegraphs and projectiles. Keep combat regions at Density ≤ 0.45.
> - Gameplay never gets `DepthOfFieldEffect`. `SunRaysEffect` is set dressing and may not render on low-end devices **[Docs]**. `ColorGradingEffect` must sit in `Lighting`, and only the most recently parented one applies **[Docs]**.

Labels: **[Docs]** · **[LihFolk]** · **[Rule of thumb]** · **[Unverified]**.

## 1. The six effects and their VFX job

| Effect | Key properties **[Docs]** | Where | Combat use | Watch out |
|---|---|---|---|---|
| `BloomEffect` | `Intensity` (how strongly bright colours add to themselves), `Size` (radius in px; 0 removes the bleed), `Threshold` (0 to 1 described) | Lighting (world) | glow on VFX cores, Neon blades, crystals | "similar to applying Neon to everything, including the Sky". A low threshold makes white walls and the sky glow |
| `ColorCorrectionEffect` | `Brightness`, `Contrast` (<0 reduces, >0 increases), `Saturation` (-1 grey), `TintColor` (multiplies) | world base in Lighting; feedback on the camera | region grade; hit pulses; impact frames ([[Impact Frames and Screen Effects]]) | instances **compose**, so a -0.1 world saturation plus a -1 impact frame goes past grey (harmless) but a world +0.1 contrast plus a +3 flash is harsher than you tested |
| `ColorGradingEffect` | `TonemapperPreset` (`Default`, `Retro`) | **Lighting only** | none in combat; Retro mutes colour and contrast | only the most recently parented one applies; extras are ignored |
| `BlurEffect` | `Size` | camera | dash and launch bursts, menus ([[Screen Effects]]) | blurs the 3D view only, not UI |
| `DepthOfFieldEffect` | `FarIntensity`, `FocusDistance`, `InFocusRadius`, `NearIntensity` | camera, cutscenes only | ultimate cut-ins ([[Cinematic Camera for Ultimates]]) | "may render differently on low-end devices"; in gameplay one fighter is always soft |
| `SunRaysEffect` | `Intensity` (opacity, toward 1 more visible), `Spread` (keep 0 to 1; outside is undefined) | Lighting | dusk arenas only, sun in frame | "may not render on low-end devices"; looking into rays lowers VFX contrast |

All effects work only while `Enabled` and parented to `Lighting` or `Workspace.CurrentCamera`. Some don't appear at a low Studio **Editor Quality Level**, so author at max and test at min **[Docs]**.

## 2. Bloom, LightEmission and Neon

How each VFX source reaches bloom:

| Source | Gets above the threshold when | Control |
|---|---|---|
| ParticleEmitter / Beam / Trail, `LightEmission` 1, `LightInfluence` 0 | `Brightness` > 1 (Beams and Trails accept up to 10000) and stacking: overlapping additive particles add up | `Brightness` per layer by screen area ([[Color and Value for Readable VFX]]) |
| Same with `LightEmission` 0 | rarely; alpha-blended colour stays ≤ its `Color` × `Brightness` | use for solid dark layers that must *not* bloom |
| Neon `BasePart` / MeshPart | always fairly bright; glows more at lower `Transparency` | colour value: a mid-saturated Neon blooms less than pure white Neon |
| `PointLight` from an impact | lights the floor; a hot spot can bloom if `Brightness` is high and the floor is light | keep `Brightness` 1 to 3; `Range` sets the size, `Brightness` does not **[Docs]** |
| White world parts in sun | bloom if the threshold is too low | threshold up, or off-white materials |

### Threshold above 1: an open question
- Docs describe Threshold 0 to 1, with 1 meaning only pure white blooms.
- LihFolk (rule of thumb from a reference combat project) sets **1.5 to 2** so "only deliberately over-bright effects glow" and white walls stop glowing. This assumes over-bright HDR particle colour exceeds 1.0 before bloom.
- **Test (5 minutes):** a white SmoothPlastic wall in full sun, a Neon part, and an emitter at `Brightness` 5. Step Threshold 0.9, 1, 1.5, 2. If the wall stops blooming above 1 while the emitter still glows, the LihFolk value works. If nothing changes above 1, the value is clamped, so keep 0.95 to 1 and make walls off-white. Record the result in [[API Facts Checked]].

### Starting bloom per region (rule of thumb)

| Region | Intensity | Size | Threshold | Note |
|---|---|---|---|---|
| Day arena | 0.6 to 1 | 24 to 40 | 1 (try 1.5 after the test) | VFX-only glow |
| Dusk | 0.7 | 32 | 1 | warm sky may bloom at the horizon; that's fine |
| Night | 0.8 | 30 | 0.9 to 0.95 | lanterns and Neon glow; that's the reward of night |
| Depths / dungeon | 1 | 30 | 0.9 | bioluminescent props; **scale VFX brightness down** (see 4) |

Reasoning: if bloom changes per region but VFX `Brightness` doesn't, the same move looks twice as strong in one arena. Either keep bloom constant game-wide (simplest; LihFolk advises choosing it first) or pair each region's bloom with a VFX brightness scale.

## 3. Atmosphere vs VFX contrast

- `Density` adds air "particles" that obscure objects and terrain with distance; `Haze` adds haziness toward the horizon; `Glare` adds the sun's glow onto sky and world (needs Haze > 0) **[Docs]**.
- At duel range (10 to 30 studs), Density 0.3 to 0.4 barely changes VFX. At 60 to 120 studs, where projectiles, ultimates and approaching enemies show, hazy air **lowers their contrast toward the atmosphere colour** **[Rule of thumb]**.
- Whether particles and beams are hazed the same way as parts isn't stated in the docs **[Unverified]**. Test it: an emitter and a part side by side at 150 studs, Density 0.5.
- `Glare` plus looking toward the sun (and `SunRaysEffect`) brightens the whole background, which hurts **additive** VFX most: additive light on a bright background has nothing to add to. Bake the dark layer into important telegraphs ([[Color and Value for Readable VFX]]), or face the arena's main fighting axis across the sun, not into it.
- Rule of thumb for combat regions: Density ≤ 0.45, Haze ≤ 1.5, Glare ≤ 0.5. Save heavier fog for travel zones or horror areas where nobody parries.
- Fog properties (`FogStart`, `FogEnd`) are ignored while an Atmosphere exists **[Docs]**. Pick one.

## 4. Exposure and environment scales vs VFX

| Property | Effect on world | Effect on VFX | Use |
|---|---|---|---|
| `ExposureCompensation` (-5 to 5) | biases exposure before tonemapping; +1 = 2× | probably brightens unlit VFX too, since it is a whole-frame bias **[Unverified]** | lift dark sets; recheck the bloom blow-out after |
| `EnvironmentDiffuseScale` | sky-derived ambient on surfaces | none on `LightInfluence` 0 VFX | soft fill; lower `Ambient` when raising it **[Docs]** |
| `EnvironmentSpecularScale` | sky reflections on smooth and metal surfaces | Neon and glass props pick up sky; particles don't | low (0 to 0.1) in toon arenas, so plastic floors don't flare behind effects |

**Per-region VFX brightness scale.** Unlit VFX keep their absolute brightness, so their relative brightness flips between bright and dark regions. Store `VFXBrightnessScale` (for example 1.0 day, 1.1 snow, 0.8 night, 0.7 depths) as a region attribute, and have the effect player multiply `Brightness` at emit ([[Building an Effect Library]]). Telegraph layers keep a floor (never below 0.8) so they stay readable.

## 5. Ownership and stacking

- **World layer** (one owner: the region preset switcher in [[Arena Lighting Presets]]): `Lighting` properties, Atmosphere, a world `BloomEffect`, a world `ColorCorrectionEffect`, SunRays.
- **Feedback layer** (one owner: the camera grade stack in [[Screen Effects]]): a camera `ColorCorrectionEffect`, `BlurEffect`, DOF for cutscenes.
- Because CC instances compose, the two layers don't fight. Still, **ultimates and domains own both layers** while they run: set a lock flag so the region switcher steps aside, then hand back ([[Ultimate VFX Escalation]]).
- One `ColorGradingEffect` at most, in Lighting.

## Common mistakes

- Bloom tuned last, after 40 effects were authored against no bloom (or Studio at low quality, where bloom may not show).
- A low threshold that makes white floors, the sky and the UI-coloured parts glow behind every fight.
- Region bloom raised for night without lowering VFX brightness, so night fights become white blobs.
- Heavy Atmosphere in a PvP arena; projectiles fade into the air.
- DOF left on after a cutscene. Tie its lifetime to the cutscene's cleanup.
- Two ColorGradingEffects, one silently ignored.
- Treating CC instances as exclusive when they compose (double contrast on impact frames).

## Checklist

- [ ] Bloom chosen first; the threshold-above-1 test run and recorded.
- [ ] Every effect checked with bloom on, at Editor Quality Level max and min.
- [ ] Dark layers on telegraphs use `LightEmission` 0 so they never bloom away.
- [ ] Combat regions at Density ≤ 0.45; the main fight axis is not into the sun.
- [ ] Per-region `VFXBrightnessScale` with a floor for telegraphs.
- [ ] World layer and feedback layer each have one owner; ultimates lock both.
- [ ] No DOF or SunRays dependence for gameplay.

## Sources

- creator-docs BloomEffect.yaml (Threshold 0/1 meanings, composes, Neon-like), ColorCorrectionEffect.yaml (composes), ColorGradingEffect.yaml (Lighting only, last parented), SunRaysEffect.yaml (may not render on low-end, Spread 0 to 1), DepthOfFieldEffect.yaml (low-end differences), Atmosphere.yaml, Lighting.yaml (ExposureCompensation), read 2026-11-05: https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- Roblox docs, Post-processing effects: https://create.roblox.com/docs/environment/post-processing-effects
- Roblox docs, Atmospheric effects: https://create.roblox.com/docs/environment/atmosphere
- Roblox docs, Particle emitters: https://create.roblox.com/docs/effects/particle-emitters
- LihFolk Vault V2: Atmosphere Sky Clouds and Post-Processing (bloom thresholds, grade stack) · Stylized Lighting Recipes (dark-zone rebake: emissive 1.1 to 1.9) · Light Sources and Shadows

Related: [[Anime PvP VFX MOC]] · [[Lighting for Combat Readability]] · [[Arena Lighting Presets]] · [[Graphics Quality and VFX Scaling]] · [[Color and Value for Readable VFX]] · [[Impact Frames and Screen Effects]] · [[Screen Effects]]
