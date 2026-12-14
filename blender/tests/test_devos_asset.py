"""Self-test for devos_asset.py. Builds fixtures in an empty scene, so no .blend files are needed.

Run: scripts/check.sh (or the Blender command in devos_asset.py with this file instead).
Exits non-zero on failure (Blender needs --python-exit-code 1).
"""

import json
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import devos_asset  # noqa: E402


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def add_cube(name, size=4.0):
    bpy.ops.mesh.primitive_cube_add(size=size)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def problems_of(name):
    res = devos_asset.report(bpy.context.scene)
    return next(o["problems"] for o in res["objects"] if o["name"] == name)


failures = []


def expect(cond, label):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond:
        failures.append(label)


# 1. good asset passes
reset()
add_cube("SM_Crate")
expect(problems_of("SM_Crate") == [], "clean cube passes")

# 2. bad name
reset()
add_cube("Cube")
expect(any("name" in p for p in problems_of("Cube")), "bad name rejected")

# 3. unapplied scale
reset()
o = add_cube("SM_Wall")
o.scale = (2, 1, 1)
expect(any("scale" in p for p in problems_of("SM_Wall")), "unapplied scale rejected")

# 4. too many materials
reset()
o = add_cube("SM_Sign")
for i in range(5):
    o.data.materials.append(bpy.data.materials.new(f"M_{i}"))
expect(any("materials" in p for p in problems_of("SM_Sign")), "material budget enforced")

# 5. triangle budget
reset()
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64)
bpy.context.active_object.name = "SM_Ball"
res = devos_asset.report(bpy.context.scene, max_tris=1000)
expect(not res["ok"], "triangle budget enforced")

# 6. geometry: origin, inverted normals, loose edge, open collision mesh
reset()
o = add_cube("SM_Far")
for v in o.data.vertices:
    v.co.x += 100
expect(any("origin" in p for p in problems_of("SM_Far")), "origin far from mesh rejected")
reset()
o = add_cube("SM_Inside")
for poly in o.data.polygons:
    poly.flip()
expect(any("normals" in p for p in problems_of("SM_Inside")), "inverted normals rejected")
reset()
o = add_cube("SM_Loose")
o.data.vertices.add(2)
o.data.vertices[-1].co = (5, 0, 0)
o.data.edges.add(1)
o.data.edges[-1].vertices = (len(o.data.vertices) - 2, len(o.data.vertices) - 1)
o.data.update()
expect(any("non-manifold" in p for p in problems_of("SM_Loose")), "loose edge rejected")
reset()
bpy.ops.mesh.primitive_plane_add(size=4)
bpy.context.active_object.name = "COL_Floor"
expect(any("not closed" in p for p in problems_of("COL_Floor")), "open collision mesh rejected")
reset()
bpy.ops.mesh.primitive_plane_add(size=4)
o = bpy.context.active_object
o.name = "SM_Floor"
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode="OBJECT")
expect(problems_of("SM_Floor") == [], "open visual plane allowed")

# 7. export round trip: 4-stud cube exports, re-imports at 4 units
reset()
add_cube("SM_Crate", size=4.0)
with tempfile.TemporaryDirectory() as tmp:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(tmp) / "crate.blend"))
    rc = devos_asset.main(["--out", tmp, "--format", "fbx"])
    fbx = Path(tmp) / "crate.fbx"
    sidecar = json.loads((Path(tmp) / "crate.json").read_text())
    expect(rc == 0 and fbx.exists() and sidecar["export"]["sha256"], "fbx + sidecar written")
    reset()
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    dims = [round(d, 2) for d in bpy.context.scene.objects[0].dimensions]
    expect(dims == [4.0, 4.0, 4.0], f"fbx round trip keeps 4-stud size (got {dims})")

print(f"{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
