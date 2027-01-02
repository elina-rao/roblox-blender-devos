# Reference-Driven 3D Asset Workflow

This guide applies to **all** Roblox asset categories, not only creatures: characters, creatures, mounts, weapons, tools, accessories, props, vehicles, buildings, furniture, environment assets, modular kits, and UI-adjacent 3D objects.

## Input checklist

1. Locate the actual uploaded image, drawing, model, texture, or technical file. Record its exact path and type.
2. If the user gave a URL, verify that it is accessible and inspectable. If not, ask for a local upload.
3. For multiple files, identify the primary reference and assign roles to supporting references.
4. Do not assume an agent's prompt context means a 3D tool received the file. Verify tool support and successful input.
5. Keep the source reference unchanged and store working assets separately.

## Reference Match Brief

Before modeling, record:

- Asset type and gameplay purpose.
- Reference file(s) and what each one is used for.
- Match mode: `MATCH`, `ADAPT`, or `REDESIGN`.
- Silhouette, proportions, major shapes, landmarks, and negative spaces.
- Visible-view observations and uncertain/hidden geometry.
- Shape language, color palette, material identities, and focal points.
- Moving components, attachment locations, pivots, openings, and required interactions.
- Performance budget and expected camera distance.
- Acceptance criteria that can be checked visually or technically.

Do not invent hidden details as if they were visible. Make sensible assumptions only when necessary and record them.

## Match modes

- `MATCH`: closely follow the reference, allowing only technical and platform-driven changes.
- `ADAPT`: preserve signature design cues but alter details for Roblox readability, performance, rigging, or originality.
- `REDESIGN`: use the reference as inspiration and intentionally change the design.

When a user explicitly asks to use or match a reference, default to `MATCH`. Do not preserve an existing asset when its silhouette conflicts with the reference.

## Correction loop

1. Block out primary masses and silhouette.
2. Compare against the reference from comparable angles.
3. Write the three to five largest visual mismatches.
4. Correct silhouette and proportions before surface details.
5. Repeat with component placement, material/color, and detail density.
6. Check front/side/rear/three-quarter views where applicable.
7. Check intended gameplay distance.
8. Freeze visual changes only after major acceptance criteria are met; then complete technical validation.

If comparison tools are unavailable, use rendered screenshots or viewport captures and state the limitation. Do not claim pixel-level or image-conditioned matching without evidence.

## Geometry guidance by reference type

- **Single perspective image:** match the visible view; infer unseen geometry conservatively. Do not treat perspective proportions as exact measurements.
- **Orthographic turnaround/blueprint:** align shared landmarks and dimensions across views before modeling.
- **Multiple photographs:** reconcile camera angle, scale, lighting, and occlusion; separate actual material color from lighting effects.
- **Concept art:** preserve design intent and shape language, not necessarily every painted highlight.
- **Existing 3D model:** inspect topology, transforms, hierarchy, materials, and license/ownership constraints before editing.
- **Texture/material reference:** use it to guide surface properties, not as a substitute for correct geometry.
- **Logo or symbol:** preserve legibility, spacing, and silhouette; use geometry only where it makes sense.

## Tool honesty

A URL in a text prompt is not proof that a generation tool consumed the image. If the tool supports image conditioning, provide the actual file through its documented input and verify acceptance. If only text-to-3D is available, use the brief to guide generation and then manually inspect and correct the result. If no modeling or generation tool is available, do not claim to have created or edited a mesh.

## Blender reference images

For Blender modeling, reference images can be placed in the viewport and aligned to orthographic views. The official Blender manual describes image empties and their display options: [Blender Manual — Empties](https://docs.blender.org/manual/en/latest/modeling/empties.html). Viewport reference images are modeling guides, not mesh geometry and not a substitute for importing or modeling the asset.
