---
tags: [vfx, textures, cc0, licences, assets, kenney, flipbook, roblox]
source_confidence: medium (licences read from each source's own page on 2026-11-04; pack contents partly unverified)
updated: 2026-11-05
---
# Free VFX Texture Sources and Licences

> [!tldr]
> - **CC0 first.** CC0 means no attribution and commercial use allowed, so it is safe to ship in a monetised Roblox game. Anything else (CC-BY, "free for personal use", "pay what you want" bundles) needs its licence read and recorded.
> - Best free starting points: **Kenney Particle Pack** (80 sprites at 512 × 512, CC0), **Unity Labs VFX image sequences and flipbooks** (about 30 Houdini smoke, fire, cloud and explosion sims, CC0), and the **user's own CC0 library** for noise and surface detail.
> - Treat downloaded textures as **raw material**: convert to white-on-alpha, posterise to anime value steps, re-pack to Roblox's 1024 grid, and keep the original zip plus its licence text in a `_licences` folder.
> - **Never** rip textures from other Roblox games or from Toolbox models you don't own. A texture id you didn't upload can be taken down, and copying a rival's art is the fastest way to a DMCA strike.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Source table

| Source | What you get | Licence | Fit for an anime PvP game |
|---|---|---|---|
| **Kenney Particle Pack** (kenney.nl/assets/particle-pack) | 80 particle sprites, 512 × 512 (the page confirms count and size). Contents as remembered: circles, flares, stars, sparks, smoke puffs, magic shapes, traces **[Unverified: open the zip]** | **CC0** (stated on the page) | Excellent base set. Most sprites are white on transparent already, so they tint in engine. Use them as placeholders and as stamps for your own sheets |
| **Unity Labs, Free VFX image sequences and flipbooks** (Unity blog, 2016) | About 30 sims: candle, disc and wispy smoke, clouds, explosions, fireballs, flames. Each as a pre-built flipbook, an EXR sequence and a TGA sequence | **CC0** (the post links CC0 1.0) | Realistic. Re-pack the TGA frames to 1024 and **posterise** before use, or they clash with cel-shaded effects ([[Textures and Flipbooks]]) |
| **OpenGameArt**, e.g. Reactorcore "fire smoke animations" | Pixel-art fire and smoke frames | CC0 on that page; **licences vary per item** on the site | Pixel style only; check each item's licence field |
| **CGHEVEN free smoke and fire flipbooks** | 25 flipbooks in 6 × 6 and 8 × 8 grids (August 2025 post) | Listed as CC0 **[Unverified: read the download page]** | 6 × 6 does not map to a Roblox preset; use `Custom` layout with `FlipbookSizeX/Y` = 6, or re-pack to 8 × 8 |
| **Brackeys VFX Bundle** (itch.io) | Particle textures, flipbooks, sprite sheets | Mixed: a remix of several creators' packs | Read the bundled licence file item by item before shipping |
| **ambientCG, Poly Haven** | PBR surfaces and noise-like materials (rock, ground, cracks) | CC0 | Cut out crack patterns, rock grain and noise for ground decals and erosion masks |
| **A CC0 texture library** (below) | 2K textures and 4K HDRIs | CC0 (already curated) | Surface detail and noise, not ready-made sprites |
| **Your own procedural generators** | Noise, rings, gradients from Krita, GIMP filters, Blender or a Python script | You own it | The most reliable route; see [[Painting VFX Textures - Workflow]] |

## 2. A CC0 texture library

The CC0 library in LihFolk V1 has two top-level folders (listed only, not opened):

| Folder | Use for VFX textures |
|---|---|
| `Textures 2K` | Source material for **cracks, rock grain, dirt, and noise**. Desaturate, threshold (Levels or Curves), invert if needed, and cut out to white on alpha for ground-crack decals, debris variety sheets and erosion masks. Downscale 2K to 512 or 1024 before upload |
| `HDRIs 4K` | Not used for particle textures. Useful in Blender as lighting when rendering mesh-to-sprite sheets, and as reference for sky glow colour |

Ready-made sprites such as stars, slashes and sparks are **not** in that library; get those from Kenney or paint them.

## 3. Licence hygiene

1. Download into a dated folder per source and **keep the original zip** and the licence or readme file next to it.
2. Add one line per texture to a sheet: file, source URL, licence, date, Roblox asset id after upload.
3. CC-BY is usable, but it requires credit. Put credits in the game description or an in-game credits panel, and don't mix CC-BY files into packs you might share as CC0.
4. "Free for personal use" and "non-commercial" are **not** fine for a game with game passes or developer products.
5. Upload under the **group** that owns the game when the game is group-owned, so the ids stay usable ([[Uploading and Testing VFX Textures in Roblox]]).
6. AI-generated textures: check the generator's terms for commercial use and keep the prompt and date. Roblox moderation treats them like any other image.

## 4. Converting a downloaded texture into a Roblox-ready one

| Problem in the download | Fix |
|---|---|
| Coloured sprite (orange fire) | Desaturate, then Levels so the core reaches white. Tint in engine with `Color` |
| Black background, no alpha | Either keep it and use `LightEmission = 1` (additive hides black) **[Docs]**, or convert black to alpha (GIMP *Colors → Color to Alpha*, Krita *Filter → Colors → Color to Alpha*) for a normal-blended layer |
| Odd grid (6 × 6, 5 × 5) or odd frame size | Split the frames and re-pack to 2 × 2, 4 × 4 or 8 × 8 on 1024, or use the `Custom` layout ([[Flipbook Sheet Production]]) |
| Realistic soft smoke | Posterise to 3-4 levels, then a slight blur of 1-2 px to anti-alias the bands |
| Bigger than 1024 | Downscale yourself with a good filter (Lanczos) before upload, instead of letting Roblox do it |

## Common mistakes

- Shipping a pack because its store page said "free" without reading the licence.
- Using the same Kenney flare as everyone else unchanged. Players have seen it in hundreds of games; at least recolour, re-shape or combine it.
- Uploading a 2K surface texture straight to a particle: it gets downscaled anyway and costs a full 1024 texture.
- Mixing realistic Unity Labs smoke with hand-drawn slashes without posterising.
- Losing track of which ids came from which source, so a takedown can't be traced.

## Checklist

- [ ] Every shipped texture is CC0, owned, or has its licence (and credit) recorded.
- [ ] Original zips and licence files kept.
- [ ] Converted to white or greyscale on alpha, or deliberately additive on black.
- [ ] Re-packed to a Roblox flipbook grid and at most 1024 px.
- [ ] Uploaded by the account or group that owns the game.

## Sources

- Kenney, Particle Pack (80 files, 512 × 512, CC0): https://kenney.nl/assets/particle-pack
- Unity blog, Free VFX image sequences and flipbooks (CC0): https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks
- OpenGameArt, fire smoke animations: https://opengameart.org/content/fire-smoke-animations
- CGHEVEN, free smoke and fire assets: https://cgheven.com/blog/top-free-smoke-fire-vfx-assets-for-real-time-rendered-use
- Brackeys VFX Bundle: https://brackeysgames.itch.io/brackeys-vfx-bundle
- Roblox docs, Particle emitters (`.png` with transparency preferred; `LightEmission` 1 hides dark regions of a texture without alpha): https://create.roblox.com/docs/effects/particle-emitters
- LihFolk Vault V2: Legal Basics - IP Licenses and Assets, Designing VFX Textures and Flipbooks in Figma

Related: [[Anime PvP VFX MOC]] · [[Painting VFX Textures - Workflow]] · [[Texture Recipes - Slashes Stars Sparks Smoke]] · [[Flipbook Sheet Production]] · [[Textures and Flipbooks]]
