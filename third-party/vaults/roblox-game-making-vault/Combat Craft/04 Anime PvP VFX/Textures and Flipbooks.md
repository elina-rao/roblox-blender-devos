---
tags: [vfx, textures, flipbook, particles, krita, photoshop, embergen, blender, roblox]
source_confidence: medium-high (flipbook limits from the Roblox docs; authoring workflow from tutorials and rule of thumb)
updated: 2026-11-05
---
# Textures and Flipbooks

> [!tldr]
> - Paint VFX textures **white or greyscale on transparent**, and tint them in engine with `Color`. Then one texture serves every element.
> - Flipbooks: make the sheet **1024 × 1024** **[Docs vs engine, checked 2026-11-05]**: the reference now says only that the sheet must be an exact multiple of the layout size, but the engine's own warning text still reads "must be 1024 by 1024". Exactly 1024 × 1024 satisfies both, so keep it. `FlipbookLayout` = None, Grid2x2 (512 px frames), Grid4x4 (256 px), Grid8x8 (128 px) or Custom (`FlipbookSizeX/Y`), and `FlipbookFramerate` maxes out at **30 fps** **[Docs]**.
> - `FlipbookMode`: **OneShot** plays the frames once over the particle's life (best for slashes and bursts), **Loop** for fire and auras, **PingPong**, and **Random** for static variety sheets such as rocks and leaves.
> - Flipbooks cost texture memory, and low-memory phones may disable them **[Docs]**. Reuse a few sheets across many effects.
> - Anime look: hand-painted hard shapes with soft falloff (Krita or Photoshop), plus Blender-rendered or EmberGen-simulated sheets for smoke and fire, simplified and posterised so they match the style.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

Revised 2026-11-05: Squash row and a Common mistakes entry now spell out the sign relative to `VelocityParallel` travel (positive = along the velocity), after the Light Slash Arc Wind, Dash_Burst Streaks and parry Streaks were found inverted and fixed. Docs checked: ParticleEmitter.Squash in the creator-docs YAML.

## 1. Texture types you need (starter library)

| Texture | Use | Notes |
|---|---|---|
| Hard flash or star (4-8 spikes) | impact flash | white centre and sharp spikes; make a few variants |
| Soft glow | underlays, auras | radial gradient. Keep the edges fully transparent, or square edges show |
| Spark streak | streaks with `VelocityParallel` | thin, tapered, white core |
| Slash crescents (4x4 OneShot) | slash cards | frames: sweep in (0-3), hold (4-5), erode (6-15) **[Measured, LihFolk recipe]** |
| Shockwave ring (thin and thick) | ground rings, air rings | thin hard ring plus a wide soft ring |
| Wind ring or spiral | wind slashes, dashes | broken strokes, not a full circle |
| Stylised smoke (4x4 or 8x8) | dust, puffs | cel-shaded with 2-3 value steps; reads better than realistic smoke in anime styles |
| Fire (4x4 Loop) | fire elements, auras | |
| Lightning (4x4 Random/Loop) | crackle around a source | |
| Rock or debris variety sheet (8x8 Random) | debris without meshes | `FlipbookStartRandom` true and a very low framerate give 64 static random shapes **[Measured, LihFolk]** |
| Speed lines | dashes, impact frames | for ScreenGui or Beam |

## 2. Flipbook settings (exact)

| Property | Value |
|---|---|
| `Texture` | 1024 × 1024 sheet. Studio reports "Particle texture must be 1024 by 1024 to use flipbooks" otherwise **[API dump]**; the docs now word the rule as "an exact multiple of the flipbook layout size" (conflict, keep 1024) |
| `FlipbookLayout` | `Enum.ParticleFlipbookLayout.Grid2x2`, `Grid4x4` or `Grid8x8`. `Custom` uses `FlipbookSizeX` and `FlipbookSizeY` **[Docs]** |
| `FlipbookMode` | `Enum.ParticleFlipbookMode.Loop`, `OneShot`, `PingPong` or `Random` |
| `FlipbookFramerate` | NumberRange, at most 30. **Ignored in OneShot**, where the frames spread evenly across the particle's `Lifetime` **[Docs: reference and particle guide, checked 2026-11-05]** |
| `FlipbookStartRandom` | random start frame (Loop/Random) |

- **Leave transparent spacing between frames** (a few pixels), or neighbouring frames bleed in at low mips **[Docs]**.
- A 16-frame OneShot on a 0.3 s particle shows about 53 frames per second of drawings, so the eye sees a smooth wipe.
- Author particle textures at 1024 or smaller. Since Jan 2026 MeshPart, SurfaceAppearance, Texture, Decal and MaterialVariant can render up to 4096, but ParticleEmitter, Beam, Trail and GUI were not in the 4K list, so treat 1024 as their working cap **[DevForum 4K announcement; particles unverified]**.

## 3. Authoring workflow

### Hand-painted (Krita, Photoshop, Photopea)
1. Use a 1024 canvas and a 4×4 guide grid (256 px cells).
2. Paint in white on transparent. Use **value bands**: core 100%, body 60-70%, edge 35-45%. A single tint then still gives three tones ([[Color and Value for Readable VFX]]).
3. For a slash sequence, draw key frames 0, 4 and 10 first, then in-betweens. Erode the tail first and the inner edge before the outer rim.
4. Export PNG (straight alpha) and import it through the Asset Manager.

### Blender renders (meshes to sprites)
- Animate the shape (a ring mesh scaling, a smoke ball with a displace modifier) and render with a transparent film. EEVEE is fine. Assemble the frames into a grid with a sprite-sheet tool or a script.
- The tornado tutorial's node chain also works for flat sprites: Texture Coordinate → Mapping → **Voronoi** → **Color Ramp** (hard steps) → Mix of Transparent and Emission, with a **Greater Than 0.5** math node for crisp anime edges, and the Mapping offset driven by `#frame/75` for flowing streaks (DazMuky).

### Simulated (EmberGen and similar)
- EmberGen exports flipbook sheets (PNG, TGA, EXR) directly, with a flipbook preview and loop check (JangaFX).
- For anime style, **posterise** the result (2-4 value steps), sharpen the silhouette and remove the soft noise. Raw sims look realistic and clash with cel-shaded rigs.

## 4. Particle orientation tricks for textures

| Want | Setting |
|---|---|
| Billboard puff | `Orientation = FacingCamera` |
| Puff that doesn't roll with camera tilt | `FacingCameraWorldUp` |
| Streak along its velocity | `VelocityParallel` |
| **Flat card** in a chosen plane (slash, ground ring) | `VelocityPerpendicular`, `Speed` 0.001, emitter aimed along the card normal. At Speed 0 the particle has no direction and disappears (Twist VFX) |
| Anamorphic stretch | `Squash` NumberSequence (positive stretches vertically and thins horizontally) **[Docs]**. With `VelocityParallel` the texture's vertical axis follows the velocity, so **positive = longer along the travel** (speed lines, sparks, wind streaks) and negative = wider across it. Author streak textures vertical |

## Common mistakes

- Coloured textures that can't be re-tinted per element.
- **Negative Squash on velocity streaks.** It reads as "squash the width", but negative values grow the particle horizontally and shrink it vertically **[Docs]**, so a `VelocityParallel` streak turns into a short smear across its path. Use positive values. Three Forge recipes shipped this way until 2026-11-05.
- Flipbook sheets that are not 1024 × 1024, so they silently don't animate.
- Frames touching the cell border, causing bleeding.
- Realistic smoke under cel-shaded anime effects.
- A unique 1024 flipbook for every move, which bloats memory and causes pop-in while the textures load.
- Forgetting that new uploads take time to become available, so preload them (`ContentProvider:PreloadAsync`) with the character kit.

## Checklist

- [ ] White or greyscale textures with value bands, tinted in engine.
- [ ] Flipbooks are 1024 × 1024 with spacing and the correct layout.
- [ ] OneShot for bursts and slashes; Loop for fire and auras; Random for variety sheets.
- [ ] Sheets shared across moves; total unique flipbooks tracked.
- [ ] Textures preloaded with the kit.

## Sources

- Roblox docs, Particle emitters (flipbooks, orientation, squash): https://create.roblox.com/docs/effects/particle-emitters
- DevForum, Animated particles with the particle flipbooks beta: https://devforum.roblox.com/t/animated-particles-with-the-particle-flipbooks-beta/1718023
- DevForum, How do you make flipbook particles from scratch: https://devforum.roblox.com/t/how-do-you-make-flipbook-particles-from-scratch/2645538
- DazMuky, Roblox 3D Mesh VFX Guide - Tornado (Blender node chain): https://www.youtube.com/watch?v=Ro7cra2v6Yw
- DevForum, How to make animated slashes (Blender to sprite sheet): https://devforum.roblox.com/t/how-to-make-animated-slashes-20/1880010
- JangaFX EmberGen: https://jangafx.com/software/embergen
- LihFolk Vault V2: Designing VFX Textures and Flipbooks in Figma, Slash VFX Recipes - Crescent and Ring
- creator-docs ParticleEmitter.yaml (FlipbookIncompatible: "exact multiple of the flipbook layout size"; OneShot ignores FlipbookFramerate), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml
- Engine API dump 0.746 (FlipbookIncompatible default message "Particle texture must be 1024 by 1024 to use flipbooks."): https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/Mini-API-Dump.json
- DevForum, "4k Texture Rendering" (Jan 30 2026: MeshPart, SurfaceAppearance, Texture, Decal, MaterialVariant render up to 4096; uploads up to 8K stored and transcoded to 4K): https://devforum.roblox.com/t/4k-texture-rendering/4316229
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Mesh VFX]] · [[Slash and Arc VFX]] · [[VFX Forge MOC]]

Deeper production notes: [[Painting VFX Textures - Workflow]] · [[Texture Recipes - Slashes Stars Sparks Smoke]] · [[Flipbook Sheet Production]] · [[Scrolling Textures for Beams and Meshes]] · [[Free VFX Texture Sources and Licences]] · [[Uploading and Testing VFX Textures in Roblox]]
