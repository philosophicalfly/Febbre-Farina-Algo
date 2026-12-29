"""The models of the roadside assets, as make_assets.py wrote them: flat triangles with a colour at every
corner, in metres, y up, standing on 0 and facing +z. A file holds the variants "0", "1", ... of an asset
and of each the lighter copies for further away: "0far" and "0mini". What of it the game moves (kit.Mesh)
is kept apart: "0falls" and "0plumes"."""
import os
from functools import lru_cache

import numpy as np

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")


def save(path, meshes, moving=None):
    """{name: (triangles, linear colours)}, both (n, 3, 3), as whole numbers: a third of the size of a .glb.
    moving: {name: rows of kit.Mesh.falls or .plumes}."""
    packed = {name: np.float32(rows) for name, rows in (moving or {}).items()}
    for name, (tris, cols) in meshes.items():
        unit = max(float(np.abs(tris).max()), 0.01) / 32767.0
        packed[name + ".unit"] = np.float32(unit)
        packed[name + ".pos"] = np.round(tris / unit).astype(np.int16)
        packed[name + ".col"] = np.round(np.sqrt(np.clip(cols, 0, 1)) * 255).astype(np.uint8)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, **packed)


@lru_cache(maxsize=None)
def load(path):
    """What `save` was given; `path` is relative to the models folder, without its suffix."""
    with np.load(os.path.join(DIR, path + ".npz")) as f:
        names = [key[:-5] for key in f.files if key.endswith(".unit")]
        out = {n: (f[n + ".pos"] * float(f[n + ".unit"]), (f[n + ".col"] / 255.0) ** 2) for n in names}
        return out | {key: f[key] for key in f.files if key.endswith(("falls", "plumes"))}


def moving(asset, k=0):
    """The falls and the plumes of a variant of what `load` returned; empty where it has none."""
    return asset.get("%dfalls" % k, ()), asset.get("%dplumes" % k, ())
