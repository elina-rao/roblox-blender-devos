"""Phone box from one photo. Sizes in studs, from `reference_match.py` (see README.md). Run in Blender: --python build.py -- out.blend"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

W = 3.19         # MEASURED plinth width; the depth is the same: the K6 is square in plan
PLINTH = 0.41    # MEASURED
STEP = 0.08      # ESTIMATED how far the plinth sticks out
BODY = 0.01      # MEASURED from the outline: left edge of the body
HEAD = 0.07      # MEASURED left edge under the roof
DOOR_TOP = 7.62  # MEASURED
WIN_Z = (1.08, 7.36)     # MEASURED, outside of the window frame
WIN_X = (0.397, 2.594)     # MEASURED
SIGN_X, SIGN_Z = (0.299, 2.784), (7.882, 8.42)  # MEASURED
EAVE = 8.446     # MEASURED, underside of the roof edge
ARCH_TOP = 8.98  # KNOWN: 8 ft 3 in
EDGE = 0.17      # ESTIMATED roof edge thickness
OUT = 0.07       # MEASURED roof edge overhang
ROWS, COLS = 8, (0.17, 0.838)  # OBSERVED panes; bar positions as part of the window width
BAR, FRAME, WALL = 0.085, 0.09, 0.14  # ESTIMATED

verts, faces, mats = {"SM_PhoneBox": [], "SM_PhoneBoxGlass": []}, {"SM_PhoneBox": [], "SM_PhoneBoxGlass": []}, []


def spin(p, side):
    x, y = p[0] - W / 2, p[1] - W / 2
    for _ in range(side):
        x, y = -y, x
    return x + W / 2, y + W / 2, p[2]


def solid(points, quads, mat, side=0, name="SM_PhoneBox"):
    start = len(verts[name])
    verts[name].extend(spin(p, side) for p in points)
    faces[name].extend([start + i for i in q] for q in quads)
    if name == "SM_PhoneBox":
        mats.extend([mat] * len(quads))


BOX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def box(x, y, z, mat, side=0, name="SM_PhoneBox"):
    solid([(a, b, c) for c in z for a, b in ((x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1]))], BOX, mat, side, name)


def arch(x, low, high):
    """Height of a circle arc that starts at `low` on both sides and reaches `high` in the middle."""
    half, rise = W / 2 - HEAD + OUT, high - low
    r = (half ** 2 + rise ** 2) / (2 * rise)
    return high - r + math.sqrt(max(r * r - (x - W / 2) ** 2, 0))


GREEN, BLACK, WHITE = range(3)
box((0, W), (0, W), (0, PLINTH), BLACK)
box((BODY, W - BODY), (BODY, W - BODY), (DOOR_TOP, 7.78), GREEN)  # ceiling, carries the roof
N = 16
for side in range(4):
    y = (BODY, BODY + WALL)
    box((BODY, WIN_X[0]), y, (PLINTH, DOOR_TOP), GREEN, side)
    box((WIN_X[1], W - BODY - WALL), y, (PLINTH, DOOR_TOP), GREEN, side)
    box((WIN_X[0], WIN_X[1]), y, (PLINTH, WIN_Z[0]), GREEN, side)
    box((WIN_X[0], WIN_X[1]), y, (WIN_Z[1], DOOR_TOP), GREEN, side)
    face, wide, tall = (BODY - 0.03, BODY + 0.09), WIN_X[1] - WIN_X[0], WIN_Z[1] - WIN_Z[0]
    for x in (WIN_X[0], WIN_X[1] - FRAME):
        box((x, x + FRAME), face, WIN_Z, GREEN, side)
    for z in (WIN_Z[0], WIN_Z[1] - FRAME):
        box((WIN_X[0] + FRAME, WIN_X[1] - FRAME), face, (z, z + FRAME), GREEN, side)
    for c in COLS:
        x = WIN_X[0] + c * wide
        box((x - BAR / 2, x + BAR / 2), (BODY, BODY + 0.08), (WIN_Z[0] + FRAME, WIN_Z[1] - FRAME), GREEN, side)
    for row in range(1, ROWS):
        z = WIN_Z[0] + row * tall / ROWS
        box((WIN_X[0] + FRAME, WIN_X[1] - FRAME), (BODY + 0.005, BODY + 0.075), (z - BAR / 2, z + BAR / 2), GREEN, side)
    box((WIN_X[0] + 0.02, WIN_X[1] - 0.02), (BODY + 0.03, BODY + 0.05), (WIN_Z[0] + 0.02, WIN_Z[1] - 0.02), 0, side, "SM_PhoneBoxGlass")
    box((SIGN_X[0], SIGN_X[1]), (HEAD - 0.03, HEAD + 0.05), (SIGN_Z[0], SIGN_Z[1]), GREEN, side)
    box((SIGN_X[0] + 0.1, SIGN_X[1] - 0.1), (HEAD - 0.04, HEAD + 0.02), (SIGN_Z[0] + 0.08, SIGN_Z[1] - 0.08), WHITE, side)
    # Curved gable under the roof edge, then the roof edge itself.
    for front, back, low, high, x0, x1 in ((HEAD, HEAD + WALL, None, (EAVE, ARCH_TOP - EDGE), HEAD, W - HEAD),
                                           (HEAD - OUT, HEAD + WALL, (EAVE, ARCH_TOP - EDGE), (EAVE + EDGE, ARCH_TOP), HEAD - OUT, W - HEAD + OUT)):
        pts, quads = [], []
        for i in range(N + 1):
            x = x0 + (x1 - x0) * i / N
            inner = x0 + back - front + (x1 - x0 - 2 * (back - front)) * i / N  # mitred, so corners do not overlap
            top, bottom = arch(x, *high), arch(x, *low) if low else 7.78
            pts += [(x, front, bottom), (inner, back, bottom), (inner, back, top), (x, front, top)]
        for i in range(N):
            a, b = 4 * i, 4 * i + 4
            quads += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
        quads += [(0, 1, 2, 3), (4 * N, 4 * N + 3, 4 * N + 2, 4 * N + 1)]
        solid(pts, quads, GREEN, side)
# Domed roof: each edge follows the arch. The top cannot be seen in the photo: ESTIMATED.
half, rise = W / 2 - HEAD - 0.05, ARCH_TOP - 0.02 - (EAVE + EDGE)
pts = []
for level in (0, 1):
    for i in range(N + 1):
        for j in range(N + 1):
            u, v = 2 * i / N - 1, 2 * j / N - 1
            near, far = 1 - min(u * u, v * v), 1 - max(u * u, v * v)
            z = EAVE + EDGE - 0.02 + (rise * (near + 0.35 * far) if level else -0.1)
            pts.append((W / 2 + u * half, W / 2 + v * half, z))
M = N + 1
quads = []
for i in range(N):
    for j in range(N):
        a = i * M + j
        quads += [(a, a + 1, a + M + 1, a + M), (M * M + a, M * M + a + M, M * M + a + M + 1, M * M + a + 1)]
rim = [i * M for i in range(N)] + [N * M + j for j in range(N)] + [i * M + N for i in range(N, 0, -1)] + [j for j in range(N, 0, -1)]
quads += [(a, b, b + M * M, a + M * M) for a, b in zip(rim, rim[1:] + rim[:1])]
solid(pts, quads, GREEN)

bpy.ops.wm.read_factory_settings(use_empty=True)
colours = {"Green": (0.0, 0.17, 0.05, 1), "Black": (0.012, 0.012, 0.014, 1), "White": (0.75, 0.8, 0.78, 1), "Glass": (0.03, 0.045, 0.05, 1)}
for name in verts:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts[name], [], faces[name])
    for key in (("Glass",) if name.endswith("Glass") else ("Green", "Black", "White")):
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = colours[key]
        mesh.materials.append(m)
    if not name.endswith("Glass"):
        mesh.polygons.foreach_set("material_index", mats)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")
    origin = Vector((W / 2, W / 2, 0 if not name.endswith("Glass") else WIN_Z[0] + 0.02))
    mesh.transform(Matrix.Translation(-origin))
    # The photo's points count from the front of the body, so move the model's front there.
    obj.location = origin - Vector((0, STEP, 0))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
