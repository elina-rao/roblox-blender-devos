"""Self-test for reference_match.py: a made-up photo of a box with a known camera. Run it like test_devos_asset.py."""

import json
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reference_match as rm  # noqa: E402

SIZE = (600, 900)
W, D, H = 3.0, 4.0, 9.0
failures = []


def expect(cond, label):
    print(("ok      " if cond else "FAILED  ") + label)
    if not cond:
        failures.append(label)


def box(w, d, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(w / 2, d / 2, h / 2), scale=(w, d, h))
    bpy.context.active_object.name = "SM_Box"


# Camera in front, to the right and a little above, looking at the middle of the box.
eye, target = np.array([9.0, -14.0, 7.0]), np.array([W / 2, D / 2, H / 2])
back = (eye - target) / np.linalg.norm(eye - target)
right = np.cross([0, 0, 1], back)
right /= np.linalg.norm(right)
turn = np.stack([right, np.cross(back, right), back])
camera = np.concatenate([[math.log(900)], rm.rotation_vector(turn), -turn @ eye])
corners = {"a": (0, 0, 0), "b": (W, 0, 0), "c": (W, D, 0), "d": (0, 0, "height"), "e": (W, 0, "height"), "f": (W, "depth", "height")}
real = np.array([[{"height": H, "depth": D}.get(c, c) for c in at] for at in corners.values()], float)
px = rm.project(camera, real, SIZE)
points = [{"name": n, "px": p.tolist(), "at": [*at]} for (n, at), p in zip(corners.items(), px)]

params, result = rm.solve(points, SIZE)
sizes = {k: v["size"] for k, v in result["sizes_studs"].items()}
expect(abs(sizes["height"] - H) < 0.01 and abs(sizes["depth"] - D) < 0.01, f"finds the unknown sizes: {sizes}")
expect(abs(result["focal_length_px"] - 900) < 2, "finds the focal length")

rng = np.random.default_rng(1)
for p in points:
    p["px"] = (np.array(p["px"]) + rng.normal(0, 1, 2)).tolist()
noisy = rm.solve(points, SIZE)[1]["sizes_studs"]
expect(all(abs(noisy[k]["size"] - v) <= 2 * noisy[k]["plus_minus"] for k, v in (("height", H), ("depth", D))),
       f"with 1-pixel mistakes the real size is within twice the stated margin: {noisy}")

for bad, label in ((points[:3], "too few points"), ([{**p, "at": ["x", "y", "z"]} for p in points], "no known size")):
    try:
        rm.solve(bad, SIZE)
        expect(False, f"refuses {label}")
    except ValueError:
        expect(True, f"refuses {label}")

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    rm.save(np.full((SIZE[1], SIZE[0], 3), 0.5), tmp / "photo.png")
    front = rm.project(camera, np.array([(0, 0, 0), (W, 0, 0), (W, D, 0), (W, D, H), (W, 0, H), (0, 0, H)], float), SIZE)
    for p, exact in zip(points, px):
        p["px"] = exact.tolist()
    (tmp / "photo.ref.json").write_text(json.dumps({"image": "photo.png", "points": points, "outline": front.tolist()}))
    scores = []
    for w, d, h in ((W, D, H), (W, D, H * 0.8)):
        box(w, d, h)
        code = rm.main([str(tmp / "photo.ref.json"), "--out", str(tmp / "out"), "--pixels", "450"])
        scores.append(json.loads((tmp / "out/report.json").read_text(encoding="utf-8")))
        expect(code == 0 and (tmp / "out/side_by_side.png").exists(), "writes the report and pictures")
    expect(scores[0]["outline_match_percent"] > 98, f"the right model matches: {scores[0]['outline_match_percent']} %")
    expect(scores[1]["outline_match_percent"] < 88 and scores[1]["model_height_vs_photo_percent"] < 90,
           f"a model that is too low is caught: {scores[1]['outline_match_percent']} %")

print("ALL PASSED" if not failures else f"{len(failures)} FAILED")
sys.exit(bool(failures))
