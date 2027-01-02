"""Tests the checks of make.py. Run it like a model. Broken must show four FAULT lines (size, triangles, loose, flicker), Wall none."""
from kit import model


@model(size=(2, 2, 2), triangles=20)
def broken(m):
    m.box(0, 1, 0, 2, 2, 2, "FF0000", bevel=0)
    m.box(0.5, 1, 0, 2, 2, 1, "0000FF", bevel=0)  # its top lies in the red top
    m.box(0, 4, 0, 0.5, 0.5, 0.5, "00FF00", bevel=0)  # touches nothing


@model(size=(4, 2, 1), at="back", triangles=500)
def wall(m):
    for x in range(4):
        for y in range(2):
            m.box(x - 1.5, y + 0.5, 0, 1, 1, 1, "FF8800" if (x + y) % 2 else "3344AA", bevel=0)
