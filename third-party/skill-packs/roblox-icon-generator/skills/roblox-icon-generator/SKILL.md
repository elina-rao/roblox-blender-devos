---
name: roblox-icon-generator
description: Roblox icon generator - Claude draws picture-like game icons itself, by code (a Python script), free, with no AI image generator and no credits. Chunky sticker look with a thick dark outline, few flat tones, light from the upper left, transparent PNG, readable at 40 px. Use when the user asks for a "Roblox icon", "icon for my game", "game icon", "shop icon", HUD, item, tool, quest, reward, currency or currency-pack picture or "sticker icon", when a game that already has such icons is missing one, or before paying an image generator for a simple icon. Works for any game, not only Roblox. Not for plain UI symbols (gear, close, arrow, sound), the big thumbnail of a game page, or painted artwork.
---

# Roblox icon generator

The "generator" is you: you write a short script that draws the icon, shape by shape. No AI picture, no image generator, no credits. It works for any game; nothing in it needs Roblox.

`references/look.png` is the goal: 24 icons drawn this way. Look at it before you start and again when you judge your own.

The drawing tools are in `scripts/sticker.py`. They need `python -m pip install numpy opencv-python pillow` (`python3` on a Mac) and nothing else.

## Steps
1. **Look at the real thing first.** If the item exists in the game, look at a picture of its model and write down its big shapes, colors and the one detail everybody would recognize. The icon has to match it in shape and color. If there is no model, look at how such a thing really is built. Also look at the icons the game already has: outline, tones, how full the frame is.
2. **Pick the view.** The one with the clearest outline: tools on a diagonal, containers from slightly above with the content showing. If you can't tell what it is from its black silhouette, choose another view.
3. **Set the look once per game**, at the top of a copy of `sticker.py`: `INK`, `OUTLINE`, `LINE`, `TONES`. All icons of a game share them.
4. **Build it from 5 to 12 big simple shapes, from back to front.** Start from the example closest to yours in `scripts/examples.py`: `burger` (easy), `sword` (medium, tilted), `potion` (glass, liquid, shaded prints), `chest` (hard, something full of something). Draw a tilted part straight around 0,0 and turn it with `place`.
5. **Make the page:** `sheet({'name': picture}, 'sheet.png', beside=[icons the game has])`. It shows each icon large, on a dark HUD row, and at 40 px on dark and on light beside the old ones.
6. **Look at it once, critically**, with the list below. Fix, look again, done.
7. **Show the user the page.** `save` writes 512 and 256 px. Uploading is public and permanent: only after the user's own yes.

```python
from sticker import *
p = Sticker()
p.add(tube(soft([(130, 420), (240, 290), (350, 160)]), 56), 'wood')         # back
p.add(poly(place(box(-120, -66, 120, 66), (350, 160), 40), 16), 'steel')    # front
p.shine((282, 74), (322, 108), w=14); save(p.done(), 'icons', 'mallet')
```

**Shapes:** `poly`, `tube`, `disc`, `ring`, `star`, `heart`, `p.gem`; round lines with `soft`, joined with `|`, cut with `& ~`. A print on a shape: `p.flat(mask, color, inside=shape, shade=darker)`; `edge(mask, dx, dy)` gives the strip on one side. Shapes may stick out 64 px beyond the 512; the error names the side and how far.

**Many icons:** one function each, then `draw_all([sword, bomb, chest], 'icons')` under `if __name__ == '__main__':` draws them at the same time. `sheet` stays one page. For a picture that shows them all off (post, store page): `python scripts/showcase.py icons showcase.png sword gift:-6 gem`.

## The rules of the look
| | |
|---|---|
| Light | always from the upper left: thin light edge there, wider shade at the lower right. `add` does it |
| Tones | three per material. The shade is a deeper color (yellow goes to orange), not the same one with black |
| Shine | one white dash, or dash and dot, on the biggest shiny shape. Not on every part |
| Outline | 20 around the whole, 8 between parts, 5 around small parts, at 512. Very dark navy, not black |
| Prints, dots, folds | no line of their own: `line=0` or `flat`, they differ by color only |
| Corners | nearly all rounded, 4 to 16. Sharp ones only for crystals and blades |
| Frame | filled to the edge in at least one direction, 4 px air. `done` does it |
| Color | one main color on the biggest shape, one accent, the rest neutral |
| Text | none in the picture. Numbers and names belong to the game's interface |

## Mistakes to check for
- **Straight cut edges.** A part that runs off the canvas ends in a flat cut. `done` stops with an error. Move the part in.
- **Slivers and hard cuts where two pictures were put together.** Pasting a piece of one picture into another shows bright slivers and straight edges. Draw the whole thing in layers: back of the opening, content, then the front rim over it.
- **Black crescents.** Seeds, sprinkles or toppings with an ink line each sit in thick black rings. Small things lying flat on something get no line.
- **Dark on dark.** A nearly black part looks fine on grey and is gone on a dark HUD. Big "black" parts use `rubber`; `coal` is for small parts.
- **Too small at 40 px.** The teeth of a key can be correct and still invisible. Make the telling detail about 1.5 times its real size, with clear gaps. Anything under about 25 px at 512 is gone at 40.
- **One picture of a set looks small.** A tall icon looks small beside a wide one. Compare the set side by side; "more" has to look bigger.
- **Thin bent lines for wings or feathers** look like spider legs. Draw one solid shape and cut two lines into it.
- **Slivers behind.** A back shape that sticks out only a few px behind a front one leaves a thin sliver of color. Hide it fully or let at least 15 px show.
- **Leftovers in holes.** What lies behind a ring shows through it. Fill the hole with `flat(..., INK)`, then draw the ring.
- **Flat, wide things** (a cap, a car) look small in a square. Show them higher or at an angle.

A good one is recognized in a second at 40 px, looks like it comes from the same hand as the icons beside it, and still has a small detail to find when it is large.

## Limits
- **Plain UI symbols** (gear, close, arrow, sound) are better taken from a free icon set.
- **Never copy another studio's icon** or trace it. Work from the game's own models and icons, or from how the real thing looks.
- **People, animals with fur, painted or very detailed pictures** are beyond this. That takes an image generator, which costs credits: tell the user the model and the full price and wait for their yes. Never start one because a drawing is hard.
- **Uploading, publishing, replacing icons in a live game:** only with the user's own yes.
