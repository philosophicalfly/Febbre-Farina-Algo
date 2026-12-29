"""The shade map of a track: a picture of the land from above that says how much sky and how much sun
reach the ground, worked out once when the track is built and read by the game's shaders.

Method: the horizon of a height field (Timonen & Westerholm 2010; Snyder & Nowrouzezahrai 2008). From every
point of the ground one looks along a few directions for the steepest thing in the way: that angle hides
so much of the sky, and the sun where it stands lower.

The file: "SHD2", x0, z0, metres a texel, base height (4 floats), width, height, lamps (3 int32); then for
each texel, rows along z, three bytes (sky, sun: 255 is open; 255 where water lies); then for each texel the
floor's height over the base as a 16-bit float, so that the game shades only what stands on that floor; then
x y z r g b (floats) of each lamp beside the road, for the game to draw its light in the air."""
import math
import struct

import numpy as np

import fast

TEXEL = 1.5       # metres, more if the land is too large for MOST texels a side
MOST = 2048
MARGIN = 70.0     # metres of map beyond the road
SKY_AZIMUTHS = 12
SKY_REACH = (1.5, 3.0, 4.5, 6.5, 9.0, 13.0, 18.0, 24.0)            # metres
SUN_REACH = (1.5, 3.0, 4.5, 6.5, 9.0, 13.0, 18.0, 25.0, 34.0, 45.0, 60.0, 80.0)
SUN_SPREAD = (-7.0, -3.5, 0.0, 3.5, 7.0)                           # degrees: the soft edge of a shadow
PENUMBRA = 0.08   # of the slope: from lit to shaded
LEVELS = 31       # steps of sky and sun: the game bands them anyway, and the file packs far better
FLOOR_STEP = 0.25 # metres
LAMP_AREA = 1.5   # square metres: what glows and is larger is a window or a sign, not a lamp
LAMP_CELL = 4.0   # metres: lamp faces this near are one lamp
LAMPS = 600       # at most


def splat(grid, tris, x0, z0, texel):
    """Raises `grid` to the highest point of the triangles in each texel (walls, which have no area seen from
    above, included)."""
    rows, cols = grid.shape
    if fast.LIB:
        flat, = fast.numbers(tris)
        fast.LIB.febbre_splat(grid.ctypes, rows, cols, flat.ctypes, len(flat), x0, z0, texel)
        return
    low, high = tris[:, :, [0, 2]].min(1), tris[:, :, [0, 2]].max(1)
    inside = (high[:, 0] >= x0) & (high[:, 1] >= z0) & (low[:, 0] < x0 + cols * texel) & (low[:, 1] < z0 + rows * texel)
    tris = tris[inside]
    longest = np.linalg.norm(tris - np.roll(tris, 1, axis=1), axis=2).max(1)
    n = np.clip(np.ceil(longest / (texel * 0.6)), 1, 256).astype(int)
    for k in np.unique(n):
        ij = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k
        bary = np.stack([1 - ij.sum(1), ij[:, 0], ij[:, 1]], 1)
        chosen = tris[n == k]
        for part in np.array_split(chosen, len(chosen) * len(bary) // 2_000_000 + 1):
            b0, b1, b2 = (bary[:, c, None] for c in range(3))  # in the order of mesh.c
            x, y, z = (b0 * part[:, None, 0] + b1 * part[:, None, 1] + b2 * part[:, None, 2]).reshape(-1, 3).T
            col, row = np.floor((x - x0) / texel).astype(int), np.floor((z - z0) / texel).astype(int)
            on = (col >= 0) & (col < cols) & (row >= 0) & (row < rows)
            np.maximum.at(grid, (row[on], col[on]), y[on])


def horizon(top, floor, azimuth, reach, texel):
    """Slope (rise over run) to the highest thing seen from every texel towards `azimuth`."""
    rows, cols = floor.shape
    pad = int(math.ceil(reach[-1] / texel)) + 1
    padded = np.pad(top, pad, mode="edge")
    steepest = np.zeros_like(floor)
    for r in reach:
        dx, dz = round(math.cos(azimuth) * r / texel), round(math.sin(azimuth) * r / texel)
        if dx or dz:
            seen = padded[pad + dz:pad + dz + rows, pad + dx:pad + dx + cols]
            np.maximum(steepest, (seen - floor) / (math.hypot(dx, dz) * texel), out=steepest)
    return steepest


def lamps(tris, colours, pos, hw, bright):
    """Where lamps and neon hang beside the road: (n, 6) of place and colour. `colours`: one for each corner,
    before any light; `bright`: which of them glow (glow.bright)."""
    colour = colours.mean(1)
    area = 0.5 * np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    small = bright(colour) & (area < LAMP_AREA)
    at, colour = tris[small].mean(1), colour[small]
    near = np.zeros(len(at), bool)
    for part in np.array_split(np.arange(len(at)), len(at) // 2000 + 1):
        flat_gap = np.hypot(at[part, None, 0] - pos[:, 0], at[part, None, 2] - pos[:, 2]) - hw
        road = flat_gap.argmin(1)
        rise = at[part, 1] - pos[road, 1]
        near[part] = (flat_gap[np.arange(len(part)), road] < 12.0) & (rise > 1.2) & (rise < 10.0)
    at, colour = at[near], colour[near]
    if not len(at):
        return np.zeros((0, 6))
    _, which = np.unique(np.floor(at / LAMP_CELL).astype(int), axis=0, return_inverse=True)
    count = np.bincount(which)
    out = np.stack([np.bincount(which, v) / count for v in np.concatenate([at, colour], 1).T], 1)
    return out[:: len(out) // LAMPS + 1]


def bake(tris, road_tris, land, sun, lights=np.zeros((0, 6))):
    """`tris`: every triangle of the world (n, 3, xyz); `road_tris`: what can be driven on; `land`: the height
    grid of scenery.py; `sun`: towards the sun. Returns the file."""
    tris, road_tris = np.asarray(tris, float).reshape(-1, 3, 3), np.asarray(road_tris, float).reshape(-1, 3, 3)
    lo = road_tris[:, :, [0, 2]].min((0, 1)) - MARGIN
    hi = road_tris[:, :, [0, 2]].max((0, 1)) + MARGIN
    texel = max(TEXEL, float((hi - lo).max()) / MOST)
    cols, rows = np.ceil((hi - lo) / texel).astype(int)
    x0, z0 = lo

    # the floor: the land, and over it the road
    xs, zs, height = land["xs"], land["zs"], land["height"]
    u = np.interp(x0 + (np.arange(cols) + 0.5) * texel, xs, np.arange(len(xs)))
    v = np.interp(z0 + (np.arange(rows) + 0.5) * texel, zs, np.arange(len(zs)))
    i, j = np.minimum(u.astype(int), len(xs) - 2), np.minimum(v.astype(int), len(zs) - 2)
    u, v = u - i, (v - j)[:, None]
    near = height[j][:, i] * (1 - u) + height[j][:, i + 1] * u
    far = height[j + 1][:, i] * (1 - u) + height[j + 1][:, i + 1] * u
    floor = (near * (1 - v) + far * v).astype(np.float32)
    road = np.full(floor.shape, -np.inf, np.float32)
    splat(road, road_tris, x0, z0, texel)
    driven = np.isfinite(road)
    floor[driven] = road[driven]

    top = floor.copy()
    splat(top, tris, x0, z0, texel)
    top[driven] = floor[driven]  # what hangs over the road (gantry, sign, mountain over a tunnel) casts nothing on it
    water = np.zeros_like(driven)
    if "wet" in land:  # water lies flat over its bed: its surface is the floor there, or the bed would be all shade
        water = land["wet"][np.round(v[:, 0] + j).astype(int)][:, np.round(u + i).astype(int)] & ~driven
        floor[water] = top[water]

    sky = np.zeros_like(floor)
    for k in range(SKY_AZIMUTHS):
        t = horizon(top, floor, k * 2 * math.pi / SKY_AZIMUTHS, SKY_REACH, texel)
        sky += 1.0 - t / np.sqrt(1.0 + t * t)
    sky /= SKY_AZIMUTHS

    rise = sun[1] / max(math.hypot(sun[0], sun[2]), 1e-6)
    towards = math.atan2(sun[2], sun[0])
    lit = np.zeros_like(floor)
    for off in SUN_SPREAD:
        t = horizon(top, floor, towards + math.radians(off), SUN_REACH, texel)
        hidden = np.clip((t - rise) / PENUMBRA + 0.5, 0.0, 1.0)
        lit += 1.0 - hidden * hidden * (3.0 - 2.0 * hidden)
    lit /= len(SUN_SPREAD)

    for channel in (sky, lit):
        channel[[0, -1]] = 1.0
        channel[:, [0, -1]] = 1.0
    base = float(floor.min())
    texels = np.stack([np.round(sky * LEVELS) / LEVELS, np.round(lit * LEVELS) / LEVELS, water], 2)
    texels = np.round(texels * 255.0).astype(np.uint8)
    head = struct.pack("<4s4f3i", b"SHD2", x0, z0, texel, base, cols, rows, len(lights))
    height = np.round((floor - base) / FLOOR_STEP) * FLOOR_STEP
    return head + texels.tobytes() + height.astype("<f2").tobytes() + np.asarray(lights, "<f4").tobytes()
