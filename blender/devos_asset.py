"""Validate and export Blender assets for Roblox Studio.

Run headless (Blender 5.x; tested on 5.2.2 LTS):

  /Applications/Blender.app/Contents/MacOS/Blender -b path/to/asset.blend \
    --factory-startup --python-exit-code 1 \
    --python-expr "import sys; sys.dont_write_bytecode = True" \
    --python blender/devos_asset.py -- --out exports/ [--format fbx|glb] [--max-tris 10000] [--max-materials 4]

`sys.dont_write_bytecode` stops Blender's Python from writing .pyc files into
Blender.app, which macOS App Management blocks.

Scale contract: 1 Blender unit = 1 stud. Import in Studio with
File Geometry > Scale Unit = Stud, World Forward = Front, World Up = Top.
Settings follow the Roblox Creator docs page "Blender" (art/blender.md).
"""

import argparse
import hashlib
import json
import math
import re
import sys
import tempfile
from pathlib import Path
from unittest import mock

import bmesh
import bpy
from io_scene_fbx.encode_bin import FBXElem  # Blender's own FBX exporter

NAME_RE = re.compile(r"^(SM|SK|COL)_[A-Za-z0-9]+(_[A-Za-z0-9]+)*$")
DEFAULT_MAX_TRIS = 10_000  # house budget per object
ROBLOX_MAX_TRIS = 20_000  # Roblox docs, "Mesh specifications": limit per mesh
DEFAULT_MAX_MATERIALS = 4
EXPORT_COLLECTION = "EXPORT"  # if the file has this collection, only its objects are checked and exported


def export_collection():
    """The file's own EXPORT collection or None, found the same way as in the FBX and glTF exporters."""
    return bpy.data.collections.get((EXPORT_COLLECTION, None))


def shipped_objects():
    """Everything the exporters write, whatever its type."""
    col = export_collection()
    bpy.context.view_layer.update()  # else its object list can be out of date
    return list(col.all_objects if col else bpy.context.view_layer.objects)  # scene.objects has unticked collections too


def export_objects():
    """The meshes to check, plus curves, text and similar with faces: the exporters drop those or ship them unchecked."""
    return [o for o in shipped_objects()
            if o.type == "MESH" or (o.type in {"CURVE", "SURFACE", "META", "FONT"} and tri_count(o))]


def evaluated(obj):
    """The object with modifiers applied, from the same depsgraph the FBX and glTF exporters use."""
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get())


def tri_count(obj):
    ev = evaluated(obj)
    mesh = ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        return len(mesh.loop_triangles)
    finally:
        ev.to_mesh_clear()


def size_studs(obj):
    """Size after modifiers. obj.dimensions can be wrong here: with Subdivision last it gave 4 studs for a 3.36-stud mesh."""
    ev = evaluated(obj)
    scale = ev.matrix_world.to_scale()
    verts = [v.co.copy() for v in ev.to_mesh().vertices]
    ev.to_mesh_clear()
    return [round((max(v[i] for v in verts) - min(v[i] for v in verts)) * abs(scale[i]), 3) if verts else 0.0
            for i in range(3)]


def unit_scale_problem(scene):
    """Sizes shown in Blender only equal studs at Unit Scale 1. Blender ignores the value when the system is None."""
    units = scene.unit_settings
    if units.system == "NONE" or math.isclose(units.scale_length, 1.0, abs_tol=1e-4):
        return None
    return (f"scene Unit Scale is {units.scale_length:.4g}, must be 1 "
            "(Scene Properties > Units > Unit Scale), then check dimensions_studs")


def is_scale_only(matrix, scale):
    return all(math.isclose(matrix[i][j], scale[i] if i == j else 0.0, abs_tol=1e-4) for i in range(3) for j in range(3))


def inherits_transform(obj):
    """Scale or rotation from a parent or constraint, unless a bone holds it (its direction turns things) or the parent reports it."""
    up = obj
    while up.parent:
        if up.parent_type == "BONE":
            return False
        up = up.parent
    turned = [not is_scale_only(evaluated(o).matrix_world, (1, 1, 1)) for o in (obj, obj.parent or obj)]
    reported = obj.parent and obj.parent.type == "MESH" and obj.parent in shipped_objects() and turned[1]
    return turned[0] and not reported


def check_object(obj, max_tris, max_materials):
    """Return a list of problem strings for one object (empty = pass)."""
    if obj.type != "MESH":
        return [f"{obj.type.lower()} object '{obj.name}' is not a mesh (Object > Convert > Mesh)"]
    problems = []
    if not evaluated(obj).is_evaluated:
        problems.append("switched off (monitor icon, or its collection), so it would lose its position and modifiers (switch it on, or move it out of the export)")
    if not NAME_RE.match(obj.name):
        problems.append(f"name '{obj.name}' must match SM_/SK_/COL_ + PascalCase parts")
    scale = [s * d for s, d in zip(obj.scale, obj.delta_scale)]
    scaled = any(not math.isclose(s, 1.0, abs_tol=1e-4) for s in scale)
    if scaled:
        problems.append(f"unapplied scale {tuple(round(s, 4) for s in scale)} (Ctrl+A > Scale)")
    # the object's own matrix covers every rotation mode and delta transforms; without rotation only scale is left in it
    rotated = not is_scale_only(obj.matrix_basis, scale)
    if rotated:
        problems.append("unapplied rotation (Ctrl+A > Rotation)")
    if not scaled and not rotated and inherits_transform(obj):
        problems.append("scale or rotation from a parent or constraint (Ctrl+A on the parent, "
                        "or on the object after Alt+P > Clear and Keep Transformation)")
    tris = tri_count(obj)
    if tris > max_tris:
        problems.append(f"{tris} triangles > budget {max_tris}")
    if not tris:
        problems.append("no triangles to export after modifiers (Geometry Nodes instances need Realize Instances)")
    used = {s.material.name for s in obj.material_slots if s.material}
    if len(used) > max_materials:
        problems.append(f"{len(used)} materials > budget {max_materials}")
    if not obj.name.startswith("COL_") and len(obj.data.polygons) and not obj.data.uv_layers:
        problems.append("no UV map")
    problems += geometry_problems(obj)
    return problems


def geometry_problems(obj):
    """Origin, non-manifold edges and inverted normals."""
    problems = []
    verts = [v.co for v in obj.data.vertices]  # bound_box can be stale in background mode
    lo = [min(v[i] for v in verts) - 0.01 for i in range(3)] if verts else []
    hi = [max(v[i] for v in verts) + 0.01 for i in range(3)] if verts else []
    if verts and not all(lo[i] <= 0 <= hi[i] for i in range(3)):
        problems.append("origin is outside the mesh bounds (Set Origin > Origin to Geometry, or to the base)")
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bad = sum(1 for e in bm.edges if len(e.link_faces) == 0 or len(e.link_faces) > 2)
        open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        if bad:
            problems.append(f"{bad} non-manifold edges (loose or shared by 3+ faces)")
        if open_edges and obj.name.startswith("COL_"):
            problems.append(f"collision mesh is not closed ({open_edges} open edges)")
        if not bad and not open_edges and bm.faces and bm.calc_volume(signed=True) < 0:
            problems.append("normals point inward (Mesh > Normals > Recalculate Outside)")
    finally:
        bm.free()
    return problems


def inward_parts(bm):
    """Closed loose parts whose faces point inward. Open parts have no inside, so they are not counted."""
    count, todo = 0, set(bm.faces)
    while todo:
        stack, volume, closed = [todo.pop()], 0.0, True
        origin = stack[0].verts[0].co.copy()  # near the part: keeps the sum exact far from the object's origin
        while stack:
            face = stack.pop()
            first, *rest = (v.co - origin for v in face.verts)
            volume += sum(first.dot(b.cross(c)) for b, c in zip(rest, rest[1:]))
            for edge in face.edges:
                closed = closed and edge.is_contiguous  # exactly two faces, wound the same way
                new = todo.intersection(edge.link_faces)
                todo -= new
                stack.extend(new)
        count += closed and volume < -1e-6
    return count


def object_warnings(obj):
    """Things that often look wrong in Studio but can be intended. They never block the export."""
    if obj.type != "MESH":
        return []
    warnings = []
    rig = obj.find_armature()
    if rig and rig not in shipped_objects():
        where = f"outside collection {EXPORT_COLLECTION}" if export_collection() else "in an unticked collection"
        warnings.append(f"rig '{rig.name}' is {where} and will not be exported (move it in)")
    tris = tri_count(obj)
    if tris > ROBLOX_MAX_TRIS:
        warnings.append(f"{tris} triangles > Roblox's limit of {ROBLOX_MAX_TRIS} per mesh (split or simplify it)")
    ev = evaluated(obj)
    mesh = ev.to_mesh()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        flipped = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
        inward = inward_parts(bm)
        flat = sum(1 for f in bm.faces if f.calc_area() < 1e-6)
        uv_maps = len(mesh.uv_layers)
    finally:
        bm.free()
        ev.to_mesh_clear()
    if flipped:
        warnings.append(f"neighbouring faces point opposite ways along {flipped} edges (Mesh > Normals > Recalculate Outside)")
    if inward:
        warnings.append(f"{inward} loose parts point inward (Mesh > Normals > Recalculate Outside; fine for the inside of a hollow shape)")
    if flat:
        warnings.append(f"{flat} faces with no area (Mesh > Clean Up > Degenerate Dissolve)")
    if uv_maps > 1:
        warnings.append(f"{uv_maps} UV maps, Roblox uses one (remove the others)")
    for mat in sorted({s.material for s in obj.material_slots if s.material}, key=lambda m: m.name):
        warnings += [f"material '{mat.name}': {w}" for w in material_warnings(mat)]
    return warnings


def images_into(socket):
    """Images wired to a shader input, directly or through a Normal Map, Separate Color or Reroute node."""
    for link in socket.links:
        node = link.from_node
        if node.type == "TEX_IMAGE" and node.image:
            yield node.image
        elif node.type in {"NORMAL_MAP", "SEPARATE_COLOR", "REROUTE"}:
            for s in node.inputs:
                yield from images_into(s)


def linked_images(mat):
    nodes = mat.node_tree.nodes if mat.node_tree else []
    return {n.image for n in nodes if n.type == "TEX_IMAGE" and n.image and any(o.is_linked for o in n.outputs)}


def image_path(image):
    return Path(bpy.path.abspath(image.filepath, library=image.library))


def shared_image_names():
    """File names that different images have in common. In the FBX they get one name, and Blender's importer then mixes them up."""
    paths = {}
    for mat in {s.material for obj in shipped_objects() for s in obj.material_slots if s.material}:
        for path in (image_path(i).resolve() for i in linked_images(mat) if i.filepath):
            paths.setdefault(path.name.lower(), set()).add(path)
    return sorted(name for name, same in paths.items() if len(same) > 1)


def material_warnings(mat):
    """Missing image files, wrong colour spaces and glow that Studio drops."""
    # shortcut: nodes inside node groups are not read, add that if grouped materials turn up
    nodes = mat.node_tree.nodes if mat.node_tree else []
    warnings = [f"texture '{i.name}' has no image file (find it, save it or pack it)"
                for i in sorted(linked_images(mat), key=lambda i: i.name)
                if not i.packed_file and not image_path(i).is_file()]
    for bsdf in (n for n in nodes if n.type == "BSDF_PRINCIPLED"):
        for name, is_data in (("Base Color", False), ("Emission Color", False),
                              ("Metallic", True), ("Roughness", True), ("Normal", True)):
            for image in images_into(bsdf.inputs[name]):
                space = image.colorspace_settings
                if space.is_data != is_data:
                    warnings.append(f"texture '{image.name}' is {space.name} but feeds {name} "
                                    f"(set its Color Space to {'Non-Color' if is_data else 'sRGB'})")
        glow, strength = bsdf.inputs["Emission Color"], bsdf.inputs["Emission Strength"]
        glows = (strength.is_linked or strength.default_value > 0) and (glow.is_linked or any(glow.default_value[:3]))
        if glows and not any(images_into(glow)):
            warnings.append("glow colour without a glow texture is lost in Studio (use an emission texture)")
    return warnings


def report(scene, max_tris=DEFAULT_MAX_TRIS, max_materials=DEFAULT_MAX_MATERIALS):
    objs = export_objects()
    col = export_collection()
    scope = f"collection {EXPORT_COLLECTION}" if col else f"whole scene (no collection named {EXPORT_COLLECTION})"
    result = {"scope": scope, "objects": [], "ok": bool(objs)}
    if not objs:
        result["error"] = f"{'collection ' + EXPORT_COLLECTION if col else 'scene'} has no mesh objects"
    elif col and any(o.name not in bpy.context.view_layer.objects for o in objs):
        result.update(ok=False, error=f"collection {EXPORT_COLLECTION} has objects outside the active view layer, so "
                      "their modifiers are ignored (tick the collection in the Outliner of the active scene)")
    elif unit_problem := unit_scale_problem(scene):
        result.update(ok=False, error=unit_problem)
    for obj in objs:
        problems = check_object(obj, max_tris, max_materials)
        result["objects"].append({
            "name": obj.name,
            "triangles": tri_count(obj),
            "materials": sorted({s.material.name for s in obj.material_slots if s.material}),
            "dimensions_studs": size_studs(obj),
            "problems": problems,
            "warnings": object_warnings(obj),
        })
        if problems:
            result["ok"] = False
    return result


def without_folder(text):
    """An absolute path (macOS, Linux or Windows) as its file name only. Other text stays as it is."""
    return re.sub(r"(?s)^(/|[A-Za-z]:[\\/]|\\\\).*[\\/]", "", text)


def holds_private_folder(data):
    """True if the bytes name a home folder or macOS disk, the folder of any .blend file, or the open file's folder."""
    data = re.sub(rb"\\+", b"/", data)
    folder = Path(bpy.data.filepath).parent
    return bool(re.search(rb"/(Users|home|Volumes)/[^/\0]|/[^/\0]*\.blend", data)
                or len(folder.parts) > 1 and folder.as_posix().encode() + b"/" in data)


def export(out_dir, fmt):
    """Write the file and return its path. Raises ValueError, and writes nothing, if it would be wrong or hold a private folder path."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{Path(bpy.data.filepath).stem or 'untitled'}.{fmt}"
    if fmt == "fbx" and (shared := shared_image_names()):
        raise ValueError(f"not exported: different images share the file name {', '.join(shared)}, and an FBX would mix them up "
                         "(give each image file its own name, or use --format glb)")
    with tempfile.TemporaryDirectory() as tmp:
        write_file(Path(tmp) / name, fmt)
        data = (Path(tmp) / name).read_bytes()
    if holds_private_folder(data):
        raise ValueError("not exported: the file would hold a folder path from a computer, in an image's metadata or in a name. "
                         "Blender puts it in renders: turn off Output Properties > Metadata > File Name and render the texture again")
    (out_dir / name).write_bytes(data)
    return out_dir / name


def write_file(path, fmt):
    collection = EXPORT_COLLECTION if export_collection() else ""  # "" = whole scene
    if fmt == "fbx":
        add_text = FBXElem.add_string_unicode  # every path goes through this; no path mode leaves the folders out
        with mock.patch.object(FBXElem, "add_string_unicode", lambda elem, text: add_text(elem, without_folder(text))):
            bpy.ops.export_scene.fbx(
                filepath=str(path),
                collection=collection,
                apply_unit_scale=False,  # else the file is scaled by the scene's Unit Scale; glTF never is
                apply_scale_options="FBX_SCALE_UNITS",  # Roblox docs: "recommended way to export .fbx files at the same scale"
                axis_forward="Z",
                axis_up="Y",
                object_types={"MESH", "ARMATURE", "EMPTY"},
                use_mesh_modifiers=True,
                add_leaf_bones=False,
                bake_anim=False,
                path_mode="COPY",  # with embed_textures: images go inside the file, as in the GLB
                embed_textures=True,
            )
    elif fmt == "glb":
        ticked = bpy.data.collections.new(bpy.context.scene.name)  # the glTF exporter also takes unticked collections
        for obj in shipped_objects():
            ticked.objects.link(obj)
        try:
            bpy.ops.export_scene.gltf(
                filepath=str(path),
                collection=ticked.name,
                export_format="GLB",
                export_apply=True,
                export_animations=False,
            )
        finally:
            bpy.data.collections.remove(ticked)
    else:
        raise ValueError(f"unknown format {fmt}")


def main(argv):
    p = argparse.ArgumentParser(prog="devos_asset")
    p.add_argument("--out", help="export folder; omit to validate only")
    p.add_argument("--format", choices=["fbx", "glb"], default="fbx")
    p.add_argument("--max-tris", type=int, default=DEFAULT_MAX_TRIS)
    p.add_argument("--max-materials", type=int, default=DEFAULT_MAX_MATERIALS)
    p.add_argument("--force", action="store_true", help="export even if validation fails")
    args = p.parse_args(argv)

    result = report(bpy.context.scene, args.max_tris, args.max_materials)
    path = None
    if holds_private_folder(json.dumps(result, ensure_ascii=False).encode()):
        result.update(ok=False, error="a name in this report holds a folder path (rename that object, material or image)")
    elif args.out and (result["ok"] or args.force):
        try:
            path = export(args.out, args.format)
        except ValueError as err:
            result.update(ok=False, error=str(err))
    if path:
        result["export"] = {
            "file": path.name,
            "format": args.format,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "blender": bpy.app.version_string,
            "source": Path(bpy.data.filepath).name,  # no folder: reports are committed to game repos
            "import_settings": {"Scale Unit": "Stud", "World Forward": "Front", "World Up": "Top"},
            "status": "exported-not-imported",  # set to "tested" only after a Studio import check
        }
        path.with_name(path.name + ".json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sys.exit(main(argv))
