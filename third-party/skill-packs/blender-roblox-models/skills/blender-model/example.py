"""A miner's lantern, held in the hand. Studded toy style, warm yellow, readable from 30 studs away."""
from kit import model


@model(size=(1.7, 2.9, 1.7), at="hand", triangles=1500)
def miners_lantern(m):
    m.colors.update(a="F2A81D", b="4A4E5C", c="FFD75E")
    # 1. The big shapes at their true size. The hand holds it at 0, 0, 0, so it hangs below that.
    m.box(0, -2.43, 0, 1.6, 0.64, 1.6, "a", studs="sk")
    m.box(0, -1.6, 0, 0.9, 1.4, 0.9, "c!")
    m.box(0, -0.75, 0, 1.5, 0.4, 1.5, "a")
    m.tube([(-0.55, -0.6, 0), (-0.55, -0.2, 0), (-0.3, 0, 0), (0.3, 0, 0), (0.55, -0.2, 0), (0.55, -0.6, 0)], [0.17] * 6, "b", fin="metal")
    if m.grey:
        return
    # 2. Details and colours.
    m.box(0, -0.46, 0, 1.16, 0.22, 1.16, "a-", studs="t")
    for z in (-0.58, 0.58):
        with m.both():
            m.box(0.58, -1.6, z, 0.2, 1.44, 0.2, "b", fin="metal")
    m.hoop(0, -1.6, 0, 1.52, 0.12, 0.12, "b", n=4, start=0.125, fin="metal")
    m.box(0, -2.43, -0.84, 0.5, 0.38, 0.1, "b")  # the knob sits on the front
    m.disc(0, -2.43, -0.93, 0.26, 0.14, "c", (90, 0, 0), 8, "metal")
