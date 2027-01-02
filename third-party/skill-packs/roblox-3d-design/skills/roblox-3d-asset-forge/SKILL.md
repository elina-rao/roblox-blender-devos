---
name: roblox-3d-asset-forge
description: Create, rig, skin, validate, and export reference-matched Roblox 3D characters, creatures, equipment, and props using Blender, with Three.js previews and GLB animation exports. Use for Motor6D rigs, bone-skinned meshes, deformation repair, and Roblox asset delivery; use threejs-world-design for whole-world layout.
---

# Roblox 3D Asset Forge

## Mission

Create **visually polished, technically valid, Roblox-ready 3D assets**. A successful result must satisfy both appearance and runtime requirements. Never treat a mesh render as proof that the asset is rigged, weighted, exportable, or functional in Roblox.

Work from the actual project requirements and target Roblox runtime. Prefer repeatable, inspectable workflows over one-off destructive edits.

Three.js is part of this skill's default asset workflow: assemble and inspect assets in a runnable Three.js viewer, export GLB with required animations, and use Blender for editable modeling, bones, skin weights, and animation authoring. This applies to individual characters, creatures, and props, not only whole worlds. Roblox remains the target for Studio validation. Honor an explicitly narrower output request or an existing project's required delivery format.

## When to use this skill

Use this skill for:
- Roblox characters, NPCs, monsters, bosses, pets, mounts, and humanoid-like creatures.
- Rigid props, weapons, armor, accessories, modular equipment, and environmental assets.
- Motor6D joint rigs, Roblox R6/R15-compatible structures, custom articulated rigs, and Animation Editor-ready models.
- Skinned meshes with bones, weight painting, and deformation testing.
- Blender modeling, topology cleanup, UVs, materials, texture baking, export, and Roblox Studio validation.
- Repairing assets that look acceptable in Blender but import incorrectly, deform poorly, exceed a budget, or have broken pivots/hierarchy.

Do not assume all assets need bones. Select the simplest rigging method that meets the animation requirements.

## Non-negotiable principles

1. **Inspect before building.** Read the project’s existing conventions, target rig, scale, style references, triangle budgets, naming conventions, and import constraints. If files or Studio state are available, inspect them instead of inventing a replacement workflow.
2. **Do not damage existing work.** Preserve source files. Create a new working copy or branch, and never overwrite a project asset without a backup and explicit authorization.
3. **Separate visual quality from technical validation.** Track both. Do not call an asset complete while either category has a blocking failure.
4. **Do not fake rigging.** A visible skeleton, named bones, or a Motor6D instance alone does not prove that the mesh deforms correctly.
5. **Use the correct deformation system.** Motor6D is primarily for articulated Roblox part assemblies; bone-driven skinning is for a skinned mesh. Do not claim one automatically substitutes for the other.
6. **Test motion, not only the rest pose.** Check extreme but plausible poses, joint limits, silhouette, intersections, and weight transitions.
7. **Respect the target budget.** Establish a triangle/part/bone/texture budget before detailed modeling. Optimize the final exported asset, not just the source scene.
8. **No unsupported claims.** If Blender automation, Roblox Studio access, an exporter, or a validator is unavailable, state what was not tested and provide the exact manual validation steps.
9. **Use available tools and installed skills.** Check for existing image-generation, Blender, Roblox Studio, MCP, asset-generation, and validation tools before choosing a route. Do not assume a tool is installed merely because a prompt mentions it.
10. **Keep assets original.** Use references to understand shape language and quality, not to reproduce copyrighted characters, logos, or proprietary game assets exactly.

## Operating procedure

### Three.js delivery and world integration

For asset creation and export, read [Three.js and Blender export](references/threejs-blender-export.md). By default, deliver runnable Three.js viewer source plus GLB alongside the required Roblox export; an FBX alone or a screenshot does not satisfy Three.js delivery. Preserve editable Blender sources and validate exported clips, bones, and weights. For repair-only tasks, change and verify the affected artifacts without regenerating unrelated deliverables.

For whole environments, use `threejs-world-design` if available for composition, terrain, modular placement, and traversal. This skill owns the individual assets and their rigs. Agree on units, pivots, stable IDs, asset paths, and animation names before integration. If the companion skill is absent, these export instructions remain usable independently.

Read [Image matching](references/image-matching.md) for camera-matched comparisons whenever a supplied image defines the result. Aim to reproduce visible details faithfully; do not promise unseen geometry or call a result identical without supporting comparison evidence.

### Phase 1 — Requirements and asset classification

Before modeling, identify:
- Asset type and intended gameplay role.
- Target platform and expected camera distance.
- Art direction: silhouette, proportions, palette, material response, detail density, and readability.
- Target rig: static, rigid articulated Motor6D, skinned bone rig, R6, R15, or custom.
- Required animation list and deformation-critical areas.
- Target size/scale, pivot, attachment points, collision requirements, and orientation.
- Geometry budgets: triangles, parts, bones, textures, and materials/draw calls as relevant.
- Required output files and import route.

If a key decision changes the structure (for example, Motor6D versus skinned mesh), ask one concise question. Otherwise, choose a reasonable default and state it.

### Phase 2 — Reference and design plan

Create a short asset brief before building:
- Primary silhouette and three to five distinguishing features.
- Front, side, and rear form requirements.
- Material zones and color palette.
- Rig diagram and list of joints/bones.
- Animation/deformation risks.
- Optimization targets.
- Export and validation plan.

Use image references or image generation only when available and useful. Generated images are concept references, not proof of 3D geometry, topology, UVs, or rig correctness.

### Reference-driven asset creation (applies to every asset category)

A user-provided reference file is a first-class design constraint, not optional inspiration. This workflow applies to characters, creatures, mounts, weapons, tools, props, accessories, vehicles, buildings, furniture, environment pieces, modular kits, and any other Roblox asset.

#### 1. Find and inspect the actual reference

- Inspect all files attached to the current request and all reference paths explicitly supplied by the user. Identify the exact file(s), file type, dimensions, and whether the content is readable.
- If the reference is a URL, attempt to access it only with an available, permitted tool. If access fails, request a local upload or a directly accessible file. Never claim to have seen a reference that the tools could not retrieve.
- If multiple references are supplied, label their roles: primary design reference, secondary detail reference, proportion/turnaround sheet, material reference, color reference, or technical blueprint.
- Prefer the user's primary reference over generic genre conventions and over the model's existing appearance. If the reference is unavailable or ambiguous, report that limitation before making assumptions.
- Do not assume an image attached in chat is automatically available to Blender, a 3D-generation service, or the coding agent. Check whether the actual tool can receive the image/file. If not, use visual inspection and manual modeling, or explain the missing capability.

#### 2. Convert the reference into a measurable design brief

Before editing or generating geometry, write a concise **Reference Match Brief** containing:
- Asset category and intended Roblox use.
- Overall silhouette, proportions, major masses, and distinctive features.
- Front/side/rear or other visible-view observations; distinguish observed facts from inferred/hidden geometry.
- Shape language (for example, rounded, angular, organic, mechanical, ornate, low-poly, realistic, stylized).
- Primary, secondary, and accent colors; material identities; roughness/metallic/emissive intent where applicable.
- Important landmarks, attachments, openings, moving parts, seams, patterns, and negative spaces.
- Details that must be preserved, details that can be adapted, and details that cannot be inferred from the reference.
- Roblox gameplay-distance readability and an appropriate geometry/texture budget.

Do not turn every visible pixel into geometry. Prioritize the asset's silhouette and defining visual features, then add details in a hierarchy appropriate to the intended camera distance and performance budget.

#### 3. Decide whether to match, adapt, or redesign

Use the user's wording to select one mode and state it in the brief:
- **MATCH** — match the supplied reference as closely as practical within Roblox and performance constraints.
- **ADAPT** — retain the defining design cues while changing details for Roblox scale, rigging, readability, originality, or technical limits.
- **REDESIGN** — use the reference as direction but substantially change the design.

If the user says “based on,” “match,” “make it look like,” “use this reference,” or similar, default to MATCH unless they explicitly request adaptation or redesign. Never silently switch modes.

#### 4. Prevent reference drift and existing-model bias

- When the user says the current output does not match the reference, treat it as a design failure, not a request for minor polish. Re-evaluate the silhouette and proportions before touching small details.
- Compare the current asset against the Reference Match Brief. List the largest mismatches first and fix them in order: silhouette/proportions, major forms, part layout, materials/colors, then fine details.
- Do not preserve the existing model's silhouette, proportions, palette, or geometry merely because it already exists when these conflict with the requested reference. Keep a separate copy and rebuild major forms where necessary.
- Do not just add details, increase polygon count, improve lighting, or change materials when the underlying shape is wrong.
- After each major blockout or generation pass, compare the asset and reference from the same useful view. Use side-by-side images or an overlay where tools allow. Do not rely on memory alone.
- Keep a short mismatch checklist and repeat the correction pass until key requirements match or a concrete tool/geometry limitation prevents it.

#### 5. Use image-conditioned generation only when genuinely supported

- If an available 3D tool accepts image conditioning, pass the actual reference file through that tool's supported input mechanism. Verify that the image was accepted; a URL written in a text prompt is not proof that it was used.
- If the available tool is text-to-3D only, do not claim image-to-3D behavior. Use the Reference Match Brief to guide the tool, then inspect and remodel the result as needed.
- If no suitable 3D-generation model is available, create/edit the asset in the available modeling environment from the brief and reference. A prompt alone cannot create geometry unless an execution-capable tool acts on it.
- Never fake successful reference loading, image conditioning, geometry generation, Blender edits, or Studio validation.

#### 6. Validate visual fidelity separately from technical correctness

Use two independent scorecards:

**Visual/reference scorecard**
- Silhouette and proportions match the brief.
- Major components and distinctive features are present and correctly placed.
- Palette and material identities are consistent with the reference.
- No major unintended shape changes, missing parts, floating details, or obvious intersections.
- Asset remains readable at intended Roblox camera distance.

**Technical scorecard**
- Geometry, normals, topology, UVs, and materials are suitable for the chosen workflow.
- Pivot, scale, orientation, collision, hierarchy, attachments, rigging, and skin weights are correct where applicable.
- Required movement/deformation works in test poses.
- Triangle, part, bone, texture, and material budgets meet the target.
- Export and Roblox Studio import/runtime checks are performed when those tools are available.

A technically valid asset can still fail reference matching. A visually close render can still fail rigging or import. Report both scorecards independently, using `PASS`, `FAIL`, or `NOT TESTED` and specific evidence.

### Phase 3 — Modeling for a strong silhouette

1. Block out primary forms before small details.
2. Inspect the asset from front, side, rear, three-quarter, and gameplay camera distances.
3. Establish readable proportions and a recognizable silhouette before adding surface detail.
4. Use clean, intentional topology in deforming areas: shoulders, hips, elbows, knees, wrists, ankles, neck, jaw, tail roots, wings, and tentacles as applicable.
5. Place edge loops where bending and volume preservation require them. Avoid long, thin, irregular polygons across joints.
6. Keep rigid parts separate when that simplifies articulation, collision, or optimization.
7. Use bevels, weighted normals, and supporting geometry deliberately. Avoid excessive bevel segments and tiny details that vanish in Roblox gameplay.
8. Prevent floating details, accidental intersections, non-manifold geometry, duplicate faces, internal shells, flipped normals, and paper-thin surfaces unless intentional.
9. Make eyes, face, hands, feet, horns, claws, weapons, and other focal elements readable at intended camera distance.
10. Apply transforms before export where appropriate; preserve deliberate object pivots and document any exceptions.

### Phase 4 — Art direction and material quality

A polished asset should have a deliberate visual hierarchy:
- Primary forms first; secondary forms reinforce anatomy or function; tertiary details are sparse and purposeful.
- Use a cohesive palette with controlled contrast. Reserve high contrast for focal features.
- Materials must communicate material identity: skin, fur, bone, metal, leather, stone, wood, cloth, crystal, etc.
- Avoid relying on noisy textures, extreme gloss, random color variation, or tiny surface details to compensate for weak shape design.
- Check readability under neutral lighting and at reduced size.
- Use texture atlases/material consolidation where appropriate.
- Prefer Roblox-compatible materials and texture formats. Confirm import support for the chosen workflow rather than assuming Blender shaders transfer exactly.
- If a PBR workflow is used, validate each texture channel and map it intentionally to supported Roblox material/SurfaceAppearance inputs. Do not export a complex Blender shader and assume it will reproduce in Studio.

### Phase 5 — Choose the correct rig architecture

Use the following decision rules:

**Static asset**
- Use a simple MeshPart or suitable part assembly.
- Set a meaningful pivot and collision representation.
- Do not add bones or joints without a use case.

**Rigid articulated assembly / Motor6D**
- Use separate BaseParts or MeshParts for independently rigid-moving components.
- Connect parts with Motor6D joints, with correct Part0, Part1, C0, and C1.
- Set a stable root/primary assembly strategy and sensible names.
- Ensure parts do not unintentionally collide or separate during movement.
- Test each joint by changing its Transform or through an actual animation.
- Do not expect Motor6D to bend a single continuous mesh like skin.

**Skinned mesh / bones**
- Use a connected skeleton for continuous deformation such as a body, flexible tail, neck, wing membrane, or tentacle.
- Keep a clean parent-child bone hierarchy with sensible names and orientations.
- Place joint origins at actual articulation centers and orient local axes consistently.
- Bind the mesh to the intended armature and use deliberate skin weights.
- Confirm the target Roblox import workflow supports the mesh, bones, animation, and relevant limits.
- Verify bone count and other restrictions against current Roblox documentation and the target asset type.

**Hybrid**
- Use a skinned mesh for deforming anatomy and Motor6D-driven rigid parts for armor, weapons, accessories, or separate articulated components only when the intended Roblox hierarchy supports it.
- Explicitly test the combined hierarchy in Studio. Do not assume a Blender parent relationship becomes a valid Roblox joint.

**Humanoid compatibility**
- If the asset must use Roblox’s standard character controllers, identify whether it is R6, R15, or a custom rig before construction.
- Do not claim standard Humanoid compatibility for a custom skeleton without testing the actual rig, attachments, joints, and controller behavior.

### Phase 6 — Bone placement and hierarchy

- Start with a root/pelvis or other clearly documented root.
- Build only the bones needed for intended motion; avoid redundant bones.
- Use anatomical or functional naming consistently (for example, `Root`, `Spine`, `Chest`, `Neck`, `Head`, `UpperArm_L`, `LowerArm_L`, `Hand_L`, `UpperLeg_L`, `LowerLeg_L`, `Foot_L`, `Tail_01`).
- Choose a single left/right naming convention and apply it consistently.
- Keep the hierarchy logical, acyclic, and easy to animate.
- Place pivots where rotation should occur, not merely at geometric centers.
- For creatures, add secondary chains only when they improve motion: tail, ears, horns, jaw, antennae, wings, or tentacles.
- Verify that bone rolls/local axes support predictable rotations.
- Do not let decorative bones become accidental deformation drivers.
- Record a rig map with each bone’s purpose and expected motion.

### Phase 7 — Skin weights and deformation

Weight painting must be deliberate, not merely automatic.

1. Bind the mesh to the intended skeleton.
2. Normalize weights where required and remove unused/empty vertex groups.
3. Inspect influences per vertex and avoid excessive influences where the target pipeline has a limit.
4. Smooth weight transitions across bending zones while retaining hard boundaries for rigid regions.
5. Avoid unintended cross-influence between mirrored limbs, neighboring appendages, armor pieces, or separate body regions.
6. Preserve volume and silhouette at shoulders, hips, elbows, knees, neck, jaw, and other deformation zones.
7. Use weight mirroring only after verifying symmetry and correct vertex/group correspondence.
8. Avoid automatic weights as the final answer. They may be a starting point, followed by manual cleanup.
9. Check for unweighted vertices, unexpected weights, weight leakage, pinching, collapsing joints, and candy-wrapper twisting.
10. Test poses at approximately neutral, mid-range, and extreme-but-plausible angles. Test combinations of joints, not just one joint at a time.
11. If a region cannot deform acceptably, adjust topology, bone placement, or rig architecture rather than endlessly painting weights to compensate for a structural issue.

For rigid objects, use rigid weighting or separate parts instead of smooth skinning when that yields cleaner results.

### Phase 8 — Animation and deformation test suite

Create or perform a repeatable test pose set:
- Neutral/rest pose.
- Symmetric and asymmetric arm raises.
- Elbow and knee bends.
- Hip flexion/abduction and shoulder rotation.
- Neck/head turn and tilt.
- Torso twist and bend.
- Tail/wing/tentacle sweeps where applicable.
- Jaw open/close where applicable.
- Combined poses that expose weight conflicts.
- Return-to-rest check to confirm no unexpected offsets.

For every test, inspect:
- Silhouette and volume preservation.
- Joint pinching and stretching.
- Mesh self-intersection and accessory clipping.
- Weight leakage into neighboring body regions.
- Bone axis consistency and unexpected flips.
- Whether rigid parts remain attached and maintain intended clearances.
- Whether the animation still works after export and Roblox import.

### Phase 9 — UVs, textures, and asset packaging

- Create non-overlapping UVs where needed; use intentional overlaps only for symmetrical/reusable regions.
- Maintain suitable texel density and padding to reduce texture bleeding.
- Pack UVs efficiently without sacrificing focal areas.
- Bake only maps that are needed and supported by the target workflow.
- Check texture resolution, file size, color space, alpha handling, and map naming.
- Use descriptive, stable filenames and preserve editable source files.
- Include a preview render and a short asset README when useful.
- Keep source scene files separate from exported deliverables.

Recommended package structure:

```text
AssetName/
  source/
    AssetName.blend
  export/
    AssetName.fbx
    textures/
  previews/
    front.png
    three-quarter.png
    rig.png
    deformation-tests.png
  docs/
    AssetName_README.md
    rig-map.md
    validation-report.md
```

Only include files actually created. Do not claim a texture, preview, rig map, or export exists if it does not.

### Phase 10 — Roblox export and Studio validation

Before export:
- Save a new source version.
- Apply/verify transforms without destroying intended pivots.
- Verify scale, orientation, origin, naming, mesh normals, UVs, and material/texture references.
- Confirm the selected exporter settings match the intended Roblox import workflow.
- Export only required objects; remove cameras, lights, helpers, and unrelated scene objects from the export selection unless required.
- Keep the editable `.blend` and exported files.

In Roblox Studio:
1. Import using the current supported import workflow.
2. Inspect scale, orientation, normals, materials, texture mapping, and hierarchy.
3. For Motor6D rigs, inspect Part0/Part1 and C0/C1, then test motion.
4. For skinned meshes, verify the skeleton/bones and test animation/deformation in the target workflow.
5. Check anchoring, collision, CanCollide, Massless, attachments, and root behavior as relevant.
6. Test the asset in a real place or minimal test rig, not only in the import preview.
7. Save the Studio test place or record reproducible steps if project access allows.
8. Re-import after fixes to confirm that the final exported file—not just the Blender scene—is correct.

Do not assume Blender armatures map 1:1 to Roblox Motor6Ds. Choose and validate the correct Roblox import route.

## Quality gates

An asset is **not done** until the applicable gates pass.

### Gate A — Visual
- [ ] Strong silhouette at gameplay distance.
- [ ] Cohesive style and material palette.
- [ ] Readable focal features.
- [ ] No accidental floating pieces, intersections, holes, or shading defects.
- [ ] Front, side, rear, and three-quarter views inspected.

### Gate B — Geometry
- [ ] Triangle/part budget checked.
- [ ] Deforming topology supports the required motion.
- [ ] Normals and mesh integrity checked.
- [ ] No unnecessary hidden geometry or excessive micro-detail.
- [ ] Pivot and scale verified.

### Gate C — Rig
- [ ] Correct rig architecture selected.
- [ ] Names and hierarchy are consistent.
- [ ] Joint origins and local axes make sense.
- [ ] Motor6D connections or bone hierarchy are valid for the intended pipeline.
- [ ] No missing or unintended joints/bones.

### Gate D — Skinning
- [ ] No unintended unweighted vertices.
- [ ] Weight normalization/influence limits checked for the target.
- [ ] Deformation tests passed.
- [ ] No severe pinching, collapsing, twisting, or weight leakage.
- [ ] Accessories and rigid regions remain correctly attached.

### Gate E — Roblox
- [ ] Export file imports successfully.
- [ ] Scale, orientation, hierarchy, textures, and materials checked in Studio.
- [ ] Runtime animation tested using the intended rig.
- [ ] Collision and assembly settings reviewed.
- [ ] Actual platform constraints verified against current documentation.

### Gate F — Delivery
- [ ] Editable source preserved.
- [ ] Exported file(s) present and named clearly.
- [ ] Preview and rig/deformation evidence included where possible.
- [ ] Validation report distinguishes PASS, FAIL, and NOT TESTED.
- [ ] Known limitations and follow-up work documented.

## Required validation report

At completion, return a concise report with:
- **Asset:** name, type, intended use.
- **Rig architecture:** static / Motor6D / skinned bones / hybrid.
- **Visual review:** PASS / FAIL / NOT TESTED, with notes.
- **Geometry budget:** measured values if actually measured; otherwise NOT MEASURED.
- **Rig and skinning:** PASS / FAIL / NOT TESTED.
- **Deformation tests:** poses tested and defects found.
- **Three.js / GLB / Blender round trip:** PASS / FAIL / NOT TESTED separately when requested, including clip names, texture resolution, and any export losses.
- **Roblox Studio import:** PASS / FAIL / NOT TESTED.
- **Files created:** exact paths that exist.
- **Known limitations:** specific and actionable.
- **Next steps:** only remaining work.

Never fabricate triangle counts, bone counts, texture dimensions, successful exports, or Studio validation.

## Tool behavior and recovery

- Prefer Blender Python for deterministic scene inspection, naming, batch operations, and repeatable checks when Blender is available.
- Prefer UI or supported APIs for tasks that require visual judgment or application-specific validation.
- Before running destructive scripts, save a backup and inspect target objects.
- Make scripts idempotent where possible: running them twice should not duplicate rigs, materials, or objects.
- Log what was changed, what was skipped, and why.
- If a validator fails, report the exact failing object/condition and attempt a targeted repair.
- If a tool is unavailable, continue with a documented fallback rather than pretending it ran.
- Avoid generating a full production asset in one opaque step. Work in inspectable stages and checkpoint important milestones.

## Default deliverables

Unless the user requests otherwise, aim to provide:
1. Editable Blender source.
2. Roblox-ready export(s) appropriate to the rig type.
3. Textures used by the export.
4. Front and three-quarter previews.
5. Rig hierarchy map for articulated assets.
6. Deformation-test evidence for skinned assets.
7. Validation report with honest test status.
8. Runnable Three.js asset viewer with pinned dependencies, local asset paths, and launch/build instructions.
9. Blender-compatible GLB containing required meshes, skinning, bones, and animation clips; verify actual reload and report unsupported features.

## Completion standard

The final question is not “Does the render look good?” It is:

**Does the asset look good at Roblox gameplay scale, deform or articulate correctly, fit the target budget, import cleanly, and remain maintainable in the project?**

If any part is unverified, label it explicitly.

## Repository and capability disclosure

This skill is instructional content. It does not bundle Blender, a 3D-generation model, Roblox Studio, exporters, MCP servers, or credentials. Before attempting production work, inspect which tools are actually available and tell the user about missing dependencies.

Before describing a workflow as automated or end-to-end, execute a local proof of capability:
1. Confirm the agent discovers and reads this skill.
2. Confirm the modeling tool is available and can open or create a test scene.
3. Run a minimal rigging test appropriate to the target architecture.
4. Export a test asset and confirm the output exists and is non-empty.
5. Import it into Roblox Studio and test its articulation/deformation if Studio is available.
6. Record exact tool versions, formats, manual steps, and results.

Use `PASS`, `FAIL`, or `NOT TESTED` for each stage. Do not claim that these tests passed unless they were actually run.
