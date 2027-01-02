# Image-matched 3D reconstruction

## Establish the evidence

Inspect the actual supplied image at useful resolution. Record its dimensions, crop, perspective or orthographic appearance, main silhouettes, relative object sizes, occlusion order, horizon, vanishing directions, palette, and lighting. Mark geometry visible in the image separately from plausible hidden geometry. If the file cannot be accessed, say so; do not claim an image-conditioned build from a textual description alone.

If multiple images disagree, identify which view controls which feature. Default to matching the primary reference. Do not redesign, simplify distinctive elements, or replace proportions merely because a procedural generator or existing model makes another shape easier.

## Fit the camera before sculpting detail

1. Match the reference aspect ratio and framing. Estimate projection, focal length or orthographic size, camera height, tilt, target, and horizon.
2. Place a few large masses and prominent landmarks. Compare their screen-space positions and relative sizes.
3. Adjust camera and major geometry together until perspective and silhouette agree. Save that reference camera; keep free inspection controls separate.
4. Refine object shapes, negative spaces, attachments, and material zones in decreasing order of visible impact.
5. Re-render from the saved camera after each substantial pass. Compare side by side or with a registered opacity overlay. Do not rely on visual memory.

For a measurable review, record chosen landmarks in normalized image coordinates and compare silhouette boundaries, bounding boxes, and dominant color areas. Use difference images only after aligning crop and camera. A global pixel similarity score can hide missing geometry and is not proof of identity.

## Completion criteria

Inspect composition, silhouette/proportions, component placement, material/color, and lighting separately. Keep a short list of concrete mismatches and correct the largest first. If progress stops because the source is ambiguous or a tool lacks a needed capability, state the specific mismatch and limitation; do not mark it passed or iterate indefinitely on lighting.

The requested target can be an identical visible view; a single image cannot establish unique hidden geometry, material physics, or a full rig. Never promise exact reconstruction of unobserved surfaces. For an explorable world, build plausible hidden geometry and disclose it. A reference-image billboard, camera projection, or background plate may aid matching, but cannot replace required 3D forms or be presented as reconstructed geometry.

Save the reference camera settings, actual comparison captures, and mismatch notes with the delivery. Keep image references separate from authored textures unless using the image as a texture is part of the requested method.
