---
name: game-tri-optimizer
description: Use when a 3D model, prop, character, voxel build, map or scene for any game has too many triangles, when a game lags because of meshes, when a model must fit a triangle limit (Roblox, mobile, web, VR, Unity, Unreal, Godot), or when lighter far-away versions (LODs) are needed. Triggers on "too many triangles", "reduce polys", "optimise this model", "decimate", "LOD", "tri count", "game lags", "make it low poly", "over the limit", and on .glb .gltf .fbx .obj .blend files that are too heavy.
license: MIT
---

# Game triangle optimiser

Fewest triangles that still look the same from where the player stands. Measure, remove waste, reduce shape only if needed, prove it with pictures.

**Needs:** Blender 4.2 or newer (tested on 4.4, Windows). Nothing else. The input file is never changed.

## Run it
```
blender -b --factory-startup -P scripts/tri_cut.py -- in=model.glb out=result mode=report
```
Windows, if `blender` is not found: `"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe"`. Mac: `/Applications/Blender.app/Contents/MacOS/Blender`. It prints a long log: read only the lines with `TRI_CUT`, or `report.json`. On a weak PC add `-t 2` after `-b`. Use the path of `scripts/` inside this skill's folder.

| mode | Does | Use for |
|---|---|---|
| `report` | measures only | always first |
| `safe` (default) | removes doubled faces, walls between touching blocks, and cuts across flat areas | everything |
| `auto` | safe, then as light as the shape allows. `tol=0.3` = surface moves at most 0.3 % of the size | rocks, sculpts, scans, AI-made models |
| `target` | safe, then down to `tris=5000` or `ratio=0.5` | a hard limit. The number is for the whole file, with the parts it may not touch |

| Extra | Does |
|---|---|
| `hidden=1` | drops faces no outside view reaches. Things behind glass stay |
| `floor=1` | drops undersides that lie on the ground |
| `lods=0.5,0.25` | also saves `name_LOD1.glb`, `name_LOD2.glb` with that share of the finished model |
| `keep=head,hand` / `only=rock` | leave alone / touch only objects with these words in their name. All objects are still saved |
| `tex=1024`, `fmt=glb\|fbx\|obj` | largest texture size, file type |

## Steps
1. **Ask or work out three things:** platform, how close the player gets, does it move. State your guess and go on if nobody answers.
2. **`mode=report`.** Read `kind` for each object, the biggest objects, draw calls and texture size. Triangles may not be the problem: see "When triangles are not the cause".
3. **Pick the route:**

| `kind` | Route |
|---|---|
| `blocky` (voxel, LEGO-like, plain boxes) | `safe`, plus `hidden=1` for solid props. Never `auto` or `target`: it melts the corners. For less, rebuild from the voxel source with colours in a texture, so faces of different colours can merge |
| `hard` (crates, buildings, machines) | `safe`, plus `hidden=1` for solid props. Then remove tiny bevels and cut round parts to 8-16 sides by hand |
| `organic` | `auto`, `tol=0.1` for heroes, `0.3` for props and background, `1` only for things that stay far away |
| `skinned` (has bones) | `safe`; `target` only if over the limit. Its joints are kept denser |
| shape keys | only measured. Reduce it by hand |

Different kinds in one file: run once per kind with `only=`, feeding each result into the next run.

4. **Look at `compare.png`** (before, after, difference x4) and read the verdict yourself. `same`: done. `look at compare.png`: open it and decide at the player's distance. `visible change`: go back a step, with a smaller `tol` or `keep=`.
5. **Lighter copies** with `lods=` for anything seen from far. `compare.png` does not show them: open them yourself. In Roblox leave this to `RenderFidelity = Automatic`.
6. **Report** before and after triangles, points on the graphics card, draw calls, the verdict, and what was not tested. Always say whether anyone has seen it in the game engine.

## Do not
- `hidden=1` on rooms, caves, open containers, cut-away models or anything with parts that open: the inside goes.
- `floor=1` on things that can tip over, fly or be seen from below.
- Reduce the model the player holds or stands beside to win a number. Start with what is far away or repeated most.
- Trust standing pictures for an animated model. With an animation in the file, half the pictures show it moving; without one, test it in the engine.

## Budgets (rough starting points, one asset)
| Platform | Main character | Prop | Whole view |
|---|---|---|---|
| Phone | 5-15k | 0.3-3k | 100-300k |
| Roblox | about 10k for an avatar body | under 20k a MeshPart, most far less | measure on a phone |
| Web, stand-alone VR | 10-40k | 1-10k | 200-750k |
| PC, console | 50-150k | 5-50k | millions |

Limits change: check the engine's own documentation before promising a number.

## When triangles are not the cause
| Report shows | Do |
|---|---|
| draw calls much higher than objects | join materials: one shared texture sheet for many props |
| points far above half the triangles | too many hard edges and texture seams |
| texture_mb large | `tex=1024` or 512; small props rarely need 2048 |
| `shared_copies` above 0 | place one mesh many times in the engine instead of importing copies |
| note "faces lie on top of another" | fix in the source: these flicker, and they make `compare.png` speckle even when nothing changed |
| all small, still slow | shadows, lights, see-through layers, scripts: use the engine's profiler |

Also cheap in any engine: no shadows for small props, box collision instead of the mesh's own shape, hide what is behind walls.

## Limits of the tool
- Speed: 330,000 triangles took 85 seconds in `auto` on two processor threads. Split a whole map into files.
- It warns about faces stacked in the same plane (they flicker in a game) but does not remove them.
- FBX and OBJ keep simple materials only. GLB keeps the most.
- `safe` judges flatness to 0.1 degrees and keeps material, colour, texture and hard-edge borders.
- Faces painted with changing point colours are not merged.
