---
name: lighting-preset
description: Use when setting up or comparing four times of day in Roblox Studio or Blender. Save named presets and check highlights, shadow color and readability at desktop and phone sizes.
license: MIT
---
# Lighting presets

## Inputs

- A test place or Blender scene, approved light references and the current palette.
- A fixed view with a bright surface, a shadowed path and a focal object.

## Steps

1. Choose the four times of day from the brief. If none are specified, start with dawn, midday, dusk and night. Pair each with a reference.
2. Save the starting settings. Keep the camera and materials fixed while adjusting light direction, intensity, ambient color and exposure for each time.
3. Name each preset and record its values in the project notes. When matching Blender and Studio, compare frames from both tools and save the settings for each separately.
4. Make a comparison sheet with a 1920x1080 frame and a 667x375 crop for every preset. Check the focal object, path edges and bright surfaces in each pair.
5. Reuse the same named preset across map variants. If a single area fails, check its local lights and materials before changing the shared preset.

## Example

For golden dusk, warm the sunlit wall and keep the shadows crisp blue. If the snow loses all surface detail or the path becomes a flat gray patch, adjust the light and repeat the pair.

## Output

Return a preset module or a settings list for the place or scene, plus the comparison sheet. Flag any time of day that still obscures the route.
