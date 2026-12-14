---
title: Material and Lighting Pass
date: 2026-12-13
tags: [environment, materials, lighting]
status: untested
---

# Material and Lighting Pass

Checklist for stages 7 and 12 of [[Reference-to-Roblox Workflow]]. Untested guidance that points to the detailed notes.

## Materials

- Limit each building to 3-5 core materials; vary colour and trim instead of adding more.
- Use `Material` plus `MaterialVariant` or SurfaceAppearance for custom looks: [[Materials Textures and PBR]] · [[Skill - Roblox Asset Import]].
- Tile textures at a consistent texel density so a wall and its neighbour match.
- Keep roughness readable; avoid pure white and pure black.

## Lighting

1. Pick a mood and time of day first ([[Lighting Mood and Time of Day]]).
2. Choose the lighting technology that matches your target devices ([[Lighting Technologies and Settings]]).
3. Add interior lights deliberately: a handful of well-placed lights beat many weak ones; each shadowed light costs performance.
4. Add atmosphere, colour correction and bloom lightly ([[Stylized Lighting Recipes]]).
5. Recheck on a phone: interiors that look fine on a monitor are often too dark on mobile.

## Done when

- [ ] Materials listed in the building note and applied consistently
- [ ] Lighting set for day and night if the game has a day cycle
- [ ] Screenshot taken from the same angle as the reference for [[Final Reference Comparison]]

Links: [[Environment Building MOC]] · [[00 Home]]
