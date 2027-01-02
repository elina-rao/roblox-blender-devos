---
tags: [vfx, flipbook, sprite-sheet, imagemagick, ffmpeg, embergen, blender, after-effects, krita, roblox]
source_confidence: medium-high (grid and mode rules from Roblox docs; ffmpeg and Python packers run and checked on 2026-11-04; ImageMagick and TexturePacker commands from their documentation, not run here)
updated: 2026-11-05
---
# Flipbook Sheet Production

> [!tldr]
> - A Roblox flipbook is **one 1024 × 1024 PNG**: Grid2x2 = 4 frames of 512, Grid4x4 = 16 of 256, Grid8x8 = 64 of 128. The docs' example sheet is 1024; **[Docs vs engine, checked 2026-11-05]**: the reference now says only that the sheet must be an exact multiple of the layout size, but the engine's own warning text still reads "must be 1024 by 1024". Exactly 1024 × 1024 satisfies both, so keep it. `Custom` takes any `FlipbookSizeX` × `FlipbookSizeY`.
> - **Frame order is row-major**: left to right along the top row, then the next row down (Dogmath; same as every engine's default). Zero-pad frame numbers (`f_001.png`) so tools sort them correctly.
> - **Pad every cell** (16 / 12 / 8 px for 512 / 256 / 128 cells) and keep the transparent background **white**, not black.
> - Render all frames on **one fixed square canvas with a locked camera**. Never auto-crop frames one by one, or the effect jumps and pulses between frames.
> - Free packers that work: **ffmpeg `tile`** (tested), a 25-line **Python + Pillow** script (tested, below), **ImageMagick `montage`**. TexturePacker works only with trimming and rotation off.
> - Choose the grid by **how fast and how big** the effect is: 4 × 4 is the default for slashes, rings and puffs; 8 × 8 only for small or long sequences; 2 × 2 for big slow shapes.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Pick the grid

| Grid | Frames | Cell | Pick when | Typical mode |
|---|---|---|---|---|
| `Grid2x2` | 4 | 512 | Big, slow or hero shapes (a full-screen impact frame, a large smoke bloom) where detail matters more than smoothness | OneShot, or Random for 4 variants |
| `Grid4x4` | 16 | 256 | **Default.** Slashes, rings, puffs, fire loops, lightning crackle | OneShot (bursts), Loop (fire) |
| `Grid8x8` | 64 | 128 | Small sprites, long loops, or 64 static variants (rocks, leaves) with `FlipbookFramerate` 0 and `FlipbookStartRandom` **[Docs]** | Loop, Random |
| `Custom` | X × Y | 1024 / X | Packs from other engines (6 × 6, 5 × 5). Keep the sheet 1024 × 1024 | any |

How many frames do you need? A 0.3 s OneShot with 16 frames shows about 53 drawings per second, which already looks smooth; 8 × 8 adds nothing there. `FlipbookFramerate` maxes out at 30 fps for Loop, PingPong and Random, and is **ignored in OneShot**, which spreads the frames across the particle's lifetime **[Docs]**.

## 2. Sheet layout rules

| Rule | Value |
|---|---|
| Sheet size | exactly 1024 × 1024, PNG with alpha (engine warning text; docs only require an exact multiple of the layout) |
| Order | row-major: frame 0 top-left, frame 3 top-right (4 × 4), frame 4 starts row 2 |
| Cell padding | 16 px (512 cells), 12 px (256), 8 px (128). Art fades to zero alpha before the padding |
| Empty cells | Fill all cells. In Loop mode an empty cell is a blink; in OneShot an empty final cell is fine as a clean fade-out |
| Background RGB | white at alpha 0 (or edge-dilated), so mips don't pull in black |
| Scale | the same scale for every frame. The effect may grow inside the cell, but the cell content must not be resized per frame |
| Pivot | the effect's origin at the cell centre in every frame (for slashes, the arc's centre) |
| Loop seam | for Loop, the last frame must flow into the first. Check by playing at `FlipbookFramerate` 2 |

## 3. Getting frames

### Hand-drawn (Krita, free)
1. New document 1024 × 1024, or draw each frame larger (2048, then downscale) for cleaner lines.
2. Krita's **Animation** workspace: one frame per timeline key, onion skin on. Draw keys first (start, peak, end), then in-betweens (see [[Texture Recipes - Slashes Stars Sparks Smoke]] for a 16-frame slash plan).
3. *File → Render Animation* → **Image sequence**, PNG, keeping alpha. Pack with section 4.
4. Alternative without the timeline: draw on a 1024 canvas with a 4 × 4 grid (*View → Show Grid*, spacing 256 px) and a 12 px inset guide in each cell; export the canvas directly as the sheet.

### Blender (free): meshes, smoke or Voronoi shaders to sprites
1. Camera: **Orthographic**, square output (*Output → Resolution* e.g. 512 × 512), **Film → Transparent** on.
2. Lock the camera; frame the **largest** frame of the effect inside about 90% of the view.
3. Render engine EEVEE is fine. Emission-only materials give pure shape and value; colour comes from Roblox later, so keep them white or greyscale.
4. Output: PNG, **RGBA**, 8-bit, and render the animation to a folder. Pack with section 4.
5. Frame count: render more than you need (e.g. 48) and let the packer pick 16 evenly spaced frames.

### EmberGen (paid) for smoke, fire and explosions
From JangaFX's own flipbook tutorial:
- Captures come from the **Camera** node, not the default viewport camera. Frame your shot in the default view and use the camera node's "copy from current camera", or the export will have the wrong framing.
- Keep the sim **inside the frame bounds** for the whole range; one stray arm of smoke that pokes out forces you to frame wider and wastes cells.
- Set the **first and last frame** of the useful part (the tutorial used about frame 4 to 120) on every export node; each node has its own range.
- Exports go out as **PNG, TGA or EXR**, chosen in the save dialog. Preview with **P** (play) and arrow keys (step) in the export view.
- Roblox has **no custom shaders**, so motion vectors, normals and six-point lighting channels are useless here. Export the **combined render with alpha** (for normal-blended smoke) or the **emissive** channel on black (for additive fire, `LightEmission` 1).
- Then posterise for the anime look ([[Textures and Flipbooks]]).

Le Lu's texture guide agrees EmberGen is powerful but expensive, GPU-hungry and slow to learn; for a solo Roblox dev, Blender or hand-drawn sheets are usually enough.

### After Effects (paid)
- Comp 1024 × 1024 (or per-frame size), transparent background.
- *Composition → Add to Render Queue*, Output Module **PNG Sequence**, channels **RGB + Alpha**. With plain RGB you lose transparency and get a black background (DazMuky).
- Effects useful for VFX: Roughen Edges (Spiky) on a soft mask for anime spikes and beam ends, Fractal Noise and Turbulent Displace for energy, CC Particle World for spark bursts.

### Photopea or GIMP (free, browser or desktop)
- Fine for single sprites and for **cleaning** frames (erase overspill, fix edges, Levels). Not practical for drawing 16 frames; use them on the final sheet.

## 4. Packing the frames into a sheet

### ffmpeg (free, already installed with yt-dlp on this machine). Tested
```bash
# 16 frames (f_000.png ... f_015.png) -> 4x4 sheet, 256 px cells with 12 px transparent padding
ffmpeg -i frames/f_%03d.png \
  -vf "format=rgba,scale=232:232:flags=lanczos,pad=256:256:12:12:color=white@0,tile=4x4" \
  -frames:v 1 -update 1 sheet_4x4.png

# 8x8: scale=112:112, pad=128:128:8:8, tile=8x8      2x2: scale=480:480, pad=512:512:16:16, tile=2x2
# Too many frames? Keep every 3rd one first:  -vf "select='not(mod(n\,3))',format=rgba,..."
```
`tile` fills rows left to right, top to bottom, which matches Roblox. `color=white@0` keeps the padding white and transparent.

### Python + Pillow (free). Tested
Save as `pack_flipbook.py`, run `python pack_flipbook.py frames_folder sheet.png 4`:
```python
# pack_flipbook.py  <frames_folder> <out.png> <grid 2|4|8>
# Packs a numbered PNG sequence into a 1024x1024 Roblox flipbook sheet.
# Row-major (left to right, top row first), padded cells, transparent WHITE background.
# If there are more frames than cells, picks evenly spaced frames (first and last kept).
import sys, glob
from PIL import Image

src, out, grid = sys.argv[1], sys.argv[2], int(sys.argv[3])
cells = grid * grid
cell = 1024 // grid
pad = {2: 16, 4: 12, 8: 8}[grid]
inner = cell - 2 * pad

files = sorted(glob.glob(f"{src}/*.png"))  # zero-pad your numbers: f_001.png, not f_1.png
if not files:
    sys.exit("no PNG frames found")
if len(files) > cells:
    step = (len(files) - 1) / (cells - 1)
    files = [files[round(i * step)] for i in range(cells)]

sheet = Image.new("RGBA", (1024, 1024), (255, 255, 255, 0))
for i, path in enumerate(files):
    frame = Image.open(path).convert("RGBA")
    # Same scale for every frame: render all source frames on the same square canvas.
    frame = frame.resize((inner, inner), Image.LANCZOS)
    col, row = i % grid, i // grid
    sheet.alpha_composite(frame, (col * cell + pad, row * cell + pad))

sheet.save(out)
print(f"{len(files)} frames -> {out}: Grid{grid}x{grid}, {cell}px cells, {pad}px padding")
```
Source frames must be square (they're resized to the cell). Tested on 16 and 48 generated ring frames; the 48-frame run kept 16 evenly spaced frames.

### ImageMagick montage (free). From the docs, not run here
```bash
# ImageMagick 7. -geometry WxH+X+Y: each tile is resized to WxH and gets X/Y px border on each side.
magick montage frames/f_*.png -tile 4x4 -geometry 232x232+12+12 -background none sheet_4x4.png
```
232 + 2 × 12 = 256, so the sheet comes out 1024. `-background none` keeps transparency, though the border pixels will be transparent **black**; on normal-blended layers, check for halos and prefer the ffmpeg or Python route if you see them. On ImageMagick 6 the command is plain `montage`. On Windows, don't call `convert`: that name is a Windows disk tool.

### TexturePacker (free basic version, paid pro)
Built for atlases, so its defaults break flipbooks. If you use it: **trim off**, **rotation off**, fixed size 1024 × 1024, a grid or fixed-cell layout, extrude or padding on **[Unverified: check option names in your version]**. The Blender "Sprite Sheet Maker" extension is another option.

## 5. Check the sheet before uploading

1. View the PNG over mid-grey: all 16 (or 64) cells present, in order, nothing touching cell borders.
2. Scroll through the frames (EmberGen's P key, Krita's timeline, or a GIF made with `ffmpeg -i f_%03d.png out.gif`).
3. In Studio, set `FlipbookMode = Loop` and `FlipbookFramerate = 2` to see each frame slowly; then switch to the real mode.
4. Confirm the first frame reads alone, because low-memory clients turn flipbooks off **[Docs]**.

## Common mistakes

- Column-first packing, or frames sorted `f_1, f_10, f_11, f_2`.
- Trimming or auto-cropping frames, so the sprite scales and slides each frame.
- A camera that moved during capture (JangaFX hit this in their own tutorial).
- A 1000 × 1000 or 1024 × 1023 sheet: the flipbook silently fails.
- Exporting PNG sequences without alpha (After Effects RGB only).
- Exporting EmberGen's normal or motion-vector channels for Roblox, which can't use them.
- Using 8 × 8 everywhere. 128 px cells look soft on any particle bigger than a fist on screen.

## Checklist

- [ ] Grid chosen by size and speed; 4 × 4 unless there's a reason.
- [ ] Frames on one fixed square canvas, locked camera, same scale.
- [ ] Zero-padded file names; row-major packing; all cells filled (or last cell blank for OneShot).
- [ ] Padding 16 / 12 / 8 px; background white at alpha 0.
- [ ] Sheet is exactly 1024 × 1024 PNG.
- [ ] Checked at 2 fps in Studio; first frame reads alone.

## Sources

- Roblox docs, Particle emitters (layouts, modes, 30 fps cap, OneShot ignores framerate, spacing, memory): https://create.roblox.com/docs/effects/particle-emitters
- Roblox API reference, ParticleEmitter (`FlipbookSizeX/Y`, `FlipbookIncompatible`): https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Dogmath, Roblox flipbooks (sprite sheets) tutorial in under 3 minutes (row-major order, cell sizes): https://www.youtube.com/watch?v=QKuk_Mau09I
- JangaFX, EmberGen Tutorial #0005, Creating Flipbooks for Games: https://www.youtube.com/watch?v=JrBjEoX28-c
- Le Lu, VFX Texture Creation: the ultimate guide: https://www.youtube.com/watch?v=dMthnzpR-eU
- DazMuky, Roblox Beam VFX, Kamehameha (custom textures in After Effects and Photoshop): https://www.youtube.com/watch?v=tWraodzRuZk
- ffmpeg filters documentation (`tile`, `pad`, `select`): https://ffmpeg.org/ffmpeg-filters.html
- ImageMagick montage: https://imagemagick.org/script/montage.php
- LihFolk Vault V2: Designing VFX Textures and Flipbooks in Figma, Sprite Sheets and Frame Animation with ImageRectOffset
- creator-docs ParticleEmitter.yaml (FlipbookIncompatible: "exact multiple of the flipbook layout size"; OneShot ignores FlipbookFramerate), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml
- Engine API dump 0.746 (FlipbookIncompatible default message "Particle texture must be 1024 by 1024 to use flipbooks."): https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/Mini-API-Dump.json
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Textures and Flipbooks]] · [[Painting VFX Textures - Workflow]] · [[Uploading and Testing VFX Textures in Roblox]] · [[VFX Forge Flipbooks]]
