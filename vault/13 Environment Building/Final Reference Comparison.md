---
title: Final Reference Comparison
date: 2026-12-13
tags: [environment, review, reference]
status: untested
---

# Final Reference Comparison

Stage 14 of [[Reference-to-Roblox Workflow]]: judge the finished build against the reference. The scoring table below is an untested method. The outline check has been run on one photo of a phone box, in Blender only.

> [!tip] Blender model? Compare before you export
> `blender/reference_match.py` in the Dev OS repository finds the photo's camera, renders your model from the same viewpoint and shows what is missing (red) or too much (blue). Example with numbers: <https://github.com/elina-rao/roblox-blender-devos/tree/main/docs/examples/phone-box>.

## Procedure

1. Capture in-game screenshots from the same viewpoints as the reference images (front, entrance, main interior, one detail).
2. Place reference and screenshot side by side (a Canvas or an image table in the *Building Reference* note).
3. Score each criterion 1-5 and write one sentence of evidence.

| Criterion | What to check |
|---|---|
| Silhouette | roofline, massing, footprint |
| Proportions | door, window and floor heights vs reference |
| Materials | main materials read the same |
| Colour and mood | palette and lighting feel |
| Detail density | enough to look lived in, not cluttered |
| Readability | clear entrance, clear paths for players |
| Performance | within budget on a phone |

4. List fixes, rebuild the weakest area, compare again.

> [!verified] Only claim what you checked
> Record the device, date and who tested. A building is `tested` only after the performance and collision pass in [[Collision Interaction and Performance Pass]].

Links: [[Environment Building MOC]] · [[00 Home]]
