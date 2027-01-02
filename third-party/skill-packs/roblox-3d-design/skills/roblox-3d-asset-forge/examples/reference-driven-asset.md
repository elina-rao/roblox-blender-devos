# Reference-Driven Roblox Asset — Reusable Prompt

Use the `roblox-3d-asset-forge` skill and read `references/reference-driven-workflow.md` before starting.

## Inputs
- **Reference file(s):** `[attach or provide exact local paths]`
- **Asset type and purpose:** `[character / creature / weapon / prop / vehicle / environment / accessory / other]`
- **Match mode:** `MATCH` unless I explicitly request `ADAPT` or `REDESIGN`
- **Target Roblox use:** `[gameplay role and camera distance]`
- **Style:** `[realistic / stylized / low-poly / cartoon / mechanical / etc.]`
- **Budget:** `[triangle, part, bone, texture limits if known]`
- **Required output:** `[blend, FBX, texture files, Roblox model, screenshots, report]`

## Task

1. Inspect the actual reference files. Tell me which files you could successfully open and inspect. Do not pretend a URL or attachment was consumed by a tool if it was not.
2. Produce a Reference Match Brief covering silhouette, proportions, major forms, defining features, materials/colors, visible views, uncertain hidden areas, pivots/attachments, and technical constraints.
3. Inspect the existing project and tools. Preserve the source asset and work in a separate copy.
4. Model the primary silhouette and major components first. Do not add fine detail until the overall shape and proportions match the brief.
5. Compare the result against the reference from comparable angles. List and correct the largest mismatches in order: silhouette, proportions, component placement, palette/materials, then small details. Do not merely polish an existing model if its shape conflicts with the reference.
6. Use actual image conditioning only if the available 3D tool supports it and the image is passed through its supported input. Otherwise, use the reference brief to guide modeling and be explicit about the limitation.
7. Select a suitable static, Motor6D, bone-skinned, or hybrid architecture based on actual movement requirements. Do not add rigging when the asset does not need it.
8. Optimize for Roblox without sacrificing the defining visual features. Create proper pivots, attachments, collision, UVs, materials, hierarchy, and rigging where relevant.
9. Validate visual matching separately from technical quality. Test deformations and import into Roblox Studio if the tools are available.
10. Deliver the editable source, exports, required textures, screenshots from useful views, a list of assumptions, and a report with `PASS`, `FAIL`, or `NOT TESTED` for each visual and technical criterion.

## Hard constraints

- Do not silently change from MATCH to ADAPT or REDESIGN.
- Do not preserve conflicting geometry simply because it already exists.
- Do not treat higher polygon count, extra detail, or better lighting as a fix for wrong proportions.
- Do not fabricate successful image loading, mesh generation, rigging, export, or Studio testing.
- If an essential reference is inaccessible, stop and request the actual file rather than guessing.
