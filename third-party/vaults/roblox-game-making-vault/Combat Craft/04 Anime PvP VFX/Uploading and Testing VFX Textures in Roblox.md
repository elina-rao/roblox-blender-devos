---
tags: [vfx, textures, upload, asset-manager, moderation, preload, testing, roblox]
source_confidence: medium (formats and flipbook rules from Roblox docs; the 1024 cap from Roblox staff on the DevForum; load timings measured in the LihFolk reference project; one docs conflict flagged)
updated: 2026-11-05
---
# Uploading and Testing VFX Textures in Roblox

> [!tldr]
> - Upload **PNG with alpha** (also accepted: JPG, TGA, BMP, GIF **[Docs]**). JPG has no alpha, so use it only for additive textures on black.
> - **Size cap: 1024 px on the longest side.** Bigger uploads are scaled down, which is where blur comes from (Roblox staff on the DevForum). **Resolved 2026-11-05:** since **Jan 30 2026** images can be uploaded up to 8K and render up to **4096** on MeshPart, SurfaceAppearance, Texture, Decal and MaterialVariant (texture streaming serves lower mips on weak devices). ParticleEmitter, Beam, Trail and GUI were not in that list, so keep VFX at 1024 or smaller ([[#4. The 1024 vs 4096 question]]).
> - Flipbook sheets: use **exactly 1024 × 1024**. The engine's `FlipbookIncompatible` text says "must be 1024 by 1024"; the docs now say "an exact multiple of the flipbook layout size" (conflict; 1024 satisfies both). Single sprites: 256 for sparks and specks, 512 for most cards, 1024 only for shared sheets.
> - Import with the **Asset Manager** (Bulk Import) or the Creator Dashboard. New images go through **moderation** and may not load for everyone straight away; in testing, fresh uploads failed `PreloadAsync` for **20-60 s** **[Measured, LihFolk]**.
> - Test every texture **in game**, not in a paint app: over a bright and a dark background, at `LightEmission` 0 and 1, tiny and huge, and with a greyscale ColorCorrection.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Before you upload

| Check | Why |
|---|---|
| Square, power-of-two size (128, 256, 512, 1024) | Roblox doesn't document a power-of-two rule, but GPUs mip-map power-of-two textures cleanly, and the flipbook grids divide 1024 evenly **[Rule of thumb]** |
| ≤ 1024 on the long side | Larger is downscaled by Roblox anyway; do it yourself with Lanczos so you control sharpness |
| RGB of transparent pixels is **white** (or edge-dilated), not black | Filtering mixes in the RGB of invisible pixels, so black there gives dark halos on normal-blended layers ([[Painting VFX Textures - Workflow]]) |
| Art is white or greyscale | Particle, Beam and Trail `Color` **multiplies** the texture, so white takes any tint |
| Flipbook cells padded (16 / 12 / 8 px for 512 / 256 / 128 cells) | Mip bleeding between frames **[Docs: include spacing between frames]** |
| Nothing text-like, no faces, nothing that resembles a real logo | Moderation rejects these, and a rejected image simply renders nothing |
| File named by role: `slash_crescent_4x4.png`, `spark_streak_256.png` | Easy registry lookup ([[Building an Effect Library]]) |

## 2. Upload routes

1. **Studio → Asset Manager → Bulk Import** (the import button in the Asset Manager). Best for batches; images land in the Images folder of the place's owner. The Asset Manager then lets you copy the id or insert the image.
2. **Creator Dashboard → Creations → Development Items → Decals**: upload one image. A Decal upload creates an image asset too; use the **image** id (not the decal id) in `Texture` properties. If you paste a decal id, Studio usually converts it to the image id, but check the property after pasting.
3. **Open Cloud Assets API** for automated pipelines (a script that uploads a texture folder). Not covered in this vault yet; keep the API key out of the repo.
4. **VFX Forge mesh-flipbook importer** uploads individual frames through `AssetService:CreateAssetAsync` ([[VFX Forge Flipbooks]]).

Group games: upload as the **group**. Assets are private by default, and a place can only load images its owner may use **[Docs: assets are private by default]**.

## 3. After upload: the loading gap

- **Moderation** "generally happens within a few hours" **[Docs]**. Until it passes, other players can't see the image in published games. You may still see it in Studio.
- **Preload** every effect texture when the owner of the effect loads (character spawn, weapon equip), not when the move fires:

```lua
--!strict
local ContentProvider = game:GetService("ContentProvider")

-- Preload every texture an effect kit uses. Call when the kit's owner spawns or equips.
local function preloadKit(kit: Instance)
	local items = { kit } -- PreloadAsync accepts instances and walks their content ids
	local ok, err = pcall(function()
		ContentProvider:PreloadAsync(items, function(contentId: string, status: Enum.AssetFetchStatus)
			if status ~= Enum.AssetFetchStatus.Success then
				warn(`VFX texture failed to load: {contentId} ({status.Name})`)
			end
		end)
	end)
	if not ok then
		warn(`PreloadAsync errored: {err}`)
	end
end
```

- A Beam whose texture is not loaded draws as a **solid colour ribbon** **[Docs, via LihFolk Beams and Trails]**. A flat coloured slab on the first swing means the texture wasn't preloaded or the id is wrong.

## 4. The 1024 vs 4096 question

| Source | Says |
|---|---|
| Roblox staff reply on the DevForum ("Why is the max image resolution 1024x1024?") | Maximum 1024 × 1024; larger images are compressed (downscaled), causing blur |
| DevForum follow-ups | The cap applies to the **longest axis**, so 1024 × 512 stays 1024 × 512 |
| Roblox docs, Texture specifications (read 2026-11-04, rechecked 2026-11-05) | "Up to 4096×4096" in Resolution (changed from 1024 in the 2025-12-15 docs edit) and "up to 1024×1024" texture-map space under UV mapping (older text left behind) |
| DevForum, "4k Texture Rendering" (Roblox, 2026-01-30) | 4K rendering live for MeshPart, SurfaceAppearance, Texture, Decal, MaterialVariant; uploads up to 8K stored at original quality and transcoded to 4096; goal is every texture-streaming instance. Particles, Beams, Trails and GUI not listed |

Verdict (2026-11-05): the 1024 staff reply predates 4K rendering; for meshes, decals and SurfaceAppearance 2048 and 4096 now survive. Working rule for VFX is unchanged: **author VFX at 1024 or below**. Flipbooks should be exactly 1024 anyway, and texture memory grows with pixel count (a 1024 costs 4× a 512 **[Docs]**). If you ever need to know whether 2048 survives, upload a test 2048 checkerboard and inspect it at close range; record the result here. Gap logged in the open questions.

## 5. In-game test bench

Build one test place (or a `VFXTestBench` folder) with:

| Station | What it shows |
|---|---|
| Bright plate (white `Neon` part, snow skybox) and dark plate (black part, night) side by side | Fringes, washed-out additive layers |
| Two emitters per texture: `LightEmission = 1` and `LightEmission = 0` with a dark tint | Additive hides black; normal blending shows every halo |
| Size test: one particle at `Size` 0.5 and one at 30 | Mip shimmer at small sizes; blur and upscaling at big sizes |
| Flipbook board: each sheet on `Loop` with `FlipbookFramerate` 2 | Frame order, bleeding, popping between frames |
| Beam strip: a 40-stud beam with `TextureMode = Wrap`, `TextureSpeed` 1 | Seams in scrolling textures ([[Scrolling Textures for Beams and Meshes]]) |
| ColorCorrectionEffect with `Saturation = -1` toggle | Value read in greyscale ([[Color and Value for Readable VFX]]) |
| Graphics quality 1 and 10, plus a low-memory phone | Flipbooks may switch off on low memory **[Docs]**; frame 1 must read alone |

## 6. Diagnosis table

| Symptom | Likely cause | Fix |
|---|---|---|
| Particle shows a white or grey square | Texture not loaded, moderated, or wrong id | Check the id in the Asset Manager; preload; wait for moderation |
| Dark ring around a soft sprite (normal blending) | Black RGB in transparent pixels, or gradient faded to transparent black | Repaint white on white, or dilate edges ([[Painting VFX Textures - Workflow]]) |
| Visible square edge when the particle rotates | Art reaches the canvas edge, or the edge alpha is not 0 | Fade to 0 alpha well inside the border |
| Flipbook shows the whole sheet shrunk on each particle | `FlipbookLayout` left at `None` | Set the layout |
| Flipbook doesn't animate, warning in properties | Sheet not 1024 × 1024 | Re-export at exactly 1024 |
| Frames flicker with slivers of the next frame | No cell padding | Re-pack with padding ([[Flipbook Sheet Production]]) |
| Texture looks soft or blurry | Uploaded above 1024 and downscaled, or drawn small and scaled up | Author at final size; sharpen slightly before export |
| Animation plays in the wrong order | Frames packed column-first or out of sort order | Row-major, top-left first; zero-pad frame numbers |
| Additive effect vanishes on snow maps | Additive can't darken | Add a normal-blended dark layer ([[Color and Value for Readable VFX]]) |

## Common mistakes

- Uploading 2K or 4K art "for quality". It gets downscaled and you lose control of the sharpening.
- Testing only in Studio right after upload and assuming players see the same thing before moderation.
- Pasting texture ids from Toolbox models; they can be deleted or private.
- Uploading under a personal account for a group game.
- Re-uploading in a panic when a fresh image doesn't load for a minute.
- Judging a texture over the paint app's checkerboard instead of over the real background.

## Checklist

- [ ] PNG, white or greyscale, transparent pixels white, ≤ 1024, power of two.
- [ ] Flipbooks exactly 1024 × 1024 with padded cells.
- [ ] Uploaded by the game owner (group), ids recorded with source and licence.
- [ ] Preloaded on spawn or equip; failures logged.
- [ ] Passed the test bench: bright, dark, additive, normal, tiny, huge, greyscale, low quality.

## Sources

- Roblox docs, Importer (supported image formats): https://create.roblox.com/docs/studio/importer
- Roblox docs, Assets (moderation timing, private by default): https://create.roblox.com/docs/projects/assets
- Roblox docs, Texture specifications (sizes per object scale, 4096 mention): https://create.roblox.com/docs/art/modeling/texture-specifications
- Roblox docs, Particle emitters (flipbook spacing, memory, low-memory disable, `LightEmission`): https://create.roblox.com/docs/effects/particle-emitters
- Roblox API reference, ParticleEmitter (`FlipbookIncompatible`, flipbook properties): https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- DevForum, Why is the max image resolution 1024x1024?: https://devforum.roblox.com/t/why-is-the-max-image-resolution-1024x1024/1679078
- DevForum, Dramatically increase the maximum image upload size (feature request): https://devforum.roblox.com/t/dramatically-increase-the-maximum-image-decal-texture-upload-size/649052
- LihFolk Vault V2: Textures Decals and Texture Memory, Beams and Trails, Designing VFX Textures and Flipbooks in Figma
- DevForum, "4k Texture Rendering" (Jan 30 2026: MeshPart, SurfaceAppearance, Texture, Decal, MaterialVariant render up to 4096; uploads up to 8K stored and transcoded to 4K): https://devforum.roblox.com/t/4k-texture-rendering/4316229
- Roblox docs, Texture specifications (Resolution: up to 4096×4096 since the 2025-12-15 docs edit; the UV-mapping "1024×1024" line is older text): https://create.roblox.com/docs/art/modeling/texture-specifications
- Engine API dump 0.746 (FlipbookIncompatible default message "Particle texture must be 1024 by 1024 to use flipbooks."): https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/Mini-API-Dump.json
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Textures and Flipbooks]] · [[Flipbook Sheet Production]] · [[VFX Performance Budgets]] · [[Building an Effect Library]]
