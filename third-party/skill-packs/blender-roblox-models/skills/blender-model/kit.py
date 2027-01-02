"""Shapes, colours and pictures for the models that make.py builds. Everything is written in Roblox studs and axes:
x right, y up, z towards the viewer, so the FRONT of a model faces -z. Angles are degrees, turned like CFrame.Angles.

Colours are keys of m.colors or hex. "+" lightens, "-" darkens, "!" makes it glow: "a", "a--", "FFC52E", "c!".
A finish is a Roblox material, and every finish of a model becomes one MeshPart:
  smooth SmoothPlastic   studs Plastic with a stud texture   glow Neon   metal Metal   foil Foil   glass Glass   slate Slate   marble Marble
"""
import math
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils import Matrix, Vector

FINISHES = ("smooth", "studs", "glow", "metal", "foil", "glass", "slate", "marble")
TILE = 4  # studs along one side of the stud texture
PITCH, STUD, STUD_TOP, STUD_HIGH = 0.5, 0.29, 0.21, 0.055  # modelled studs: distance, width at the foot and top, height
MODELS = []
ONLY_PICTURE, NO_PICTURE = set(), set()  # names that are not exported, or not drawn: the limbs of a character are drawn as one body
TROUBLE = []  # what a build function found wrong itself


def model(size, at="ground", triangles=2000, floats=False, name=None):
    """Marks a function as a model. size: how big it must be in the game, in studs (x, y, z). at: where a player has it: ground, hand,
    back or head; 0, 0, 0 is that spot. floats: some pieces are meant to hang in the air. name: when it must differ from the function's, like Pick_1."""
    def mark(build):
        MODELS.append((name or "".join(word.capitalize() for word in build.__name__.split("_")), build, size, at, triangles, floats))
        return build
    return mark

# ---------- colours and places ----------
def rgb(color):
    if isinstance(color, str):
        return tuple(int(color[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(color)


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def dark(color, t):
    return mix(color, "000000", t)


def light(color, t):
    return mix(color, "FFFFFF", t)


def at(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    turn = Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rz), 4, "Z")
    return Matrix.Translation((x, y, z)) @ turn


def round_the(n, radius, start=0.0):
    """n spots on a circle: x, z and the turn that faces outwards."""
    return [(math.sin(i / n * math.tau + start) * radius, math.cos(i / n * math.tau + start) * radius, math.degrees(i / n * math.tau + start)) for i in range(n)]


# ---------- shapes ----------
class Model:
    """Collects closed convex shapes. m.grey is True while only the grey version is wanted: return before the details."""

    def __init__(self, name, grey=False):
        self.name, self.grey = name, grey
        self.colors = {"k": "1E1B29", "w": "FFFFFF"}
        self.data = {}  # finish -> (points, faces, colours)
        self.shapes, self.blocks = [], []  # every shape for the checks, and as a plain block for the grey test
        self.frames, self.sides = [Matrix()], (1,)
        self.boxes, self.studded = [], []

    def paint(self, key, fin=None):
        name = key.rstrip("+-!")
        color = rgb(self.colors.get(name, name))
        plus, minus = key.count("+"), key.count("-")
        color = light(color, 1 - 0.8 ** plus) if plus else dark(color, 1 - 0.82 ** minus) if minus else color
        if self.grey:  # only light and dark stay
            tone = 0.3 + 0.45 * (0.3 * color[0] + 0.59 * color[1] + 0.11 * color[2])
            return (tone,) * 3, "smooth"
        return color, fin or ("glow" if "!" in key else "smooth")

    # ---------- placing ----------
    @contextmanager
    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
        """Everything inside is placed relative to this spot."""
        self.frames.append(self.frames[-1] @ at(x, y, z, rx, ry, rz) @ Matrix.Scale(s, 4))
        yield self
        self.frames.pop()

    @contextmanager
    def both(self):
        """Everything inside is built twice: as written and mirrored to the other side."""
        before, self.sides = self.sides, (1, -1)
        yield self
        self.sides = before

    @contextmanager
    def aim(self, start, end):
        """Everything inside sits at the middle of a line, with z running along it. Gives the line's length."""
        a, b = Vector(start), Vector(end)
        z = (b - a).normalized()
        x = Vector((0, 1, 0)).cross(z)
        x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0))
        self.frames.append(self.frames[-1] @ Matrix.Translation((a + b) / 2) @ Matrix((x, z.cross(x), z)).transposed().to_4x4())
        yield (b - a).length
        self.frames.pop()

    def emit(self, points, faces, colors, finish, m):
        """One closed convex shape with a colour per face."""
        frame = self.frames[-1] @ m
        for side in self.sides:
            world = [frame @ Vector(p) for p in points]
            if side < 0:
                world = [Vector((-p.x, p.y, p.z)) for p in world]
            middle = sum(world, Vector()) / len(world)
            verts, polys, shades = self.data.setdefault(finish, ([], [], []))
            start = len(verts)
            verts.extend(world)
            self.shapes.append((world, faces, finish, colors))
            if self.grey:
                low, high = (Vector([pick(p[i] for p in points) for i in range(3)]) for pick in (min, max))
                flip = Matrix.Diagonal((side, 1, 1))
                size = Vector([a * b for a, b in zip(high - low, frame.to_scale())])
                self.blocks.append((size, flip @ (frame @ ((low + high) / 2)), flip @ frame.to_3x3().normalized() @ flip))
            for face, color in zip(faces, colors):
                a, b, c = (world[i] for i in face[:3])
                center = sum((world[i] for i in face), Vector()) / len(face)
                if (b - a).cross(c - a).dot(center - middle) < 0:
                    face = face[::-1]
                polys.append([start + i for i in face])
                shades.append(tuple(color))

    # ---------- shapes ----------
    def box(self, x, y, z, w, h, d, key="a", r=(0, 0, 0), studs="", bevel=None, fin=None):
        """A block with its middle at x, y, z. studs: the faces that get small modelled studs (t top, s sides, k back, f front)."""
        color, finish = self.paint(key, fin)
        m = at(x, y, z, *r)
        hx, hy, hz = w / 2, h / 2, d / 2
        c = min(0.06, 0.2 * min(w, h, d)) if bevel is None else bevel
        lit, low, edge = light(color, 0.07), dark(color, 0.2), light(color, 0.2)
        if min(w, h, d) < 0.1 or c == 0:
            points = [(sx * hx, sy * hy, sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            faces = [[2, 3, 7, 6], [0, 1, 5, 4], [0, 1, 3, 2], [4, 5, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
            self.emit(points, faces, [lit, low, color, color, color, color], finish, m)
        else:
            signs = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            points, index = [], {}
            for s in signs:
                for axis in range(3):
                    index[s, axis] = len(points)
                    points.append([s[i] * (half if i == axis else half - c) for i, half in enumerate((hx, hy, hz))])
            faces, colors = [], []
            for axis in range(3):
                u, v = [i for i in range(3) if i != axis]
                for side in (-1, 1):
                    loop = []
                    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        s = [0, 0, 0]
                        s[axis], s[u], s[v] = side, su, sv
                        loop.append(index[tuple(s), axis])
                    faces.append(loop)
                    colors.append((lit if side > 0 else low) if axis == 1 else color)
            for along in range(3):
                u, v = [i for i in range(3) if i != along]
                for su in (-1, 1):
                    for sv in (-1, 1):
                        s0, s1 = [0, 0, 0], [0, 0, 0]
                        s0[u] = s1[u] = su
                        s0[v] = s1[v] = sv
                        s0[along], s1[along] = -1, 1
                        s0, s1 = tuple(s0), tuple(s1)
                        faces.append([index[s0, u], index[s1, u], index[s1, v], index[s0, v]])
                        colors.append(low if along != 1 and s0[1] < 0 else edge)
            for s in signs:
                faces.append([index[s, 0], index[s, 1], index[s, 2]])
                colors.append(edge if s[1] > 0 else color)
            self.emit(points, faces, colors, finish, m)
        frame, own = self.frames[-1] @ m, {}
        for side in self.sides:
            own[side] = len(self.boxes)
            self.boxes.append((side, frame.inverted(), hx, hy, hz))
        if studs and not self.grey:
            self.studded.append((frame, own, (hx, hy, hz), color, finish, studs))

    def wedge(self, x, y, z, w, h, d, key="a", r=(0, 0, 0), fin=None):
        """Like a Roblox wedge: tall at the back (+z), down to nothing at the front."""
        color, finish = self.paint(key, fin)
        a, b, c = w / 2, h / 2, d / 2
        self.emit([(-a, -b, -c), (a, -b, -c), (-a, -b, c), (a, -b, c), (-a, b, c), (a, b, c)], [[0, 1, 3, 2], [2, 3, 5, 4], [0, 1, 5, 4], [0, 2, 4], [1, 3, 5]],
                  [dark(color, 0.2), dark(color, 0.05), light(color, 0.14), dark(color, 0.1), color], finish, at(x, y, z, *r))

    def disc(self, x, y, z, w, h, key="a", r=(0, 0, 0), n=12, fin=None, top=None):
        """An upright prism with n sides: wheels, pots, barrels. top is its width at the top."""
        color, finish = self.paint(key, fin)
        top = w if top is None else top
        points = [(math.cos((i + 0.5) * 2 * math.pi / n) * k / 2, y0, math.sin((i + 0.5) * 2 * math.pi / n) * k / 2) for y0, k in ((-h / 2, w), (h / 2, top)) for i in range(n)]
        faces = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        colors = [dark(color, 0.2), light(color, 0.14)] + [dark(color, 0.1) if i % 2 else color for i in range(n)]
        self.emit(points, faces, colors, finish, at(x, y, z, *r))

    def ball(self, x, y, z, w, key="a", h=None, d=None, r=(0, 0, 0), n=10, fin=None):
        """A faceted ball."""
        color, finish = self.paint(key, fin)
        rings = [(0.71, 0.36), (1, 0), (0.71, -0.36)]
        points = [(0, 0.5, 0), (0, -0.5, 0)] + [(math.cos((i + 0.5) * math.tau / n) * k / 2, v, math.sin((i + 0.5) * math.tau / n) * k / 2) for k, v in rings for i in range(n)]
        points = [(p[0] * w, p[1] * (h or w), p[2] * (d or w)) for p in points]
        faces, colors = [], []
        for i in range(n):
            j = (i + 1) % n
            faces += [[0, 2 + i, 2 + j], [2 + i, 2 + j, 2 + n + j, 2 + n + i], [2 + n + i, 2 + n + j, 2 + 2 * n + j, 2 + 2 * n + i], [1, 2 + 2 * n + i, 2 + 2 * n + j]]
            colors += [light(color, 0.28), light(color, 0.12), dark(color, 0.08), dark(color, 0.22)]
        self.emit(points, faces, colors, finish, Matrix.Translation((x, y, z)) @ at(0, 0, 0, *r))

    def spike(self, x, y, z, w, h, key="c", r=(0, 0, 0), d=None, fin=None):
        """A four-sided point standing on x, y, z."""
        color, finish = self.paint(key, fin)
        a, b = w / 2, (d or w) / 2
        self.emit([(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b), (0, h, 0)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],
                  [color, dark(color, 0.12), dark(color, 0.05), light(color, 0.22), dark(color, 0.2)], finish, at(x, y, z, *r))

    def gem(self, x, y, z, w, h, key="a", r=(0, 0, 0), n=6, waist=0.55, fin=None, flat=1):
        """A cut stone with a point at both ends, its middle at x, y, z."""
        color, finish = self.paint(key, fin)
        points = [(0, -h / 2, 0), (0, h / 2, 0)] + [(math.cos(i * math.tau / n) * w / 2, h * (waist - 0.5), math.sin(i * math.tau / n) * w / 2 * flat) for i in range(n)]
        faces, colors = [], []
        for i in range(n):
            faces += [[0, 2 + i, 2 + (i + 1) % n], [1, 2 + i, 2 + (i + 1) % n]]
            colors += [dark(color, 0.1 + 0.16 * (i % 2)), light(color, 0.3 - 0.22 * (i % 2))]
        self.emit(points, faces, colors, finish, Matrix.Translation((x, y, z)) @ at(0, 0, 0, *r))

    def hoop(self, x, y, z, across, h, d, key="a", r=(0, 0, 0), n=10, part=1.0, start=0.0, fin=None):
        """A flat ring, d wide and h thick. part: how much of the circle; start: where it begins, in turns."""
        color, finish = self.paint(key, fin)
        m = Matrix.Translation((x, y, z)) @ at(0, 0, 0, *r)
        for i in range(n):
            a, b = ((start + part * k / n) * math.tau for k in (i, i + 1))
            points = [(math.sin(t) * k, u, math.cos(t) * k) for t in (a, b) for k in (across / 2 - d, across / 2) for u in (-h / 2, h / 2)]
            faces, tones = [[2, 3, 7, 6], [0, 1, 5, 4], [1, 3, 7, 5], [0, 2, 6, 4]], [color, dark(color, 0.15), light(color, 0.2), dark(color, 0.22)]
            if part < 1:
                faces, tones = faces + [[0, 1, 3, 2], [4, 5, 7, 6]], tones + [color, color]
            self.emit(points, faces, tones, finish, m)

    def tube(self, points, widths, key="a", n=6, fin=None):
        """A round bent bar, rope, strap, horn or root along a line of points; widths has one width per point."""
        for i in range(len(points) - 1):
            with self.aim(points[i], points[i + 1]) as long:
                self.disc(0, 0, 0, widths[i], long * 1.04, key, (90, 0, 0), n, fin, widths[i + 1])

    def chain(self, points, sizes, keys="a", studs="", over=0.12, fin=None, bevel=None):
        """Blocks along a line of points: straps, tails, rails. sizes: (first, last), or one per block, a number or (w, h)."""
        n = len(points) - 1
        sizes = [size if isinstance(size, tuple) else (size, size) for size in sizes]
        for i in range(n):
            w, h = sizes[i] if len(sizes) == n else (a + (b - a) * i / max(1, n - 1) for a, b in zip(sizes[0], sizes[-1]))
            with self.aim(points[i], points[i + 1]) as long:
                self.box(0, 0, 0, w, h, long + over, keys[i % len(keys)] if isinstance(keys, (list, tuple)) else keys, studs=studs, fin=fin, bevel=bevel)

    def puff(self, x, y, z, outline, thick, key="a", r=(0, 0, 0), middle=(0, 0), size=1.0, fin=None):
        """A flat outline facing the front, blown up towards its middle like a cut stone: hearts and stars."""
        color, finish = self.paint(key, fin)
        m, n = Matrix.Translation((x, y, z)) @ at(0, 0, 0, *r), len(outline)
        front, back = (middle[0] * size, middle[1] * size, -thick / 2), (middle[0] * size, middle[1] * size, thick / 2)
        for i in range(n):  # one thin tetrahedron per edge
            (ax, ay), (bx, by) = outline[i], outline[(i + 1) % n]
            long = math.hypot(bx - ax, by - ay)
            tone = ((ax - bx) * -0.24 + (by - ay) * -0.13) / long + 0.06 * (-1) ** i  # lit from above and from the left
            self.emit([(ax * size, ay * size, 0), (bx * size, by * size, 0), front, back], [[0, 1, 2], [0, 1, 3]], [light(color, tone) if tone > 0 else dark(color, -tone), dark(color, 0.12)], finish, m)

    def star(self, x, y, z, across, thick, key="a", r=(0, 0, 0), n=5, inner=0.45, fin=None):
        """A star facing the front."""
        self.puff(x, y, z, [(math.sin(i * math.pi / n) * (inner if i % 2 else 1), math.cos(i * math.pi / n) * (inner if i % 2 else 1)) for i in range(2 * n)], thick, key, r, (0, 0), across / 2, fin)

    def cog(self, x, y, z, across, thick, key="a", r=(0, 0, 0), teeth=8, hub="k", fin=None):
        """A gear lying flat."""
        with self.at(x, y, z, *r):
            self.disc(0, 0, 0, across * 0.8, thick, key, fin=fin)
            for i, (px, pz, turn) in enumerate(round_the(teeth, across * 0.44)):
                self.box(px, 0, pz, across * 0.17, thick, across * 0.2, key, (0, turn, 0), bevel=0, fin=fin)
            self.disc(0, 0, 0, across * 0.32, thick * 1.2, hub)

    def plate(self, art, size, thick, x=0, y=0, z=0, r=(0, 0, 0), root="c", keys=None, deep=None, fin=None):
        """Pixel art as a plate, written as it looks from the front: rows from top to bottom split by "/" or spaces, "." is empty. root says which spot of the picture sits at
        x, y, z: c the middle, b the bottom middle, l the bottom left corner. keys renames letters, deep gives some letters another thickness."""
        rows = art.replace("/", " ").split()
        high, wide = len(rows), max(len(row) for row in rows)
        left = 0 if root == "l" else -wide / 2
        low = -high / 2 if root == "c" else 0
        grid = {(col, high - 1 - i): letter for i, row in enumerate(rows) for col, letter in enumerate(row) if letter != "."}
        for (col, row) in sorted(grid, key=lambda cell: (cell[1], cell[0])):
            letter = grid.get((col, row))
            if letter is None:
                continue
            w = h = 1
            while grid.get((col + w, row)) == letter:
                w += 1
            while all(grid.get((col + i, row + h)) == letter for i in range(w)):
                h += 1
            for i in range(w):
                for j in range(h):
                    del grid[col + i, row + j]
            color, finish = self.paint((keys or {}).get(letter, letter), fin)
            t = (deep or {}).get(letter, thick) / 2
            x0, x1, y0, y1 = (-(left + col + w) * size, -(left + col) * size, (low + row) * size, (low + row + h) * size)  # reads right from the front
            points = [(px, py, pz) for px in (x0, x1) for py in (y0, y1) for pz in (-t, t)]
            faces = [[2, 3, 7, 6], [0, 1, 5, 4], [0, 1, 3, 2], [4, 5, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
            shade = dark(color, 0.1)
            self.emit(points, faces, [light(color, 0.16), dark(color, 0.22), shade, shade, color, color], finish, at(x, y, z, *r))

    # ---------- finishing ----------
    def covered(self, p, own):
        """Is this spot inside, or right up against, another brick?"""
        for i, (side, inverse, hx, hy, hz) in enumerate(self.boxes):
            q = inverse @ (p if side > 0 else Vector((-p.x, p.y, p.z)))
            if i != own and abs(q.x) < hx + 0.09 and abs(q.y) < hy + 0.09 and abs(q.z) < hz + 0.09:
                return True
        return False

    def finish(self):
        """Places the modelled studs, except where another block covers the spot. make.py calls it after the last shape."""
        spots = []
        for frame, own, half, color, finish, faces in self.studded:
            for letter, axis, sign in (("t", 1, 1), ("s", 0, 1), ("s", 0, -1), ("k", 2, 1), ("f", 2, -1)):
                if letter not in faces:
                    continue
                u, v = [i for i in range(3) if i != axis]
                across, up = int((2 * half[u] - 0.12) / PITCH), int((2 * half[v] - 0.12) / PITCH)
                for i in range(across):
                    for j in range(up):
                        spot, out = [0, 0, 0], [0, 0, 0]
                        spot[axis], out[axis] = sign * half[axis], sign
                        spot[u], spot[v] = (i - (across - 1) / 2) * PITCH, (j - (up - 1) / 2) * PITCH
                        along = [0, 0, 0]
                        along[u] = 1
                        for side, box in own.items():
                            flip = Matrix.Scale(side, 4, (1, 0, 0))
                            world = flip @ frame @ Vector(spot)
                            normal = (flip.to_3x3() @ frame.to_3x3() @ Vector(out)).normalized()
                            if normal.y < -0.5 or self.covered(world + normal * 0.05, box):
                                continue
                            direction = (flip.to_3x3() @ frame.to_3x3() @ Vector(along)).normalized()
                            spots.append([world, normal, direction, color, finish])
        self.frames, self.sides = [Matrix()], (1,)
        tall = STUD_HIGH
        for world, normal, u, color, finish in spots:
            v = normal.cross(u)
            points = [world + (u * i + v * j) * STUD / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            points += [world + (u * i + v * j) * STUD_TOP / 2 + normal * tall for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            verts, polys, shades = self.data.setdefault(finish, ([], [], []))
            start = len(verts)
            verts.extend(points)
            middle = world + normal * tall / 2
            for face in ([4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
                a, b, c = (points[i] for i in face[:3])
                n = (b - a).cross(c - a)
                center = sum((points[i] for i in face), Vector()) / 4
                if n.dot(center - middle) < 0:
                    face = face[::-1]
                    n = -n
                n.normalize()
                shades.append(tuple(light(color, 0.13) if min(face) >= 4 else light(color, 0.1) if n.y > 0.4 else dark(color, 0.17)))
                polys.append([start + i for i in face])

    def triangles(self):
        return sum(len(p) - 2 for _, polys, _ in self.data.values() for p in polys)

    def to_objects(self, collection):
        made = []
        for finish in FINISHES:
            if finish not in self.data:
                continue
            verts, polys, colors = self.data[finish]
            name = f"{self.name}__{finish}"
            # Put each object's origin in the middle of its box, as Roblox does.
            points = np.array([(v.x, -v.z, v.y) for v in verts])
            origin = (points.min(0) + points.max(0)) / 2
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata((points - origin).tolist(), [], polys)
            attribute = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
            attribute.data.foreach_set("color", [c for poly, color in zip(polys, colors) for _ in poly for c in (*color, 1.0)])
            mesh.color_attributes.active_color = attribute
            mesh.materials.append(material(finish))
            obj = bpy.data.objects.new(name, mesh)
            obj.location = origin
            collection.objects.link(obj)
            made.append(obj)
        return made


# ---------- materials, light and pictures ----------
def stud_height(size=512):
    """Height of a stud tile, 0 to 1: rounded squares, one per stud."""
    cell = size // TILE
    axis = (np.arange(cell) + 0.5) / cell - 0.5
    x, y = np.meshgrid(np.abs(axis), np.abs(axis))
    half, corner, slope = 0.29, 0.09, 0.055
    dx, dy = np.maximum(x - half + corner, 0), np.maximum(y - half + corner, 0)
    distance = np.hypot(dx, dy) - corner + np.minimum(np.maximum(x - half + corner, y - half + corner), 0)
    t = np.clip(0.5 - distance / slope, 0, 1)
    return np.tile(t * t * (3 - 2 * t), (TILE, TILE)), np.tile(distance, (TILE, TILE))


def stud_image():
    """The stud texture as Roblox will light it, for the pictures only."""
    size = 512
    height, distance = stud_height(size)
    shade = 0.9 + 0.1 * height - 0.16 * np.exp(-(np.clip(distance, 0, 1) / 0.05)) * (1 - height)  # bright tops, a soft dark line round each stud
    slope_x = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * size / TILE / 2 * 0.13
    slope_y = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * size / TILE / 2 * 0.13
    normal = np.dstack([-slope_x, -slope_y, np.ones_like(height)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    sun = np.array([-0.45, 0.5, 0.74])  # Roblox lights the normal map itself; the preview needs that light painted in
    lit = np.clip(shade * (0.55 + 0.45 * (normal @ sun) / sun[2]), 0, 1)
    image = bpy.data.images.new("Studs", size, size, alpha=False)
    image.pixels.foreach_set(np.dstack([lit, lit, lit, np.ones((size, size))]).astype(np.float32).ravel())
    image.pack()
    return image


def material(finish):
    name = "Finish_" + finish.capitalize()
    found = bpy.data.materials.get(name)
    if found:
        return found
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = 0.55
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name, color.name = "Col", "Col"
    links.new(color.outputs["Color"], shader.inputs["Base Color"])
    return mat


def preview_materials():
    """Makes Blender show what Roblox will: sRGB colours, studs and glow. Call it after exporting, never before."""
    studs = stud_image()
    for finish in FINISHES:
        mat = material(finish)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        gamma = nodes.new("ShaderNodeGamma")
        gamma.inputs["Gamma"].default_value = 2.2
        links.new(nodes["Col"].outputs["Color"], gamma.inputs["Color"])
        links.new(gamma.outputs["Color"], shader.inputs["Base Color"])
        if finish in ("metal", "foil", "glass"):
            shader.inputs["Metallic"].default_value, shader.inputs["Roughness"].default_value = (0, 0.12) if finish == "glass" else (0.55, 0.35)
        if finish == "glow":
            links.new(gamma.outputs["Color"], shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = 1.6
        elif finish == "studs":
            place, scale = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
            scale.inputs["Scale"].default_value = (1 / TILE,) * 3
            links.new(place.outputs["Object"], scale.inputs["Vector"])
            texture = nodes.new("ShaderNodeTexImage")
            texture.image, texture.projection, texture.projection_blend = studs, "BOX", 0.08  # without a little blend, diagonal faces turn white
            links.new(scale.outputs["Vector"], texture.inputs["Vector"])
            multiply = nodes.new("ShaderNodeMix")
            multiply.data_type, multiply.blend_type = "RGBA", "MULTIPLY"
            multiply.inputs["Factor"].default_value = 1
            colors = [s for s in multiply.inputs if s.type == "RGBA"]
            links.new(gamma.outputs["Color"], colors[0])
            links.new(texture.outputs["Color"], colors[1])
            links.new(next(s for s in multiply.outputs if s.type == "RGBA"), shader.inputs["Base Color"])


def studio():
    """Light and background for the contact sheets."""
    scene = bpy.context.scene
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.6, 0.05
    sun.rotation_euler = (math.radians(42), math.radians(-14), math.radians(200))
    scene.collection.objects.link(sun)
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    background = next(n for n in nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value, background.inputs["Strength"].default_value = (0.62, 0.74, 0.86, 1), 0.95
    seen, mix, path = nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeLightPath")  # the camera sees a darker backdrop than the light: white in shade would vanish
    seen.inputs["Color"].default_value = (0.2, 0.33, 0.46, 1)
    links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    links.new(background.outputs[0], mix.inputs[1])
    links.new(seen.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], next(n for n in nodes if n.type == "OUTPUT_WORLD").inputs["Surface"])
    scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 8
    glow = bpy.data.materials.get("Finish_Glow")
    if glow:  # close up, full strength would turn every glowing colour white
        next(n for n in glow.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 0.3
