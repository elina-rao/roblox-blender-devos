"""blender -b --factory-startup -P check.py -- result files... : opens each one and prints what is in it"""
import sys
import bpy
for p in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {"glb": bpy.ops.import_scene.gltf, "fbx": bpy.ops.import_scene.fbx, "obj": bpy.ops.wm.obj_import}[p[-3:]](filepath=p)
    M = [o for o in bpy.data.objects if o.type == "MESH" and o.users_scene]
    sums = [sum(g.weight for g in v.groups) for o in M if o.vertex_groups for v in o.data.vertices]
    off = sum(o.data.corner_normals[l].vector.dot(q.normal) < 0.86 for o in M for q in o.data.polygons for l in q.loop_indices)
    print("CHECK", p, {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in M}, "materials", len({m for o in M for m in o.data.materials}), "uv", sum(len(o.data.uv_layers) for o in M), "images", [tuple(i.size) for i in bpy.data.images if i.size[0]], "weights", (round(min(sums), 2), round(max(sums), 2)) if sums else None, "actions", len(bpy.data.actions), "shape keys", sum(bool(o.data.shape_keys) for o in M), "corners over 30 degrees off", off)
