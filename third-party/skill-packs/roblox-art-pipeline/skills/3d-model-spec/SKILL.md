---
name: 3d-model-spec
description: Use before modeling a Roblox prop, crop or pet in Blender or Rodin. Write a one-page mesh spec with scale, triangle budget, materials, pivot and attachment points.
license: MIT
---
# 3D model spec

Give the modeler enough information to place the finished mesh in Studio without guessing its size or orientation.

## Inputs

- An approved still, the asset category and a nearby object for scale.
- The project asset list, naming rules and mesh budgets.

## Steps

1. Look for a matching uploaded mesh first. If it fits, record the verified asset ID and list any changes needed. Leave unknown IDs blank.
2. Use the project's naming scheme for the mesh, export and Open Cloud upload. A simple pattern is `R` plus three digits, category and variant, such as `R012PlanterA`.
3. Describe the silhouette at gameplay distance. For a toy-like crop, use broad leaves and a thick stem. Leave out tiny sculpted veins that disappear on a phone.
4. Record width, height and depth in studs, the forward direction, pivot location and the name and offset of each attachment.
5. Set a triangle limit and list material slots with their surface finishes. Flag missing budget decisions before modeling.

## Example

For a wooden planter, specify 4 × 2 × 2 studs, a bottom-center pivot, and a soil attachment 1.8 studs above the pivot. An example budget is 800 triangles and two material slots, matte wood and soil.

## Output and check

Return the one-page spec with the reference and reuse decision. Check that the pivot puts the base on the ground and that a crop attached at the soil surface will clear the rim.
