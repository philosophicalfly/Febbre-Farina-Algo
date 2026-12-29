"""Makes the models of every roadside asset, with Blender:

    blender -b -P tools/febbre/world/make_assets.py -- [--only kit-oak,1.1-] [--part 0/8] [--looks DIR]

Writes tools/febbre/models/kit/ (the reusable ones, assets.py) and models/tracks/<track>/ (the World Tour's
own). The contact shade is worked out here and painted into the corners. --looks saves a picture of each,
lit as in the game (sheets.py puts them beside the photos)."""
import argparse
import math
import os
import sys

import bpy
import mathutils
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import assets  # noqa: E402
import catalog  # noqa: E402
import kit  # noqa: E402
import lib  # noqa: E402
import models  # noqa: E402

RAYS = 20
SHADE = 0.62  # how dark a fully hidden corner gets
FAR_FINENESS = 0.6
MINI_CELLS = 9
SUN, SUN_COL, AMB = np.array([0.42, 0.72, 0.55]), np.array([1.0, 0.93, 0.78]), np.array([0.36, 0.44, 0.56])


def hemisphere():
    """RAYS directions spread over the half ball about +z, most of them near its pole."""
    k = np.arange(RAYS) + 0.5
    up, turn = np.sqrt(1 - k / RAYS), k * 2.39996
    out = np.sqrt(1 - up * up)
    return np.stack([out * np.cos(turn), out * np.sin(turn), up], 1)


def contact_shade(tris):
    """(n, 3): the share of light each corner keeps, with the model itself and the ground in the way."""
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
    tree = BVHTree.FromPolygons(tris.reshape(-1, 3).tolist(), np.arange(len(tris) * 3).reshape(-1, 3).tolist())
    reach = float(np.clip(np.ptp(tris.reshape(-1, 3), axis=0).max() * 0.22, 0.8, 14.0))
    start = tris * 0.94 + tris.mean(1, keepdims=True) * 0.06 + normal[:, None] * reach * 0.012
    rays, keep, seen = hemisphere(), np.ones(tris.shape[:2]), {}
    for i, n in enumerate(normal):
        side = np.cross(n, [0.0, 1.0, 0.0] if abs(n[1]) < 0.9 else [1.0, 0.0, 0.0])
        side /= np.linalg.norm(side)
        ways = rays @ np.stack([side, np.cross(n, side), n])
        for c in range(3):
            key = (*np.round(tris[i, c], 2), *np.round(n, 1))
            if key not in seen:
                hidden, at = 0.0, start[i, c]
                for way in ways:
                    far = tree.ray_cast(at, way, reach)[3]
                    if way[1] < -0.05:  # the ground
                        ground = max(at[1], 0.0) / -way[1]
                        far = ground if far is None else min(far, ground)
                    if far is not None and far < reach:
                        hidden += 1 - far / reach
                seen[key] = 1 - SHADE * hidden / RAYS
            keep[i, c] = seen[key]
    return keep


def painted(mesh, seed):
    """The mesh's triangles and its finished corner colours."""
    tris, cols = mesh.shaded(seed)
    lit = kit.glows(cols[:, 0])
    return tris, np.where(lit[:, None, None], cols, np.clip(cols * contact_shade(tris)[..., None], 0, 1))


def make_object(name, tris, cols):
    verts = tris.reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]  # the kit's y is up, Blender's z
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts.tolist(), [], np.arange(len(verts)).reshape(-1, 3).tolist())
    layer = data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    rgba = np.concatenate([cols.reshape(-1, 3), np.ones((len(verts), 1))], 1)
    layer.data.foreach_set("color", rgba.astype(np.float32).ravel())
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def clear():
    for kind in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras):
        for one in list(kind):
            kind.remove(one)


def picture(tris, cols, path):
    """The model as the game would light it, from a driver's height, a little to one side."""
    clear()
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    facing = n @ (SUN / np.linalg.norm(SUN))
    light = AMB + SUN_COL * (0.8 * np.maximum(facing, 0) + 0.1 * (facing + 1))[:, None] * 0.95
    glow = kit.glows(cols[:, 0])
    lit = np.where(glow[:, None, None], cols, cols * light[:, None])
    make_object("look", tris, np.clip(lit, 0, 1))
    scene = bpy.context.scene
    turn, tilt = math.radians(28), math.radians(13)
    away = mathutils.Vector((math.sin(turn) * math.cos(tilt), -math.cos(turn) * math.cos(tilt), math.sin(tilt)))
    rot = away.to_track_quat("Z", "Y")
    v = tris.reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]
    axes = np.array(rot.to_matrix())
    flat = v @ axes
    lo, hi = flat.min(0), flat.max(0)
    cam = bpy.data.cameras.new("eye")
    cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", max(hi[0] - lo[0], (hi[1] - lo[1]) * 4 / 3) * 1.06, 1e5
    eye = bpy.data.objects.new("eye", cam)
    scene.collection.objects.link(eye)
    eye.rotation_mode, eye.rotation_quaternion = "QUATERNION", rot
    eye.location = axes @ np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 50.0])
    scene.camera = eye
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.show_backface_culling = True
    scene.display.shading.light, scene.display.shading.color_type = "FLAT", "VERTEX"
    scene.render.resolution_x, scene.render.resolution_y = 480, 360
    scene.view_settings.view_transform = "Standard"
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.world.color = (0.32, 0.45, 0.62)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def pieces(tris):
    """Which connected piece every triangle belongs to."""
    _, corner = np.unique(np.round(tris.reshape(-1, 3), 3), axis=0, return_inverse=True)
    corner = corner.reshape(-1, 3)
    label = np.arange(corner.max() + 1)
    while True:
        least = label[corner].min(1)
        lower = label.copy()
        np.minimum.at(lower, corner.ravel(), np.repeat(least, 3))
        if (lower == label).all():
            return least
        label = lower


def post(tris, cols):
    """A trunk or a pole as three plain sides, from its foot to its top."""
    points, tint = tris.reshape(-1, 3), cols.reshape(-1, 3)
    y, low, tall = points[:, 1], points[:, 1].min(), np.ptp(points[:, 1])
    rings, paint = [], []
    for end in (y < low + 0.1 * tall, y > low + 0.9 * tall):
        middle = points[end].mean(0)
        wide = np.hypot(*(points[end] - middle)[:, [0, 2]].T).mean()
        middle[1] = points[end, 1].min() if len(rings) == 0 else points[end, 1].max()
        rings.append([middle + wide * np.array([math.cos(a), 0, math.sin(a)]) for a in (0.5, 2.6, 4.7)])
        paint.append(tint[end].mean(0))
    foot, top = rings
    sides, shades = [], []
    for k in range(3):
        n = (k + 1) % 3
        sides += [[foot[k], top[n], foot[n]], [foot[k], top[k], top[n]]]
        shades += [[paint[0], paint[1], paint[0]], [paint[0], paint[1], paint[1]]]
    return np.array(sides), np.array(shades)


def merged(tris, cols, cells):
    """The model as it looks from far away: its corners gathered into a grid `cells` wide, one colour to each.
    What is thinner than a cell would vanish: trunks and poles become posts instead."""
    lo = tris.min((0, 1))
    size = max(float(np.ptp(tris.reshape(-1, 3), axis=0).max()) / cells, 0.05)
    piece, posts, height = pieces(tris), [], np.ptp(tris[..., 1])
    for one in np.unique(piece):
        own = piece == one
        wide, tall, deep = np.ptp(tris[own].reshape(-1, 3), axis=0)
        if max(wide, deep) < 1.6 * size and tall > max(size, 0.25 * height, 2.0 * max(wide, deep)):
            posts.append(post(tris[own], cols[own]))
            tris, cols, piece = tris[~own], cols[~own], piece[~own]
    if posts and not len(tris):
        return tuple(np.concatenate(v) for v in zip(*posts))
    points, tint = tris.reshape(-1, 3), cols.reshape(-1, 3)
    _, which = np.unique(np.floor((points - lo) / size + 0.5).astype(int), axis=0, return_inverse=True)
    which = which.ravel()
    count = np.bincount(which)
    mean = lambda v: np.stack([np.bincount(which, v[:, k]) / count for k in range(3)], 1)
    at, corner = mean(points), which.reshape(-1, 3)
    foot = at[:, 1] < lo[1] + size  # the lowest row still stands on the ground
    least = np.full(len(count), np.inf)
    np.minimum.at(least, which, points[:, 1])
    at[foot, 1] = least[foot]
    keep = (corner[:, 0] != corner[:, 1]) & (corner[:, 1] != corner[:, 2]) & (corner[:, 0] != corner[:, 2])
    corner = corner[keep]
    _, first = np.unique(np.roll(corner, 0, 1), axis=0, return_index=True)
    corner = corner[np.sort(first)]
    return tuple(np.concatenate(v) for v in zip((at[corner], mean(tint)[corner]), *posts))


def make(spec, variants):
    """{mesh name: (triangles, colours)}: the variants of one asset, near, far and very far; and what moves of them."""
    out, moving = {}, {}
    for k in range(variants):
        kit.fineness(1.0)
        whole = lib.build(lib.variant(spec, k))
        out[str(k)] = painted(whole, k + 1)
        if whole.falls:
            moving["%dfalls" % k] = np.concatenate(whole.falls)
        if whole.plumes:
            moving["%dplumes" % k] = whole.plumes
        kit.fineness(FAR_FINENESS)
        far = painted(lib.build(lib.variant(spec, k)).far(), k + 1)
        out["%dfar" % k] = far
        small = merged(*far, MINI_CELLS)
        lost = far[0][..., 1].min() + 0.03 * np.ptp(far[0][..., 1])  # a foot above this height
        out["%dmini" % k] = small if 8 <= len(small[0]) < len(far[0]) and small[0][..., 1].min() <= lost else far
    kit.fineness(1.0)
    return out, moving


def wanted():
    """Every model to make: (file without suffix, spec, how many variants, picture name)."""
    for name, asset in assets.KIT.items():
        yield "kit/" + name, asset.spec, assets.VARIANTS.get(asset.job, 1), "kit-" + name
    for t in catalog.load().values():
        for sec in t["sectors"]:
            for item in sec["items"]:
                if not isinstance(item["spec"], str):
                    yield catalog.model_path(t, item), item["spec"], 1, item["key"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="starts of picture names, comma separated: kit-oak, 1.1-")
    ap.add_argument("--part", default="0/1", help="k/n: every n-th model from the k-th, to share the work")
    ap.add_argument("--looks", default="", help="a folder for pictures")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    part, of = map(int, args.part.split("/"))
    starts = tuple(args.only.split(",")) if args.only else ("",)
    todo = [w for w in wanted() if w[3].startswith(starts)][part::of]
    for path, spec, variants, label in todo:
        meshes, moving = make(spec, variants)
        models.save(os.path.join(models.DIR, path + ".npz"), meshes, moving)
        if args.looks:
            picture(*meshes["0"], os.path.join(args.looks, label + ".png"))
    print("ASSETS %d written" % len(todo))


if __name__ == "__main__":
    main()
