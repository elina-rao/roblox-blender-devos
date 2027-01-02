# Three.js, Blender, and Roblox interchange

## Ownership and formats

Three.js owns browser scene assembly, controls, and rendering. Blender owns editable meshes, UVs, deform rigs, skin weights, and authored animation. Keep native sources; GLB is an interchange artifact, not a lossless replacement for a `.blend` file. Deliver a runnable Three.js project with pinned matching core/addon versions and a lockfile. Use a local HTTP development server, relative asset paths, and explicit load errors.

Use GLB for portable geometry, supported materials, skeletons, skinning, and clips. Three.js `scene.toJSON()` is an optional engine-specific snapshot, not Blender interchange. Save runtime behavior and presentation settings in source or a manifest; JavaScript logic, physics, controls, and postprocessing do not become Blender systems through GLB.

## Units, axes, and placement

Record source units, runtime units, up/forward axes, root convention, and target size. Let the exporter/importer perform their documented coordinate conversion before adding any corrective rotation. Use an asymmetric test object with a known dimension and forward marker to detect mirroring, axis swaps, and double scaling. Measure it after each import. Define a project-specific studs conversion for Roblox and verify actual imported dimensions.

Keep local asset transforms separate from world placement. Store quaternions with an explicit component order and transform space. Avoid negative or nonuniform scale above deforming meshes. Do not apply transforms to a bound rig without checking the bind pose and animations. Preserve origins at intended hinges, sockets, or modular snap points.

## Rigs and clips

Separate authoring controls from the export skeleton. Bake evaluated IK, constraints, and procedural motion into supported transform tracks when required by the chosen exporter. Preserve all joints needed for skinning and hierarchy, not just a guessed subset. Keep the mesh bound; applying an armature modifier into a static mesh loses deformation.

Record each required clip's name, frame range, frame rate, duration, loop intent, and root-motion policy. Inspect the installed Blender exporter's animation modes and action/track selection; do not assume every action is automatically exported. Test idle/locomotion transitions, contact points, extreme poses, and loop seams as appropriate. Keep root translation deliberate to avoid both animation and controller moving the asset twice.

After export, compare the actual clip list with the intended list, and inspect each clip at start, middle, end, and a deformation-critical pose. Check missing bones, invalid bind relationships, unweighted vertices, and influence limits against the target, without inventing universal limits.

## Three.js loading and export

Load GLB using `GLTFLoader` and retain its `scene` and `animations`. Configure required compression decoders only for extensions actually used. See [GLTFLoader documentation](https://threejs.org/docs/pages/GLTFLoader.html).

Use `AnimationMixer` rooted at the imported asset and advance it with delta time in seconds. Build clip selection from actual loaded names. Reset/stop previous actions when testing isolated clips; deliberately configure blending for transitions. See [AnimationMixer](https://threejs.org/docs/pages/AnimationMixer.html).

For independently animated copies, use `SkeletonUtils.clone` on a root containing both meshes and bones. Give each independent actor appropriate animation state. Shared geometry/materials still require care when editing or disposing resources. See [SkeletonUtils](https://threejs.org/docs/pages/module-SkeletonUtils).

For browser-authored scenes, use `GLTFExporter.parseAsync` with `binary: true` and an explicit `animations` list; the exporter's default animation list is empty. Export a dedicated asset root containing required hierarchy and exclude editor helpers deliberately. Include hidden required parts by choosing visibility/export settings intentionally. See [GLTFExporter](https://threejs.org/docs/pages/GLTFExporter.html).

Write the returned binary data to a real `.glb` file through an available file/download mechanism. Reload that exact file in a fresh scene. A successful in-memory export is not proof of a delivered file.

## Materials and round trip

Prefer an interoperable PBR material subset. Bake procedural appearance when needed; package all referenced textures. Record custom shader, fog, environment, tone-mapping, and postprocessing settings separately. Do not promise identical rendering across engines from GLB alone.

Import the final GLB into a clean Blender scene. Check dimensions, orientation, hierarchy, texture paths, armature binding, and clip playback; inspect the result visually. If export from Blender is part of the route, reload that output in Three.js too. Preserve rigging source files so an interchange limitation does not destroy editable controls. Blender lists GLB/glTF among supported interchange formats in its [pipeline documentation](https://www.blender.org/features/pipeline/); consult the installed version's glTF exporter options for animation selection.

## Roblox branch

Roblox's importer supports FBX and glTF workflows including rigs and animation. glTF/GLB hierarchy can differ from FBX: a glTF mesh can import as a Model containing MeshParts for its primitives. Match imported objects using a verified mapping rather than assuming identical paths. See [Roblox Importer](https://create.roblox.com/docs/studio/importer).

Neither a Three.js skeleton nor a Blender armature automatically proves a valid Motor6D assembly. Verify the chosen Roblox architecture, pivot/scale, materials, collision, and animation in Studio. Keep browser, Blender, and Roblox results separate. When an importer is unavailable, mark its checks `NOT TESTED` and provide reproducible manual steps.
