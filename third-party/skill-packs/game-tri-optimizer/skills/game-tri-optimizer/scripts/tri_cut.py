"""tri_cut: cut the triangles of any game model, then prove that it still looks the same. One file, Blender 4.2 or newer, nothing to install.

  blender -b --factory-startup -P tri_cut.py -- in=model.glb out=folder [options]

in        .glb .gltf .fbx .obj .blend (never changed)            out       a folder for the results
mode      report  measure only, writes nothing but the report
          safe    remove only what cannot be seen (default)
          auto    safe, then as few triangles as the shape allows (see tol)
          target  safe, then down to a number (tris=5000 for the whole file, or ratio=0.5)
tol       auto: how far the surface may move, in % of each object's size (default 0.3; 0.1 careful, 1 rough)
hidden=1  also remove faces that no outside view can reach. Not for rooms or anything a player can enter
floor=1   also remove faces that lie flat on the ground, looking down
lods=0.5,0.25   also write lighter copies for far away, as <name>_LOD1, <name>_LOD2
tex=1024  shrink larger textures to this
keep=a,b  leave objects alone whose name holds one of these words        only=a,b  touch only these
fmt=glb|fbx|obj  output format (default: as the input, .blend gives glb)
views=6   pictures for the comparison, 0 for none        threads=2   processor threads for them
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


# ---------- reading
def options():
    a = dict(x.split("=", 1) for x in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if "=" in x)
    known = {"in", "out", "mode", "tol", "hidden", "floor", "lods", "tex", "keep", "only", "fmt", "views", "threads", "tris", "ratio"}
    if "in" not in a or "out" not in a:
        raise SystemExit(__doc__)
    if set(a) - known:
        raise SystemExit("unknown option: " + ", ".join(sorted(set(a) - known)))
    if a.get("mode", "safe") not in ("report", "safe", "auto", "target"):
        raise SystemExit("mode is report, safe, auto or target")
    if a.get("mode") == "target" and not ("tris" in a or "ratio" in a):
        raise SystemExit("mode=target needs tris=<number> or ratio=<0..1>")
    return a


def load(path):
    path = os.path.abspath(path)
    ext = os.path.splitext(path)[1].lower()
    if not os.path.exists(path):
        raise SystemExit("not found: " + path)
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
        return ext
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise SystemExit("cannot read " + ext)
    return ext


def meshes():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.polygons) and o.visible_get()]


def tris(me):
    return sum(max(0, p.loop_total - 2) for p in me.polygons)


def gpu_verts(me):
    """what the graphics card counts: a corner is shared only if position, normal and UV are all the same"""
    n = len(me.loops)
    vi = np.empty(n, np.int32)
    me.loops.foreach_get("vertex_index", vi)
    no = np.empty(n * 3, np.float32)
    me.corner_normals.foreach_get("vector", no)
    cols = [vi[:, None], np.round(no.reshape(-1, 3) * 200).astype(np.int32)]
    if me.uv_layers.active:
        uv = np.empty(n * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        cols.append(np.round(uv.reshape(-1, 2) * 8192).astype(np.int32))
    return len(np.unique(np.hstack(cols), axis=0))


def is_clear(m):
    """glass and cut-out materials: you can see through them"""
    if not m or not m.node_tree:
        return False
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            a, t = n.inputs.get("Alpha"), n.inputs.get("Transmission Weight")
            if a and (a.is_linked or a.default_value < 0.99) or t and (t.is_linked or t.default_value > 0.01):
                return True
        if n.type in ("BSDF_TRANSPARENT", "BSDF_GLASS"):
            return True
    return False


def locked(o):
    """why an object can only be measured, or None"""
    if o.data.shape_keys:
        return "has shape keys (face or morph animation), only measured"
    if o.data.library:
        return "is linked from another file"
    return None


def skinned(o):
    return any(m.type == "ARMATURE" for m in o.modifiers) or o.parent_type == "ARMATURE"


def kind(me):
    """blocky: nearly all faces look along the axes. hard: big flat areas. organic: the rest"""
    area = np.empty(len(me.polygons), np.float32)
    me.polygons.foreach_get("area", area)
    no = np.empty(len(area) * 3, np.float32)
    me.polygons.foreach_get("normal", no)
    no = np.abs(no.reshape(-1, 3))
    total = max(1e-12, area.sum())
    if area[no.max(1) > 0.999].sum() / total > 0.9:
        return "blocky"
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=weld_size(me))
    e = [x.calc_face_angle(math.pi) for x in b.edges if len(x.link_faces) == 2]
    b.free()
    flat = sum(1 for x in e if x < 0.001) / max(1, len(e))
    sharp = sum(1 for x in e if x > 0.5) / max(1, len(e))
    return "hard" if flat > 0.35 or sharp > 0.15 else "organic"


def size_of(me):
    if not me.vertices:
        return 1e-6
    c = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3)
    return max(1e-6, float(np.linalg.norm(c.max(0) - c.min(0))))


def weld_size(me):
    return size_of(me) * 2e-6


def stacked(me):
    """faces that lie on another face in the same plane, looking the same way: in a game these flicker"""
    t, s, n = tree_of(me), size_of(me) * 1e-5, 0
    for p in me.polygons:
        n += any(i != p.index and q.dot(p.normal) > 0.999 for _c, q, i, _d in t.find_nearest_range(p.center, s))
    return n


# ---------- the safe pass: nothing you can see changes
def bake_modifiers(o):
    arm = [m for m in o.modifiers if m.type == "ARMATURE"]
    if len(arm) == len(o.modifiers):
        return
    for m in arm:
        m.show_viewport = False
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    for m in list(o.modifiers):
        if m.type == "ARMATURE":
            m.show_viewport = True
        else:
            o.modifiers.remove(m)
    o.data = me


def gradient(f, uv):
    """how the texture lies on a face: change of UV per unit along x, y, z. None if the face has no area"""
    ls = f.loops
    a = ls[0]
    for i in range(1, len(ls) - 1):
        p, q = ls[i].vert.co - a.vert.co, ls[i + 1].vert.co - a.vert.co
        g = p.cross(q)
        d = g.length_squared
        if d > 1e-20 and g.length > 1e-4 * p.length * q.length:
            u, v = ls[i][uv].uv - a[uv].uv, ls[i + 1][uv].uv - a[uv].uv
            gp, gq = q.cross(g) / d, g.cross(p) / d
            return gp * u.x + gq * v.x, gp * u.y + gq * v.y
    return None


def safe(me, remove, bends=False):
    """remove: face numbers to drop first. Returns how many triangles each step saved"""
    log = {}
    count = lambda b: sum(len(f.verts) - 2 for f in b.faces)
    dist = weld_size(me)
    n = len(me.loops)
    normals = np.empty(n * 3, np.float32)
    me.corner_normals.foreach_get("vector", normals)
    for old in [a for a in me.color_attributes if a.domain == "POINT"]:   # colours on points would mix when points are joined
        vi = np.empty(n, np.int32)
        me.loops.foreach_get("vertex_index", vi)
        c = np.empty(len(me.vertices) * 4, np.float32)
        old.data.foreach_get("color", c)
        name, typ = old.name, old.data_type
        me.color_attributes.remove(old)
        new = me.color_attributes.new(name, typ, "CORNER")
        new.data.foreach_set("color", c.reshape(-1, 4)[vi].ravel())
    if me.has_custom_normals:
        att = me.attributes.get("custom_normal")
        if att:
            me.attributes.remove(att)
        else:
            me.normals_split_custom_set([(0, 0, 0)] * n)
    b = bmesh.new()
    b.from_mesh(me)
    N = b.loops.layers.float_vector.new("tc_normal")
    b.faces.ensure_lookup_table()
    i = 0
    for f in b.faces:
        for l in f.loops:
            l[N] = Vector(normals[i:i + 3])
            i += 3
    t0 = count(b)
    if remove:
        bmesh.ops.delete(b, geom=[b.faces[i] for i in remove], context="FACES")
        log["hidden"] = t0 - count(b)
        t0 = count(b)
    # two faces on the same spot: the same way round is a copy, the other way round is the inside between two touching blocks
    bmesh.ops.join_triangles(b, faces=[f for f in b.faces if len(f.verts) == 3], cmp_uvs=True, cmp_vcols=True, cmp_materials=True, angle_face_threshold=0.002, angle_shape_threshold=0.002)   # exporters cut squares in two, each its own way
    b.normal_update()
    seen, gone, pairs = {}, set(), []
    key = lambda f: tuple(sorted(tuple(round(x / (dist * 4 + 1e-12)) for x in v.co) for v in f.verts))
    see_through = {i for i, m in enumerate(me.materials) if is_clear(m)}
    for f in b.faces:
        if f.material_index in see_through:
            continue
        k = key(f)
        g = seen.get(k)
        if g is None:
            seen[k] = f
        elif g.normal.dot(f.normal) > 0.999:
            gone.add(f)
        elif g.normal.dot(f.normal) < -0.999:
            pairs.append((f, g))
            del seen[k]
    if pairs:
        gone |= inner(b, pairs, gone)
    backs = {v for f, g in pairs if f not in gone for v in g.verts if all(h is g or any(h is q for _p, q in pairs) for h in v.link_faces)}   # the back of a thin sheet
    if gone:
        bmesh.ops.delete(b, geom=list(gone), context="FACES")
    log["doubled"] = t0 - count(b)
    t0 = count(b)
    backs = {v for v in backs if v.is_valid}
    for part in ([v for v in b.verts if v not in backs], list(backs)):      # joined with its front it would vanish
        if part:
            bmesh.ops.remove_doubles(b, verts=part, dist=dist)
    bmesh.ops.dissolve_degenerate(b, edges=b.edges[:], dist=dist)
    # walls that no merge may cross: material, shading, texture and painted colour
    uvs, cols = list(b.loops.layers.uv.values()), list(b.loops.layers.color.values()) + list(b.loops.layers.float_color.values())
    seams = b.edges.layers.int.new("tc_seam")
    even = {f: all((Vector(l[c]) - Vector(f.loops[0][c])).length < 0.004 for c in cols for l in f.loops) for f in b.faces} if cols else {}
    grads = [{f: gradient(f, uv) for f in b.faces} for uv in uvs]
    for e in b.edges:
        e[seams] = int(e.seam)
        if len(e.link_faces) != 2:
            e.smooth = e.smooth and len(e.link_faces) < 3
            continue
        f, g = e.link_faces
        at = {l.vert: l for l in f.loops if l.vert in e.verts}
        bt = {l.vert: l for l in g.loops if l.vert in e.verts}
        if any(at[v][N].dot(bt[v][N]) < 0.9986 for v in e.verts):
            e.smooth = False
        wall = f.material_index != g.material_index or cols and (not even[f] or not even[g] or any((Vector(f.loops[0][c]) - Vector(g.loops[0][c])).length > 0.004 for c in cols))
        for uv, gr in zip(uvs, grads):
            if wall:
                break
            p, q = gr[f], gr[g]
            if any((at[v][uv].uv - bt[v][uv].uv).length > 2e-4 for v in e.verts):
                wall = True
            elif p and q and any((x - y).length > 0.02 * max(x.length, y.length) + 1e-7 for x, y in zip(p, q)):
                wall = True
        if wall:
            e.seam = True
    for f in b.faces:
        f.smooth = True
    if not bends:      # flat while standing still is not flat while moving
        bmesh.ops.dissolve_limit(b, angle_limit=math.radians(0.1), use_dissolve_boundaries=False, verts=b.verts[:], edges=b.edges[:], delimit={"SEAM", "MATERIAL"})
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    for e in b.edges:
        e.seam = bool(e[seams])
    log["flat"] = t0 - count(b)
    b.edges.layers.int.remove(seams)
    b.loops.layers.float_vector.remove(N)
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    b.to_mesh(me)
    b.free()
    me.update()
    return log


def inner(b, pairs, gone):
    """of faces lying back to back, those with solid on both sides: the wall between two touching blocks. A thin sheet with a front and a back
    has air on both sides and stays. Inside or not: count the faces a ray goes in and out through"""
    b.verts.index_update()
    skip = {f for p in pairs for f in p} | gone      # a pair cancels itself out
    rest = [f for f in b.faces if f not in skip]
    if not rest:
        return set()
    tree = BVHTree.FromPolygons([v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in rest])
    normal = [f.normal.copy() for f in rest]
    span = max((v.co - b.verts[:][0].co).length for v in b.verts) + 1e-9
    ways = [Vector(w).normalized() for w in ((0.31, 0.52, 0.79), (-0.67, 0.23, 0.41), (0.17, -0.83, -0.36))]

    def solid(p):
        yes = 0
        for w in ways:
            q, n = p, 0
            for _ in range(200):
                at, _no, i, _d = tree.ray_cast(q, w)
                if at is None:
                    break
                n += 1 if normal[i].dot(w) > 0 else -1
                q = at + w * span * 1e-5
            yes += n > 0
        return yes >= 2
    out = set()
    for f, g in pairs:
        c, n = f.calc_center_median(), f.normal * span * 1e-4
        c = c.lerp(f.verts[0].co, 0.13).lerp(f.verts[1].co, 0.07)      # off the middle, so rays do not run along edges
        if solid(c + n) and solid(c - n):
            out.update((f, g))
    return out


# ---------- hidden faces
def unseen(objs):
    """faces no outside view can reach: rays from four places on each face, 48 ways out"""
    V, F, own, ghost = [], [], [], []
    for o in objs:
        base = len(V)
        V += [o.matrix_world @ v.co for v in o.data.vertices]
        clear = {i for i, m in enumerate(o.data.materials) if is_clear(m)}
        for p in o.data.polygons:
            own.append((o, p.index))
            ghost.append(p.material_index in clear)
            F.append([base + i for i in p.vertices])
    solid = [i for i, g in enumerate(ghost) if not g]
    if not solid:
        return {}
    tree = BVHTree.FromPolygons(V, [F[i] for i in solid])
    span = max(max(v[i] for v in V) - min(v[i] for v in V) for i in range(3))
    eps = span * 1e-5
    ways = [Vector((math.cos(k * 2.39996) * math.sqrt(1 - z * z), math.sin(k * 2.39996) * math.sqrt(1 - z * z), z)) for k in range(96) for z in ((k + 0.5) / 48 - 1,)]
    out = {}
    for (o, i), f, g in zip(own, F, ghost):
        pts = [V[k] for k in f]
        c = sum(pts, Vector()) / len(pts)
        n = Vector()
        for a, b_ in zip(pts, pts[1:] + pts[:1]):
            n += a.cross(b_)
        if n.length < 1e-20 or g:
            continue
        n.normalize()
        spots = [c] + [c.lerp(p, 0.8) for p in pts]
        if all(tree.ray_cast(s + n * eps, w)[0] is not None for s in spots for w in ways if w.dot(n) > 0.05):
            out.setdefault(o.name, set()).add(i)
    return out


# ---------- the shape pass: fewer triangles, small measured changes
def reduced(me, ratio, groups=None):
    """a copy of the mesh with ratio of its triangles. groups: an animated object, whose joints are kept dense"""
    o = bpy.data.objects.new("tc_tmp", me.copy())
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = max(0.0, min(1.0, ratio))
    d.use_collapse_triangulate = True
    if groups:
        for g in groups.vertex_groups:
            o.vertex_groups.new(name=g.name)
        k = o.vertex_groups.new(name="tc_joints")
        for v in o.data.vertices:
            top = max((g.weight for g in v.groups if g.group != k.index), default=1)
            k.add([v.index], 1 if top < 0.98 else 0, "REPLACE")
        d.vertex_group, d.invert_vertex_group, d.vertex_group_factor = "tc_joints", True, 10
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if groups:      # the helper weights were the last group: take them out again
        last = len(o.vertex_groups) - 1
        b = bmesh.new()
        b.from_mesh(out)
        W = b.verts.layers.deform.active
        for v in b.verts:
            if W and last in v[W]:
                del v[W][last]
        b.to_mesh(out)
        b.free()
    old = o.data
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(old)
    return out


def reshade(me, ref):
    """after a reduction: hard edges go where the original had them, read from its shading on both sides of each edge"""
    t, near = tree_of(ref), size_of(ref) * 0.01
    cn, pv, pl = ref.corner_normals, [p.vertices[:] for p in ref.polygons], [p.loop_start for p in ref.polygons]

    def look(p, n):
        hits = [h for h in [t.find_nearest(p)] if h[0] is not None and h[1].dot(n) > 0.7] or sorted((h for h in t.find_nearest_range(p, near) if h[1].dot(n) > 0.7), key=lambda h: h[3])
        if not hits:
            return n
        at, _n, i, _d = hits[0]
        w = [1 / ((ref.vertices[v].co - at).length + near * 1e-4) for v in pv[i]]
        return sum((cn[pl[i] + k].vector * x for k, x in enumerate(w)), Vector()).normalized()
    b = bmesh.new()
    b.from_mesh(me)
    b.normal_update()
    for e in b.edges:
        if len(e.link_faces) != 2:
            continue
        e.smooth = True
        a = [look(e.verts[0].co.lerp(e.verts[1].co, k).lerp(f.calc_center_median(), 0.03), f.normal) for k in (0.25, 0.75) for f in e.link_faces]
        if a[0].dot(a[1]) < 0.996 or a[2].dot(a[3]) < 0.996:      # 5 degrees
            e.smooth = False
    for f in b.faces:
        f.smooth = True
    b.to_mesh(me)
    b.free()
    me.update()


def tree_of(me):
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [p.vertices[:] for p in me.polygons])


def spots(me, most=3000):
    """points spread over the surface, more on big faces"""
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", t)
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    P = v.reshape(-1, 3)[t.reshape(-1, 3)]
    a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    if not len(a) or a.sum() <= 0:
        return []
    g = np.random.default_rng(1)
    i = g.choice(len(a), most, p=a / a.sum())
    r = np.sqrt(g.random(most))[:, None]
    s = g.random(most)[:, None]
    Q = P[i, 0] * (1 - r) + P[i, 1] * r * (1 - s) + P[i, 2] * r * s
    corner = v.reshape(-1, 3)[g.permutation(len(me.vertices))[:most]]   # corners and tips count too
    return [Vector(q) for q in np.vstack([Q, corner])]


def gap(a, ta, pa, b):
    """how far the two surfaces are apart, both ways: the 99.5th percentile, in % of the size"""
    if not len(b.polygons):
        return 100.0
    tb = tree_of(b)
    d = [tb.find_nearest(p)[3] or 0 for p in pa] + [ta.find_nearest(p)[3] or 0 for p in spots(b)]
    return float(np.percentile(d, 99.5)) / size_of(a) * 100


def lightest(me, ref, tol):
    """the fewest triangles that stay within tol of the original"""
    t, p = tree_of(ref), spots(ref)
    if not p:
        return me, 1.0
    lo, hi, best, keep = 0.0, 1.0, me, 1.0
    for _ in range(7):
        r = (lo + hi) / 2
        c = reduced(me, r)
        if gap(ref, t, p, c) <= tol:
            hi = r
            if best is not me:
                bpy.data.meshes.remove(best)
            best, keep = c, r
        else:
            lo = r
            bpy.data.meshes.remove(c)
    return best, keep


# ---------- copies of the same thing
def share_copies(objs):
    """identical meshes become one mesh used several times"""
    seen, n = {}, 0
    for o in objs:
        me = o.data
        c = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", c)
        parts = [np.round(c / weld_size(me) / 8).astype(np.int64).tobytes()]
        v = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", v)
        parts.append(v.tobytes())
        for uv in me.uv_layers:
            u = np.empty(len(me.loops) * 2, np.float32)
            uv.data.foreach_get("uv", u)
            parts.append(np.round(u * 4096).astype(np.int32).tobytes())
        for ca in me.color_attributes:
            u = np.empty(len(ca.data) * 4, np.float32)
            ca.data.foreach_get("color", u)
            parts.append(np.round(u * 255).astype(np.int32).tobytes())
        mi = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", mi)
        k = hash((*parts, mi.tobytes(), tuple(m.name if m else "" for m in me.materials), tuple(g.name for g in o.vertex_groups)))
        if o.vertex_groups:
            continue
        if k in seen and seen[k] is not me:
            o.data = seen[k]
            n += 1
        seen.setdefault(k, me)
    return n


# ---------- pictures: the same cameras before and after
def moved():
    """a frame in which the animated objects are bent, or None"""
    best, frame, sc = 1e-4, None, bpy.context.scene
    arms = [o for o in sc.objects if o.type == "ARMATURE"]
    acts = [o.animation_data.action for o in arms if o.animation_data and o.animation_data.action]
    if not acts:
        return None
    a, b = min(x.frame_range[0] for x in acts), max(x.frame_range[1] for x in acts)
    for k in range(9):
        sc.frame_set(round(a + (b - a) * k / 8))
        bend = sum((p.matrix @ p.bone.matrix_local.inverted() - Matrix.Identity(4)).to_3x3().col[i].length for o in arms for p in o.pose.bones for i in range(3))
        if bend > best:
            best, frame = bend, sc.frame_current
    return frame


def shoot(folder, tag, n, threads, box, pose=None):
    sc = bpy.context.scene
    still = sc.frame_current
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 12
    sc.cycles.seed = 1
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.render.threads_mode, sc.render.threads = "FIXED", threads
    sc.render.resolution_x = sc.render.resolution_y = 384
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    lo, hi = box
    mid, r = (lo + hi) / 2, max(1e-6, (hi - lo).length / 2)
    hidden = [o for o in sc.objects if o.type == "LIGHT"]
    for o in hidden:
        o.hide_render = True
    w = bpy.data.worlds.new("tc_world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.5, 0.58, 1)
    was, sc.world = (sc.world, sc.camera), w
    sun = bpy.data.objects.new("tc_sun", bpy.data.lights.new("tc_sun", "SUN"))
    sun.data.energy = 2.5
    sun.rotation_euler = (0.75, 0.2, 0.6)
    cam = bpy.data.objects.new("tc_cam", bpy.data.cameras.new("tc_cam"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", r * 2.04
    cam.data.clip_start, cam.data.clip_end = r * 0.01, r * 10
    for o in (sun, cam):
        sc.collection.objects.link(o)
    sc.camera = cam
    out = []
    for i in range(n):
        a, up = i * math.tau / n + 0.5, (0.35, 0.9, 0.12, -0.35)[i % 4]
        if pose is not None:      # every second picture shows the model moving
            sc.frame_set(pose if i % 2 else still)
        d = Vector((math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)))
        cam.location = mid + d * r * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        f = os.path.join(folder, f"_{tag}_{i}.png")
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(f)
        px = np.empty(len(img.pixels), np.float32)
        img.pixels.foreach_get(px)
        out.append(px.reshape(384, 384, 4)[::-1])
        bpy.data.images.remove(img)
        os.remove(f)
    for o in (sun, cam):
        bpy.data.objects.remove(o)
    for o in hidden:
        o.hide_render = False
    sc.world, sc.camera = was
    sc.frame_set(still)
    return out


def compare(a, b, path):
    """before | after | difference x4, one row a view. Returns shape match and the worst 24 px block"""
    rows, match, worst = [], 1.0, 0.0
    over = lambda p: p[..., :3] * p[..., 3:] + 0.16 * (1 - p[..., 3:])
    for x, y in zip(a, b):
        s, t = x[..., 3] > 0.5, y[..., 3] > 0.5
        match = min(match, (s & t).sum() / max(1, (s | t).sum()))
        d = np.abs(over(x) - over(y)).mean(2)
        blocks = d.reshape(16, 24, 16, 24).mean((1, 3))
        worst = max(worst, float(blocks.max()))
        rows.append(np.hstack([over(x), over(y), np.repeat(np.clip(d * 4, 0, 1)[..., None], 3, 2)]))
    sheet = np.vstack(rows)
    img = bpy.data.images.new("tc_sheet", sheet.shape[1], sheet.shape[0])
    img.pixels.foreach_set(np.dstack([sheet, np.ones(sheet.shape[:2])])[::-1].astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    bpy.data.images.remove(img)
    return float(match), worst * 255


# ---------- writing
def save(folder, stem, fmt, objs):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    objs = [o for o in objs if len(o.data.polygons) or o.children]      # emptied ones stay behind
    keep = set(objs)
    for o in objs:
        p = o.parent
        while p:
            keep.add(p)
            p = p.parent
        keep |= {m.object for m in o.modifiers if m.type == "ARMATURE" and m.object}
    for o in keep:
        o.hide_set(False)
        o.select_set(True)
    f = os.path.join(folder, stem + "." + fmt)
    if fmt == "glb":
        bpy.ops.export_scene.gltf(filepath=f, export_format="GLB", use_selection=True)
    elif fmt == "fbx":
        bpy.ops.export_scene.fbx(filepath=f, use_selection=True, path_mode="COPY", embed_textures=True, add_leaf_bones=False)
    else:
        bpy.ops.wm.obj_export(filepath=f, export_selected_objects=True, path_mode="COPY")
    return f


def bounds(objs):
    P = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return Vector(min(p[i] for p in P) for i in range(3)), Vector(max(p[i] for p in P) for i in range(3))


def main():
    A = options()
    mode, out = A.get("mode", "safe"), os.path.abspath(A["out"])
    ext = load(A["in"])
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(A["in"]))[0]
    fmt = A.get("fmt") or {".glb": "glb", ".gltf": "glb", ".fbx": "fbx", ".obj": "obj"}.get(ext, "glb")
    target = os.path.join(out, stem + "." + fmt)
    if os.path.abspath(A["in"]).lower() == target.lower():
        raise SystemExit("out is the folder of the input: that would overwrite it. Pick another folder")
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    objs = meshes()
    if not objs:
        raise SystemExit("no visible mesh in this file")
    words = lambda k: [w.strip().lower() for w in A.get(k, "").split(",") if w.strip()]
    skip, only = words("keep"), words("only")
    rep = {"file": os.path.basename(A["in"]), "mode": mode, "objects": {}, "notes": []}
    work = []
    for o in objs:
        why = locked(o)
        if any(w in o.name.lower() for w in skip) or only and not any(w in o.name.lower() for w in only):
            why = "left alone as asked"
        if not why and mode != "report":
            if o.data.users > 1 and o.modifiers and not skinned(o):
                o.data = o.data.copy()
            bake_modifiers(o)
            o.data.validate(clean_customdata=False)
        rep["objects"][o.name] = {"kind": "skinned" if skinned(o) else kind(o.data), "before": tris(o.data), "after": tris(o.data), "materials": len({m for m in o.data.materials if m})}
        over = stacked(o.data)
        if over:
            rep["objects"][o.name]["stacked"] = over
            rep["notes"].append(f"{o.name}: {over} faces lie on top of another face in the same plane. They flicker in a game and speckle the comparison. Not fixed by this tool: move or delete them in the source")
        if why:
            rep["objects"][o.name]["left"] = why
        else:
            work.append(o)
    total = lambda: sum(tris(o.data) for o in objs)
    imgs = {n.image for o in objs for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
    rep["before"] = {"tris": total(), "gpu_verts": sum(gpu_verts(o.data) for o in objs), "draw_calls": sum(len({p.material_index for p in o.data.polygons}) for o in objs), "materials": len({m for o in objs for m in o.data.materials if m}), "texture_mb": round(sum(i.size[0] * i.size[1] * 4 * 4 / 3 for i in imgs) / 2**20, 1), "textures": {i.name: list(i.size) for i in imgs}}
    if mode == "report":
        rep["after"] = rep["before"]
    else:
        n, th, box = int(A.get("views", 6)), int(A.get("threads", 2)), bounds(objs)
        now = bpy.context.scene.frame_current
        pose = moved() if any(skinned(o) for o in objs) else None
        bpy.context.scene.frame_set(now)
        if pose is not None:
            grow = (box[1] - box[0]).length * 0.2
            box = (box[0] - Vector((grow,) * 3), box[1] + Vector((grow,) * 3))
        elif any(skinned(o) for o in objs):
            rep["notes"].append("animated model without an animation in the file: the pictures only show it standing still")
        first = shoot(out, "a", n, th, box, pose) if n else []
        gone = {}
        if A.get("hidden") == "1" or A.get("floor") == "1":
            still = [o for o in work if not skinned(o)]
            if A.get("hidden") == "1":
                gone = unseen(objs)
            if A.get("floor") == "1" and still:
                for k, v in floor_only(still).items():
                    gone.setdefault(k, set()).update(v)
            gone = {k: v for k, v in gone.items() if k in {o.name for o in still}}
        done, refs = {}, {}
        for o in work:
            me = o.data
            if me in done and not gone.get(o.name) and not done[me][1]:
                continue
            if me.users > 1 and gone.get(o.name):      # copies that lose different faces cannot share a mesh
                me = o.data = me.copy()
            refs[me] = me.copy()
            done[me] = (safe(me, sorted(gone.get(o.name, ())), skinned(o)), bool(gone.get(o.name)))
            for k, v in done[me][0].items():
                rep.setdefault("saved_by", {}).setdefault(k, 0)
                rep["saved_by"][k] += v * sum(1 for q in objs if q.data is me)
        rep["after_safe"] = total()
        users = lambda me: [q for q in objs if q.data is me]
        shaped = []
        if mode == "auto":
            tol = float(A.get("tol", 0.3))
            for me in list(done):
                if any(skinned(q) for q in users(me)):
                    rep["notes"].append(f"{users(me)[0].name}: animated, so only the safe pass. Use mode=target for less, then look at it moving")
                    continue
                new, r = lightest(me, me.copy(), tol)
                if new is not me:
                    swap(me, new, users(me))
                    refs[new] = refs.pop(me)
                    shaped.append(new)
        if mode == "target":
            want = float(A["tris"]) if "tris" in A else rep["before"]["tris"] * float(A["ratio"])
            fixed = sum(tris(o.data) for o in objs if o not in work)
            have = sum(tris(o.data) for o in work)
            r = (want - fixed) / max(1, have)
            if r <= 0:
                raise SystemExit("the objects that may not be touched already have more triangles than that")
            if r < 1:
                for me in list(done):
                    new = reduced(me, r, next((q for q in users(me) if skinned(q)), None))
                    swap(me, new, users(me))
                    refs[new] = refs.pop(me)
        for me, ref in refs.items():
            us = users(me)
            if us and tris(me) < tris(ref) and (mode == "target" or me in shaped):
                reshade(me, ref)
            if us and mode in ("auto", "target"):
                g = gap(ref, tree_of(ref), spots(ref), me)
                for o in us:
                    rep["objects"][o.name]["moved_percent"] = round(g, 3)
        rep["shared_copies"] = share_copies([o for o in work if not skinned(o)])
        if "tex" in A:
            for i in imgs:
                k = int(A["tex"]) / max(1, *i.size)
                if k < 1:
                    i.scale(max(1, round(i.size[0] * k)), max(1, round(i.size[1] * k)))
                    i.pack()
        for o in objs:
            rep["objects"][o.name]["after"] = tris(o.data)
        rep["after"] = {"tris": total(), "gpu_verts": sum(gpu_verts(o.data) for o in objs), "draw_calls": sum(len({p.material_index for p in o.data.polygons}) for o in objs), "unique_meshes": len({o.data for o in objs}), "texture_mb": round(sum(i.size[0] * i.size[1] * 4 * 4 / 3 for i in imgs) / 2**20, 1)}
        if n:
            shape, worst = compare(first, shoot(out, "b", n, th, box, pose), os.path.join(out, "compare.png"))
            rep["look"] = {"outline_match": round(shape, 4), "worst_spot": round(worst, 1), "verdict": "same" if shape > 0.995 and worst < 6 else "look at compare.png" if shape > 0.97 and worst < 25 else "visible change"}
        rep["written"] = [os.path.basename(save(out, stem, fmt, objs))]
        if A.get("lods"):
            names = {o: o.name for o in objs}
            full = {o: o.data for o in objs}
            for k, r in enumerate(float(x) for x in A["lods"].split(",")):
                made = {}
                for o in work:
                    if full[o] not in made:
                        made[full[o]] = reduced(full[o], r, o if skinned(o) else None)
                        reshade(made[full[o]], full[o])
                    o.data = made[full[o]]
                for o in objs:
                    o.name = f"{names[o]}_LOD{k + 1}"
                rep["written"].append(os.path.basename(save(out, f"{stem}_LOD{k + 1}", fmt, objs)))
                rep.setdefault("lods", {})[f"LOD{k + 1}"] = total()
                for o in objs:
                    o.name = names[o]
            for o in objs:
                o.data = full[o]
    for o, r in rep["objects"].items():
        if "left" in r:
            rep["notes"].append(f"{o}: {r['left']}")
    with open(os.path.join(out, "report.json"), "w", encoding="utf8") as f:
        json.dump(rep, f, indent=1)
    b, a = rep["before"], rep["after"]
    print(f"TRI_CUT {rep['file']} mode={mode}: {b['tris']} -> {a['tris']} triangles ({100 * (a['tris'] / max(1, b['tris']) - 1):+.1f}%), points on the graphics card {b['gpu_verts']} -> {a['gpu_verts']}, draw calls {b['draw_calls']}, textures {b['texture_mb']} -> {a['texture_mb']} MB")
    for k in ("saved_by", "look", "lods", "shared_copies", "written", "notes"):
        if rep.get(k):
            print("TRI_CUT  ", k, rep[k])
    for name, r in sorted(rep["objects"].items(), key=lambda x: -x[1]["before"])[:12]:
        print("TRI_CUT   ", name, r)


def swap(old, new, users):
    new.name = old.name
    for o in users:
        o.data = new


def floor_only(objs):
    """faces flat on the ground that look down"""
    lo, hi = bounds(objs)
    out = {}
    for o in objs:
        m = o.matrix_world
        R = m.to_3x3().inverted_safe().transposed()
        for p in o.data.polygons:
            if (R @ p.normal).normalized().z < -0.999 and max((m @ o.data.vertices[i].co).z for i in p.vertices) < lo.z + (hi - lo).length * 1e-3:
                out.setdefault(o.name, set()).add(p.index)
    return out


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        print("TRI_CUT stopped:", e)
        sys.stdout.flush()
        os._exit(2)
    except Exception:
        import traceback
        traceback.print_exc()
        print("TRI_CUT failed, see above")
        sys.stdout.flush()
        os._exit(1)
