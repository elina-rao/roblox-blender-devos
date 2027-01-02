"""Shows exported models in Studio without uploading them. Studio reads its own content folder, so the meshes go there for the test:

  python try_in_studio.py <file.glb> [more.glb]    then run try_in_studio.luau in Studio (Edit)
  python try_in_studio.py clean                     when done. Never save the place while test models are in it: players could not load them.
"""
import glob
import json
import os
import shutil
import struct
import sys
import time
from array import array
from xml.sax.saxutils import escape

studio = max((d for d in glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\Versions\*")) if os.path.exists(os.path.join(d, "RobloxStudioBeta.exe"))), key=os.path.getmtime)
OUT = os.path.join(studio, "content", "blender_try")
KIND = {5126: ("f", 1), 5125: ("I", 1), 5123: ("H", 65535), 5121: ("B", 255)}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read(head, body, index):
    a = head["accessors"][index]
    kind, full = KIND[a["componentType"]]
    values, wide = array(kind), WIDE[a["type"]]
    start = head["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
    values.frombytes(body[start:start + a["count"] * wide * values.itemsize])
    return values, wide, full


def mesh(head, body, part):
    """One part as a Roblox mesh file, version 2.00: 40 bytes per point (place, normal, uv, tangent, colour), then the triangles."""
    (place, _, _), (normal, _, _) = (read(head, body, part["attributes"][key]) for key in ("POSITION", "NORMAL"))
    paint, wide, full = read(head, body, part["attributes"]["COLOR_0"])
    faces, _, _ = read(head, body, part["indices"])
    count = len(place) // 3
    points = bytearray()
    for i in range(count):
        color = [min(255, round(paint[i * wide + k] / full * 255)) for k in range(3)]
        points += struct.pack("<8f4b4B", *place[i * 3:i * 3 + 3], *normal[i * 3:i * 3 + 3], 0, 0, 0, 0, 0, 127, *color, 255)
    return b"version 2.00\n" + struct.pack("<HBBII", 12, 40, 12, count, len(faces) // 3) + bytes(points) + array("I", faces).tobytes()


shutil.rmtree(OUT, ignore_errors=True)
if sys.argv[1:] == ["clean"]:
    print("removed", OUT)
    sys.exit()
os.makedirs(OUT)
listed, stamp = [], int(time.time())  # new names every time: Studio remembers a mesh by its name
for path in sys.argv[1:]:
    raw = open(path, "rb").read()
    long = struct.unpack("<I", raw[12:16])[0]
    head, body, batch = json.loads(raw[20:20 + long]), raw[28 + long:], os.path.splitext(os.path.basename(path))[0]
    for node in head["nodes"]:
        if "mesh" in node:
            name = f"{stamp}_{len(listed)}.mesh"
            open(os.path.join(OUT, name), "wb").write(mesh(head, body, head["meshes"][node["mesh"]]["primitives"][0]))
            listed.append([batch, node["name"], name, *(round(v, 4) for v in node.get("translation", (0, 0, 0)))])
xml = f'<roblox version="4"><Item class="StringValue" referent="A"><Properties><string name="Value">{escape(json.dumps(listed))}</string></Properties></Item></roblox>'
open(os.path.join(OUT, "list.rbxmx"), "w", encoding="utf-8").write(xml)
print(len(listed), "parts ready in", OUT)
