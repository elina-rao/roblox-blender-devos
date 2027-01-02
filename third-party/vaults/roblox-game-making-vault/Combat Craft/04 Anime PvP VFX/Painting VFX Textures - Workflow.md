---
tags: [vfx, textures, krita, gimp, photopea, photoshop, alpha, additive, lightemission, workflow, roblox]
source_confidence: medium-high (blending rules from Roblox docs; tool steps from tutorials and tool manuals; converter script run and checked 2026-11-04)
updated: 2026-11-05
---
# Painting VFX Textures - Workflow

> [!tldr]
> - **Free tools first:** Krita (painting, symmetry, wrap mode, G'MIC filters, animation) is the one tool to learn, says Le Lu. Photopea (browser Photoshop clone) and GIMP for cleanup, cut-outs, Offset and Color to Alpha. Photoshop and After Effects only if you already pay for them.
> - Two workflows: **alpha** (white RGB, shape in alpha; works at any `LightEmission`, required for dark or ink layers) and **additive on black** (greyscale, no alpha; only works at `LightEmission = 1`, where black adds nothing) **[Docs]**. Default to alpha. Convert black-background art with Color to Alpha or the script below.
> - Paint at **2× the final size** (1024 for a 512 sprite), in **white and greys**, with **three value bands** (core 100%, body 60-70%, edge 35-45%). Colour comes from `Color` in Roblox.
> - Everything fades to **alpha 0 well before the canvas edge**. Transparent pixels must be **white**, not black, or normal-blended layers get dark halos.
> - Judge the texture over **mid-grey, white and black** backgrounds and finally in Studio, never over the paint app's checkerboard.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Tools (free first)

| Tool | Cost | Best for | Key features for VFX |
|---|---|---|---|
| **Krita** | free | painting every texture type, hand-drawn flipbooks | Multibrush (radial symmetry, e.g. 8 copies, for stars and bursts), mirror symmetry, line and curve tools plus fill for crisp shapes, airbrush and blending (smudge) brush for wind and motion, scatter brush, **Wrap Around Mode** (W) for tiling, Gaussian blur, **G'MIC** filters (deformation, morphological dissolve for erosion), animation timeline (Le Lu) |
| **Photopea** | free (browser, ads) | Photoshop-style edits without installing anything | Layers, masks, Levels and Curves, *Filter → Other → Offset* (wrap), soft eraser cleanup (DazMuky trims beam spikes this way), PNG export |
| **GIMP** | free | cut-outs, conversions, tiling | *Layer → Transparency → Add Alpha Channel*, Free Select + Invert + Cut to cut shapes out of photos, *Colors → Desaturate*, *Colors → Color to Alpha*, *Layer → Transform → Offset* (wrap around), *Filters → Map → Tile Seamless*, tileable Solid Noise |
| **Blender** | free | sprites from meshes and shaders, smoke and swirls | Orthographic camera, transparent film, Voronoi and Noise → Color Ramp emission ([[Flipbook Sheet Production]]) |
| **Online generators** | free | noise, electric, flowers, suns, sparks | Le Lu points to the free "Texture tools for VFX" database by Simon Trümpler, which lists packs, brushes and in-browser generators, including an effect texture maker with tiling and animated output |
| **Pixel Composer** | about $10 | node-based procedural sprites and animated textures | Noise, dissolve, particles, animation; not a game engine (Le Lu) |
| **OpenToonz** | free | hand-drawn animated effects in anime keyframe style | Used by Japanese studios; steep layout (Le Lu) |
| **Photoshop** | subscription | stroke-with-gradient tapers, photo cleanup | *Channels*: Ctrl+click a channel to turn brightness into a selection (Le Lu); Photopea has the same channel trick |
| **After Effects** | subscription | procedural beam strips and spikes | Roughen Edges (Spiky), Fractal Noise; export PNG sequence **RGB + Alpha** (DazMuky) |
| **EmberGen** | paid, GPU-hungry | realistic sims to flipbooks | Le Lu calls it overkill for most solo devs ([[Flipbook Sheet Production]]) |

## 2. Alpha vs additive (what Roblox actually does)

| | **Alpha workflow** (default) | **Additive on black** |
|---|---|---|
| File | PNG, RGB white, shape and softness in alpha | PNG or JPG, greyscale, black background, no alpha needed |
| Works at `LightEmission` 0 (normal blend) | yes | **no**: the black square shows |
| Works at `LightEmission` 1 (additive) | yes | yes: black adds nothing, so it disappears **[Docs]** |
| Dark or ink layers (dark tint, `LightEmission` 0) | yes | impossible |
| On bright maps (snow, sky) | can be solid and readable | washes out; additive can never darken |
| Typical source | painted in Krita, Kenney sprites | EmberGen emissive, After Effects or Blender renders on black, many old packs |

Roblox's docs say to prefer `.png` with a transparent background, and for a greyscale texture without alpha to set `LightEmission = 1` to hide the dark areas **[Docs]**. DazMuky warns that black-background textures cause lighting problems in Roblox and exports with alpha so the same beam texture can also be used with `LightEmission` removed and a black tint for a matte dark layer. That is the core argument for alpha: **one texture serves the glow layer and the dark layer** ([[Color and Value for Readable VFX]]).

### Converting black-background art to alpha
- **GIMP or Krita:** *Colors → Color to Alpha* (GIMP) or *Filter → Colors → Color to Alpha* (Krita), colour **black**. Then set the layer to white with alpha locked (or fill white with "lock alpha").
- **Photopea or Photoshop:** Ctrl+click the RGB channel thumbnail to load brightness as a selection, new layer, fill **white**, hide the original.
- **Script (tested):**

```python
# black_to_alpha.py <in.png> <out.png>: additive black-background texture -> white-on-alpha
# Brightness becomes alpha, RGB becomes pure white, so the texture also works with LightEmission 0.
import sys
from PIL import Image, ImageChops
src = Image.open(sys.argv[1]).convert("RGBA")
lum = src.convert("L")                              # brightness of each pixel
if src.getextrema()[3][0] < 255:                    # keep any existing alpha too
    lum = ImageChops.multiply(lum, src.getchannel("A"))
out = Image.new("RGBA", src.size, (255, 255, 255, 0))
out.putalpha(lum)
out.save(sys.argv[2])
```
Checked on a grey disc on black: background became white at alpha 0, the disc white at alpha 200.

## 3. Canvas, size and power of two

| Texture | Paint at | Export at |
|---|---|---|
| Specks, sparks, glints | 512 | **128-256** |
| Stars, puffs, slash cards, rings | 1024 | **512** |
| Beam and trail strips | 1024 × 256 or 2048 × 512 | **512 × 128** or **1024 × 256** ([[Scrolling Textures for Beams and Meshes]]) |
| Flipbook sheets | frames at 2× cell size | **exactly 1024 × 1024** ([[Flipbook Sheet Production]]) |

- Use **powers of two** (128, 256, 512, 1024). Roblox doesn't document a requirement, but mip-maps divide evenly and flipbook grids need it **[Rule of thumb]**.
- Never upload above 1024: Roblox scales it down ([[Uploading and Testing VFX Textures in Roblox]]).
- Downscale with Lanczos or bicubic, then a light sharpen if lines went soft.
- Memory scales with pixels: a 1024 costs 4× a 512 **[Docs]**. Most VFX sprites cover a small part of the screen for 0.2 s; 512 is plenty ([[VFX Performance Budgets]]).

## 4. The painting workflow, step by step

1. **Reference and silhouette.** Decide the shape language: sharp wedges for cuts and sparks, round billows for smoke, broken strokes for wind ([[VFX Principles for Combat]]).
2. **New canvas** at 2× export size, transparent background. In Krita, fill a **background layer with mid-grey** to judge the work, and hide it before export.
3. **Guides:** snap guides to the centre (drag from the rulers; Le Lu snaps them to the middle), and for flipbooks show the cell grid.
4. **Block the shape** in pure white with hard tools: line or curve tool plus fill, or the polygon lasso. Use symmetry (mirror for slashes and wings, Multibrush radial with 4, 6 or 8 copies for stars).
5. **Value bands.** On new layers, lower the opacity of the body to 60-70% and the edge to 35-45%; keep a thin 100% core. All bands stay **white**; lower alpha, not RGB ([[Color and Value for Readable VFX]]).
6. **Softness:** duplicate the shape layer, Gaussian blur the copy, and put it under the sharp one for glow (each extra duplicate intensifies it, per Le Lu). Keep the sharp silhouette on top for the anime look.
7. **Breakup:** erase or mask with a noise brush, smudge along the motion direction, or run a G'MIC deformation for crackle. Soft dissolve edges come from G'MIC morphological filters.
8. **Edge check:** every pixel within about 4% of the border (20 px on 512) must be alpha 0. A rotating particle shows a square otherwise.
9. **Fix transparent RGB:** if you painted with colours or blurred over black, fill the layer white with alpha locked.
10. **View over mid-grey, white and black.** A dark ring on white means black in the edge RGB (see section 5).
11. **Export PNG** (8-bit RGBA, not premultiplied), name by role: `star_impact_512.png`.
12. **Test in Studio** on the test bench, then reuse the texture across elements by tint ([[Uploading and Testing VFX Textures in Roblox]]).

## 5. Edge halos (the most common bug)

| Cause | Fix |
|---|---|
| Gradient from white to **black at 0%** opacity | Both stops white; only opacity changes (LihFolk Figma note) |
| Painted in colour, then erased | Lock alpha and fill white |
| Blur over a black or transparent-black layer | Blur on its own layer above a transparent **white** layer, or fill white with alpha locked afterwards |
| Downloaded sprite with premultiplied edges | Run black-to-alpha, or dilate edge colour outward before upload |
| Halo visible only on the dark layer (`LightEmission` 0) | Normal; additive hides fringes. Fix the texture anyway |

## 6. Value and shape rules for readable textures

- **Silhouette first.** A texture must read as a shape at 64 px. Squint, or downscale a copy to 64 px: if it turns into a grey blob, the shape is too busy **[Rule of thumb]**.
- **Hard outer shape, soft inside** for anime: crisp silhouette edges with a 1-2 px anti-alias, gradients inside the form.
- **Leave negative space.** Gaps between spikes or streaks read at speed; solid discs don't.
- **Three value bands per texture**, white core small. Big areas of 100% white turn into bloom blobs ([[Color and Value for Readable VFX]]).
- **Direction:** taper streaks and slashes from a thick head to a thin tail, so motion reads even on one frame.
- **Avoid symmetry that looks mechanical** on organic textures (smoke, fire); add one or two broken edges. Keep strict symmetry for magic glyphs and stars.
- **Variation without new textures:** use random `Rotation`, flips via `Size`, or a sprite sheet with `Random` mode. VFX Apprentice's point: the eye spots repeated visuals fast, so a few variants beat one perfect texture.
- **Noise and erosion maps** are supporting textures, not the star. Roblox has no erosion shader, so bake the dissolve into flipbook frames ([[Mesh VFX]]).

## Common mistakes

- Painting in final colours instead of white, so the texture can't be re-tinted per element.
- Black-background textures used on `LightEmission` 0 layers.
- Art touching the edge of the canvas.
- Uploading 2048 or 4096 paintings straight from Krita.
- Too much 100% white: a white blob under Bloom.
- Detail that only reads zoomed in at 400%; players see it at 60 px for 0.2 s.
- Gradients with a black transparent stop.

## Checklist

- [ ] Painted at 2× in white and greys with three value bands.
- [ ] Alpha workflow, or deliberately additive and only used at `LightEmission` 1.
- [ ] Transparent pixels white; no halo over white, grey or black.
- [ ] Edge 4% fully transparent.
- [ ] Exported PNG at a power of two, ≤ 1024, named by role.
- [ ] Reads at 64 px and in greyscale; tested in Studio.

## Sources

- Le Lu, VFX Texture Creation: the ultimate guide (Krita tools, Multibrush, wrap mode, blur glow, G'MIC, Photoshop channel trick, Pixel Composer, OpenToonz, EmberGen caveats, Simon Trümpler's database): https://www.youtube.com/watch?v=dMthnzpR-eU
- VFX Apprentice, Textures, Meshes, Shaders (texture types, black and white textures tinted in engine, flipbook order, noise and erosion maps, variation): https://www.youtube.com/watch?v=ZG_RUL9egl4
- Krita, Advanced texturing effects with Krita (Wrap Around Mode not perfect on its own, clone-brush seam fix, Offset, blur-and-subtract tone flattening, pattern scripts): https://www.youtube.com/watch?v=HPwVdOJo-28
- spydurhank, Particle texture creation tutorial (GIMP add alpha, free select, invert and cut, desaturate, rotated variants): https://www.youtube.com/watch?v=pslMfTBFAEY
- DazMuky, Roblox Beam VFX, Kamehameha (After Effects and Photopea; black backgrounds and lighting; PNG RGB + Alpha): https://www.youtube.com/watch?v=tWraodzRuZk
- MrWonderHow, Flipbook particle animation in Roblox (LightInfluence 0 and Brightness for glow): https://www.youtube.com/watch?v=iW9Z1Iss5I8
- Simon Trümpler, Texture tools for VFX database (named by Le Lu; link is in that video's description; not opened here, his site is simonschreibt.de)
- Roblox docs, Particle emitters (`.png` with transparency; `LightEmission` 1 hides dark regions; memory): https://create.roblox.com/docs/effects/particle-emitters
- LihFolk Vault V2: Designing VFX Textures and Flipbooks in Figma (white-on-white, halos, padding), Textures Decals and Texture Memory

Related: [[Anime PvP VFX MOC]] · [[Texture Recipes - Slashes Stars Sparks Smoke]] · [[Textures and Flipbooks]] · [[Color and Value for Readable VFX]] · [[Free VFX Texture Sources and Licences]]
