---
name: ui-kit-clean
description: Use when an approved Roblox UI mockup needs reusable PNG frames, buttons or toggles. Remove labels and icons from a working copy while preserving borders, spacing and transparency.
license: MIT
---
# Clean UI kit

Use this optional method when the design calls for reusable image pieces. A screen built with code can follow the same approved mockup without a PNG kit.

## Inputs

- A mockup PNG you have permission to edit, the current palette and target screen sizes.
- A list of parts that repeat across screens or change with player state.

## Steps

1. Keep the source intact. Mark the frame edges, corner shapes, shadows, padding and areas where text or icons will change.
2. On a copy, separate the icons and remove baked-in labels. Rebuild the exposed background from neighboring colors and texture. Preserve the original border thickness and transparent edges.
3. Export the plain frame, decorative variants, button states, tabs, toggles and icons as separate PNGs. Name each by role or state. Keep seasonal decoration on its own layer when possible.
4. Inspect the edges on light, dark and checkerboard backgrounds. Place a short label and a long label over the cleaned button at desktop and phone sizes.
5. Compare the assembled screen with the approved mockup. Document which pieces are optional and which palette belongs to this screen.

## Example

A shop might use `frame-plain`, `frame-checker`, `frame-winter-props`, `buttons-green`, `buttons-tabs`, `settings-toggles` and `icons`. The settings screen can reuse the plain frame without the winter trim.

## Output and check

Return the PNG kit and a preview with new labels. Check for ghost lettering, clipped corners, color fringes and stretched borders.
