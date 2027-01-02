---
tags: [vfx, mesh, blender, export, fbx, obj, import, meshpart, specialmesh, roblox]
source_confidence: medium-high (scale, axes, triangle limit and importer options from Roblox docs; pivot and import traps measured in the LihFolk vault; VFX budgets rule of thumb)
updated: 2026-11-05
---
# Blender Mesh VFX - Setup and Export to Roblox

> [!tldr]
> - **Scene:** Unit System None, 1 Blender unit = 1 stud, Z up. Build every VFX mesh **lying in Blender's XY plane** (rings, slashes and ground cracks flat) and **around the origin it will scale and spin from** (ring centre, crescent arc centre, spike base, swirl axis base).
> - **Before export:** apply all transforms (Ctrl+A), apply or export-apply modifiers, check Face Orientation (blue out), Shade Smooth, and keep each mesh well under the **20,000-triangle per-mesh limit** **[Docs]**. VFX meshes should sit at roughly 64-3,000 triangles **[Rule of thumb]**.
> - **FBX export:** Selected Objects, Mesh only, Apply Scalings = **FBX Unit Scale**, other scales 1.0, Apply Modifiers on, Path Mode Copy + Embed Textures if textured **[Docs]**. Blender's defaults (Forward −Z, Up Y) map Blender Z-up to Roblox Y-up. OBJ and GLB also work; GLB needs no FBX scale step **[Docs]**.
> - **Import:** File → Import 3D. Scale Unit **Stud**, World Forward **Front**, World Up **Top** **[Docs]**; Merge Meshes **off**, Upload off while iterating, Anchored on.
> - **After import:** CanCollide, CanTouch, CanQuery and CastShadow off; CollisionFidelity **Box** (set in Properties; the docs confirm it "cannot be read or manipulated by scripts during runtime"); DoubleSided on for open shells. For per-hit pooled effects, copy the uploaded mesh id into a **Part + SpecialMesh** template ([[Animating Mesh VFX in Roblox]]).

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

## 1. Blender scene setup (once per VFX file)

| Setting | Value | Why |
|---|---|---|
| Scene → Units → Unit System | None, Rotation Degrees | Roblox docs recommend this so sizes read as studs **[Docs]** |
| Scale convention | 1 unit = 1 stud | Avoids the 100× FBX error and odd `MeshSize` values (vault) |
| Build size | At the **end size** it will have in game (a 12-stud ring is 12 units across) | Texture density and spin speed stay predictable; Studio scale tweens multiply from a sane base |
| Collections | One collection per effect (`Slash_Heavy`, `Ring_Air`) | Export by selection, keep layers separate |
| Naming | `VFX_Ring_Air_A`, `VFX_Crescent_Core` | Object names become MeshPart names on import |
| Viewport | Overlays → Face Orientation, Statistics | Normals and triangle count always visible |

### Orientation conventions (decide once for the whole library)

| Mesh | Build in Blender | In Roblox after a standard import |
|---|---|---|
| Ground ring, crack, swirl disc | flat in XY, centred on origin | flat on the floor (XZ), origin at centre |
| Air ring / funnel | flat in XY, funnel opening toward +Z | axis vertical; rotate with `CFrame.lookAt` plus a stored correction ([[Shockwaves and Rings]]) |
| Crescent slash | flat in XY, **arc centre on the origin**, arc spanning symmetric around +Y or −Y | horizontal slash; roll the CFrame for diagonal and vertical cuts |
| Swirl / tornado | axis on Z, base at origin | stands upright, grows up from the ground |
| Spike | base at origin, tip toward +Z | points up; scale Y only to "stab out" |
| Dome | flat cut on XY, dome toward +Z | sits on the floor |

Blender is Z-up; Roblox is Y-up with `LookVector` = −Z. The FBX exporter's default Forward −Z / Up Y plus the importer's Front/Top settings keep "up in Blender = up in Roblox" **[Docs + Rule of thumb]**. Check the first import of each mesh family with an asymmetric test shape before batching ([[Mesh VFX Library Checklist]]).

## 2. Pre-export pass

| Check | How | VFX-specific note |
|---|---|---|
| Transforms applied | Ctrl+A → All Transforms | Unapplied scale skews the twist and bend modifiers' results and the import size |
| Modifiers | Apply, or rely on the exporter's Apply Modifiers | Noise-carved meshes ([[Mesh VFX]]) **must** export the evaluated result. Freeze a version you like (Apply) before the noise texture changes |
| Origin | Object → Set Origin → Origin to 3D Cursor (cursor at the scale/spin pivot) | A crescent's origin must be its arc centre or the sweep wobbles |
| Normals | Face Orientation blue facing the camera side; Shift+N recalculates | Single-sided card + `DoubleSided` in Roblox, or export an inward copy as a separate object |
| Smoothing | Shade Smooth (Shade Auto Smooth for hard edges) | Faceted shading shows on textured lit meshes; matters less on Neon |
| Subdivision | Subdivision Surface **level 1** at most for export | Higher levels balloon triangles and can fail import (UmBCyFXHNvo tutorial) |
| Triangles | Statistics overlay | Hard cap 20,000 per mesh **[Docs]**; targets in the table below |
| Loose geometry | Mesh → Clean Up → Delete Loose, Merge by Distance | Mask modifiers leave stray islands and single vertices |
| UVs | One UV map, inside 0-1 | Roblox reads one UV set **[Docs, via vault]**; layout rules in [[UV Layout for Fading and Scrolling VFX]] |
| Material slots | One per object | Several slots split into several MeshParts on import (vault) |
| Volume | Docs ask for watertight, non-zero-thickness meshes **[Docs]** | In practice flat VFX cards and open shells import as MeshParts (the tutorials here all do); watertight is a hard rule only for avatar items (vault). Add a Solidify of 0.02-0.05 only if the importer rejects a mesh |

### Triangle targets for VFX **[Rule of thumb]**

| Mesh | Target triangles | Note |
|---|---|---|
| Flat ring, funnel | 64-256 | 32-64 segments round the circle is plenty at combat distance |
| Crescent | 200-800 | 32-64 segments along the arc, 2-4 across |
| Spike burst | 100-600 | low-poly cones, 6-8 sides |
| Dome / sphere shell | 500-2,000 | 24-32 segments |
| Swirl / tornado | 800-3,000 | the twist needs height loops to bend smoothly |
| Noise-carved sphere | 2,000-5,000 | the heaviest family; keep few on screen |

Each VFX layer is its own draw call and its own transparent sort entry, so **fewer layers beat fewer triangles** for performance ([[VFX Performance Budgets]], [[Mesh VFX Sorting and Transparency Issues]]).

## 3. Export settings

**FBX (most common):**
- Include: Limit to **Selected Objects**; Object Types: **Mesh** only.
- Transform: Scale 1.0, Apply Scalings **FBX Unit Scale** (the Roblox-recommended route; the alternatives, Transform Scale 0.01 or scene unit scale 0.01, cause trouble elsewhere) **[Docs]**. Forward −Z, Up Y (Blender defaults). Apply Transform optional; you already applied them.
- Geometry: **Apply Modifiers** on; Smoothing: Face; Triangulate Faces on if twisted quads render differently in Studio than in Blender **[Rule of thumb]**.
- Path Mode **Copy** + Embed Textures if the mesh carries its texture **[Docs]**. Most VFX textures are uploaded separately and set as `TextureID`, so embedding is optional.
- Armature: Add Leaf Bones off; Bake Animation off **[Docs]**.

**OBJ** (older tutorials, MaskedFaces): fine for static VFX, Y-up −Z-forward export, but carries no embedded texture; set `TextureID` after import.

**GLB:** no FBX scale step needed **[Docs]**; name the import or it arrives as `Scene` (vault measured).

## 4. Importing into Studio

| Importer option | VFX setting | Source |
|---|---|---|
| Scale Unit | Stud | **[Docs]** |
| World Forward / World Up | Front / Top | **[Docs]** |
| Merge Meshes | **Off**, so every layer is its own part | vault Mesh VFX Packs |
| Upload to Roblox | Off while iterating; on for the final import | vault importer reference |
| Creator | The user or group that owns the experience | vault |
| Anchored | On | vault importer reference |
| Use Imported Pivot / Set Pivot to Scene Origin | On, so your Blender origin becomes the pivot | vault |
| Insert Using Scene Position | On if layers were modelled in place relative to each other | **[Docs]** |

Read the importer's warnings every time (triangle count, non-manifold, missing textures). Bulk route: Asset Manager → Bulk Import for many meshes, then build templates.

### The pivot trap for rotating meshes
A MeshPart's `CFrame` sits at the mesh's **bounding-box centre**; the imported pivot lives in `PivotOffset` **[Rule of thumb, consistent with vault pivot notes]**. A crescent whose arc centre is outside its own bounding box will spin around the wrong point if you tween `CFrame`. Either place it with `part:PivotTo(pivotCFrame)` each frame, or compute `part.CFrame = pivotCFrame * part.PivotOffset:Inverse()`. Some upload add-ons leave a rotated `PivotOffset`; reset it if a part arrives tilted (vault measured).

## 5. Post-import template setup

| Property | Value |
|---|---|
| `Anchored` | true |
| `CanCollide`, `CanTouch`, `CanQuery` | false |
| `CastShadow` | false |
| `CollisionFidelity` | `Box` (set in Properties before saving the template; scripts can't read or change it at runtime **[Docs]**) |
| `RenderFidelity` | `Automatic` (detail drops at 250 and 500 studs **[Docs]**) |
| `DoubleSided` | true for open shells, cards and rings |
| `Material` / `TextureID` | Neon for untextured glow; a `TextureID` overrides Material changes (vault measured) |
| Attributes | `BaseScale` (Vector3), `AxisFix` (CFrame) for meshes authored on a different axis |

**Converting to Part + SpecialMesh:** copy the MeshPart's mesh asset id into a `SpecialMesh` (`MeshType = FileMesh`) under a plain anchored Part, set `TextureId`, and record its native-size `Scale` in `BaseScale`. This is the template the pooled player and VFX Forge's Part Mesh preset want ([[VFX Forge Mesh VFX]]).

## Common mistakes

- Building a ring standing up in Blender, then fixing it with a 90° rotation in every script.
- Crescent origin at the bounding-box centre instead of the arc centre, so the sweep wobbles.
- Unapplied scale (an object scaled 0.1 in Object Mode) giving huge or tiny imports and wrong twist results.
- Subdivision level 2-3 on a swirl, 40k triangles, rejected by the importer.
- Merge Meshes on, so a five-layer slash arrives as one part.
- Uploading every iteration, filling the inventory with test meshes.
- Uploading under your user while the game is group-owned, so the meshes don't load in the game.
- Forgetting CollisionFidelity Box on templates, paying for mesh collision on every pooled VFX part.

## Checklist

- [ ] Unit System None, 1 unit = 1 stud, built flat in XY around the pivot origin.
- [ ] Transforms applied, modifiers applied or exported, loose geometry cleaned.
- [ ] Normals checked; DoubleSided plan chosen per mesh.
- [ ] Triangles within the VFX target; well under 20,000.
- [ ] One UV map in 0-1; one material slot.
- [ ] FBX: Selected, Mesh, FBX Unit Scale, Apply Modifiers.
- [ ] Import: Stud, Front, Top, Merge Meshes off, correct Creator.
- [ ] Template: anchored, no collide/touch/query/shadow, CollisionFidelity Box, attributes set.

## Sources

- Roblox docs, Modeling specifications (20,000 triangles, watertight, no zero thickness): https://create.roblox.com/docs/art/modeling/specifications
- Roblox docs, Export requirements (FBX: Path Mode Copy, Embed Textures, FBX Unit Scale, leaf bones off): https://create.roblox.com/docs/art/modeling/export-requirements
- Roblox docs, Blender configuration (Unit System None, FBX scaling options, importer Stud/Front/Top): https://create.roblox.com/docs/art/blender
- Roblox docs, Meshes (RenderFidelity distances, importer flags errors): https://create.roblox.com/docs/parts/meshes
- MaskedFaces, How To Make A Blender VFX For Roblox Studio (noise sphere, OBJ export, MeshId import): https://www.youtube.com/watch?v=ivILbr1D5e8
- How To Make A Blender Mesh VFX For Roblox Studio [2026] (half-spiral, subdivision level 1, DoubleSided, Neon 0.9): https://www.youtube.com/watch?v=UmBCyFXHNvo
- LihFolk Vault V2: Exporting and Validating Models for Roblox, 3D Importer Settings Reference, Parts Unions and MeshParts, Mesh VFX Packs Built in Blender
- creator-docs MeshPart.yaml (MeshId write security NotAccessibleSecurity; "cannot be changed directly by scripts"), TriangleMeshPart.yaml (CollisionFidelity "cannot be read or manipulated by scripts during runtime"), checked 2026-11-05: https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Mesh VFX]] · [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] · [[UV Layout for Fading and Scrolling VFX]] · [[Mesh VFX Library Checklist]]
