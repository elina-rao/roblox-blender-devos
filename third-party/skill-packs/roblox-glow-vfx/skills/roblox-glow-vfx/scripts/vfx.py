# Glowing flipbook VFX for Roblox: original light-only textures made from noise, no packs.
#   python vfx.py <slash|impact> <fire|wind|water|lightning> <outdir>
# Writes a 1024 4x4 flipbook, a spark texture, a preview GIF (dark and bright ground) and a Luau module.
import os, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
rng = np.random.default_rng(21)
SS = 2; N = 256 * SS
PAL = {  # brightness 0..1 -> colour: deep tail, vivid element, white-hot core
    "fire": [(0, (120, 0, 10)), (.22, (220, 20, 10)), (.45, (255, 90, 0)), (.68, (255, 185, 20)), (.86, (255, 240, 140)), (1, (255, 255, 235))],
    "wind": [(0, (0, 70, 80)), (.22, (0, 150, 120)), (.45, (20, 220, 150)), (.68, (120, 255, 190)), (.86, (215, 255, 225)), (1, (250, 255, 250))],
    "water": [(0, (30, 0, 120)), (.22, (20, 40, 230)), (.45, (0, 130, 255)), (.68, (40, 210, 255)), (.86, (190, 245, 255)), (1, (250, 255, 255))],

    "lightning": [(0, (40, 0, 110)), (.22, (100, 20, 220)), (.45, (170, 80, 255)), (.68, (220, 170, 255)), (.86, (245, 225, 255)), (1, (255, 255, 255))],
}
def ramp(v, el):
    st = PAL[el]; xs = [s[0] for s in st]
    return np.stack([np.interp(v, xs, [s[1][c] for s in st]) for c in range(3)], -1)
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def tile_noise(h, w, octs):
    out = np.zeros((h, w)); amp = 1
    for fy, fx in octs:
        g = rng.random((fy + 1, fx)); g = np.concatenate([g, g[:, :1]], 1)
        Y, X = np.meshgrid(np.linspace(0, fy, h), np.linspace(0, fx, w, endpoint=False), indexing="ij")
        out += amp * map_coordinates(g, [Y, X], order=3, mode="nearest"); amp *= .55
    out -= out.min(); return out / out.max()
def samp(tex, rr, uu):
    h, w = tex.shape; rr, uu = np.broadcast_arrays(np.asarray(rr, float), np.asarray(uu, float))
    return map_coordinates(tex, [np.clip(rr, 0, 1) * (h - 1), (uu % 1) * (w - 1)], order=1, mode="nearest")

y, x = np.mgrid[0:N, 0:N]; x = (x + .5) / N * 2 - 1; y = 1 - (y + .5) / N * 2
r = np.hypot(x, y); th = np.degrees(np.arctan2(x, y))
SPAN = 200.0; u = (th + SPAN / 2) / SPAN
fibers = tile_noise(512, 2048, [(30, 9), (70, 18), (150, 40)])
cloud = tile_noise(64, 1024, [(6, 10), (14, 30), (30, 70)])

def to_rgba(I, el, c=None):
    """ brightness I -> alpha, c -> position on the colour ramp """
    I = np.clip(I, 0, 1.6)
    if c is None: c = I / 1.25
    col = ramp(np.clip(c, 0, 1), el)
    a = np.clip(I, 0, 1) ** .85
    im = np.dstack([col, a * 255])
    im = im.reshape(256, SS, 256, SS, 4).mean((1, 3))
    return im.clip(0, 255).astype(np.uint8)

strands = tile_noise(512, 2048, [(14, 4), (26, 9), (44, 19)])
brk = tile_noise(64, 2048, [(8, 24), (16, 50)])
_sr = np.random.default_rng(9)
SHARDS = [(_sr.random(), .15 + _sr.random() * .9, .5 + _sr.random() * 1.0, .007 + _sr.random() * .010,   .03 + _sr.random() * .05) for _ in range(26)]

def slash(f, el):
    t = f / 15
    head = .08 + smooth(0, .32, t) * 1.0
    tail = smooth(.18, 1, t) * .8
    R = .72
    lo, hi = max(tail - .05, 0), min(head, 1.0)
    ul = np.clip((u - lo) / max(hi - lo, .03), 0, 1)
    taper = np.sin(np.pi * ul ** .85) ** .9
    thick = (.02 + .34 * taper) * (1 - .35 * smooth(.4, 1, t))
    if el == "wind": thick *= .85
    alive = (u > lo) & (u < hi)
    d = (R - r) / thick
    wav = 0
    if el == "water": wav = .025 * np.sin(u * 2 * np.pi * 6 - t * 8)
    if el == "fire": wav = .03 * (samp(cloud, .5, u * 2 - t * .5) - .5)
    d = (R + wav - r) / thick
    dc = np.clip(d, 0, 50)
    inside = smooth(-.04, 0, d)
    core = np.exp(-dc * 20) * inside

    sv = samp(strands, np.clip(d, 0, 1) * .97, u * .9 - t * .35)
    fib = smooth(.58, .70, sv) * smooth(.30, .55, samp(brk, np.clip(d, 0, 1), u * 1.3 - t * .5))
    dens = np.exp(-dc * (2.2 if el != "wind" else 3.0)) * inside * (1 - smooth(.9, 1.25, d))
    body = dens * (.06 + 1.0 * fib)
    if el == "wind":
        lines = sum(np.exp(-((d - p) / .03) ** 2) * (.4 + .6 * samp(brk, .3 + k * .2, u * 1.1 + k * .17 - t * .3)) for k, p in enumerate((.22, .48, .74)))
        body = body * .7 + lines * .65 * inside
    lead = np.exp(-((u - head + .03) / .06) ** 2) * (1 - smooth(.3, .5, t)) * np.exp(-dc * 4)
    I = (core * (1.0 + 1.6 * ul ** 1.5) + body + lead * 1.1) * taper * alive
    diss = smooth(.35, 1.0, t)
    I *= smooth(diss - .25, diss + .1, samp(cloud, np.clip(d, 0, 1), u * 1.5 + t * .3) * .8 + (1 - np.clip(d, 0, 1)) * .3 + .1)

    sh = np.zeros_like(I)
    for u0, sp, rr0, w, ln in SHARDS:
        us = u0 * (hi - lo) + lo
        if not (lo <= us <= hi): continue
        age = np.clip(t * 1.6 - (us - lo) * .4, 0, 1)
        if age <= 0: continue
        ang = np.radians(us * SPAN - SPAN / 2) - age * .25 * sp
        rad = R - .05 + (rr0 - 1) * .32 + age * .12 * sp
        cx, cy = np.sin(ang) * rad, np.cos(ang) * rad
        tx, ty = np.cos(ang), -np.sin(ang)
        dx, dy = x - cx, y - cy
        al = dx * tx + dy * ty; pe = -dx * ty + dy * tx
        sh += np.exp(-(al / ln) ** 2 - (pe / w) ** 2) * (1 - age) ** .7 * (.7 + .5 * sp)
    I = I + np.clip(sh, 0, 1.2) * 1.2
    I *= 1 - smooth(.85, 1.0, t)
    I = I + gaussian_filter(I, N * .010) * .40
    I *= smooth(1.14, 1.0, u) * smooth(-.14, 0, u) * smooth(.98, .80, np.abs(x)) * smooth(.98, .80, np.abs(y))

    c = .10 + .48 * ul ** 1.3 + .40 * np.exp(-dc * 10) * (.4 + .6 * ul) + .12 * np.clip(I, 0, 1) - .25 * smooth(.4, 1, t)
    return to_rgba(I, el, c)

def spark(el):
    M = 256
    yy, xx = np.mgrid[0:M, 0:M]; X = (xx + .5) / M * 2 - 1; Y = 1 - (yy + .5) / M * 2
    R = np.hypot(X, Y)
    star = np.exp(-np.abs(X) / .025) * np.exp(-np.abs(Y) / .45) + np.exp(-np.abs(Y) / .025) * np.exp(-np.abs(X) / .45)
    dot = np.exp(-(R / .09) ** 2) * 1.4
    halo = np.exp(-(R / .35) ** 2) * .35
    I = np.clip(star + dot + halo, 0, 1.6)
    col = ramp(np.clip(I / 1.25, 0, 1), el); a = np.clip(I, 0, 1) ** .85
    return Image.fromarray(np.dstack([col, a * 255]).clip(0, 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS)


_ir = np.random.default_rng(5)
# (angle, reach, half width, length): a few long main spikes and many thin short ones, unevenly spread
RAYS = [(_ir.random() * 2 * np.pi, .55 + _ir.random() * .35, .022 + _ir.random() * .022, .35 + _ir.random() * .3) for _ in range(9)] + \
       [(_ir.random() * 2 * np.pi, .25 + _ir.random() * .55, .005 + _ir.random() * .010, .08 + _ir.random() * .2) for _ in range(40)]

def impact(f, el):
    """hit burst: jagged star flash, tapered streaks flying out, torn flame tongues. No discs, no rings."""
    t = f / 15
    grow = 1 - (1 - t) ** 3
    a = np.arctan2(x, y)
    star = np.zeros_like(r)
    I = np.zeros_like(r)
    for i, (ang, reach, width, length) in enumerate(RAYS):
        ux, uy = np.sin(ang), np.cos(ang)
        al = x * ux + y * uy
        pe = -x * uy + y * ux
        if i < 9:   # spikes of the central flash
            k = np.clip(al / (reach * (.45 + .55 * grow)), 0, 1)
            star = np.maximum(star, np.exp(-(pe / (width * 2.6 * (1 - k) + 1e-4)) ** 2) * ((al > 0) & (k < 1)) * (1 - .5 * k))
        head = .08 + reach * grow
        ln = length * (1 - .5 * t) + .02
        s = np.clip((head - al) / ln, 0, 1)
        w = width * np.sin(np.pi * np.clip(s, .02, .98)) + 1e-4
        I = I + np.exp(-(pe / w) ** 2) * ((al < head) & (al > head - ln)) * (1 - t) ** .6 * 1.2
    I = I + star * 1.5 * (1 - smooth(.08, .55, t))
    turn = (a / (2 * np.pi) + .5) % 1
    ragged = samp(cloud, .3, turn * 3) - .5
    front = .06 + .42 * grow + .45 * ragged * grow
    tongue = smooth(.56, .74, samp(strands, turn, r * .55 - t * .35))
    I = I + np.exp(-((r - front) / (.10 + .10 * t)) ** 2) * tongue * (1 - t) * 1.5
    I *= smooth(.99, .82, np.abs(x)) * smooth(.99, .82, np.abs(y))
    I = I + gaussian_filter(I, N * .012) * .45
    I *= 1 - smooth(.8, 1.0, t)
    return to_rgba(I, el, .12 + .8 * np.clip(I, 0, 1.2) - .25 * t - .25 * np.clip(r - .2, 0, 1))

def sheet(kind, el):
    im = np.zeros((1024, 1024, 4), np.uint8)
    for f in range(16):
        c = (slash if kind == "slash" else impact)(f, el)
        c[:3, :, 3] = 0; c[-3:, :, 3] = 0; c[:, :3, 3] = 0; c[:, -3:, 3] = 0
        q, p = divmod(f, 4)
        im[q * 256:q * 256 + 256, p * 256:p * 256 + 256] = c
    return im

def preview(im, path):
    frames = []
    for f in range(16):
        q, p = divmod(f, 4)
        c = im[q * 256:q * 256 + 256, p * 256:p * 256 + 256].astype(float)
        rgb, a = c[..., :3], c[..., 3:] / 255
        light = rgb * a
        glow = light + gaussian_filter(light, (5, 5, 0)) * .5 + gaussian_filter(light, (18, 18, 0)) * .35
        dark = np.array((16, 16, 22)) + glow                                   # additive on night
        base = np.array((150, 165, 140)) * (1 - a * .7) + rgb * a * .7         # colour layer on daylight
        day = base + glow * .8
        frames.append(Image.fromarray(np.hstack([dark, day]).clip(0, 255).astype(np.uint8)))
    frames[0].save(path, save_all=True, append_images=frames[1:] + [frames[-1]] * 6, duration=50, loop=0)

LUAU = """-- ModuleScript (client). Upload the two PNGs, then put their ids here.
local SHEET, SPARK = "rbxassetid://0", "rbxassetid://0"
local COLOR = Color3.fromRGB(%s)
local KIND, LIFE = "%s", %s

return function(cf: CFrame, radius: number?)
	radius = radius or 4
	local host = Instance.new("Part")
	host.Anchored, host.CanCollide, host.CanQuery, host.CanTouch = true, false, false, false
	host.Transparency, host.Size, host.CFrame, host.Parent = 1, Vector3.one, cf, workspace
	local at = Instance.new("Attachment", host)
	local function layer(texture, size, glow, bright, alpha, z)
		local p = Instance.new("ParticleEmitter")
		p.Texture, p.LightEmission, p.LightInfluence, p.Brightness = texture, glow, 0, bright
		p.Transparency, p.ZOffset = NumberSequence.new(alpha), z
		p.Size, p.Lifetime = NumberSequence.new(size), NumberRange.new(LIFE)
		p.Speed, p.Rate, p.LockedToPart = NumberRange.new(0.001), 0, true
		if texture == SHEET then
			p.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
			p.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			if KIND == "slash" then p.Orientation = Enum.ParticleOrientation.VelocityPerpendicular end
		end
		p.Parent = at
		return p
	end
	local size = radius * 2 / 0.72
	layer(SHEET, size, 0, 1, 0.3, 0):Emit(1)   -- colour layer, keeps it vivid in daylight
	layer(SHEET, size, 1, 2, 0, 0.1):Emit(1)   -- additive light
	local sparks = layer(SPARK, radius * 0.18, 1, 2.5, 0, 0.2)
	sparks.Color = ColorSequence.new(COLOR)
	sparks.Speed, sparks.SpreadAngle = NumberRange.new(radius * 2, radius * 6), Vector2.new(180, 180)
	sparks.Drag, sparks.LockedToPart = 4, false
	sparks.Lifetime = NumberRange.new(LIFE * 0.6, LIFE * 1.2)
	sparks:Emit(24)
	game:GetService("Debris"):AddItem(host, LIFE * 2)
end
"""

if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("slash", "impact") or sys.argv[2] not in PAL:
        sys.exit("usage: vfx.py <slash|impact> <%s> <outdir>" % "|".join(PAL))
    kind, el, out = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    name = os.path.join(out, kind + "_" + el)
    im = sheet(kind, el)
    Image.fromarray(im).save(name + "_sheet.png")
    spark(el).save(name + "_spark.png")
    preview(im, name + "_preview.gif")
    col = PAL[el][3][1]
    with open(name + ".lua", "w", encoding="utf-8") as fh:
        fh.write(LUAU % ("%d, %d, %d" % col, kind, "0.4" if kind == "slash" else "0.35"))
    print("OK", name)
