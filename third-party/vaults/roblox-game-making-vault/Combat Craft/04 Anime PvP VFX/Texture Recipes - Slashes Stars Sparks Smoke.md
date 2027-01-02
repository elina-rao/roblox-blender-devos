---
tags: [vfx, textures, recipes, krita, gimp, slash, impact, sparks, smoke, cracks, lightning, speed-lines, shockwave, roblox]
source_confidence: medium (recipes assembled from tutorials and rule of thumb; starter generator script run and checked 2026-11-04; Roblox settings point to measured values in sibling notes)
updated: 2026-11-05
---
# Texture Recipes - Slashes Stars Sparks Smoke

> [!tldr]
> - Ten recipes for the starter library: **slash crescent**, **impact star**, **soft glow / gradient**, **spark streak**, **cel smoke puff**, **ground crack**, **electric arc**, **speed lines**, **shockwave ring**, **wind or energy strip**. All white on alpha, tinted in engine.
> - Krita steps are given; GIMP or Photopea equivalents are in brackets. Paint at 2× and export at the listed size ([[Painting VFX Textures - Workflow]]).
> - Anime rule for every recipe: **hard silhouette, soft interior, small white core, lots of negative space.**
> - A tested Python generator makes four of them (glow, ring, star, radial speed lines) as placeholders in seconds; paint the hero versions by hand.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

Every recipe ends with "Roblox use", which links to the note holding the emitter or beam values.

## 1. Slash crescent (single card, plus a 16-frame flipbook)

**Single card (512):**
1. Canvas 1024², guides at the centre. Ellipse tool: draw a circle about 80% of the canvas; draw a second circle offset toward one side and about 85% of the first one's size.
2. Fill the first circle white, then select the second and delete: a crescent, thick in the middle, pointed at both tips. Erase one tip back so it tapers longer (the tail).
3. Layer 2: duplicate, Gaussian blur 12-20 px, put below: the glow.
4. Body band: lower the inner half of the crescent to 60-70% opacity with a soft eraser at low flow; keep a thin 100% line on the **outer** edge (the cutting edge).
5. Breakup: a few streaks along the arc with the smudge or blending brush (direction of the swing), and 2-3 nicks in the inner edge with a hard eraser.
6. Export 512.

**Flipbook (4 × 4, 256 cells):** frames 0-3 sweep in (the arc grows from the head), 4-5 hold at full shape, 6-15 erode: the tail and inner edge go first, the outer rim last, then thin out to nothing **[Measured, LihFolk recipe]**. Draw frames 0, 4 and 10 first, then in-betweens ([[Flipbook Sheet Production]]).

Roblox use: flat cards with `VelocityPerpendicular`, OneShot ([[Slash and Arc VFX]], [[Textures and Flipbooks]]).

## 2. Impact star (512)

1. Canvas 1024², centre guides. Krita **Multibrush**, type Symmetry or Mirror, **4 copies** (or 8 for a denser star) (Le Lu).
2. Line tool with horizontal symmetry: draw one long thin wedge from near the centre to about 85% of the radius; fill it white. Multibrush repeats it around the centre. (GIMP/Photopea: draw one wedge with Free Select, fill, duplicate the layer and rotate 90° three times.)
3. Second layer: shorter wedges (about 45% radius) on the diagonals, 75-80% opacity.
4. Core: a white disc about 15% of the canvas, then a blurred copy below it for the glow.
5. Variants: 3 stars with different spike counts and lengths, so random picks don't repeat (VFX Apprentice's variation point).

Roblox use: the flash layer, `LightEmission` 1, very short life, random `Rotation` ([[Anime Impact VFX Anatomy]]).

## 3. Soft glow and gradients (256-512)

- **Radial glow:** gradient tool, radial, **white at 100% to white at 0%** (never to black). Make the falloff steeper than linear (ease-in curve) and reach 0 at about 90% of the radius.
- **Linear gradient strip** (for beam fades and trail ends): white to transparent white along one axis.
- **Ring gradient** (for dome flashes): radial gradient with 0% centre, 100% at 80% radius, 0% at 90%.
- Keep these at 256: gradients have no detail to lose, and they cover big areas, so they're the cheapest place to save memory.

Roblox use: underlays and auras with low `Brightness` and high transparency because they cover large areas ([[Color and Value for Readable VFX]]).

## 4. Spark streak (128-256)

1. Canvas 512 × 512 (it will be stretched by `VelocityParallel`, so draw it **vertical** and thin).
2. Line tool, pressure brush: one stroke from a thick bright head to a needle-thin tail, about 70% of the canvas height.
3. Duplicate, blur 6-10 px, below: soft halo.
4. Keep the head 100% white and the tail fading to 30%.
5. Export 128 or 256.

Roblox use: `Orientation = VelocityParallel`, high speed, short life, high `Brightness` (tiny sprites can be bright) ([[Weapon Trails and Impact VFX by Class]]).

## 5. Cel-shaded smoke puff (512; or a 4 × 4 flipbook)

1. Silhouette: a cluster of 4-7 overlapping circles of different sizes, filled white at **60%** (the body tone). Bias them to one side so the puff has a direction.
2. Shadow band: a second layer at **35-40%**, painted as a crescent on the bottom-away side of each circle; hard edges (anime cel step), not a blur.
3. Highlight band: a small **90-100%** crescent on the top-lit side of the largest circles.
4. Edges: a 1-2 px blur only, to anti-alias. Optionally a few hard-edged holes near the rim for breakup.
5. Flipbook version: frame 0 small and dense, growing over frames 1-6, then holes open and spread (erode from the inside out), the last 3 frames are thin wisps. Or render from Blender and **posterise to 3-4 levels** ([[Flipbook Sheet Production]]).
6. Photo route (spydurhank, GIMP): cut a smoke or cloud shape from a CC0 photo with Free Select, Invert, Cut; *Colors → Desaturate*; then Posterize; save rotated variants for frames.

Roblox use: dust puffs with `LightEmission` 0 and a dark saturated tint for the shadow layer, or 0.3 for a lit puff; never grey ([[Color and Value for Readable VFX]], [[Ground Debris and Craters]]).

## 6. Ground crack (512-1024, for a flat decal or flat card)

1. Start from a crack or dry-earth photo in a CC0 texture library or ambientCG (CC0) ([[Free VFX Texture Sources and Licences]]).
2. Desaturate, then Levels or Threshold until only the cracks remain dark. Invert so cracks are white.
3. Or draw: a hard brush, 5-7 main branches from the centre, each splitting 2-3 times and thinning out. Make the main branches jagged: short straight segments with sharp turns.
4. Remove everything near the edge, and fade the outer branches to transparent.
5. A second, wider "glow" version (blurred) for an energy crack, tinted with the element colour on `LightEmission` 1.

Roblox use: a flat card (`VelocityPerpendicular` on an emitter pointing up, Speed 0.001) or a Decal on a thin part; pair with debris ([[Ground Debris and Craters]]).

## 7. Electric arc (4 × 4 Random sheet, or a strip for beams)

1. Line tool, short straight segments with random sharp angles between two points across the cell (left to right). The main bolt is about 6-8 px wide at 256 cells.
2. Add 2-3 thinner branches splitting off and ending in points.
3. Duplicate, blur 4-8 px below: glow. Core stays 100%, glow 50%.
4. Draw **16 different bolts** (one per cell). In Roblox `Random` mode with a fast framerate, they crackle without needing a smooth animation ([[Textures and Flipbooks]]).
5. Beam version: one long zigzag strip that tiles left to right, or 3-4 strips swapped every 0.05 s ([[Scrolling Textures for Beams and Meshes]]).
6. Procedural shortcut: the free online effect generators listed in Simon Trümpler's database have lightning and electric presets (Le Lu); clean the output in Photopea.

Roblox use: crackle around a source and on stunned targets ([[Element Themes]]).

## 8. Speed lines (512-1024)

- **Radial (impact frames, dashes toward camera):** many thin wedges pointing at the centre, starting at 45-70% of the radius and ending before the edge; random widths and opacities 55-100%; **empty centre**.
- **Parallel (side dashes):** thin horizontal streaks of random lengths, tapered at both ends, mostly transparent canvas.
- Krita: line tool with a pressure-tapered brush; for radial, set Multibrush to 12-16 copies and vary the strokes by hand afterwards so the pattern isn't mechanical.
- Roblox use: ScreenGui ImageLabel for impact frames, or a beam or card for dashes ([[Impact Frames and Screen Effects]], [[Dash and Movement Trails]]).

## 9. Shockwave ring (512; thin and thick versions)

1. Ellipse tool from the centre (hold Shift and Ctrl in Krita to drag from the centre, per Le Lu): a circle at 88% radius, filled white.
2. Delete an inner circle at about 82% for a thin ring (70% for a thick one).
3. Inner falloff: a radial gradient inside the ring from transparent at the centre to 50-60% at the inner edge, so the ring has body when it's huge.
4. Optional breakup: erase a few gaps (a broken ring reads as wind; a full ring as force).
5. Flipbook alternative: the ring expanding and thinning over 16 frames, rendered with the packer in [[Flipbook Sheet Production]].

Roblox use: flat cards scaled up with an ease-out size curve ([[Shockwaves and Rings]]).

## 10. Wind or energy strip (512 × 128, tiling)

1. Canvas 1024 × 256, Krita **Wrap Around Mode** on (W).
2. Blending brush strokes left to right at different heights, varying pressure; a few thin bright streaks with the line tool.
3. Wrap mode off; fix any seam by Offset + clone brush (Krita's own tutorial notes wrap mode alone isn't always perfectly seamless).
4. Vertical gradient mask so the top and bottom edges fade to 0.
5. Export 512 × 128.

Roblox use: beam with `TextureMode = Wrap` and `TextureSpeed` ([[Scrolling Textures for Beams and Meshes]]).

## 11. Generator for placeholders (tested)

Makes `glow_soft_512`, `ring_shock_512`, `star_impact_512` and `speedlines_radial_512` as white on alpha. Run `python make_basics.py out_folder` (needs Pillow: `pip install pillow`).

```python
# make_basics.py <out_folder>: white-on-alpha starter textures (glow, ring, star, speed lines)
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
S = 512; C = S / 2

def save(alpha, name):  # RGB stays white everywhere; only alpha carries the shape
    im = Image.new("RGBA", (S, S), (255, 255, 255, 0)); im.putalpha(alpha); im.save(f"{out}/{name}.png")

def radial(fn):  # build an alpha image from a function of distance to the centre
    im = Image.new("L", (S, S), 0)
    im.putdata([int(fn(math.hypot(x - C, y - C))) for y in range(S) for x in range(S)])
    return im

# 1. Soft glow: steep radial falloff that reaches 0 well before the edge
save(radial(lambda d: max(0, 1 - d / (C * 0.9)) ** 2.2 * 255), "glow_soft_512")

# 2. Shockwave ring: hard bright rim, soft inner falloff, nothing outside
def ring_a(d):
    r = d / (C * 0.88)
    if r > 1: return 0
    return 255 if r > 0.93 else 255 * (r / 0.93) ** 6 * 0.6
save(radial(ring_a).filter(ImageFilter.GaussianBlur(1.5)), "ring_shock_512")

# 3. Impact star: 4 long spikes + 4 short, bright core
star = Image.new("L", (S, S), 0); d = ImageDraw.Draw(star)
for i in range(8):
    a = i * math.pi / 4; L = C * (0.85 if i % 2 == 0 else 0.42); w = 0.09
    tip = (C + math.cos(a) * L, C + math.sin(a) * L)
    l = (C + math.cos(a + math.pi / 2) * C * w, C + math.sin(a + math.pi / 2) * C * w)
    r = (C + math.cos(a - math.pi / 2) * C * w, C + math.sin(a - math.pi / 2) * C * w)
    d.polygon([tip, l, r], fill=200)
d.ellipse((C - 40, C - 40, C + 40, C + 40), fill=255)
save(star.filter(ImageFilter.GaussianBlur(1.2)), "star_impact_512")

# 4. Radial speed lines: thin wedges from outside in, empty centre, faded before the edge
random.seed(7); sl = Image.new("L", (S, S), 0); d = ImageDraw.Draw(sl)
p = lambda ang, rr: (C + math.cos(ang) * rr, C + math.sin(ang) * rr)
for i in range(70):
    a = random.uniform(0, 2 * math.pi); w = random.uniform(0.004, 0.012); r0 = random.uniform(0.45, 0.7) * C
    d.polygon([p(a, r0), p(a - w, C * 0.9), p(a + w, C * 0.9)], fill=random.randint(140, 255))
fade = radial(lambda dist: 255 if dist < C * 0.82 else 0).filter(ImageFilter.GaussianBlur(10))
save(ImageChops.multiply(sl, fade), "speedlines_radial_512")
print("written to", out)
```
Checked over a dark background: all four render as intended with clean transparent edges. They are deliberately plain; use them for blocking ([[VFX Timing and Layering]]) and replace the hero ones with painted versions.

## Common mistakes

- Symmetric, perfectly smooth shapes that look like clip art. Add one broken edge or nick.
- Slashes thick at both ends: no direction.
- Smoke with soft airbrush shading instead of 2-3 hard value steps under a cel-shaded game.
- Lightning drawn as smooth curves; it needs straight segments and sharp turns.
- Speed lines that fill the centre and cover the action.
- Ring textures with a filled centre, which turn into a big disc when scaled up.
- One crack texture used for every impact; make 3-4 and rotate them randomly.

## Checklist

- [ ] Starter library: crescent card and 4 × 4 sheet, 3 stars, glow, spark, smoke puff or sheet, 3 cracks, lightning sheet, radial and parallel speed lines, thin and thick ring, one tiling strip.
- [ ] Each one white on alpha with three value bands; edges clear.
- [ ] Each exported at its listed size (128-512, sheets 1024).
- [ ] Variants exist for anything that plays on every hit.
- [ ] Each linked to its Roblox use note and registered in the effect library ([[Building an Effect Library]]).

## Sources

- Le Lu, VFX Texture Creation: the ultimate guide (Multibrush stars, symmetric line plus fill, curve tool, centre guides, blur glow, smudge for wind, wrap mode): https://www.youtube.com/watch?v=dMthnzpR-eU
- VFX Apprentice, Textures, Meshes, Shaders (core flash, soft glow, tiling ring, erosion maps, variation): https://www.youtube.com/watch?v=ZG_RUL9egl4
- Krita, Advanced texturing effects with Krita (wrap mode seams and clone fix): https://www.youtube.com/watch?v=HPwVdOJo-28
- spydurhank, Particle texture creation tutorial (GIMP photo cut-out, desaturate, rotated variants): https://www.youtube.com/watch?v=pslMfTBFAEY
- MrWonderHow, Flipbook particle animation in Roblox, lightning sheet: https://www.youtube.com/watch?v=iW9Z1Iss5I8
- LihFolk Vault V2: Slash VFX Recipes - Crescent and Ring (sweep, hold, erode frame plan), Designing VFX Textures and Flipbooks in Figma

Related: [[Anime PvP VFX MOC]] · [[Painting VFX Textures - Workflow]] · [[Flipbook Sheet Production]] · [[Textures and Flipbooks]] · [[Element Themes]]
