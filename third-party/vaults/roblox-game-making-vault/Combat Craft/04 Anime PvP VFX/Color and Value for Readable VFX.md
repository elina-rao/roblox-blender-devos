---
tags: [vfx, color, value, contrast, lightemission, readability, roblox]
source_confidence: medium-high (style guides, Roblox docs on blending, vault blind-review results)
updated: 2026-11-05
---
# Color and Value for Readable VFX

> [!tldr]
> - **Value before hue.** Every frame needs three values: a thin **white-hot core**, a saturated **element body**, and a **dark contrast** that is deep and saturated, never grey.
> - `LightEmission = 1` is additive glow, and additive layers stack toward white. `LightEmission = 0` with a saturated `Color` and higher `Brightness` gives solid colour that holds up on bright maps.
> - **The bigger the sprite on screen, the lower its brightness.** Tiny sparks can be very bright, but a big ring or glow card should be dim and mostly transparent.
> - Use one dominant hue plus at most one accent. Keep pure white for the flash and thin cores.
> - Set `LightInfluence = 0` on VFX so the map's lighting doesn't tint them, and test on your brightest map, your darkest map, and in greyscale.

Labels: **[Docs]** · **[Measured]** (LihFolk reference project, blind reviews) · **[Rule of thumb]** · **[Unverified]**.

## 1. The three-value stack

| Value | Role | How in Roblox |
|---|---|---|
| **White / near-white** | heat, contact, the leading edge | small flash and edge layers; `Color` white to a pale tint, `LightEmission` 1, `Brightness` 3-20 |
| **Element body** | identity and shape | mid-value saturated hue, `LightEmission` 0.3-1 depending on how solid the material should look |
| **Dark** | edge contrast, shape definition | non-additive layer (`LightEmission` 0), dark *saturated* tint (blue-black, oxblood, deep violet), transparency 0.1-0.4 |

The vault's blind reviews found that grey dark layers read as "muddy" and missing dark layers read as "flat" or "washed out". Only the three-value stack scored well **[Measured]**. The League style guide makes a related point: avoid 0% and 100% value in the *body* and keep the extremes for the flash.

## 2. Blending properties (exact behaviour)

| Property | Range | Behaviour **[Docs]** |
|---|---|---|
| `LightEmission` | 0-1 | 0 is normal alpha blending, 1 is additive. Overlapping additive particles brighten each other |
| `LightInfluence` | 0-1 | how much scene lighting affects the colour. 0 is unlit (best for VFX). The default is **0 from `Instance.new` and 1 when inserted in Studio** |
| `Brightness` | ≥ 0 | scales emitted light when `LightInfluence` is 0. Values above 1 push into bloom |
| `Color` | ColorSequence | multiplies the texture, so author textures white or greyscale and tint in engine |
| `Transparency` | NumberSequence | 0 opaque, 1 invisible |

Community tricks, all labelled **[Unverified, used in tutorials]**:
- **Slightly negative `LightEmission`** (for example -0.1) on a layer darkens it into an ink or outline look (Develuper, Twist VFX). The docs (rechecked 2026-11-05) describe only 0 (normal blending) and 1 (additive) and state no range; negative values are accepted but their effect is undocumented and could change **[Unverified]**.
- **LightEmission on dark-fringed textures** hides black halos from textures with premultiplied edges.

Beams and Trails have the same `LightEmission`, `LightInfluence` and `Brightness` trio. Neon meshes glow from `Color` and get stronger at lower transparency.

## 3. Brightness by screen area

| Sprite size on screen | Starting `Brightness` (LightEmission 1) | Transparency |
|---|---|---|
| Specks, sparks, glints (<2% of screen) | 5-30 | 0 |
| Mid shapes: star, slash core (5-15%) | 1-3 | 0-0.3 |
| Large rings, glows, auras (>20%) | 0.1-0.8 | 0.6-0.95 |

All values are **[Rule of thumb]**; tune them with your game's Bloom on. The reason is additive light: a big glowing card adds to every pixel it covers and turns the screen white.

## 4. Palette per effect

- **One dominant hue** (the element), **one accent** (often the complement, desaturated, small), and **white** for heat.
- Keep VFX more saturated than the environment, and maps slightly muted. Most top battlegrounds maps are low-saturation greys, browns and greens, so effects pop **[Rule of thumb]**.
- **Element-dark, not black:** fire uses deep red-brown, lightning deep indigo, water navy, wind deep teal (or no dark layer at all; see [[Element Themes]]), and dark energy uses violet-black with a red or magenta rim.
- **Team and enemy readability:** if your game has teams or parties, consider tinting *your own* effects slightly less saturated, or lowering their opacity on your own screen, so enemy telegraphs stand out. Several competitive games do this **[Unverified for Roblox titles]**.

## 5. Testing

1. In Studio, add a ColorCorrectionEffect with `Saturation = -1` to view the effect in greyscale. If it disappears, the values are too close.
2. Test on the brightest arena (snow, sand, sky) and the darkest (cave, night).
3. Test with graphics quality at 1 and at 10, because bloom and some effects drop at low quality **[Docs: test at lowest and highest Editor Quality Level]**.
4. Check colour-blind safety: hit, block and parry must differ in **shape and value**, not only in red versus green.

## Common mistakes

- An all-additive stack gives a white blob on snow maps.
- Grey smoke or dark layers look dirty. Saturate them.
- `Instance.new` emitters left at `LightInfluence` 0 while the Studio templates were tuned at 1 (or the reverse), so they look inconsistent.
- High brightness on large sprites blows out bloom and hides the opponent.
- Two competing accent hues give a rainbow mess.
- Colour as the only identifier (red fire next to red blood).

## Checklist

- [ ] White core, element body and saturated dark are all present in every frame.
- [ ] `LightInfluence` set explicitly (0 for VFX).
- [ ] Brightness inversely proportional to sprite area.
- [ ] One hue plus at most one accent.
- [ ] Passes the greyscale test and works on the brightest and darkest maps.
- [ ] Hit, block and parry distinguishable without colour.

## Sources

- Roblox docs, Particle emitters (LightEmission, LightInfluence, Brightness): https://create.roblox.com/docs/effects/particle-emitters
- League of Legends VFX style guide: https://nexus.leagueoflegends.com/wp-content/uploads/2017/10/VFX_Styleguide_final_public_hidpjqwx7lqyx0pjj3ss.pdf
- VFX Apprentice, 10 League of Legends VFX design tips: https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips
- Develuper, How to ACTUALLY Use VFX in Roblox: https://www.youtube.com/watch?v=TkNZETIu0CM
- LihFolk Vault V2: VFX Readability and Value - Lessons from Blind Reviews, Particle Emitters In Depth
- creator-docs ParticleEmitter.yaml, LightEmission: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Element Themes]] · [[VFX Principles for Combat]] · [[VFX Forge MOC]]
