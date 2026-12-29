# Blender → Roblox Pipeline

Status: **Blender side tested. Studio verification of the current exporter: NOT COMPLETED.** The exporter has changed since the last Studio tests: textures now sit inside the FBX and folder paths are cut from it. That FBX has only been opened again in Blender, not imported into Studio.
Earlier version, tested end to end on 2026-12-14: a 4-stud cube was exported headless (Blender 5.2.2 LTS), imported with Studio's 3D Importer (Scale Unit = Stud, factor 1, Upload to Roblox **off**), and measured in Studio at 4.000 × 4.000 × 4.000 studs with rotation 0, 0, 0.
Tool: `blender/devos_asset.py`. Test: `blender/tests/test_devos_asset.py` (175 checks, all pass on 2026-12-25, in Blender only).

## Contract

| Item | Rule | Source |
|---|---|---|
| Units | 1 Blender unit = 1 stud. Scene Unit Scale must be 1.0 (enforced); the FBX export ignores it, so a file made with `--force` is still 1 unit = 1 stud | Roblox docs `art/blender.md` (DOCUMENTED CLAIM); round trip DEMONSTRATED |
| FBX export | Apply Scaling = FBX Unit Scale, Forward = Z, Up = Y, no leaf bones | Roblox docs `art/blender.md` |
| Studio import | Scale Unit = Stud, World Forward = Front, World Up = Top, Insert Using Scene Position if placing a kit | Roblox docs `art/blender.md` |
| Transforms | Scale and rotation applied (1,1,1 / 0,0,0), in any rotation mode, delta transforms included | enforced by the validator, on the object and on what it gets from its parents or constraints. Objects held by a bone are checked on their own transform only |
| Visibility | Not switched off with the monitor icon, on the object or its collection: Blender then exports it at the origin and without its modifiers. The eye and camera icons do not matter; such objects ship | enforced |
| Names | `SM_` static mesh, `SK_` skinned mesh, `COL_` collision helper, PascalCase parts | enforced |
| Materials | ≤ 4 per object (aim 1–2); one image per PBR map. The export puts the images inside the FBX or GLB. Give every image file its own name: an FBX with two different `paint.png` files showed one of them on both models when opened in Blender again (not tried in Studio), so that export is refused (the GLB is fine) | enforced (count, and image names for FBX) |
| Triangles | house budget per object, default 10,000; kit pieces 2,000 | enforced, counted after modifiers as exported |
| UVs | every visible mesh has a UV map | enforced |
| Origin | bottom-centre of the footprint, on the grid | enforced only that it lies inside the mesh bounds; the exact spot is a manual check |
| Geometry | No loose edges, no edge shared by 3 or more faces, closed meshes not inside out, `COL_` meshes closed. Open meshes are fine for `SM_` and `SK_` | enforced |
| What ships | With a collection named `EXPORT` (capitals), only that; it must hold a mesh and be ticked, also its inner collections. Curves, surfaces, metaballs and text with faces must be converted to meshes | enforced |

Formats: **FBX** for meshes and rigs (Roblox's main documented path). **glTF/GLB** works too (`--format glb`) and keeps PBR materials; use it when the importer's material mapping is wanted. OBJ only for simple static meshes. Both formats hold the active scene only, without animation.

## Steps

1. **Prepare.** One `.blend` per asset or kit. Collections: `EXPORT` (what ships), `WIP`, `REF`. If the file has a collection named `EXPORT`, only that is checked and exported, so put rigs and parents there too. Without one, the whole scene ships and the report's `scope` says so; collections you untick in the Outliner stay out. Convert curves and text to meshes (Object > Convert > Mesh); the validator rejects them if they have faces. Keep `.blend` files outside Git (`~/Developer/art-source/<game>/`, backed up).
2. **Model to studs.** Use the building standard's sizes. Snap to the 4-stud grid (Blender snapping increment 1, grid scale 1).
3. **Clean.** Apply transforms (Ctrl+A), recalculate normals, remove loose geometry, merge by distance.
4. **UV + materials.** One UV map, texel density consistent across a kit. Bake detail to textures rather than adding geometry.
5. **Validate and export (headless):**

   ```bash
   /Applications/Blender.app/Contents/MacOS/Blender -b ~/Developer/art-source/<game>/<asset>.blend \
     --factory-startup --python-exit-code 1 \
     --python-expr "import sys; sys.dont_write_bytecode = True" \
     --python ~/Developer/roblox-blender-devos/blender/devos_asset.py -- --out <game-repo>/art/exports --max-tris 2000
   ```

   Exit code 0 means valid and exported. The sidecar (`<asset>.fbx.json` or `<asset>.glb.json`) records triangles, materials, size in studs, SHA-256, Blender version and import settings, with `status: exported-not-imported`.
   **`problems` block the export, `warnings` do not.** Warnings cover: a rig outside the `EXPORT` collection or in an unticked one (it would not be exported), neighbouring faces that point opposite ways, closed loose parts that point inward (expected for the inside of a hollow shape), faces without area, more than one UV map, missing image files, wrong colour space (sRGB for base colour and glow, Non-Color for metallic, roughness and normal), more than 20,000 triangles (matters when `--max-tris` is raised), and glow colour without a texture (lost in Studio).
   **The strict rules are on purpose.** An empty or unticked `EXPORT` collection stops the export instead of falling back to the whole scene, because a fallback would ship the reference objects you meant to leave out. Curves and text stop it because the FBX leaves them out and the GLB ships them unchecked. The geometry rules catch meshes that show holes or collide wrongly in Studio. What can be intended, such as the inside of a hollow shape, is only a warning. `--force` exports in spite of `problems`, but never with a folder path inside or with mixed-up textures.
   **Folder paths are kept out of the export.** The export is refused if a home folder or the `.blend` file's folder would still be in it. The usual cause is a texture rendered in Blender, because Blender stores the `.blend` path in the image. Turn off Output Properties > Metadata > File Name and render it again.
   The `sys.dont_write_bytecode` line matters on macOS: it stops Blender writing `.pyc` files into `Blender.app`, which App Management blocks.
6. **Import into Studio.** File > Import (3D Importer) with the settings above. Check the preview's warnings. **Every import adds assets to the account.** Unticking "Upload to Roblox" (on by default) only keeps the model out of the inventory; meshes and images are uploaded anyway (DEMONSTRATED 2026-12-24: 17 test imports with it off created 28 assets, and no way to delete them was found). So check the file first by opening it again in Blender, import only what you need, and turn on Asset Privacy (Creator Dashboard > Settings > Advanced) before importing private work.
7. **Check in Studio.** Size against a 4-stud part; orientation; pivot; `CollisionFidelity` (Box for walls/floors, Hull for props, PreciseConvexDecomposition only if needed); `RenderFidelity` Automatic.
8. **Record.** Set the sidecar `status` to `tested` only after steps 6–7 pass. Commit export + sidecar to the game repo.
9. **Optimise.** Check draw calls and memory in the busiest scene. Reuse meshes (same MeshId) instead of unique copies.

## Rojo live sync (code)

Per game: `roblox-template/scripts/dev.sh` (copied into each game repo) (runs `rokit install`, then `rojo serve`). One-time Studio setup, done on this Mac 2026-12-14: Plugins → Manage Plugins → Rojo → allow HTTP to `localhost:34872` only, and allow Script Injection. Then `rojo serve` in the game repo and press Connect.

## Known limits

- Origin, non-manifold, inward-normal, missing-UV and material checks run on the base mesh, before modifiers. Size, triangles and the geometry warnings use the mesh after modifiers.
- The flipped-face warning compares faces that share an edge. The inward-part warning needs a closed part: an open loose part that faces the wrong way is not found.
- Texture warnings do not look inside node groups.
- Collection instances are exported but not counted in the report. If their source collection is unticked or outside `EXPORT`, its objects are not checked at all: tick it or use Object > Apply > Make Instances Real.
- Folder paths: Blender's FBX exporter writes the full path of the `.blend` file and the images. The script cuts them down to file names, by replacing one function inside Blender's exporter during the export (`add_string_unicode`; checked with Blender 5.2.2). It then searches the finished FBX or GLB for home folders (`/Users/…`, `/home/…`, `C:\Users\…`), macOS disks (`/Volumes/…`), the path of any `.blend` file and the folder of the open one, and writes nothing if it finds one, even with `--force`. Other absolute paths, compressed image metadata and UTF-16 text are not found, and neither are other private words, such as a client's name in a file or material name.
- **Studio verification of the current FBX output is not completed.** It is on hold, because every import adds assets to the account and no way to delete them was found.
- Studio import is manual. Open Cloud asset upload is not set up and needs an API key (user approval).
- Animation is not exported, and armatures are untested here; use the `animate-roblox-characters` resource (MIT) when needed.
- Blender's Python API changes between versions; re-run the self-test after every Blender upgrade.
