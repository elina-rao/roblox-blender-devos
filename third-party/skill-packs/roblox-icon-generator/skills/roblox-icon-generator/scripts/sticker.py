"""Draw picture-like game icons in sticker style, by script: thick dark outline, few flat tones, light from the upper left.
Needs: python -m pip install numpy opencv-python pillow
You draw on a square of 512 x 512 (x to the right, y down, middle 256,256). A shape is a mask; Sticker.add lays it on top of what is there.
Shapes may stick out up to 64 on every side, their outline not counted: done() fits the picture into the frame. See examples.py."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

# ---- settings: change these per game, before drawing
INK = '#0F1020'      # outline color: very dark, slightly tinted, not pure black
OUTLINE = 20         # thick line around the whole picture, at 512
LINE = 8             # line between two shapes
SHADE = (9, 12)      # how far the shade reaches in from the lower right
TONES = {            # material: base, shade, light. Shade turns toward a deeper color, not just darker
    'steel': ('#A9B4C8', '#6F7C95', '#D5DCE8'), 'gold': ('#FFC62E', '#E28F0A', '#FFE480'), 'red': ('#F0463F', '#B31A28', '#FF7F72'),
    'teal': ('#2FB9AE', '#12827D', '#7CE8DA'), 'violet': ('#7A4BE8', '#5128B4', '#A98BFF'), 'wood': ('#F0B670', '#C67F38', '#FFD79C'),
    'coal': ('#4A4F62', '#2B2E3E', '#7A8198'),       # only for small parts: big parts in coal vanish on a dark HUD
    'rubber': ('#69708A', '#444A60', '#98A0B8'),     # "black" for big parts
    'cream': ('#FFF6E6', '#D9C9AE', '#FFFFFF'), 'glass': ('#3E9FC4', '#1F6F93', '#9BE2F5'),
    'blue': ('#2F7DF6', '#1A4CC2', '#86BCFF'), 'green': ('#48C44A', '#1F8A3E', '#A2F07E'), 'pink': ('#FF74B8', '#D83E92', '#FFB9DC'), 'orange': ('#FF8B2B', '#D2540F', '#FFC07A'),
    'mint': ('#7DE6C6', '#37AC96', '#CFFDEB'), 'white': ('#F3F6FF', '#B7C3E2', '#FFFFFF'), 'ice': ('#BFD6F2', '#7F9CCB', '#EDF6FF'), 'night': ('#4D5880', '#2F3657', '#8593C4'),
    'brown': ('#87482B', '#582A1A', '#B27049'), 'oak': ('#B9703A', '#834620', '#DE9A5C'), 'bread': ('#F0A54D', '#C46E24', '#FFD18A'), 'clay': ('#E2703F', '#AB4322', '#FFA272'),
    'coin': ('#F4A71B', '#C46C08', '#FFCB4E')}      # coin: a deeper gold for the sides and the back of golden things
GEM = ('#C92A05', '#F04E00', '#FF7300', '#FF961C', '#FFBE4A')   # crystal, dark to light

# ---- canvas: 512 plus a margin, drawn three times as large. ROOM: how far shapes may stick out; the rest is there to measure what sticks out too far
S, M0, ROOM = 3, 128, 64
W = (512 + 2 * M0) * S
_y, _x = (np.mgrid[0:W, 0:W] / S - M0).astype(np.float32)
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def _px(P, k=1): return np.int32(np.round((np.array(P, float) + M0) * S * k))
def _far(m): return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE) / S      # distance to the shape
def moved(m, dx, dy): return cv2.warpAffine(m.astype(np.uint8), np.float32([[1, 0, dx * S], [0, 1, dy * S]]), (W, W)) > 0

# ---- points
def soft(P, closed=False, n=14):
    """A round line through the points. closed=True for a blob."""
    P = [np.array(p, float) for p in P]; Q = [P[-1], *P, P[0], P[1]] if closed else [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o if closed else o + [P[-1]]
def place(P, at=(256, 256), turn=0, size=1):
    """Draw a part straight around 0,0, then turn it (degrees, clockwise) and put it in its place."""
    a = math.radians(turn); return [(at[0] + size * (x * math.cos(a) - y * math.sin(a)), at[1] + size * (x * math.sin(a) + y * math.cos(a))) for x, y in P]
def box(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def arc(x, y, rx, ry, a0, a1, n=40): return [(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]

# ---- shapes (masks): join with a | b, cut with a & ~b
def poly(P, r=0):
    """Filled outline. r rounds its corners: nearly everything wants 4 to 16."""
    m = np.zeros((W, W), np.uint8); cv2.fillPoly(m, [_px(P, 16)], 1, cv2.LINE_8, 4); return rounded(m > 0, r) if r else m > 0
def tube(P, w):
    """A line of even width with round ends: hoses, wires, handles, rings."""
    m = np.zeros((W, W), np.uint8); q = _px(P); cv2.polylines(m, [q], False, 1, max(1, int(w * S)))
    for p in (q[0], q[-1]): cv2.circle(m, tuple(int(v) for v in p), int(w * S / 2), 1, -1)
    return m > 0
def disc(x, y, rx, ry=None): return ((_x - x) / rx) ** 2 + ((_y - y) / (ry or rx)) ** 2 < 1
def star(x, y, r, points=4, inner=.36): return poly([(x + q * math.sin(k * math.pi / points), y - q * math.cos(k * math.pi / points)) for k in range(2 * points) for q in [r if k % 2 == 0 else r * inner]], 4)
def ring(x, y, rx, ry=None, hole=.7):
    """hole: its size as a share of the whole."""
    ry = ry or rx; return disc(x, y, rx, ry) & ~disc(x, y, rx * hole, ry * hole)
HEART = [(math.sin(t) ** 3, (-13 * math.cos(t) + 5 * math.cos(2 * t) + 2 * math.cos(3 * t) + math.cos(4 * t) - 17) / 16) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]     # its tip at 0,0, 2 wide: for petals and leaves with place()
def heart(x, y, r, turn=0): return poly(place([(a, b + .9) for a, b in HEART], (x, y), turn, r), r * .05)      # middle, half its width
def edge(m, dx, dy):
    """The strip of a shape on the side dx, dy points to: edge(m, 10, 12) is where its shade goes."""
    return m & ~moved(m, -dx, -dy)
def rounded(m, r): m = ~(_far(~(_far(m) <= r)) <= r); return _far(~(_far(~m) <= r)) <= r

class Sticker:
    """Layers from back to front."""
    def __init__(s): s.c = np.zeros((W, W, 3), np.float32); s.c[:] = rgb(INK); s.m = np.zeros((W, W), bool)
    def add(s, m, tones, by=None, line=None, inside=None):
        """One shape: line around it, base color, shade at the lower right, light at the upper left. Returns its mask.
        tones: a name from TONES or (base, shade, light). by: smaller for small parts. line=0: a print, no line. inside: stays within this mask."""
        base, dark, light = TONES[tones] if isinstance(tones, str) else tones; bx, by_ = by or SHADE; line = LINE if line is None else line
        if inside is not None: m = m & inside
        if line: near = _far(m) <= line; s.c[near if inside is None else near & inside] = rgb(INK)
        s.c[m] = rgb(base); s.c[edge(m, -bx * .7, -by_ * .7)] = rgb(light); s.c[edge(m, bx, by_)] = rgb(dark); s.m |= m; return m
    def flat(s, m, color, inside=None, shade=None, by=None):
        """A print, stripe, dot or fold: one color, no line, only on top of something. inside: the shape it lies on. shade: a second color at its lower right."""
        m = m if inside is None else m & inside; s.c[m] = rgb(color)
        if shade: s.c[edge(m, *(by or SHADE))] = rgb(shade)
        return m
    def shine(s, *P, w=11): s.c[tube(P if len(P) > 1 else [P[0], P[0]], w)] = 255       # white dash; with one point a dot
    def gem(s, at, turn, h, w, colors=None):
        """A crystal standing on `at`, height h, width w."""
        c = colors or GEM; T = lambda P: place(P, at, turn); a, b, sh = w / 2, w * .1, h * .62
        L, R, l, r, tip = (-a, -sh), (a, -sh), (-w * .2, -sh * .88), (w * .24, -sh * .9), (b * .4, -h)
        whole = poly(T([(-a * .8, 0), L, tip, R, (a * .8, 0)])); s.c[_far(whole) <= LINE] = rgb(INK); s.m |= whole
        for P, k in (([(-a * .8, 0), L, l, (-w * .16, 0)], 2), ([(-w * .16, 0), l, r, (w * .2, 0)], 3), ([(w * .2, 0), r, R, (a * .8, 0)], 0), ([L, tip, l], 4), ([l, tip, r], 3), ([r, tip, R], 1)): s.c[poly(T(P)) & whole] = rgb(c[k])
        for P in ((L, l, r, R), ((-w * .16, 0), l, tip), ((w * .2, 0), r, tip)): s.c[tube(T(P), max(2, w * .035)) & whole] = rgb(c[4])
        mid = lambda k: (l[0] * k + tip[0] * (1 - k) - w * .07 * k, l[1] * k + tip[1] * (1 - k)); s.shine(*T([mid(.5), mid(.74)]), w=max(5, w * .1)); return whole
    def done(s, size=512, pad=4):
        """Outer line, smooth edges, fitted into the frame. Stops if a shape was cut off by the canvas."""
        ys, xs = np.where(s.m); over = {'left': M0 - xs.min() / S, 'top': M0 - ys.min() / S, 'right': xs.max() / S - M0 - 512, 'bottom': ys.max() / S - M0 - 512}
        bad = ['%s: %s%d px too far' % (k, 'at least ' if v > M0 - 2 else '', math.ceil(v - ROOM)) for k, v in over.items() if v > ROOM + .5]
        if bad: raise ValueError('A shape sticks out of the canvas (%d px beyond 512 are allowed). %s. Move it in or make the drawing smaller.' % (ROOM, ', '.join(bad)))
        full = _far(s.m) <= OUTLINE
        a = full.astype(np.float32); c = s.c * a[..., None]; n = W // S; c, a = (cv2.resize(v, (n, n), interpolation=cv2.INTER_AREA) for v in (c, a))
        im = _image(c / np.maximum(a[..., None], 1e-6), a); im = im.crop(im.getchannel('A').getbbox()); k = (size - 2 * pad) / max(im.size)
        im = small(im, round(im.width * k)); o = Image.new('RGBA', (size, size), rgb(INK) + (0,)); o.paste(im, ((size - im.width) // 2, (size - im.height) // 2)); return o

def _image(c, a): c = np.where(a[..., None] > .03, c, np.array(rgb(INK), np.float32)); return Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).round().astype(np.uint8), 'RGBA')     # empty pixels keep the ink color: no light fringe
def small(im, n):
    """Clean smaller copy, n wide."""
    r = im.convert('RGBa').resize((n, max(1, round(n * im.height / im.width))), Image.LANCZOS).convert('RGBA'); a = np.array(r).astype(np.float32); return _image(a[..., :3], a[..., 3] / 255)
def save(im, folder, name, sizes=(512, 256)):
    """name.png in the first size, name_256.png and so on in the others."""
    os.makedirs(folder, exist_ok=True)
    for i, n in enumerate(sizes): small(im, n).save(os.path.join(folder, name + ('.png' if i == 0 else '_%d.png' % n)), optimize=True)
def _draw(job): f, folder, sizes = job; im = f(); save(im, folder, f.__name__, sizes) if folder else None; return im
def draw_all(functions, folder=None, sizes=(512, 256), workers=None):
    """Many icons at the same time, one function per icon: draw_all([sword, bomb], 'icons') gives {name: picture} and saves them.
    Call it under if __name__ == '__main__': or it starts itself over and over."""
    from multiprocessing import Pool
    with Pool(workers or min(6, len(functions), os.cpu_count() or 1)) as pool: return dict(zip([f.__name__ for f in functions], pool.map(_draw, [(f, folder, sizes) for f in functions], chunksize=1)))
def sheet(icons, path, beside=(), font=None):
    """The page to judge and to show: large, on a dark HUD row (the first five), and really 40 px on dark and on light, beside icons the game already has.
    icons: {name: picture}, beside: pictures or files."""
    old = [i if isinstance(i, Image.Image) else Image.open(i).convert('RGBA') for i in beside]; new = list(icons.values()); cols = 6 if len(new) > 12 else 3 if len(new) in (3, 5, 6, 9) else min(4, len(new)); cell = 1080 // cols
    F = lambda n: ImageFont.truetype(font, n) if font else ImageFont.load_default(n); rows = -(-len(new) // cols); y = rows * cell + 10; per = 5; bars = 1; allin = new + old; C = Image.new('RGB', (1080, y + bars * 115 + 2 * (90 * -(-len(allin) // 12)) + 30), '#6B8478'); d = ImageDraw.Draw(C)
    def put(im, x, yy, n): b = small(im, n); C.paste(b, (int(x - b.width / 2), int(yy - b.height / 2)), b)
    for i, im in enumerate(new): r = i // cols; k = min(cols, len(new) - r * cols); put(im, 540 + (i % cols - (k - 1) / 2) * cell, r * cell + cell / 2 + 5, int(cell * .9))
    for i, im in enumerate(new[:per]):
        x, yy = 20 + i * 210, y; d.rounded_rectangle((x, yy, x + 198, yy + 100), 24, fill=INK); d.rounded_rectangle((x + 5, yy + 5, x + 193, yy + 95), 20, fill='#1A2320'); put(im, x + 52, yy + 50, 76); d.text((x + 142, yy + 50), '3 / 8', font=F(32), fill='white', anchor='mm')
    y += bars * 115 + 10
    for bg in ('#131C19', '#E9E4D8'):
        h = 90 * -(-len(allin) // 12); d.rectangle((0, y, 1080, y + h), fill=bg)
        for i, im in enumerate(allin): put(im, 45 + (i % 12) * 90, y + 45 + (i // 12) * 90, 40)
        y += h
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); C.save(path, **({'quality': 93} if path.lower().endswith(('jpg', 'jpeg')) else {})); return C
