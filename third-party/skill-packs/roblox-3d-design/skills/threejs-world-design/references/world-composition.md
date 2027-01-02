# World composition and assembly

## Layout before detail

Start with the user's reference or intended experience. For an original world, establish a dominant landmark, useful intermediate destinations, and a readable route between them. Use elevation, silhouette, material contrast, and sightlines to guide attention. For image reconstruction, preserve the observed arrangement even when another arrangement might play better; identify any traversal conflict before changing it.

Choose a scale convention and put a player proxy, doorway, stair, and modular tile in the blockout. Test clearances with the intended camera and controller. Keep collision proxies simple and independent of decorative meshes. Record world origin, spawn points, inaccessible areas, and the extent of the playable region.

Use foreground, middle distance, and background to make depth readable. Concentrate detail around destinations; leave quieter surfaces and negative space around routes. Avoid distributing equally sized rocks, trees, buildings, or lights at identical spacing unless the design calls for it.

## Reusable kit

Define modular dimensions and pivots before multiplying pieces. Start with a small set of floor, wall, corner, transition, and focal modules appropriate to the scene. Inspect connections for gaps, seams, floating geometry, and repetitive silhouettes. Use variants only where they solve visible repetition.

Keep placement data in a versioned manifest: each instance has a stable ID, asset reference, position, quaternion, scale, zone, and collision role. Define quaternion order and transform space explicitly. Preserve the random seed and generation parameters for procedural placement, while allowing hand-placed landmarks and exclusion zones.

Chunk large worlds into independently loadable regions if measured size or frame cost justifies it. Avoid one giant combined mesh that loses useful culling, collision editing, or asset replacement. Use instancing for compatible repeated static geometry; verify its interchange support before depending on instancing in the Blender export. A portable export can expand instances while keeping the optimized Three.js runtime version.

## Materials and light

Use a small coherent palette and consistent material scale. Resolve UV direction and texel density across connected modules. Test neutral light as well as the final mood. Use shadows and fog to support depth without concealing reference mismatches or navigation hazards.

Distinguish geometry/material appearance from runtime presentation. Tone mapping, exposure, fog, custom shaders, screen effects, and environment lighting may need explicit recreation in Blender. Save their settings alongside the reference camera; do not imply they are all carried by GLB.

## Review views

Capture the supplied image's view, a top-down layout, a gameplay-height route, and a view that exposes hidden construction errors when those views apply. Check landscape silhouettes and foreground framing at the actual viewport aspect ratio. Test a representative worst-case view with animated content active. State measured budgets and hardware rather than claiming a universal triangle limit.
