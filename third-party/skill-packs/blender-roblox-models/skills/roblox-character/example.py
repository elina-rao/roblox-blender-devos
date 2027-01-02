"""Mossback: a stocky stone guard for a mine gate. Studded toy bricks, 6.3 studs, long arms, tiny legs, moss on its back."""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/roblox-character"))
from body import character


@character(size=(5.1, 6.25, 2.3), triangles=6000,
           Root=(0, 1.75, 0), RightHip=(0.72, 1.75, 0), RightKnee=(0.72, 1.05, 0), RightAnkle=(0.72, 0.45, 0),
           Waist=(0, 2.35, 0), Neck=(0, 5.0, -0.25), RightShoulder=(1.55, 4.4, 0), RightElbow=(1.95, 3.1, 0), RightWrist=(1.95, 1.95, 0))
def mossback(c):
    c.colors.update(a="8C93A3", b="5F6675", c="6FBF4A", d="FFC93C")
    # 1. The big shapes. Every limb reaches past its joints, so nothing opens up when it bends.
    m = c.limb("LowerTorso")
    m.box(0, 2.05, 0, 1.9, 0.95, 1.4, "b")
    m = c.limb("UpperTorso")
    m.box(0, 3.65, 0.05, 2.9, 2.7, 1.8, "a", studs="s")
    m = c.limb("Head")
    m.box(0, 5.55, -0.3, 1.7, 1.35, 1.5, "a", studs="t")
    for m in c.pair("UpperArm"):
        m.box(1.92, 3.85, 0, 0.98, 1.8, 1.05, "a", studs="t")
    for m in c.pair("LowerArm"):
        m.box(1.95, 2.52, 0, 1.12, 1.5, 1.16, "b")
    for m in c.pair("Hand"):
        m.box(1.95, 1.6, 0, 1.0, 0.85, 1.05, "a")
    for m in c.pair("UpperLeg"):
        m.box(0.72, 1.42, 0, 0.9, 0.95, 1.0, "a")
    for m in c.pair("LowerLeg"):
        m.box(0.72, 0.78, 0, 0.98, 0.9, 1.08, "b")
    for m in c.pair("Foot"):
        m.box(0.72, 0.25, -0.18, 1.1, 0.5, 1.5, "a")
    if c.grey:
        return
    # 2. Details. Each one belongs to the limb it moves with.
    m = c.limb("Head")
    with m.both():
        m.box(0.42, 5.62, -1.06, 0.42, 0.34, 0.1, "d!")
    m.box(0, 5.98, -1.02, 1.5, 0.3, 0.32, "b")  # one heavy brow
    m.box(0, 5.12, -1.0, 1.2, 0.42, 0.3, "b")  # the jaw
    m = c.limb("UpperTorso")
    m.box(0, 4.75, 0.72, 2.5, 0.65, 1.2, "c", studs="tk")
    m.box(0.35, 4.1, 0.98, 1.6, 0.9, 0.32, "c--", studs="k")
    m.box(-0.55, 3.55, -0.92, 0.9, 0.55, 0.24, "b")
    m.gem(0.45, 2.95, -0.92, 0.6, 0.75, "d!")
    for m in c.pair("LowerArm"):
        m.box(1.95, 2.95, 0, 1.3, 0.34, 1.34, "c-", studs="s")
