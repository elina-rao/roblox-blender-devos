---
name: rodin-model-gen
description: Use when turning an approved reference image into a Roblox asset with Rodin. Check for reusable models, prepare an FBX or GLB export and record it in the asset manifest.
license: MIT
---
# Rodin model generation

## Inputs

- A reference PNG cleared for upload, a mesh spec and an asset name such as `R012PlanterA`.
- The project asset manifest and any approved generation allowance.

## Steps

1. Search the manifest for a matching mesh or uploaded asset. Reuse a verified match. If a new run needs credits beyond the approved allowance, stop with the prepared brief. Never buy credits.
2. Choose a still that clearly shows the silhouette, material boundaries and important openings. Use it as the image input. Add a short note about the shapes that must survive generation.
3. Record the operation ID so an interrupted job can be checked before retrying. Keep keys and private material out of the log.
4. Export FBX or GLB with textures. Keep the original export and work on a copy. For a GLB that needs cleanup, inspect it in Blender for holes, stray faces and texture seams.
5. Compare triangle count, material slots, scale, pivot and attachments with the mesh spec. Check the result in a Studio test place from the reference angle and at gameplay distance.

## Example

For a planter, use a three-quarter view showing the inner rim. If the mesh fills the opening, correct it before placing a crop. Check that the soil attachment still sits inside the rim.

## Output and check

Return the model, textures, comparison shot and a manifest row with the asset name, reference, operation ID, export filename, triangle count and review status. Add an upload ID only after verification.
