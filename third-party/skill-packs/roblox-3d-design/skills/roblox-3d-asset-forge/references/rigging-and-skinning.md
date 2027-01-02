# Rigging and Skinning Notes

## Choose architecture by motion requirement

- Static mesh: no rig unless there is a clear use case.
- Motor6D: separate rigid parts that rotate/translate as units.
- Bone-skinned mesh: continuous deformation such as limbs, faces, tails, cloth-like forms, tentacles, or wing membranes.
- Hybrid: only when the target Roblox hierarchy and import workflow support it; validate the combination in Studio.

## Weighting

- Keep influences intentional and smooth across joints.
- Inspect shoulders, hips, elbows, knees, wrists, ankles, neck, jaw, tail roots, wing roots, and other bending areas relevant to the asset.
- Avoid abrupt weight transitions, detached vertices, collapsing volume, and unrelated bones influencing decorative geometry.
- Test representative and extreme-but-plausible poses. A rest-pose render is not a deformation test.

## Motor6D checks

- Validate `Part0`, `Part1`, `C0`, and `C1`.
- Check pivots, hierarchy, anchoring, collision behavior, and root assembly.
- Test joints with an actual animation or controlled transforms.

## Evidence

Report rig architecture, joint/bone counts, deformation poses tested, known defects, and whether Studio validation was actually performed.
