"""Measure a reference photo and compare a Blender model with it from the same viewpoint. Tested with Blender 5.2 LTS.

You mark points in the photo and say where they are on the object. Write sizes you know as numbers (in studs) and
sizes you want measured as names. The script finds the camera and the named sizes, renders the open file from
that camera, and compares the outlines. Without a model it only measures.

    blender -b [model.blend] --python-expr "import sys; sys.dont_write_bytecode = True" \
        --python blender/reference_match.py -- photo.ref.json --out <folder>

photo.ref.json (pixels count from the top left of the photo; x right, y away from the camera, z up):
    {"image": "photo.jpg",
     "points": [{"name": "door bottom left", "px": [367, 2110], "at": [0, 0, 0]},
                {"name": "door top right", "px": [915, 412], "at": [3.2, 0, "door height"]}, ...],
     "outline": [[190, 195], [250, 152], ...]}

Limits: one photo, no lens distortion, and the photo's centre must be the lens centre (not cropped off-centre).
The outline only judges the silhouette. Look at side_by_side.png for windows, colours and materials.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devos_asset  # noqa: E402

CLICK = 0.002  # how exactly a point can be marked, as a part of the photo's longest side


def rotation(v):
    angle = np.linalg.norm(v)
    if angle < 1e-12:
        return np.eye(3)
    x, y, z = v / angle
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(angle) * k + (1 - math.cos(angle)) * k @ k


def rotation_vector(m):
    q = Matrix(m.tolist()).to_quaternion()
    axis, angle = q.to_axis_angle()
    return np.array(axis) * angle


def project(params, world, size):
    """Pixels of world points. params: log focal length in pixels, rotation vector, translation (camera looks down -z)."""
    cam = world @ rotation(params[1:4]).T + params[4:7]
    depth = np.maximum(-cam[:, 2], 1e-3)
    f = math.exp(min(params[0], 20))
    return np.stack([size[0] / 2 + f * cam[:, 0] / depth, size[1] / 2 - f * cam[:, 1] / depth], axis=1)


def solve(points, size):
    """Camera and named sizes with the smallest pixel error (Levenberg-Marquardt from several viewpoints)."""
    names = sorted({c for p in points for c in p["at"] if isinstance(c, str)})
    pixels = np.array([p["px"] for p in points], float)
    count = 7 + len(names)
    if 2 * len(points) < count:
        raise ValueError(f"{len(points)} points give {2 * len(points)} numbers, but {count} are unknown: mark more points")
    known = [abs(c) for p in points for c in p["at"] if not isinstance(c, str) and c]
    if not known:
        raise ValueError("no known size: write at least one size as a number, or the scale is unknown")
    span = max(known)

    fixed = np.array([[0 if isinstance(c, str) else c for c in p["at"]] for p in points], float)
    named = np.array([[[c == n for n in names] for c in p["at"]] for p in points], float).reshape(len(points), 3, len(names))

    def world(params):
        return fixed + named @ params[7:]

    def error(params):
        return (project(params, world(params), size) - pixels).ravel() / max(size)

    def jacobian(params):
        step = 1e-6
        return np.stack([(error(params + step * e) - error(params - step * e)) / (2 * step) for e in np.eye(count)], axis=1)

    def improve(params, rounds):
        damping, err = 1e-2, error(params)
        for _ in range(rounds):
            j = jacobian(params)
            normal = j.T @ j
            move = np.linalg.solve(normal + damping * np.diag(np.diag(normal) + 1e-9), -j.T @ err)
            new = error(params + move)
            if new @ new < err @ err:
                done = err @ err - new @ new < 1e-9 * (err @ err)
                params, err, damping = params + move, new, max(damping / 5, 1e-12)
                if done:
                    break
            else:
                damping *= 4
                if damping > 1e12:
                    break
        return params, err

    starts = []
    for azimuth in range(-60, 61, 30):
        for elevation in (-10, 15, 40):
            for guess in (0.5, 1.5):
                a, e = math.radians(azimuth), math.radians(elevation)
                back = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
                right = np.array([math.cos(a), math.sin(a), 0])
                turn = np.stack([right, np.cross(back, right), back])
                params = np.concatenate([[math.log(1.2 * max(size))], rotation_vector(turn), np.zeros(3), np.full(len(names), guess * span)])
                params[4:7] = -turn @ (world(params).mean(axis=0) + back * 4 * span)
                starts.append(improve(params, 25))
    starts.sort(key=lambda s: s[1] @ s[1])
    best = None
    for start, _ in starts[:6]:
        params, err = improve(start, 300)
        in_front = (world(params) @ rotation(params[1:4]).T + params[4:7])[:, 2].max() < 0
        if in_front and (best is None or err @ err < best[1] @ best[1]):
            best = params, err
    if best is None:
        raise ValueError("no camera fits these points: check that each point has the right pixel and position")
    params, err = best
    j = jacobian(params)
    spare = 2 * len(points) - count
    noise = max(CLICK, math.sqrt(err @ err / spare) if spare else CLICK)
    spread = noise * np.sqrt(np.diag(np.linalg.pinv(j.T @ j)))
    off = np.linalg.norm(err.reshape(-1, 2), axis=1) * max(size)
    return params, {
        "sizes_studs": {n: {"size": round(float(params[7 + i]), 3), "plus_minus": round(float(2 * spread[7 + i]), 3)}
                        for i, n in enumerate(names)},
        "point_error_px": {p["name"]: round(float(o), 1) for p, o in zip(points, off)},
        "spare_numbers": spare,  # 0 means that the point errors prove nothing
        "focal_length_px": round(math.exp(params[0]), 1),
    }


def fill(outline, size):
    """Outline to a yes/no picture, top row first."""
    inside = np.zeros((size[1], size[0]), bool)
    x = np.arange(size[0]) + 0.5
    for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]):
        for row in range(max(0, math.ceil(min(y0, y1) - 0.5)), min(size[1], math.ceil(max(y0, y1) - 0.5))):
            inside[row] ^= x > x0 + (row + 0.5 - y0) * (x1 - x0) / (y1 - y0)
    return inside


def pixels_of(image):
    """RGBA rows from the top, as they are shown on screen."""
    data = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(image.size[1], image.size[0], 4)[::-1]


def save(rgb, path):
    image = bpy.data.images.new("out", rgb.shape[1], rgb.shape[0])
    rgba = np.concatenate([rgb, np.ones((*rgb.shape[:2], 1))], axis=2)[::-1]
    image.pixels.foreach_set(rgba.astype(np.float32).ravel())
    image.filepath_raw, image.file_format = str(path), "PNG"
    image.save()
    bpy.data.images.remove(image)


def render(params, size, path):
    """The shipped objects from the solved camera. Returns RGBA with a see-through background."""
    scene = bpy.context.scene
    shown = {o.name for o in devos_asset.export_objects() if not o.name.startswith("COL_")}
    for obj in scene.objects:
        obj.hide_render = obj.name not in shown and obj.type != "LIGHT"
    turn = rotation(params[1:4])
    place = Matrix(turn.T.tolist()).to_4x4()
    place.translation = (-turn.T @ params[4:7]).tolist()
    data = bpy.data.cameras.new("reference")
    data.sensor_fit, data.sensor_width = "HORIZONTAL", 36
    data.lens = math.exp(params[0]) / size[0] * 36
    distance = np.linalg.norm(params[4:7])
    data.clip_start, data.clip_end = distance / 1000, distance * 100
    camera = bpy.data.objects.new("reference", data)
    camera.matrix_world = place
    scene.collection.objects.link(camera)
    if not any(o.type == "LIGHT" for o in scene.objects):
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 3
        sun.matrix_world = place @ Matrix.Rotation(math.radians(-35), 4, "X") @ Matrix.Rotation(math.radians(25), 4, "Y")
        scene.collection.objects.link(sun)
        scene.world = bpy.data.worlds.new("sky")
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.6, 0.6, 1)
    scene.camera = camera
    settings = scene.render
    settings.engine = "CYCLES"  # needs no graphics card
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", 32, False
    settings.resolution_x, settings.resolution_y, settings.resolution_percentage = size[0], size[1], 100
    settings.film_transparent, settings.use_compositing, settings.use_sequencer = True, False, False
    settings.use_border = False
    settings.image_settings.file_format, settings.image_settings.color_mode = "PNG", "RGBA"
    settings.filepath = str(path)
    scene.view_settings.view_transform = "Standard"
    bpy.ops.render.render(write_still=True)
    return pixels_of(bpy.data.images.load(str(path), check_existing=False))


def compare(photo_mask, model_mask):
    def box(mask):
        rows, cols = np.flatnonzero(mask.any(axis=1)), np.flatnonzero(mask.any(axis=0))
        return (cols[-1] - cols[0] + 1, rows[-1] - rows[0] + 1) if len(rows) else (0, 0)
    (pw, ph), (mw, mh) = box(photo_mask), box(model_mask)
    return {
        "outline_match_percent": round(100 * float((photo_mask & model_mask).sum() / (photo_mask | model_mask).sum()), 1),
        "only_in_photo_percent": round(100 * float((photo_mask & ~model_mask).sum() / photo_mask.sum()), 1),
        "only_in_model_percent": round(100 * float((model_mask & ~photo_mask).sum() / photo_mask.sum()), 1),
        "model_width_vs_photo_percent": round(100 * mw / pw, 1),
        "model_height_vs_photo_percent": round(100 * mh / ph, 1),
    }


def main(argv):
    parser = argparse.ArgumentParser(prog="reference_match")
    parser.add_argument("reference", type=Path, help="the .ref.json file")
    parser.add_argument("--out", type=Path, required=True, help="folder for the report and pictures")
    parser.add_argument("--pixels", type=int, default=1000, help="longest side of the pictures")
    args = parser.parse_args(argv)
    ref = json.loads(args.reference.read_text(encoding="utf-8"))
    image = bpy.data.images.load(str(args.reference.resolve().parent / ref["image"]))
    full = tuple(image.size)
    try:
        params, result = solve(ref["points"], full)
    except ValueError as err:
        print(f"Stopped: {err}")
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    if devos_asset.export_objects() and len(ref.get("outline", [])) > 2:
        scale = min(1, args.pixels / max(full))
        size = round(full[0] * scale), round(full[1] * scale)
        image.scale(*size)
        photo = pixels_of(image)[..., :3]
        small = params.copy()
        small[0] += math.log(size[0] / full[0])
        model = render(small, size, args.out / "render.png")
        photo_mask = fill([[x * size[0] / full[0], y * size[1] / full[1]] for x, y in ref["outline"]], size)
        model_mask = model[..., 3] > 0.5
        if not model_mask.any():
            print("Stopped: the model is not in view. Put its origin and direction where the points say.")
            return 1
        result.update(compare(photo_mask, model_mask))
        alpha = model[..., 3:]
        overlay = photo * 0.45
        overlay[photo_mask & ~model_mask] = (1, 0.15, 0.1)  # red: missing in the model
        overlay[model_mask & ~photo_mask] = (0.1, 0.45, 1)  # blue: too much in the model
        save(np.concatenate([photo, model[..., :3] * alpha + 0.75 * (1 - alpha), overlay], axis=1), args.out / "side_by_side.png")
    (args.out / "report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
