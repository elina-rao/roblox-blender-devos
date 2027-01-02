"""Old Pickett: a skinny old shopkeeper, bent forward under three pickaxes that stand up behind his bald head.
He is 8.2 studs to the top of his head (a player is 5.4) and 10.2 with the pickaxes. Studded toy bricks.
Known from far away by: the fan of three pickaxes over a stooped, bony man with a beard down to his belt."""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/roblox-character"))
from body import character


def pick(m, x, z, lean, long, metal, wood):
    """A pickaxe with the end of its handle in the quiver, leaning sideways."""
    with m.at(x, 4.75, z, 0, 0, lean):
        m.box(0, long / 2, 0, 0.27, long, 0.27, wood)
        m.box(0, long - 0.1, 0, 0.62, 0.66, 0.56, metal + "-")
        for s in (1, -1):  # not m.both(): that mirrors across the character's middle, not across the handle
            m.box(s * 0.66, long - 0.17, 0, 0.86, 0.46, 0.42, metal, (0, 0, s * -14))
            m.spike(s * 0.98, long - 0.26, 0, 0.42, 1.0, metal, (0, 0, s * -122))


@character(size=(6.3, 10.2, 3.6), scale=1.5, triangles=8000,
           Root=(0, 3.9, 0), RightHip=(0.42, 3.9, 0), RightKnee=(0.42, 2.15, 0), RightAnkle=(0.42, 0.5, 0),
           Waist=(0, 4.4, 0), Neck=(0, 6.25, -0.9), RightShoulder=(1.05, 5.85, -0.6), RightElbow=(1.34, 4.7, -0.6), RightWrist=(1.34, 3.4, -0.6))
def pickett(c):
    c.colors.update(a="2FA08F", b="F6F1E4", c="FFC52E", s="F0B48C", n="E98A74", t="35506B", e="8A5A34", i="B9C2CF", o="D9703C", l="5B3A29")
    # 1. The big shapes.
    m = c.limb("LowerTorso")
    m.box(0, 4.08, 0, 1.56, 0.95, 0.9, "t")
    m = c.limb("UpperTorso")
    with m.at(0, 4.25, 0, -24):  # the stoop: the chest leans, the arms and legs still hang straight
        m.box(0, 1.0, 0, 1.36, 2.2, 0.92, "a", studs="s")
        m.box(0, 1.75, 0.03, 2.3, 0.56, 0.86, "a", studs="t")
        m.box(0, 1.5, 0.5, 1.24, 1.2, 0.5, "a", studs="tk")
    m.box(0, 5.2, 0.62, 1.1, 1.5, 0.72, "l", fin="studs")  # the quiver
    pick(m, 0, 0.62, 0, 5.2, "i", "e")
    pick(m, -0.25, 0.42, -28, 4.5, "c", "l")
    pick(m, 0.25, 0.82, 28, 4.5, "o", "e+")
    m = c.limb("Head")
    m.box(0, 6.35, -0.95, 0.62, 0.8, 0.62, "s")
    m.box(0, 7.3, -1.25, 1.54, 1.8, 1.4, "s", studs="t")
    m.box(0, 7.2, -2.15, 0.44, 0.6, 0.64, "n")
    m.box(0, 6.45, -1.82, 1.66, 0.8, 0.6, "b", fin="studs")
    m.box(0, 5.8, -1.88, 1.22, 0.8, 0.5, "E9E2D2")
    m.box(0, 5.2, -1.92, 0.76, 0.7, 0.4, "b")
    m.box(0, 7.1, -0.62, 1.7, 0.8, 0.5, "b", studs="k")
    with m.both():
        m.box(0.86, 7.2, -0.85, 0.4, 0.72, 0.66, "b")
    for m in c.pair("UpperArm"):
        m.box(1.36, 5.32, -0.6, 0.68, 1.6, 0.72, "a", studs="sfk")
    for m in c.pair("LowerArm"):
        m.box(1.36, 4.08, -0.6, 0.46, 1.7, 0.48, "s", fin="studs")
    for m in c.pair("Hand"):
        m.box(1.36, 3.05, -0.62, 0.72, 0.9, 0.86, "s", fin="studs")
    for m in c.pair("UpperLeg"):
        m.box(0.42, 3.0, 0, 0.68, 2.1, 0.72, "t", studs="sk")
    for m in c.pair("LowerLeg"):
        m.box(0.42, 1.35, 0, 0.5, 2.0, 0.54, "t", fin="studs")
    for m in c.pair("Foot"):
        m.box(0.46, 0.35, -0.36, 0.76, 0.58, 1.8, "l", fin="studs")
    if c.grey:
        return
    # 2. Details.
    m = c.limb("Head")
    with m.both():
        m.disc(0.42, 7.55, -1.97, 0.5, 0.12, "k", (90, 0, 0), 10)
        m.hoop(0.42, 7.55, -2.03, 0.68, 0.12, 0.09, "c", (90, 0, 0), 10)
        m.box(0.45, 8.0, -2.02, 0.74, 0.26, 0.36, "b", (0, 0, -7))
        m.box(0.44, 6.86, -2.18, 0.86, 0.3, 0.38, "b", (0, 0, -16))
        m.box(0.84, 7.3, -1.36, 0.2, 0.42, 0.3, "s-")
        m.box(0.79, 7.6, -1.62, 0.08, 0.1, 0.8, "c")  # the glasses reach the ears
    for x in (0.5, -0.34):  # the glint is on the same side of both eyes
        m.box(x, 7.64, -2.04, 0.13, 0.13, 0.05, "w")
    m = c.limb("UpperTorso")
    with m.at(0, 4.25, 0, -24):
        m.box(0, 0.85, -0.48, 1.0, 1.5, 0.12, "c")
        with m.both():
            m.box(0.56, 1.5, -0.47, 0.2, 1.3, 0.14, "l")
            m.box(0.56, 2.1, 0.03, 0.2, 0.12, 1.0, "l")
    m.box(0, 5.85, 0.62, 1.22, 0.24, 0.84, "c")
    m.box(0, 4.7, 0.62, 1.2, 0.2, 0.82, "e")
    for x, z in ((1.62, 0.2), (-1.62, 0.6)):  # price tags
        with m.at(x, 7.45, z, 0, 0, -6 if x > 0 else 6):
            m.box(0, 0, 0, 0.62, 0.86, 0.1, "b")
            m.plate(".x./xxx/x../xxx/..x/xxx/.x.", 0.09, 0.05, 0, -0.04, -0.06, keys={"x": "a-"})
    m = c.limb("LowerTorso")
    m.box(0, 4.38, 0, 1.66, 0.26, 1.0, "l")
    m.box(0, 4.38, -0.52, 0.4, 0.34, 0.12, "c")
    m.box(0, 3.98, -0.47, 1.3, 0.6, 0.1, "c")
    m.box(0.3, 3.95, -0.54, 0.5, 0.34, 0.1, "c--")  # apron pocket
    m.box(-0.86, 4.05, 0.05, 0.34, 0.6, 0.56, "e")
    for m in c.pair("UpperLeg"):  # the apron is split, so that the legs can swing
        m.box(0.42, 3.15, -0.38, 0.62, 1.5, 0.12, "c")
        m.box(0.42, 2.5, -0.42, 0.66, 0.16, 0.12, "c--")
    for m in c.pair("UpperArm"):
        m.box(1.36, 4.72, -0.6, 0.8, 0.34, 0.84, "b")
    for m in c.pair("Hand"):
        m.box(1.0, 3.2, -0.9, 0.26, 0.5, 0.3, "s")
    for m in c.pair("LowerLeg"):
        m.box(0.42, 0.72, 0, 0.62, 0.3, 0.66, "b")
    for m in c.pair("Foot"):
        m.box(0.46, 0.1, -0.36, 0.84, 0.2, 1.88, "l--")
        m.box(0.46, 0.44, -1.02, 0.84, 0.44, 0.6, "e")
