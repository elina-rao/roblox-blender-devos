"""One picture that shows off many icons: they are nested so that the air between them is even, on a soft background with shadows.
python showcase.py icons showcase.png                         all pictures in the folder (name_256.png and sheets are skipped)
python showcase.py icons showcase.png sword gift:-6 gem:5     only these, in this order, left to right and top to bottom, some tilted by degrees
Options: --size 1600x900  --colors "#D9D3FF" "#A596F2" (middle, edge)  --shadow "#28146E"
Order matters: keep icons of one color apart. 12 to 30 icons work best."""
import argparse, math, os, re
import numpy as np, cv2
from PIL import Image, ImageFilter
K = 2           # drawn twice as large

def load(path, tilt, area, tall, wide):
    """All icons get the same visible area, so thin ones don't look small."""
    im = Image.open(path).convert('RGBa').rotate(-tilt, Image.BICUBIC, expand=True).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())
    a = (np.array(im.getchannel('A')) > 128).sum(); k = min((area / a) ** .5, tall / im.height, wide / im.width)
    return im.convert('RGBa').resize((round(im.width * k * K), round(im.height * k * K)), Image.LANCZOS).convert('RGBA')

def arrange(ims, W, H, rows, q=4, turns=160):
    """Start in shifted rows, then let every icon slide away from its neighbours until the air is even."""
    h, w = H // q, W // q; ms = [np.array(i.getchannel('A').resize((max(1, i.width // (K * q)), max(1, i.height // (K * q))))) > 90 for i in ims]
    rim = [np.argwhere(m & ~(cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=0) > 0)) for m in ms]; pos = []; n = len(ims); k = 0
    for r in range(rows):
        c = n // rows + (r < n % rows)
        for i in range(c): m = ms[k]; x = w * (i + .5 + (.5 if r % 2 else 0)) / (c + .5); pos.append([int(np.clip(h * (r + .5) / rows - m.shape[0] / 2, 1, h - m.shape[0] - 1)), int(np.clip(x - m.shape[1] / 2, 1, w - m.shape[1] - 1))]); k += 1
    y, x = np.mgrid[0:h, 0:w]; wall = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)).astype(float)
    def cost(k, p, D):
        e = rim[k] + p; inside = (e[:, 0] >= 0) & (e[:, 1] >= 0) & (e[:, 0] < h) & (e[:, 1] < w); return (1 / (D[e[:, 0], e[:, 1]] + .5) ** 2.6).sum() if inside.all() else 1e6
    air = []
    for t in range(turns):
        for k in range(n):
            u = np.ones((h, w), np.uint8)
            for j, m in enumerate(ms):
                if j != k: a, b = pos[j]; u[a:a + m.shape[0], b:b + m.shape[1]][m] = 0
            D = np.minimum(cv2.distanceTransform(u, cv2.DIST_L2, 5), wall); pos[k] = min(([pos[k][0] + dy, pos[k][1] + dx] for dy in range(-3, 4) for dx in range(-3, 4)), key=lambda p: cost(k, p, D))
            if t == turns - 1: e = rim[k] + pos[k]; air.append(q * D[e[:, 0], e[:, 1]].min())
    print('smallest air around an icon: %d px' % min(air)); return [(p[1] * q * K, p[0] * q * K) for p in pos]

def showcase(files, out, size=(1600, 900), colors=('#D9D3FF', '#A596F2'), shadow='#28146E', tilts=None):
    W, H = size; n = len(files); rows = max(1, math.ceil(math.sqrt(n * H / W) - .25)); cell = (W * H / n) ** .5; tilts = tilts or [0] * n; rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    ims = [load(f, t, .57 * cell ** 2, cell, 1.09 * cell) for f, t in zip(files, tilts)]; at = arrange(ims, W, H, rows); big = (W * K, H * K)
    y, x = np.mgrid[0:H * K, 0:W * K] / K; t = np.clip(np.hypot((x - W / 2) / (W * .625), (y - H * .467) / (H * .71)), 0, 1)[..., None] ** 1.6; noise = np.random.RandomState(1).uniform(-.8, .8, t.shape)      # noise against bands
    C = Image.fromarray((np.array(rgb(colors[0])) * (1 - t) + np.array(rgb(colors[1])) * t + noise).clip(0, 255).astype(np.uint8)).convert('RGBA'); icons = Image.new('RGBA', big); sh = Image.new('L', big)
    for im, p in zip(ims, at): icons.alpha_composite(im, p); sh.paste(255, p, im.getchannel('A'))
    for dy, blur, k in ((12, 11, .32), (4, 3, .24)): s = Image.new('L', big); s.paste(sh, (3 * K, dy * K)); s = s.filter(ImageFilter.GaussianBlur(blur * K)).point(lambda v: int(v * k)); C.paste(Image.new('RGBA', big, rgb(shadow) + (255,)), (0, 0), s)
    C.alpha_composite(icons); C.convert('RGB').resize((W, H), Image.LANCZOS).save(out)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('folder'); a.add_argument('out'); a.add_argument('names', nargs='*'); a.add_argument('--size', default='1600x900'); a.add_argument('--colors', nargs=2, default=['#D9D3FF', '#A596F2']); a.add_argument('--shadow', default='#28146E'); a = a.parse_args()
    names = a.names or sorted(f[:-4] for f in os.listdir(a.folder) if f.endswith('.png') and not re.search(r'(_\d+|sheet)\.png$', f)); parts = [n.partition(':') for n in names]
    showcase([os.path.join(a.folder, p[0] + '.png') for p in parts], a.out, tuple(int(v) for v in a.size.split('x')), a.colors, a.shadow, [float(p[2] or 0) for p in parts])
