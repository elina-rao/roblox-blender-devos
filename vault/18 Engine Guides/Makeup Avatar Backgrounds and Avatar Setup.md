---
title: Makeup Avatar Backgrounds and Avatar Setup
date: 2026-12-28
tags: [engine, avatar, marketplace]
status: researched
---

# Makeup Avatar Backgrounds and Avatar Setup

Three avatar tools: makeup (layered face textures), backgrounds (a picture behind the avatar on profiles) and Avatar Setup (turns a plain mesh into a rigged, caged body or accessory).

## Makeup
1. Get the official template head and textures from the makeup page. Do not rename the template objects.
2. Paint three regions: `TransferTexture_Eyes_01`, `TransferTexture_Lips_01`, `TransferTexture_Face_01` (add `_02` and up for more layers).
3. Import in Studio; it becomes `Decal` objects. Marketplace makeup: at most 6 decals and 1K textures. Made in a game: up to 4K.
4. Eyebrows and eyelashes are layered accessories with inner and outer cages, at most 4,000 triangles each.

## Backgrounds
- 2560 x 1440, sRGB, flat RGB with **no alpha channel**, up to 20 MB.
- Important content in the centre; tall objects behind the horizon line; clear floor where the avatar stands. Roblox fades the edges itself.
- Upload in Creator Hub. It costs 200 Robux, needs ID or parental verification, and publishing needs Roblox Plus and an advance fee. Check the current numbers.

## Avatar Setup (body)
1. Prepare the mesh: front facing -Z, A or T pose, watertight except eyes and mouth, two separate eyes and three separate mouth parts, no accessories, textured, within 10,742 triangles (head 4,000).
2. Select the model, **Avatar tab → Avatar Setup**.
3. Preset **Platform Avatar** to sell it, **Development Avatar** for your own NPCs and characters.
4. **Set Up**, then use **Check Body**, **Check Face** and **Test in Experience**.

## Common mistakes
- Uploading a background PNG that still has an alpha channel.
- Running Avatar Setup on a head alone with the 2D face option, or on a model that already has `FaceControls`.
- Treating a downloaded character as ready. Most need fixes, and you need the right to use it.

## How to test
Walk, jump, emote and wear layered clothing on the result; try several skin tones for makeup. Uploading costs Robux and publishes: ask before you do it. **Not tested here.**

## References
- [Makeup](https://create.roblox.com/docs/en-us/avatar/makeup.md) — official docs · opened 2026-12-28
- [Makeup specifications](https://create.roblox.com/docs/en-us/avatar/makeup/specifications.md) — official docs · opened 2026-12-28
- [Backgrounds](https://create.roblox.com/docs/en-us/avatar/backgrounds.md) — official docs · opened 2026-12-28
- [Background specifications](https://create.roblox.com/docs/en-us/avatar/backgrounds/specifications.md) — official docs · opened 2026-12-28
- [Avatar Setup](https://create.roblox.com/docs/en-us/avatar-setup.md) — official docs · opened 2026-12-28
- [Avatar Setup requirements](https://create.roblox.com/docs/en-us/avatar-setup/auto-setup-requirements.md) — official docs · opened 2026-12-28

Written from the official Roblox Creator Docs (CC BY 4.0), reworded and shortened.

See also: [[UGC Avatar Items and Accessories]] · [[Dynamic Heads]] · [[Layered Clothing Creation Workflow]]

Links: [[Engine Guides MOC]] · [[00 Home]]
