---
name: blender-beauty-scene
description: Use when staging a Roblox map or prop scene in Blender for visual review. Match three camera views and export full-size PNGs and phone crops under a shared lighting preset.
license: MIT
---
# Blender beauty scene

## Inputs

- GLB scene, approved palette, lighting preset and three reference angles.
- Available system and GPU memory for the render.

## Steps

1. Import the GLB into a working scene. Check scale, textures and material assignments before lighting it.
2. Match the three reference cameras. If the brief leaves them open, choose an establishing view, a player-height approach and a close view of the focal point. Save each camera for repeat comparisons.
3. Apply the named preset and the approved palette. For winter dusk, keep warm windows distinct from the sky and preserve texture in sunlit snow.
4. Check memory headroom and render a small preview before starting the full batch. If the preview clips highlights or drops textures, fix that first.
5. Export a 1920x1080 PNG and a 667x375 phone crop per camera. Pair them on a contact sheet, keeping the same framing across variants.

## Example

Compare a plaza, a garden and a shop entrance under one dusk preset. If only the shop snow turns solid white, inspect its material before changing exposure across the map.

## Output and check

Return the PNGs, contact sheet and location of the review JSON. Record the camera, preset, image filenames and visible issues for each view in that file. Label these as Blender renders. Use separate Studio captures to judge gameplay.
