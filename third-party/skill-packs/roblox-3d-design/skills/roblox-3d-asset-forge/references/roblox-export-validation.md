# Roblox Export and Validation Checklist

Use the current Roblox documentation and the actual target import path; platform limits and UI can change. Do not rely on stale assumptions.

## Before export

- Save an editable native source file in a separate working directory.
- Apply/retain transforms appropriately; verify scale, orientation, origin, and pivots.
- Check normals, non-manifold geometry, duplicate/internal faces, intersections, UVs, and texture paths.
- Confirm triangle/part/bone/material/texture budgets against project requirements.
- Confirm the intended rig architecture and export only required objects.
- Ensure texture assets are present and paths are portable.

## After export

- Verify the output file exists and is non-empty; record format and tool version.
- Import into Roblox Studio using the intended pipeline.
- Check scale, orientation, materials, hierarchy, pivots, attachments, and collision.
- For Motor6D rigs, test joints and an actual animation.
- For skinned meshes, test representative deformations and inspect weight artifacts.
- Test the asset in its real gameplay context where possible.

## Report format

For each check, report `PASS`, `FAIL`, or `NOT TESTED`, plus evidence and notes. Do not mark Studio import or runtime behavior as passed if it was only reasoned about or simulated outside Studio.
