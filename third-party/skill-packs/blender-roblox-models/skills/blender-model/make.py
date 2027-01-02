"""Builds, checks, draws and exports the models of one Python file. Blender runs it without a window:

  blender --background --factory-startup --python-exit-code 1 --python make.py -- <game>/assets/source/props.py [grey]

props.py has one function per model, see example.py. "grey" stops after the big shapes and writes export/props_grey.luau, which builds
them from plain parts in Studio. Without it, export/props.glb is written, but only if every check passes. Both draw previews/props_<Model>.png.
"""
import importlib.util
import json
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit

ARGS = sys.argv[sys.argv.index("--") + 1:]
FILE, GREY = os.path.abspath(ARGS[0]), "grey" in ARGS[1:]
BATCH, FOLDER = os.path.splitext(os.path.basename(FILE))[0], os.path.dirname(FILE)
HOME = os.path.dirname(FOLDER) if os.path.basename(FOLDER) == "source" else FOLDER
EXPORT, PREVIEWS = os.path.join(HOME, "export"), os.path.join(HOME, "previews")
MOST = 18000  # triangles in one part; Roblox stops at 20,000
faults = []


def check(ok, text):
    print("  ok   " if ok else "  FAULT", text)
    if not ok:
        faults.append(text)


# ---------- the shapes ----------
def solids_of(shapes):
    return [(points, faces, sum(points, Vector()) / len(points)) for points, faces, _, _ in shapes]


def inside(spot, solid):
    points, faces, middle = solid
    for face in faces:
        a, b, c = (points[i] for i in face[:3])
        out = (b - a).cross(c - a)
        if out.dot(spot - a) * out.dot(middle - a) < 0:
            return False
    return True


def loose(shapes):
    """The middles of the pieces that do not touch the main group."""
    solids = solids_of(shapes)

    def grown(by):  # two sizes, so that bricks lying exactly on each other still cross
        return [BVHTree.FromPolygons([[p[i] + math.copysign(by, p[i] - middle[i]) for i in range(3)] for p in points], faces) for points, faces, middle in solids]

    thin, thick, group = grown(0.02), grown(0.035), list(range(len(solids)))
    boxes = np.array([[[pick(p[i] for p in points) for i in range(3)] for pick in (min, max)] for points, _, _ in solids])

    def root(i):
        while group[i] != i:
            i = group[i]
        return i

    for i in range(len(solids)):
        for j in np.where((boxes[:i, 0] <= boxes[i, 1] + 0.07).all(1) & (boxes[:i, 1] >= boxes[i, 0] - 0.07).all(1))[0]:
            if root(i) != root(j) and (thin[i].overlap(thick[j]) or inside(solids[i][2], solids[j]) or inside(solids[j][2], solids[i])):
                group[root(i)] = root(j)
    roots = [root(i) for i in range(len(solids))]
    main = max(set(roots), key=roots.count)
    return [tuple(round(v, 1) for v in solids[i][2]) for i in range(len(solids)) if roots[i] != main]


def cover(a, b):
    """Do two flat convex outlines lie over each other by more than a sliver?"""
    for ring in (a, b):
        for i in range(len(ring)):
            edge = ring[i] - ring[i - 1]
            if edge.length < 1e-6:
                continue
            across = Vector((-edge.y, edge.x)).normalized()
            one, two = [across.dot(p) for p in a], [across.dot(p) for p in b]
            if min(max(one), max(two)) - max(min(one), min(two)) < 0.03:
                return False
    return True


def flicker(shapes):
    """Where faces of different colours lie in the same plane, one over the other. The game would flicker between them."""
    solids, planes, found = solids_of(shapes), {}, []
    for s, (points, faces, middle) in enumerate(solids):
        for face, color in zip(faces, shapes[s][3]):
            ring = [points[i] for i in face]
            out = (ring[1] - ring[0]).cross(ring[2] - ring[0])
            if out.length > 1e-7:
                out = out.normalized() * (1 if out.dot(ring[0] - middle) > 0 else -1)
                key = tuple(round(v, 2) + 0.0 for v in (*out, out.dot(ring[0])))
                planes.setdefault(key, []).append((s, ring, out, color, shapes[s][2]))
    for same in planes.values():
        for i, (s, ring, out, color, finish) in enumerate(same):
            for t, other, _, color2, finish2 in same[:i]:
                if s == t or finish == finish2 and max(abs(p - q) for p, q in zip(color, color2)) < 0.02:
                    continue
                u = out.orthogonal().normalized()
                v = out.cross(u)
                flat = [[Vector((u.dot(p), v.dot(p))) for p in r] for r in (ring, other)]
                if not cover(*flat):
                    continue
                x, y = ((max(min(p[k] for p in r) for r in flat) + min(max(p[k] for p in r) for r in flat)) / 2 for k in (0, 1))
                spot = u * x + v * y + out * (out.dot(ring[0]) + 0.02)
                if not any(inside(spot, solid) for k, solid in enumerate(solids) if k not in (s, t)):  # hidden ones do no harm
                    found.append(tuple(round(c, 1) for c in spot))
    return found


# ---------- the files ----------
def check_file(path, built):
    """Reads the exported file itself: names, sizes, triangles and colours, as Roblox will see them."""
    raw = open(path, "rb").read()
    long = struct.unpack("<I", raw[12:16])[0]
    head, body = json.loads(raw[20:20 + long]), raw[28 + long:]
    nodes = {n["name"]: n for n in head["nodes"] if "mesh" in n}
    names = {f"{name}__{finish}" for name, m, *_ in built for finish in m.data} | {f"Marker_{n}__smooth" for n in ("Origin", "Front", "Right")}
    check(set(nodes) == names, f"{len(nodes)} parts in the file, all named right")
    check(len(raw) < 20e6, f"{len(raw) / 1e6:.2f} MB, Roblox takes 20")
    kinds, wrong = {5126: np.float32, 5123: np.uint16, 5121: np.uint8}, []
    for name, m, _, _, points in built:
        lows, highs = [], []
        for finish, (_, _, colors) in m.data.items():
            node = nodes.get(f"{name}__{finish}")
            if not node:
                continue
            parts = head["meshes"][node["mesh"]]["primitives"]
            place, paint = (head["accessors"][parts[0]["attributes"][key]] for key in ("POSITION", "COLOR_0"))
            if len(parts) != 1 or "COLOR_1" in parts[0]["attributes"] or head["accessors"][parts[0]["indices"]]["count"] > 3 * MOST:
                wrong.append(f"{name}__{finish} has several materials, two sets of colours or too many triangles")
            home = np.array(node.get("translation", (0, 0, 0)))
            lows.append(home + place["min"])
            highs.append(home + place["max"])
            kind, wide = kinds[paint["componentType"]], int(paint["type"][-1])
            start = head["bufferViews"][paint["bufferView"]].get("byteOffset", 0) + paint.get("byteOffset", 0)
            seen = np.frombuffer(body, kind, paint["count"] * wide, start).reshape(-1, wide)[:, :3] / (1 if kind is np.float32 else np.iinfo(kind).max)
            painted = np.array(colors)
            if max(np.abs(seen.min(0) - painted.min(0)).max(), np.abs(seen.max(0) - painted.max(0)).max()) > 0.01:
                wrong.append(f"{name}__{finish} lost its colours")
        if not lows or max(np.abs(np.min(lows, 0) - points.min(0)).max(), np.abs(np.max(highs, 0) - points.max(0)).max()) > 0.01:
            wrong.append(f"{name} changed size or place")
    check(not wrong, "sizes and colours in the file are the ones painted" if not wrong else "; ".join(wrong))


def write_grey(path, built):
    lines = ["-- Grey test shapes. Run in Studio (Edit), compare with a player, then delete the Grey_ models.", "local AT = CFrame.new(0, 5, 0)",
             "local function grey(name, blocks)", '\tlocal model = Instance.new("Model")', '\tmodel.Name = "Grey_" .. name', "\tfor _, b in blocks do",
             '\t\tlocal part = Instance.new("Part")', "\t\tpart.Anchored, part.Material, part.Color = true, Enum.Material.SmoothPlastic, Color3.fromRGB(163, 162, 165)",
             "\t\tpart.Size, part.CFrame, part.Parent = Vector3.new(b[1], b[2], b[3]), CFrame.new(table.unpack(b, 4)), model", "\tend",
             "\tmodel.WorldPivot = CFrame.new()", "\tmodel:PivotTo(AT)", "\tmodel.Parent = workspace", "\tprint(name, model:GetExtentsSize())", "end"]
    for name, m, *_ in built:
        rows = ["{" + ", ".join(f"{v:.3f}" for v in (*size, *spot, *turn[0], *turn[1], *turn[2])) + "}" for size, spot, turn in m.blocks]
        lines.append(f'grey("{name}", {{ {", ".join(rows)} }})')
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


# ---------- the picture ----------
VIEW = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.radians(76), 4, "X")  # from the front, a little from above
RIGHT, UP, BACK = (VIEW.to_3x3() @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def turned(p):
    return Vector((p[0], -p[2], p[1]))  # Roblox axes to Blender axes


def picture(path, objects, spot, points, player):
    """Six views, each as big as fits: with a player for the size, two corners, front, side and top."""
    scene, made = bpy.context.scene, []
    place = {"hand": (1.5, 2.1, 0), "back": (0, 3, 0.5), "head": (0, 5.2, 0)}.get(spot, (2.6 - points[:, 0].min(), 0, 0))
    alone = [(o, Matrix()) for o in objects], [turned(p) for p in points]
    beside = [(o, Matrix.Translation(turned(place))) for o in objects] + [(o, Matrix()) for o in player[0]], [turned(p + place) for p in points] + [turned(p) for p in player[1]]
    cells = (("5-stud player", beside, 205 if spot == "back" else 25, 0), ("front corner", alone, 35, 0), ("back corner", alone, 215, 0),
             ("front", alone, 0, 0), ("back", alone, 180, 0) if spot == "back" else ("side", alone, 90, 0), ("top", alone, 0, 76))
    for i, (words, (group, spots), turn, pitch) in enumerate(cells):
        pose = Matrix.Rotation(math.radians(pitch), 4, RIGHT) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        seen = np.array([[axis.dot(pose @ p) for axis in (RIGHT, UP, BACK)] for p in spots])
        low, high = seen.min(0), seen.max(0)
        middle = sum((axis * float(v) for axis, v in zip((RIGHT, UP, BACK), (low + high) / 2)), Vector())
        target = RIGHT * ((i % 3 - 1) * 10) + UP * ((0.5 - i // 3) * 10 + 0.35)
        whole = Matrix.Translation(target) @ Matrix.Scale(8.2 / max(high[:2] - low[:2]), 4) @ Matrix.Translation(-middle) @ pose
        for obj, move in group:
            twin = obj.copy()
            twin.hide_render, twin.matrix_world = False, whole @ move @ Matrix.Translation(obj.location)
            scene.collection.objects.link(twin)
            made.append(twin)
        curve = bpy.data.curves.new("Label", "FONT")
        curve.body, curve.size, curve.align_x = words, 0.6, "CENTER"
        curve.materials.append(kit.material("glow"))
        label = bpy.data.objects.new("Label", curve)
        label.matrix_world = Matrix.Translation(target - UP * 4.95 + BACK * 20) @ VIEW
        scene.collection.objects.link(label)
        made.append(label)
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.type, camera.data.ortho_scale, camera.data.clip_end = "ORTHO", 30, 300
    camera.matrix_world = Matrix.Translation(BACK * 100) @ VIEW
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y, scene.render.filepath = 1500, 1000, path
    bpy.ops.render.render(write_still=True)
    for obj in made + [camera]:
        bpy.data.objects.remove(obj)


def make_player():
    p = kit.Model("Player")
    for side in (-1, 1):
        p.box(side * 0.5, 1, 0, 0.94, 2, 0.94, "7F8696")
        p.box(side * 1.5, 3, 0, 0.94, 2, 0.94, "AEB5C4")
        p.box(side * 0.24, 4.7, -0.6, 0.14, 0.3, 0.06, "k")
    p.box(0, 3, 0, 2, 2, 1, "969DAD")
    p.box(0, 4.6, 0, 1.2, 1.2, 1.2, "C6CCD9")
    return p


# ---------- all of it ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(1, FOLDER)
spec = importlib.util.spec_from_file_location(BATCH, FILE)
spec.loader.exec_module(importlib.util.module_from_spec(spec))
assert kit.MODELS, f"no function in {FILE} is marked with @model"
home, built = bpy.context.scene.collection, []
for name, build, size, spot, most, floats in kit.MODELS:
    m = kit.Model(name, GREY)
    build(m)
    m.finish()
    points = np.array([v for verts, _, _ in m.data.values() for v in verts])
    real = points.max(0) - points.min(0)
    print(f"{name}: {real[0]:.2f} x {real[1]:.2f} x {real[2]:.2f} studs, {m.triangles()} triangles, parts: {', '.join(m.data)}")
    if size:
        check(all(abs(a - b) <= 0.1 * b + 0.1 for a, b in zip(real, size)), f"size is about {size[0]} x {size[1]} x {size[2]}")
    check(m.triangles() <= most, f"at most {most} triangles")
    hanging = [] if floats else loose(m.shapes)
    check(not hanging, "every piece touches the rest" if not hanging else f"{len(hanging)} pieces hang loose, at {hanging[:5]}")
    double = flicker(m.shapes)
    check(not double, "nothing will flicker" if not double else f"{len(double)} spots will flicker, two colours in one plane, at {double[:5]}")
    built.append((name, m, m.to_objects(home), spot, points))
for text in kit.TROUBLE:
    check(False, text)
os.makedirs(EXPORT, exist_ok=True)
os.makedirs(PREVIEWS, exist_ok=True)
if GREY:
    write_grey(os.path.join(EXPORT, BATCH + "_grey.luau"), [b for b in built if b[0] not in kit.NO_PICTURE])
    print("WROTE", os.path.join(EXPORT, BATCH + "_grey.luau"))
elif not faults:
    for name, spot in (("Origin", (0, 0, 0)), ("Front", (0, 0, -20)), ("Right", (10, 0, 0))):  # they show how Roblox turned the import
        marker = kit.Model("Marker_" + name)
        marker.box(*spot, 1, 1, 1, "FF00FF", bevel=0)
        marker.to_objects(home)
    unwanted = {obj for name, _, objects, *_ in built if name in kit.ONLY_PICTURE for obj in objects}
    for obj in bpy.data.objects:
        obj.select_set(obj not in unwanted)
    path = os.path.join(EXPORT, BATCH + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_vertex_color="MATERIAL", export_all_vertex_colors=False,
                              export_texcoords=False, export_animations=False, export_cameras=False, export_lights=False)
    check_file(path, [b for b in built if b[0] not in kit.ONLY_PICTURE])
    if faults:
        os.remove(path)
    else:
        print("WROTE", path)
person = make_player()
player = person.to_objects(home), np.array([v for verts, _, _ in person.data.values() for v in verts])
kit.preview_materials()
kit.studio()
for obj in bpy.data.objects:
    obj.hide_render = obj.type == "MESH"
for name, _, objects, spot, points in built:
    if name in kit.NO_PICTURE:
        continue
    path = os.path.join(PREVIEWS, f"{BATCH}_{name}{'_grey' if GREY else ''}.png")
    picture(path, objects, spot, points, player)
    print("PICTURE", path)
print("RESULT", f"{len(faults)} faults, nothing exported" if faults else "all checks passed")
sys.exit(1 if faults else 0)
