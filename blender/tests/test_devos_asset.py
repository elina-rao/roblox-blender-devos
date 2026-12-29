"""Self-test for devos_asset.py. Builds fixtures in an empty scene, so no .blend files are needed.

Run: scripts/check.sh (or the Blender command in devos_asset.py with this file instead).
Exits non-zero on failure (Blender needs --python-exit-code 1).
"""

import hashlib
import json
import struct
import sys
import tempfile
import zlib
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
    sidecar = json.loads((Path(tmp) / "crate.fbx.json").read_text())
    expect(rc == 0 and fbx.exists() and sidecar["export"]["sha256"], "fbx + sidecar written")
    reset()
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    dims = [round(d, 2) for d in bpy.context.scene.objects[0].dimensions]
    expect(dims == [4.0, 4.0, 4.0], f"fbx round trip keeps 4-stud size (got {dims})")

def add_subdivision(obj, levels):
    mod = obj.modifiers.new("Sub", "SUBSURF")
    mod.subdivision_type = "SIMPLE"
    mod.levels = levels
    return mod


def export_and_reimport(tmp, *args, fmt="fbx"):
    """Run main() on the open scene. Returns (exit code, triangles, size) read back from the exported file."""
    blend = Path(tmp) / f"asset_{fmt}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    rc = devos_asset.main(["--out", tmp, "--format", fmt, *args])
    path = blend.with_suffix(f".{fmt}")
    if not path.exists():
        return rc, None, None
    reset()
    (bpy.ops.import_scene.fbx if fmt == "fbx" else bpy.ops.import_scene.gltf)(filepath=str(path))
    bpy.context.view_layer.update()
    obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    obj.data.calc_loop_triangles()
    return rc, len(obj.data.loop_triangles), [round(d, 2) for d in obj.dimensions]


# 8. modifiers: the validator judges what the exporter writes, not the mesh before modifiers
reset()
o = add_cube("SM_Dense")
add_subdivision(o, 6)
before = (len(o.data.polygons), len(o.modifiers), len(bpy.data.meshes))
res = devos_asset.report(bpy.context.scene)
expect(res["objects"][0]["triangles"] == 49152, f"modifier triangles counted (got {res['objects'][0]['triangles']})")
expect(any("49152 triangles > budget" in p for p in res["objects"][0]["problems"]), "modifier triangles hit the budget")
expect(before == (len(o.data.polygons), len(o.modifiers), len(bpy.data.meshes)), "validating leaves the scene unchanged")
with tempfile.TemporaryDirectory() as tmp:
    rc, tris, _ = export_and_reimport(tmp)
    expect(rc == 1 and tris is None, "over-budget modifier asset is not exported")
reset()
mod = add_subdivision(add_cube("SM_Hidden"), 6)
mod.show_viewport = False
res = devos_asset.report(bpy.context.scene)
expect(res["objects"][0]["triangles"] == 12, "modifier the exporter skips is not counted")
for fmt in ("fbx", "glb"):
    reset()
    add_cube("SM_Row").modifiers.new("Array", "ARRAY").count = 3
    res = devos_asset.report(bpy.context.scene)["objects"][0]
    with tempfile.TemporaryDirectory() as tmp:
        rc, tris, dims = export_and_reimport(tmp, fmt=fmt)
    expect(rc == 0 and (tris, dims) == (36, [12.0, 4.0, 4.0]), f"{fmt} array exports 36 triangles, 12 studs (got {tris}, {dims})")
    expect((res["triangles"], res["dimensions_studs"]) == (tris, dims), f"report matches the {fmt} file (got {res['triangles']}, {res['dimensions_studs']})")
reset()
o = add_cube("SM_Gone")
o.modifiers.new("Mask", "MASK").vertex_group = o.vertex_groups.new(name="Empty").name
expect(any("no triangles" in p for p in problems_of("SM_Gone")), "asset that exports empty is rejected")

# 9. scene Unit Scale: rejected, and a forced export still keeps 1 unit = 1 stud
for fmt in ("fbx", "glb"):
    for args, want in (([], None), (["--force"], [4.0, 4.0, 4.0])):
        reset()
        add_cube("SM_Crate", size=4.0)
        bpy.context.scene.unit_settings.scale_length = 0.01
        with tempfile.TemporaryDirectory() as tmp:
            rc, _, dims = export_and_reimport(tmp, *args, fmt=fmt)
        expect(rc == 1 and dims == want, f"Unit Scale 0.01 {fmt} {args}: fails, file size {want} (got rc {rc}, {dims})")
reset()
add_cube("SM_Crate")
bpy.context.scene.unit_settings.scale_length = 0.01
expect("Unit Scale" in devos_asset.report(bpy.context.scene).get("error", ""), "Unit Scale problem is explained")
bpy.context.scene.unit_settings.system = "NONE"
expect(devos_asset.report(bpy.context.scene)["ok"], "Unit Scale is ignored when the unit system is None")

# 10. EXPORT collection: only its objects are checked and exported
def add_collection(name, *objs):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for obj in objs:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        col.objects.link(obj)
    return col


def exported_names(*args, fmt="fbx"):
    """Run main() on the open scene. Returns (exit code, names of all objects in the exported file)."""
    with tempfile.TemporaryDirectory() as tmp:
        rc = export_and_reimport(tmp, *args, fmt=fmt)[0]
    return rc, sorted(o.name for s in bpy.data.scenes for o in s.objects)


for fmt in ("fbx", "glb"):
    reset()
    add_collection("EXPORT", add_cube("SM_Ship"))
    add_collection("REF", add_cube("Reference.001"))
    res = devos_asset.report(bpy.context.scene)
    expect(res["ok"] and res.get("scope") == "collection EXPORT", f"objects outside EXPORT are not checked ({fmt})")
    got = exported_names(fmt=fmt)
    expect(got == (0, ["SM_Ship"]), f"{fmt} holds only the EXPORT collection (got {got})")
    reset()
    add_cube("SM_One")
    add_collection("Props", add_cube("SM_Two"))
    res = devos_asset.report(bpy.context.scene)
    expect("no collection named EXPORT" in res.get("scope", ""), f"report says the whole scene is exported ({fmt})")
    got = exported_names(fmt=fmt)
    expect(got == (0, ["SM_One", "SM_Two"]), f"{fmt} holds the whole scene without an EXPORT collection (got {got})")
reset()
add_cube("SM_Outside")
add_collection("EXPORT")
expect("EXPORT has no mesh" in devos_asset.report(bpy.context.scene).get("error", ""), "empty EXPORT collection is rejected")
reset()
add_collection("EXPORT", add_cube("SM_Ship"))
bpy.context.view_layer.layer_collection.children["EXPORT"].exclude = True
bpy.context.view_layer.update()
expect("view layer" in devos_asset.report(bpy.context.scene).get("error", ""), "EXPORT collection switched off is rejected")

# 11. curves and text: flagged when they have faces, ignored as plain guides
for kind in ("CURVE", "FONT"):
    for bevel in (0.5, 0.0):
        reset()
        add_cube("SM_Crate")
        data = bpy.data.curves.new("Extra", kind)
        if kind == "FONT":
            data.body = "Shop" if bevel else ""
        else:
            data.dimensions = "3D"
            data.bevel_depth = bevel
            data.splines.new("POLY").points.add(1)
            data.splines[0].points[1].co = (0, 0, 9, 1)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("Extra", data))
        res = devos_asset.report(bpy.context.scene)
        flagged = any("Convert > Mesh" in p for o in res["objects"] for p in o["problems"])
        expect((flagged, res["ok"]) == ((True, False) if bevel else (False, True)),
               f"{kind} {'with faces is flagged' if bevel else 'without faces is ignored'}")

# 12. both formats hold the active scene only, without animation
for fmt in ("fbx", "glb"):
    reset()
    o = add_cube("SM_Main")
    o.keyframe_insert("location", frame=1)
    o.location.x = 4
    o.keyframe_insert("location", frame=20)
    other = bpy.data.scenes.new("Other")
    other.collection.objects.link(bpy.data.objects.new("Bad.001", o.data))
    got = exported_names(fmt=fmt)
    expect(got == (0, ["SM_Main"]), f"{fmt} holds only the active scene (got {got})")
    expect(not bpy.data.actions, f"{fmt} holds no animation (got {len(bpy.data.actions)})")

# 13. transforms: every rotation mode and delta transforms count, a parent's transform does not
for label, attrs, want in (
    ("Euler rotation", {"rotation_euler": (0, 0, 0.5)}, ["rotation"]),
    ("quaternion rotation", {"rotation_mode": "QUATERNION", "rotation_quaternion": (0.966, 0, 0, 0.259)}, ["rotation"]),
    ("axis-angle rotation", {"rotation_mode": "AXIS_ANGLE", "rotation_axis_angle": (0.5, 0, 0, 1)}, ["rotation"]),
    ("delta rotation", {"delta_rotation_euler": (0, 0, 0.5)}, ["rotation"]),
    ("delta scale", {"delta_scale": (2, 1, 1)}, ["scale"]),
    ("mirrored scale", {"scale": (-1, 1, 1)}, ["scale"]),
    ("moved object in quaternion mode", {"rotation_mode": "QUATERNION", "location": (5, 0, 0)}, []),
):
    reset()
    o = add_cube("SM_Turned")
    for attr, value in attrs.items():
        setattr(o, attr, value)
    got = problems_of("SM_Turned")
    expect([w for w in ("scale", "rotation") for p in got if f"unapplied {w}" in p] == want, f"{label}: {want or 'passes'} (got {got})")
reset()
parent, o = add_cube("SM_Parent"), add_cube("SM_Child")
parent.rotation_euler.z = 0.5
o.parent = parent
expect(problems_of("SM_Child") == [] and problems_of("SM_Parent") != [], "rotated parent is flagged, its clean child is not")

# 14. textures travel inside the file: they survive losing the image on disk, saved or packed
def add_texture(obj, path, socket="Base Color"):
    """Give obj a material whose socket reads a new red 8 px image saved at path. Returns the image."""
    img = bpy.data.images.new(path.stem, 8, 8)
    img.pixels = [1, 0, 0, 1] * 64
    img.filepath_raw, img.file_format = str(path), "PNG"
    img.save()
    mat = bpy.data.materials.new(path.stem)
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs[socket])
    obj.data.materials.append(mat)
    return img


for fmt in ("fbx", "glb"):
    for packed in (False, True):
        reset()
        with tempfile.TemporaryDirectory() as tmp:
            png, out = Path(tmp) / "paint.png", Path(tmp) / "out"
            img = add_texture(add_cube("SM_Crate"), png)
            if packed:
                img.pack()
                png.unlink()
            bpy.ops.wm.save_as_mainfile(filepath=str(Path(tmp) / "crate.blend"))
            rc = devos_asset.main(["--out", str(out), "--format", fmt])
            png.unlink(missing_ok=True)
            files = sorted(p.suffix for p in out.iterdir())
            reset()
            (bpy.ops.import_scene.fbx if fmt == "fbx" else bpy.ops.import_scene.gltf)(filepath=str(out / f"crate.{fmt}"))
            got = [[round(c, 2) for c in i.pixels[:4]] for i in bpy.data.images if tuple(i.size) == (8, 8)]
        label = f"{'packed' if packed else 'saved'} texture is inside the {fmt}"
        expect(rc == 0 and got == [[1, 0, 0, 1]] and files == sorted([f".{fmt}", ".json"]), f"{label} (got {got}, {files})")

# 15. the report names the source file without its folder
for fmt in ("fbx", "glb"):
    reset()
    add_cube("SM_Crate")
    with tempfile.TemporaryDirectory() as tmp:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(tmp) / "crate.blend"))
        devos_asset.main(["--out", tmp, "--format", fmt])
        text = next(Path(tmp).glob("*.json")).read_text()
    expect(json.loads(text)["export"]["source"] == "crate.blend", f"{fmt} report names the source file")
    expect(Path(tmp).name not in text, f"{fmt} report holds no folder path")

# 16. one report per format, each for its own file
reset()
add_cube("SM_Crate")
with tempfile.TemporaryDirectory() as tmp:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(tmp) / "crate.blend"))
    for fmt in ("fbx", "glb"):
        devos_asset.main(["--out", tmp, "--format", fmt])
    names = sorted(p.name for p in Path(tmp).glob("*.json"))
    expect(names == ["crate.fbx.json", "crate.glb.json"], f"each format has its own report (got {names})")
    for name in names:
        exported = json.loads((Path(tmp) / name).read_text())["export"]
        sha = hashlib.sha256((Path(tmp) / exported["file"]).read_bytes()).hexdigest()
        expect((exported["file"] + ".json", exported["sha256"]) == (name, sha), f"{name} describes its own file")

# 17. size is read from the mesh after modifiers, and still includes a parent's scale
for fmt in ("fbx", "glb"):
    reset()
    add_subdivision(add_cube("SM_Round"), 1).subdivision_type = "CATMULL_CLARK"
    size = [round(d, 2) for d in devos_asset.report(bpy.context.scene)["objects"][0]["dimensions_studs"]]
    with tempfile.TemporaryDirectory() as tmp:
        rc, _, dims = export_and_reimport(tmp, fmt=fmt)
    expect(rc == 0 and size == dims, f"subdivided size matches the {fmt} (got {size}, file {dims})")
reset()
o = add_cube("SM_Child")
o.parent = bpy.data.objects.new("Holder", None)
o.parent.scale = (2, 1, 1)
bpy.context.scene.collection.objects.link(o.parent)
bpy.context.view_layer.update()
size = devos_asset.report(bpy.context.scene)["objects"][0]["dimensions_studs"]
expect(size == [8.0, 4.0, 4.0], f"size includes the parent's scale (got {size})")


# 18. warnings: each one appears for its fault, stays away from the clean twin, and never blocks
def no_area(obj):
    obj.data.clear_geometry()
    obj.data.from_pydata([(0, 0, 0), (4, 0, 0), (0, 4, 0), (8, 0, 0), (12, 0, 0)], [], [(0, 1, 2), (1, 3, 4)])
    obj.data.uv_layers.new()


def flip_face(obj):
    obj.data.polygons[0].flip()
    obj.data.update()  # else the evaluated copy keeps the old face


def with_part(size, location, inward):
    def build(obj):
        bpy.ops.mesh.primitive_cube_add(size=size, location=location)
        part = bpy.context.active_object
        if inward:
            part.data.flip_normals()
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.join()
    return build


def textured(socket="Base Color", space="sRGB", lose_file=False, pack=False, through=None):
    def build(obj):
        img = add_texture(obj, Path(tmp) / "paint.png", socket)
        img.colorspace_settings.name = space
        if through:
            tree = obj.data.materials[0].node_tree
            link = next(l for l in tree.links if l.to_socket.name == socket)
            tex, target, node = link.from_socket, link.to_socket, tree.nodes.new(through)
            tree.links.new(tex, node.inputs["Color"])
            tree.links.new(node.outputs[0], target)
        if pack:
            img.pack()
        if lose_file:
            (Path(tmp) / "paint.png").unlink()
    return build


def glowing(strength, texture=False):
    def build(obj):
        add_texture(obj, Path(tmp) / "glow.png", "Emission Color" if texture else "Base Color")
        bsdf = next(n for n in obj.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Emission Strength"].default_value = strength
    return build


for label, build, want in (
    ("clean cube", lambda o: None, None),
    ("one flipped face", flip_face, "point opposite ways"),
    ("loose part", with_part(2, (5, 0, 0), False), None),
    ("loose part inside out", with_part(2, (5, 0, 0), True), "1 loose parts point inward"),
    ("hollow inside", with_part(2, (0, 0, 0), True), "fine for the inside of a hollow shape"),
    ("face without area", no_area, "no area"),
    ("second UV map", lambda o: o.data.uv_layers.new(), "2 UV maps"),
    ("lost image file", textured(lose_file=True), "no image file"),
    ("packed image without a file", textured(pack=True, lose_file=True), None),
    ("sRGB colour texture", textured(), None),
    ("Non-Color colour texture", textured(space="Non-Color"), "feeds Base Color"),
    ("sRGB roughness texture", textured("Roughness"), "feeds Roughness"),
    ("Non-Color roughness texture", textured("Roughness", "Non-Color"), None),
    ("sRGB normal map", textured("Normal", through="ShaderNodeNormalMap"), "feeds Normal"),
    ("Non-Color normal map", textured("Normal", "Non-Color", through="ShaderNodeNormalMap"), None),
    ("glow colour", glowing(5), "glow colour"),
    ("glow colour at strength 0", glowing(0), None),
    ("glow texture", glowing(5, texture=True), None),
    ("49,152 triangles", lambda o: add_subdivision(o, 6), "Roblox's limit"),
    ("12,288 triangles", lambda o: add_subdivision(o, 5), None),
):
    reset()
    with tempfile.TemporaryDirectory() as tmp:
        build(add_cube("SM_Thing"))
        res = devos_asset.report(bpy.context.scene, max_tris=100_000)
    got = res["objects"][0].get("warnings")
    ok = got == [] if want is None else bool(got) and len(got) == 1 and want in got[0]
    expect(ok and res["ok"], f"warning for {label}: {want or 'none'} (got {got}, ok {res['ok']})")
reset()
flip_face(add_cube("SM_Thing"))
with tempfile.TemporaryDirectory() as tmp:
    rc, tris, _ = export_and_reimport(tmp)
    text = (Path(tmp) / "asset_fbx.fbx.json").read_text()
expect(rc == 0 and tris == 12 and "point opposite ways" in text, "an asset with warnings exports, and its report lists them")

# 19. a rig left outside EXPORT is lost in the export, so the report says so
for inside in (False, True):
    reset()
    o = add_cube("SK_Rigged")
    rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.scene.collection.objects.link(rig)
    o.modifiers.new("Armature", "ARMATURE").object = rig
    add_collection("EXPORT", *([o, rig] if inside else [o]))
    res = devos_asset.report(bpy.context.scene)
    got = [w for w in res["objects"][0]["warnings"] if "rig 'Rig' is outside" in w]
    expect(res["ok"] and len(got) == (0 if inside else 1), f"rig {'inside' if inside else 'outside'} EXPORT (got {got})")

# 20. scale and rotation from a parent count too; moving it is fine, and a bone may turn what it holds
def under(parent, keep=False, **transform):
    child = add_cube("SM_Child")
    for key, value in transform.items():
        setattr(parent, key, value)
    if parent.name not in bpy.context.scene.objects:
        bpy.context.scene.collection.objects.link(parent)
    bpy.context.view_layer.update()
    child.parent = parent
    if keep:
        child.matrix_parent_inverse = parent.matrix_world.inverted()
    return child


def bone_holder():
    bpy.ops.object.armature_add()
    rig = bpy.context.active_object
    child = under(rig)
    child.parent_type, child.parent_bone = "BONE", rig.data.bones[0].name


for label, build, bad in (
    ("scaled Empty", lambda e: under(e(), scale=(2, 1, 1)), True),
    ("rotated Empty", lambda e: under(e(), rotation_euler=(0, 0, 0.5)), True),
    ("rotated grandparent", lambda e: setattr(under(e()).parent, "parent", under(e(), rotation_euler=(0, 0, 0.5)).parent), True),
    ("moved Empty", lambda e: under(e(), location=(10, 0, 0)), False),
    ("rotated Empty, Keep Transform", lambda e: under(e(), keep=True, rotation_euler=(0, 0, 0.5), scale=(2, 2, 2)), False),
    ("bone", lambda e: bone_holder(), False),
):
    reset()
    build(lambda: bpy.data.objects.new("Holder", None))
    got = problems_of("SM_Child")
    expect(len(got) == bad and all("from a parent" in p for p in got), f"child of a {label} {'rejected' if bad else 'passes'} (got {got})")
reset()
holder = add_cube("SM_Holder")
add_collection("EXPORT", under(holder, rotation_euler=(0, 0, 0.5)))
got = problems_of("SM_Child")
expect(len(got) == 1 and "from a parent" in got[0], f"child of a rotated mesh outside EXPORT rejected (got {got})")

# 21. Blender ignores the position and modifiers of objects switched off with the monitor icon; the eye and camera icons are harmless
def hide_collection(obj, **flags):
    col = add_collection("Hidden", obj)
    for key, value in flags.items():
        setattr(col, key, value)


for label, hide, bad in (
    ("monitor icon", lambda o: setattr(o, "hide_viewport", True), True),
    ("monitor icon on its collection", lambda o: hide_collection(o, hide_viewport=True), True),
    ("monitor icon, no modifiers", lambda o: (o.modifiers.clear(), setattr(o, "hide_viewport", True)), True),
    ("eye icon", lambda o: o.hide_set(True), False),
    ("camera icon", lambda o: setattr(o, "hide_render", True), False),
):
    for fmt in ("fbx", "glb"):
        reset()
        o = add_cube("SM_Fence")
        o.modifiers.new("Array", "ARRAY").count = 3
        hide(o)
        got = problems_of("SM_Fence")
        expect(any("switched off" in p for p in got) == bad and len(got) == bad, f"{label} {'rejected' if bad else 'passes'} (got {got})")
        with tempfile.TemporaryDirectory() as tmp:
            rc, tris, _ = export_and_reimport(tmp, fmt=fmt)
        expect((rc, tris) == ((1, None) if bad else (0, 36)), f"{label}: {fmt} {'not written' if bad else 'keeps the Array'} (got {rc}, {tris})")

# 22. without an EXPORT collection, objects in an unticked collection stay out of the report and of both formats
for fmt in ("fbx", "glb"):
    reset()
    add_collection("REF", add_cube("SM_Reference"))
    ship, rig = add_cube("SM_Ship"), bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.data.collections["REF"].objects.link(rig)
    ship.modifiers.new("Armature", "ARMATURE").object = rig
    bpy.context.view_layer.layer_collection.children["REF"].exclude = True
    collections = sorted(c.name for c in bpy.data.collections)
    res = devos_asset.report(bpy.context.scene)
    expect([o["name"] for o in res["objects"]] == ["SM_Ship"], f"unticked collection is not in the report ({fmt})")
    expect(any("rig 'Rig'" in w for w in res["objects"][0]["warnings"]), f"rig in an unticked collection is reported ({fmt})")
    with tempfile.TemporaryDirectory() as tmp:
        devos_asset.export(tmp, fmt)
        expect(sorted(c.name for c in bpy.data.collections) == collections, f"{fmt} export leaves no collection behind")
    got = exported_names(fmt=fmt)
    expect(got == (0, ["SM_Ship"]), f"{fmt} leaves out the unticked collection (got {got})")
reset()
add_collection("REF", add_cube("SM_Reference"))
bpy.context.view_layer.layer_collection.children["REF"].exclude = True
expect("no mesh" in devos_asset.report(bpy.context.scene).get("error", ""), "scene with only an unticked collection is rejected")

# 23. no folder of this computer in an exported file or its report
def add_metadata(png, text):
    """Write a text chunk into a PNG, the way Blender stores the .blend path in every render."""
    data = png.read_bytes()
    chunk = b"tEXt" + b"File\0" + text.encode()
    png.write_bytes(data[:33] + struct.pack(">I", len(chunk) - 4) + chunk + struct.pack(">I", zlib.crc32(chunk)) + data[33:])


for fmt in ("fbx", "glb"):
    reset()
    with tempfile.TemporaryDirectory() as tmp:
        project, out = Path(tmp) / "project", Path(tmp) / "out"
        project.mkdir()
        add_texture(add_cube("SM_Crate"), Path(tmp) / "paint.png")  # outside the project folder
        bpy.ops.wm.save_as_mainfile(filepath=str(project / "crate.blend"))
        rc = devos_asset.main(["--out", str(out), "--format", fmt])
        data = {p.name: p.read_bytes() for p in out.iterdir()}
        found = [name for name, raw in data.items() for folder in (tmp, tempfile.gettempdir()) if folder.encode() in raw]
    expect(rc == 0 and len(data) == 2 and not found, f"{fmt} and its report hold no folder path (got {rc}, {found})")

    for label, text, bad in (
        ("macOS home folder", "/Users/someone/art/crate.blend", True),
        ("Linux home folder", "/home/someone/art/crate.blend", True),
        ("Windows home folder", "C:\\Users\\someone\\art\\crate.blend", True),
        ("folder of the .blend file", None, True),
        ("another project on another disk", "/mnt/art/client/old.blend", True),
        ("another project on a Windows disk", "D:\\art\\client\\old.blend", True),
        ("macOS disk", "/Volumes/Work/client/paint.png", True),
        ("harmless text", "crate.blend", False),
    ):
        for force in ([], ["--force"]):
            reset()
            with tempfile.TemporaryDirectory() as tmp:
                png, out = Path(tmp) / "paint.png", Path(tmp) / "out"
                out.mkdir()
                old = out / f"crate.{fmt}"
                old.write_bytes(b"earlier export")
                add_texture(add_cube("SM_Crate"), png)
                add_metadata(png, text or str(Path(tmp) / "crate.blend"))
                bpy.ops.wm.save_as_mainfile(filepath=str(Path(tmp) / "crate.blend"))
                rc = devos_asset.main(["--out", str(out), "--format", fmt, *force])
                kept = [p.name for p in out.iterdir()] == [old.name] and old.read_bytes() == b"earlier export"
            expect((rc, kept) == ((1, True) if bad else (0, False)),
                   f"{fmt} {' '.join(force)} image metadata with {label} {'refused, nothing written' if bad else 'passes'} (got {rc}, {kept})")

    reset()
    add_cube("SM_Crate").data.materials.append(bpy.data.materials.new("C:\\Users\\someone\\wood.png"))
    with tempfile.TemporaryDirectory() as tmp:
        rc = devos_asset.main(["--out", tmp, "--format", fmt, "--force"])
        expect(rc == 1 and not list(Path(tmp).iterdir()), f"{fmt} material named after a folder path is refused (got {rc})")

for path, want in (("C:\\Users\\someone\\crate.blend", "crate.blend"), ("C:/art/crate.blend", "crate.blend"),
                   ("\\\\server\\share\\crate.blend", "crate.blend"), ("/Users/someone/crate.blend", "crate.blend"),
                   ("crate.fbm/paint.png", "crate.fbm/paint.png"), ("01/01/1970 00:00", "01/01/1970 00:00")):
    got = devos_asset.without_folder(path) if hasattr(devos_asset, "without_folder") else None
    expect(got == want, f"FBX text {path} is written as {want} (got {got})")

# 24. two different images with one file name get mixed up when an FBX is opened again
for label, second, want in (
    ("different images with one file name", "b/paint.png", {"fbx": 1, "glb": 0}),
    ("different file names", "b/wood.png", {"fbx": 0, "glb": 0}),
    ("one image used twice", "a/paint.png", {"fbx": 0, "glb": 0}),
):
    for fmt in ("fbx", "glb"):
        reset()
        with tempfile.TemporaryDirectory() as tmp:
            for folder in ("a", "b"):
                (Path(tmp) / folder).mkdir()
            add_texture(add_cube("SM_One"), Path(tmp) / "a/paint.png")
            add_texture(add_cube("SM_Two"), Path(tmp) / second)
            bpy.ops.wm.save_as_mainfile(filepath=str(Path(tmp) / "crate.blend"))
            rc = devos_asset.main(["--out", str(Path(tmp) / "out"), "--format", fmt])
            written = (Path(tmp) / f"out/crate.{fmt}").exists()
        expect((rc, written) == (want[fmt], not want[fmt]), f"{fmt} with {label} {'refused' if want[fmt] else 'passes'} (got {rc}, {written})")

print(f"{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
