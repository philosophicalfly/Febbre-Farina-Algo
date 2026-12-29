"""Writes the roadside models of the home page's 3D scene, taken from the game's kit, as one GLB.

    uv run --with numpy python scripts/export-scenery.py OUT.glb

`pnpm assets` runs it. Each model becomes one node with vertex colours; the site shades it flat."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[2] / "game/tools/febbre/models/kit"
MODELS = ["coconut_palm", "stone_pine", "cypress", "iron_lamps", "bougainvillea", "white_wall",
          "medit_rose", "medit_cream", "medit_ochre", "yacht", "white_sails", "sea_rocks"]

blob = bytearray()
views, accessors, meshes, nodes = [], [], [], []


def accessor(data, kind, target, **extra):
    while len(blob) % 4:
        blob.append(0)
    views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": data.nbytes, "target": target})
    blob.extend(data.tobytes())
    code = {np.dtype("float32"): 5126, np.dtype("uint32"): 5125, np.dtype("uint8"): 5121}[data.dtype]
    accessors.append({"bufferView": len(views) - 1, "componentType": code, "count": len(data), "type": kind, **extra})
    return len(accessors) - 1


for name in MODELS:
    model = np.load(KIT / f"{name}.npz")
    pos = (model["0.pos"].reshape(-1, 3) * float(model["0.unit"])).astype("float32")
    col = model["0.col"].reshape(-1, 3)
    corners, index = np.unique(np.hstack([pos, col.astype("float32")]), axis=0, return_inverse=True)
    points = corners[:, :3].astype("float32")
    colours = np.hstack([corners[:, 3:], np.full((len(corners), 1), 255)]).astype("uint8")
    print(f"{name}: {len(index) // 3} triangles, {points.min(0).round(1)} to {points.max(0).round(1)}")
    meshes.append({"name": name, "primitives": [{
        "attributes": {
            "POSITION": accessor(points, "VEC3", 34962, min=points.min(0).tolist(), max=points.max(0).tolist()),
            "COLOR_0": accessor(colours, "VEC4", 34962, normalized=True),
        },
        "indices": accessor(index.reshape(-1).astype("uint32"), "SCALAR", 34963),
    }]})
    nodes.append({"name": name, "mesh": len(meshes) - 1})

while len(blob) % 4:
    blob.append(0)
head = json.dumps({
    "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
    "nodes": nodes, "meshes": meshes, "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}],
}).encode()
head += b" " * (-len(head) % 4)
Path(sys.argv[1]).write_bytes(
    struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(blob))
    + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
