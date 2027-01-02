---
tags: [vfx, mesh, library, checklist, pipeline, qa, roblox, blender]
source_confidence: medium (pipeline assembled from the other mesh VFX notes; QA thresholds rule of thumb)
updated: 2026-11-05
---
# Mesh VFX Library Checklist

> [!tldr]
> - Build a **small shared mesh kit** (about 15-25 meshes) and reuse it across moves by recolouring, rescaling and retiming. Unique meshes per move cost memory, import time and draw-call batching.
> - Every mesh goes through the same pipeline: **recipe → UV test → export → import → template → animation spec → QA**. One spec row per mesh records pivot, axis, triangles, texture and template type.
> - Templates live in `ReplicatedStorage/VFX/Meshes`, one per mesh, with attributes `BaseScale`, `AxisFix` and `Tier`. Effects reference meshes by name, never by asset id in gameplay code.
> - QA at gameplay camera distance on a phone, orbiting the effect, with the sort and budget checks from [[Mesh VFX Sorting and Transparency Issues]] and [[VFX Performance Budgets]].

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Starter kit for an anime PvP game

| # | Mesh | Variants | Used by |
|---|---|---|---|
| 1 | Crescent strip | core, glow, dark smear, hot edge | all slashes ([[Slash and Arc VFX]]) |
| 2 | Spin ring (350° crescent) | core, glow | spin attacks, parry flourishes |
| 3 | Sword-smear ribbon | thin, wide | heavies, finishers |
| 4 | Flat ring | thin, wide, jagged crown | ground shockwaves ([[Shockwaves and Rings]]) |
| 5 | Funnel ring | short, long | punch air rings, dash bursts |
| 6 | Dome / sphere shell | smooth, noise-carved | explosions, barriers |
| 7 | Noise sphere | 2-3 thresholds | impact bursts ([[Mesh VFX]]) |
| 8 | Swirl column | full, half-spiral | wind moves, charge-ups ([[Auras and Charge-ups]]) |
| 9 | Tornado | hourglass | ultimates |
| 10 | Spike ring | 8 and 12 spikes, separate parts | earth, ice |
| 11 | Star burst | one mesh | heavy hit flash shells |
| 12 | Ground crack card | 2 patterns | heavies, landings ([[Ground Debris and Craters]]) |
| 13 | Shard set | 4-6 shards | ice, glass, rock |
| 14 | Mesh flipbook set | 6-10 frames | dissolves ([[Textures and Flipbooks]]) |

Shared textures: one crescent strip set (plus 4-6 erosion stages), one ring strip, one swirl streak, one crack card, one test gradient.

## 2. Per-mesh spec sheet (one row each)

| Field | Example |
|---|---|
| Name | `VFX_Crescent_Core` |
| Blender file / collection | `vfx_meshes.blend` / `Slash` |
| Pivot | arc centre |
| Authored axis | flat XY, arc centred on −Y |
| `AxisFix` | `CFrame.identity` |
| Triangles | 512 |
| UV | U tail → head, V inner → outer |
| Texture | `crescent_strip_01` (1024×256) |
| Template type | Part + SpecialMesh (pooled) or MeshPart |
| DoubleSided | yes |
| `BaseScale` | from the template |
| Tier | M1 / heavy / ultimate |

Keep it as a table in your project notes; an Obsidian Base over these notes also works.

## 3. Pipeline checklist

### Blender
- [ ] Scene: Unit System None, 1 unit = 1 stud ([[Blender Mesh VFX - Setup and Export to Roblox]]).
- [ ] Built flat in XY around the pivot origin, at end size.
- [ ] UVs laid out before deforms; gradient test passes ([[UV Layout for Fading and Scrolling VFX]]).
- [ ] Modifiers applied or exported; loose parts cleaned; transforms applied.
- [ ] Normals checked; DoubleSided plan noted.
- [ ] Triangles within the family target, far below 20,000 **[Docs limit]**.
- [ ] Layers as separate, named objects.

### Export and import
- [ ] FBX: Selected, Mesh, FBX Unit Scale, Apply Modifiers (or GLB).
- [ ] Importer: Stud, Front, Top, Merge Meshes off, Upload off until final, correct Creator.
- [ ] Importer warnings read and resolved.
- [ ] Uploaded `PivotOffset` checked (reset if rotated).

### Template
- [ ] Anchored; CanCollide, CanTouch, CanQuery, CastShadow off; CollisionFidelity Box.
- [ ] Part + SpecialMesh for per-hit effects; MeshPart only where DoubleSided, SurfaceAppearance or precise lighting matter ([[Animating Mesh VFX in Roblox]]).
- [ ] Attributes: `BaseScale`, `AxisFix`, `Tier`.
- [ ] Stored in `ReplicatedStorage/VFX/Meshes`; texture ids in one config module and preloaded.

### Animation spec (per effect)
- [ ] Layer table: scale, CFrame, transparency, texture and colour channels with curves and durations.
- [ ] Timing matched to animation markers ([[VFX Timing and Layering]]).
- [ ] Hit-stop freezes the mesh clock.
- [ ] Low tier version with 2-3 layers.

### QA
- [ ] Orbit test in Play mode (sort flicker, seams, backfaces).
- [ ] Gameplay camera distance, phone screen, real speed.
- [ ] Large shells transparent within about 0.1-0.15 s.
- [ ] Busy-fight test: many players, frame time stable, pool size enough.
- [ ] Runs on the client only ([[Client-side VFX Replication Pattern]]).
- [ ] Reduced-flash setting respected ([[Impact Frames and Screen Effects]]).

## 4. Asset hygiene

- One Blender file per family, with every exported mesh kept (unapplied source objects hidden in a `_src` collection) so you can re-export after a tweak.
- Record each uploaded asset id next to its spec row; re-upload only changed meshes (vault pipeline practice).
- Upload under the group that owns the game.
- Version names (`_A`, `_B`) instead of overwriting templates other moves already use.

## Common mistakes

- One unique mesh and texture per move; the library balloons and nothing batches.
- Asset ids hard-coded in move scripts, so swapping a mesh means editing ten scripts.
- No spec sheet, so nobody remembers which mesh needs an axis fix.
- Skipping the phone and orbit tests because it looked fine in the Studio edit camera.
- Templates with collision or shadows left on.

## Checklist

- [ ] Starter kit covered before making move-specific meshes.
- [ ] Every mesh has a spec row and passed the pipeline checklist.
- [ ] Templates referenced by name; ids live in one config.
- [ ] QA passes recorded per effect.

## Sources

- LihFolk Vault V2: Mesh VFX Packs Built in Blender (pooling, low versions, shared textures), Exporting and Validating Models for Roblox (id maps, re-uploads), VFX Performance Budgets and Culling
- Roblox docs, Modeling specifications (20,000-triangle limit): https://create.roblox.com/docs/art/modeling/specifications
- Other notes in this vault, listed below

Related: [[Anime PvP VFX MOC]] · [[Building an Effect Library]] · [[Mesh VFX]] · [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] · [[VFX Refinement Checklist]]
