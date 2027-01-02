---
tags: [vfx, beam, trail, scrolling, seamless, tiling, mesh-vfx, krita, gimp, photopea, roblox]
source_confidence: medium (Beam and Trail properties from Roblox docs and the LihFolk Beams note; tiling workflows from the tools' documented filters; mesh scrolling options partly community and unverified)
updated: 2026-11-05
---
# Scrolling Textures for Beams and Meshes

> [!tldr]
> - A scrolling texture must **tile along the scroll direction only**. Across the ribbon, it should **fade to alpha 0 at both long edges** so the beam has soft sides.
> - Make the repeat seamless with **Offset (wrap around)** in GIMP, Photopea or Photoshop, or paint it in Krita's **Wrap Around Mode** (W). Check by tiling it 3× side by side.
> - Beams scroll for free: `TextureMode = Wrap` (repeat every `TextureLength` studs), `TextureSpeed` (cycles per second from Attachment0 to Attachment1, negative reverses) **[Docs]**. Trails have `TextureMode` and `TextureLength` but no speed.
> - **Meshes can't scroll UVs** in Roblox. Fake it by spinning the mesh, swapping `TextureId` frames (a mesh flipbook), using Texture instances on parts, or ForceField material **[Unverified details]**.
> - Keep the strip's aspect honest: if a 512 × 128 strip sits on a 1-stud-wide beam, set `TextureLength` ≈ 4 studs in Wrap mode, or the pattern stretches.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. What scrolls in Roblox

| Carrier | Scroll control | Notes |
|---|---|---|
| `Beam` | `TextureSpeed`, `TextureMode`, `TextureLength`, `SetTextureOffset(offset)` | `Stretch` repeats the texture `TextureLength` times over the whole beam; `Wrap` and `Static` repeat every `TextureLength` studs **[Docs]**. An unloaded texture draws a solid ribbon, so preload |
| `Trail` | none (moves with the trail) | `TextureMode`: `Stretch` squeezes over the trail life, `Wrap` tiles every `TextureLength` studs, `Static` stays where drawn **[Docs via LihFolk]** |
| `Texture` instance on a Part face | tween `OffsetStudsU` / `OffsetStudsV`; `StudsPerTileU` / `StudsPerTileV` set the repeat | Box faces only; good for floors, walls, conveyor-style energy panels |
| MeshPart or SpecialMesh texture | no UV offset property | Use the fakes in section 4 |
| `ParticleEmitter` | no scroll | Use a flipbook instead ([[Flipbook Sheet Production]]) |

**Texture orientation on a beam is not stated in the docs.** The LihFolk reference project recorded the texture's Y axis running along the beam, while many community beam textures are drawn as horizontal strips. Before painting a final strip, upload a test texture with an **arrow and the letters "A0 → A1"** and look at it on a beam ([[Uploading and Testing VFX Textures in Roblox]]). Record the result here.

## 2. Making a strip that tiles

Canvas: **512 × 128** or **1024 × 256** for beams (long axis along the scroll), **256 × 256** for a square tile on a Texture instance.

### GIMP or Photopea (free)
1. Paint or generate the pattern (streaks, noise, electric zigzags) roughly filling the canvas.
2. **Offset by half the width with wrap around**: GIMP *Layer → Transform → Offset* (Shift+Ctrl+O), "By width/2", Edge behaviour **Wrap around**. Photopea and Photoshop: *Filter → Other → Offset*, horizontal = half the width, **Wrap Around**.
3. The old edges now meet in the middle. Paint over the seam (clone, smudge, or more strokes) until it disappears.
4. Offset back by the same amount (optional; the image tiles either way).
5. If the strip tiles **only along its length**, offset only horizontally. Don't fix a vertical seam you don't need.
6. Fade the two long edges: a layer mask with a vertical gradient, black at the top and bottom edges, white in the middle 50-70%.
7. Export PNG, art white on transparent white ([[Painting VFX Textures - Workflow]]).

Shortcuts: GIMP *Filters → Map → Tile Seamless* blends a whole image into a tile automatically (good for noise, bad for crisp shapes). GIMP *Filters → Render → Noise → Solid Noise* has a **Tileable** checkbox for instant seamless noise.

### Krita (free)
1. **View → Wrap Around Mode** (shortcut W) shows the canvas tiled; every stroke that crosses an edge wraps to the other side, so the tile is seamless as you paint (Le Lu uses this for repeating wave and wind textures).
2. Smudge or the blending brush along the direction of motion gives wind and energy streaks.
3. Turn wrap mode off and add the edge fade mask (step 6 above).

### Blender (free) for procedural strips
- A plane with an Emission material driven by Noise or Voronoi → Color Ramp (hard steps for anime). Tiling: drive the texture with coordinates that wrap, or render a wider strip and crop to one period. For noise, the simplest reliable path is GIMP's tileable Solid Noise or the Offset trick on a render.

### Checking the tile
- Make a 3× wide preview: `ffmpeg -loop 1 -i strip.png -vf "tile=3x1" -frames:v 1 -update 1 check.png` (tested; without `-loop 1` only the first tile is filled). Seams, brightness jumps and repeating blobs show at once. ([[Flipbook Sheet Production]] has the ffmpeg setup.)
- Avoid one standout feature (a big bright blob). At scroll speed it becomes a visible "thing" that repeats every cycle. Spread detail evenly **[Rule of thumb]**.

## 3. Beam recipes

| Effect | Texture | Beam settings (starting points) |
|---|---|---|
| Energy beam core | soft horizontal streaks, bright centre line, faded long edges | `TextureMode = Wrap`, `TextureLength` ≈ beam width × strip aspect, `TextureSpeed` 2-5, `LightEmission` 1 (LihFolk laser recipe) |
| Anime beam shell (DazMuky Kamehameha style) | spiky streak strip from After Effects Roughen Edges | Speed about 5, tweak `TextureLength` until the spikes have the right rhythm; a second beam with the same texture, `LightEmission` 0 and a black or deep tint gives the dark matte layer |
| Lightning arc | jagged white zigzag strip, transparent around it | `TextureSpeed` 0 and swap between 3-4 zigzag strips every 0.05 s, or high speed with `Wrap` for a crackling look |
| Wind ribbon | broken thin streaks, mostly transparent | `FaceCamera = false`, slow speed 0.5-1.5, two beams at different speeds and lengths so the pattern never repeats in sync |
| Guide line or chain | chevrons or links | `Wrap`, `TextureLength` = one link's length in studs, speed toward the target |
| Smoke drag | soft smoke strip | `FaceCamera = false`, speed 0.5 (LihFolk) |

**Two-layer trick:** stack two beams with the same strip at different `TextureSpeed` (e.g. 2 and -1.3) and `TextureLength` (e.g. 4 and 6.5). The interference pattern looks like a non-repeating flow for the cost of one extra beam **[Rule of thumb]**.

**Reset for one-shot use:** call `beam:SetTextureOffset(0)` before each play so the pattern starts in the same place every cast.

```lua
--!strict
-- Configure a scrolling beam from a white strip texture. Tint comes from Color.
local function setupScrollBeam(beam: Beam, textureId: string, stripAspect: number, width: number, speed: number)
	beam.Texture = textureId -- "rbxassetid://<your upload>"
	beam.TextureMode = Enum.TextureMode.Wrap
	beam.TextureLength = width * stripAspect -- e.g. 512x128 strip -> aspect 4
	beam.TextureSpeed = speed -- cycles per second, Attachment0 -> Attachment1
	beam.Width0 = width
	beam.Width1 = width
	beam.LightEmission = 1
	beam.LightInfluence = 0
	beam:SetTextureOffset(0)
end
```

## 4. Meshes: faking scroll

| Method | How | Cost and caveats |
|---|---|---|
| **Spin the mesh** | Paint a texture with streaks along U and spin the crescent, ring or tornado mesh around its axis. Looks like flow | Cheapest; works for anything rotationally symmetric |
| **TextureId flipbook** | Bake 8-16 offset versions of the strip (offset by 1/N of the width each), swap `SpecialMesh.TextureId` (or a MeshPart's texture) every frame | Each frame is a separate texture in memory; preload all frames. VFX Forge automates this with decal flipbooks ([[VFX Forge Flipbooks]]) |
| **Mesh variants with shifted UVs** | Export N copies of the mesh with UVs shifted in Blender and swap visibility | More meshes, one texture. Swap pre-made parts; a MeshPart's `MeshId` can't be set at runtime **[Docs]** |
| **ForceField material** | MeshPart with `Material = ForceField` and a `TextureID`; the engine animates the texture in a scrolling, additive-looking way | Docs require UVs covering much of 0-1 and a `TextureID` with a wide dark-to-light range; the animation and transparency behaviour is otherwise unspecified **[Unverified]**; see [[Mesh VFX]] |
| **Beams along the mesh** | Run a beam crescent along the same arc as the mesh ([[Slash and Arc VFX]]) and let the beam do the scrolling | Real scrolling; needs attachments per arc |

**UV rule for mesh VFX textures (Blender):** unwrap so **U runs along the length** of the swirl or crescent (0 at the tail, 1 at the head) and **V across** it. Then a strip texture that tiles in U works for both the spin trick and the flipbook trick, and the long-edge fade in V gives soft sides ([[Mesh VFX]]).

## Common mistakes

- Tiling the strip in both axes, so the soft edge fade breaks or a hard line appears along the ribbon's sides.
- A strip with art touching the long edges: the beam gets hard, flickering sides.
- One bright blob in the strip, which visibly repeats every cycle.
- `Stretch` mode on a beam whose length changes (a growing beam attack): the pattern stretches as it grows. Use `Wrap`.
- `TextureLength` left at 1 on a 3-stud-wide beam, so the pattern is squashed into thin slices.
- Expecting a MeshPart texture to scroll like a beam.
- Forgetting to preload: the first cast shows a flat coloured slab.

## Checklist

- [ ] Strip is 512 × 128 or 1024 × 256, white on alpha, tiles only along its length.
- [ ] Seam fixed with Offset or Wrap Around Mode; 3× preview shows no seam or standout blob.
- [ ] Long edges fade to alpha 0.
- [ ] Texture orientation confirmed once with an arrow test texture.
- [ ] Beam uses `Wrap`, `TextureLength` = width × aspect, speed tuned; two-layer interference where it matters.
- [ ] Meshes use spin, TextureId flipbook or a companion beam; frames preloaded.

## Sources

- Roblox docs, Beams (texture across the length, TextureMode and TextureLength rules, segments, FaceCamera): https://create.roblox.com/docs/effects/beams
- Roblox API reference, Beam (`TextureSpeed`, `SetTextureOffset`): https://create.roblox.com/docs/reference/engine/classes/Beam
- Roblox API reference, Texture (`OffsetStudsU/V`, `StudsPerTileU/V`): https://create.roblox.com/docs/reference/engine/classes/Texture
- DazMuky, Roblox Beam VFX, Kamehameha (custom textures; speed about 5 and texture length tuning; dark layer with LightEmission removed): https://www.youtube.com/watch?v=tWraodzRuZk
- Le Lu, VFX Texture Creation: the ultimate guide (Krita wrap mode for repeating textures): https://www.youtube.com/watch?v=dMthnzpR-eU
- GIMP manual, Offset and Tile Seamless: https://docs.gimp.org/en/gimp-layer-offset.html
- Krita manual, Wrap Around Mode: https://docs.krita.org/en/reference_manual/main_menu/view_menu.html
- LihFolk Vault V2: Beams and Trails (texture modes, recipes, solid-ribbon gotcha, orientation note)
- creator-docs Material enum, ForceField: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/enums/Material.yaml
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[UV Layout for Fading and Scrolling VFX]] · [[Animating Mesh VFX in Roblox]] · [[Beam Attacks and Explosions]] · [[Mesh VFX]] · [[Slash and Arc VFX]] · [[Painting VFX Textures - Workflow]]
