"""Every shape of kit.py once, seen from the front: the catalogue in shapes.png. Run it with make.py after changing kit.py."""
from kit import model


@model(size=(11.8, 6, 1.8), triangles=3000, floats=True)
def shapes(m):
    m.colors.update(a="45A5F5", b="FFC52E", c="FF4F9E")
    # top row: box with studs, wedge, ball, disc, spike, gem
    m.box(-5, 5, 0, 1.6, 1.6, 1.6, "a", studs="tsf")
    m.wedge(-3, 5, 0, 1.6, 1.6, 1.6, "b", (0, 90, 0))
    m.ball(-1, 5, 0, 1.7, "c")
    m.disc(1, 5, 0, 1.2, 1.7, "a", top=1.7)
    m.spike(3, 4.2, 0, 1.5, 1.7, "b")
    m.gem(5, 5, 0, 1.4, 1.8, "c!")
    # middle row: hoop, star, cog, tube, chain
    m.hoop(-5, 2.8, 0, 1.7, 0.4, 0.4, "a", (90, 0, 0), 12)
    m.star(-3, 2.8, 0, 1.8, 0.6, "b", fin="foil")
    m.cog(-1, 2.8, 0, 1.7, 0.5, "c", (90, 0, 0), fin="metal")
    m.tube([(0.3, 2.1, 0), (0.6, 3.2, 0), (1.3, 3.4, 0), (1.7, 2.4, 0)], [0.5, 0.4, 0.3, 0.1], "a", 8)
    m.chain([(2.4, 2.2, 0), (2.8, 3.1, 0), (3.5, 3.1, 0), (3.8, 2.2, 0)], (0.5, 0.3), ("b", "k"))
    m.plate(".cc.cc./ccccccc/cwccccc/.ccccc./..ccc../...c...", 0.25, 0.5, 5, 2.8, 0)
    # bottom row: both, at, light and dark, finishes
    with m.both():
        m.box(5.2, 0.7, 0, 0.8, 1.3, 0.8, "a")
    with m.at(-3, 0.7, 0, 0, 0, 30, 0.8):
        m.box(0, 0, 0, 1.4, 1.4, 1.4, "b")
    for i, key in enumerate(("c++", "c+", "c", "c-", "c--", "c---")):
        m.box(-1.55 + i * 0.36, 0.7, 0, 0.34, 1.3, 1, key, bevel=0)
    for i, fin in enumerate(("smooth", "studs", "metal", "foil", "glass", "slate", "marble")):
        m.box(1.4 + i * 0.44, 0.7, 0, 0.4, 1.3, 1, "a", bevel=0, fin=fin)
