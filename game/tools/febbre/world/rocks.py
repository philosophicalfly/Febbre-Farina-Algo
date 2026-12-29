"""Stones, mountains, dunes, cliffs, ice and heaps."""
import math

import numpy as np

from kit import Mesh, blend, builder, rng_of, tone


@builder("rock")
def boulder(r=2.0, colour="7a756e", n=3, squash=0.7, top=None, seed=1):
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -r * 0.15, 0, r, colour, squash, seed, top or tone(colour, 1.14))
    for k in range(n - 1):
        a, s = rng.uniform(0, 6.28), r * rng.uniform(0.3, 0.55)
        m.rock(math.cos(a) * (r + s * 0.5), -s * 0.2, math.sin(a) * (r * 0.8 + s * 0.4), s, tone(colour, rng.uniform(0.85, 1.05)), squash, seed + k + 1,
               top or tone(colour, 1.14), bands=3, sides=7)
    return m


SHAPES = {  # share of the height: share of the radius
    "cone": [(0, 1.0), (0.14, 0.82), (0.3, 0.63), (0.48, 0.45), (0.66, 0.29), (0.82, 0.16), (0.93, 0.07), (1.0, 0.0)],
    "volcano": [(0, 1.0), (0.16, 0.77), (0.36, 0.56), (0.58, 0.38), (0.8, 0.24), (1.0, 0.15), (0.93, 0.08)],
    "dome": [(0, 0.86), (0.2, 0.8), (0.42, 0.7), (0.62, 0.58), (0.8, 0.42), (0.93, 0.23), (1.0, 0.0)],
    "mesa": [(0, 1.0), (0.12, 0.88), (0.28, 0.76), (0.38, 0.66), (0.44, 0.67), (0.68, 0.64), (0.7, 0.62), (0.95, 0.6), (1.0, 0.55)],
    "karst": [(0, 0.6), (0.1, 0.54), (0.3, 0.52), (0.52, 0.5), (0.72, 0.44), (0.88, 0.3), (1.0, 0.0)],
    "needle": [(0, 1.0), (0.14, 0.62), (0.32, 0.4), (0.52, 0.26), (0.72, 0.17), (0.88, 0.08), (1.0, 0.0)],
    "ridge": [(0, 1.0), (0.16, 0.82), (0.34, 0.62), (0.54, 0.42), (0.72, 0.26), (0.87, 0.12), (1.0, 0.0)],
}


@builder("rock")
def mountain(r=80.0, h=50.0, bands=("6f6a62", "77706a"), cap=None, kind="cone", sides=11, snow=0.72, ribs=None, smoke=None, seed=1):
    """kind: cone, volcano (open top), dome, mesa, ridge, karst, needle. `bands` colour it bottom up,
    `cap` above the `snow` share of its height with a ragged edge; `ribs` is how deep its gullies cut;
    `smoke` is the colour of what rises from its crater."""
    m, rng = Mesh(), rng_of(seed)
    shape = SHAPES[kind]
    ribs = {"dome": 0.05, "mesa": 0.13, "karst": 0.14, "volcano": 0.1}.get(kind, 0.22) if ribs is None else ribs
    around = sides * 2  # a spur and a gully by turns
    turn = np.arange(around) * 2 * math.pi / around
    spur = np.where(np.arange(around) % 2 == 0, 1.0, 1.0 - ribs) * rng.uniform(0.9, 1.08, around)
    squash, waves = (0.42 if kind == "ridge" else 1.0), rng.uniform(0, 6.28, 2)
    rings = []
    for y, f in shape:
        wide = f * r * (1 + (spur - 1) * math.sin(math.pi * min(y * 0.9 + 0.12, 1))) * (1 + rng.uniform(-0.05, 0.05, around))
        up = np.full(around, y * h - (3.0 if y == 0 else 0))
        if kind not in ("mesa", "volcano") and 0 < y < 1:
            up = up + h * 0.045 * np.sin(turn * 2 + waves[0]) + rng.uniform(-0.02, 0.02, around) * h
        x = wide * np.cos(turn)
        if kind == "ridge":  # a long crest with peaks and saddles
            x = x + r * 0.62 * (y ** 1.5) * np.sign(np.cos(turn)) * np.abs(np.cos(turn)) ** 0.5
            up = up * (1 - 0.32 * y * np.abs(np.sin(np.cos(turn) * 4.4 + waves[1])))
        rings.append(np.stack([x, up, wide * np.sin(turn) * squash], 1))
    faces = {}
    line = rng.uniform(-0.09, 0.09, around)
    for k in range(len(rings) - 1):
        for i in range(around):
            j = (i + 1) % around
            a, b, c, d = rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]
            for t in ([a, c, b], [a, d, c]):
                t = np.array(t)
                n = np.cross(t[1] - t[0], t[2] - t[0])
                if np.linalg.norm(n) < 1e-6:
                    continue
                high = t[:, 1].mean() / h
                if cap and high > snow + line[i] + (0.07 if i % 2 else -0.05):
                    colour = cap if i % 4 < 2 else blend(cap, "9ab0cc", 0.35)
                else:
                    colour = tone(bands[min(int(high * len(bands) + 0.12 * math.sin(i * 1.7)), len(bands) - 1)], 1.06 if i % 2 else 0.9)
                faces.setdefault(colour, []).append(t)
    for colour, tris in faces.items():
        m.parts.append((np.array(tris), colour))
    if kind == "mesa":
        top = rings[-1]
        m.solid([[top[i], top[(i + 1) % around], top.mean(0)] for i in range(around)], (0, 0, 0), cap or tone(bands[-1], 1.15))
    if smoke:
        m.plume(0, h * 0.92, 0, h * 0.9, r * 0.075, smoke)
    return m


@builder("rock")
def peaks(w=200.0, h=70.0, n=4, bands=("5a6a44", "6f6a62", "7f7a72"), cap="f4f8fc", snow=0.6, sharp=1.0, tops=None, d=None, seed=1):
    """A range of `n` mountains: sharp crests, spurs and gullies, snow above the `snow` share of the height.
    `tops`: [(x, height)] as shares instead of random ones; `sharp` below 1 gives rounder backs."""
    m, rng = Mesh(), rng_of(seed)
    d = d or w * 0.42
    nx, nz = max(int(14 + n * 7), 24), 11
    tops = tops or [((k + 0.5) / n * 1.7 - 0.85 + rng.uniform(-0.1, 0.1), rng.uniform(0.6, 1.0) if k != n // 2 else 1.0) for k in range(n)]
    xs, zs = np.linspace(-1, 1, nx), np.linspace(-1, 1, nz)
    gx, gz = np.meshgrid(xs + 0, zs)
    gx = gx + rng.uniform(-0.35, 0.35, gx.shape) * (xs[1] - xs[0]) * (np.abs(gx) < 0.99)
    gz = gz + rng.uniform(-0.3, 0.3, gz.shape) * (zs[1] - zs[0]) * (np.abs(gz) < 0.99)
    up = np.zeros_like(gx)
    for k, (tx, th) in enumerate(tops):
        wide = 0.62 * th * (3.2 / (len(tops) + 1.4)) ** 0.5
        away, turn = np.hypot((gx - tx) / wide, gz * 0.92 / max(th, 0.5)), np.arctan2(gz, gx - tx)
        spur = 1 + 0.2 * np.cos(turn * 5 + k * 1.7) * np.clip(away * 1.6, 0, 1)
        up = np.maximum(up, th * np.clip(1 - away * spur, 0, 1) ** (0.8 + 0.35 * sharp))
    up = up * (1 + rng.uniform(-0.09, 0.09, up.shape)) * h - np.where((np.abs(gz) > 0.99) | (np.abs(gx) > 0.99), 4.0, 0.0)
    grid = np.stack([gx * w / 2, up, gz * d / 2], 2)
    faces = {}
    for j in range(nz - 1):
        for i in range(nx - 1):
            a, b, c, e = grid[j, i], grid[j, i + 1], grid[j + 1, i + 1], grid[j + 1, i]
            for t in (([a, c, b], [a, e, c]) if (i + j) % 2 else ([a, e, b], [b, e, c])):
                t = np.array(t)
                y = t[:, 1].mean() / h
                if t[:, 1].max() < 0:
                    continue
                normal = np.cross(t[1] - t[0], t[2] - t[0])
                flatness = abs(normal[1]) / max(np.linalg.norm(normal), 1e-9)
                if cap and y > snow - 0.16 * (flatness - 0.5) + rng.uniform(-0.05, 0.05):
                    colour = cap if normal[0] < 0 else blend(cap, "8aa4c8", 0.3)
                else:
                    colour = tone(bands[min(int(y * len(bands) / (snow if cap else 1.0)), len(bands) - 1)], rng.choice([0.9, 1.0, 1.08]))
                faces.setdefault(colour, []).append(t if normal[1] > 0 else t[[0, 2, 1]])
    for colour, tris in faces.items():
        m.tris(tris, colour)
    return m


@builder("rock")
def stripes(r=90.0, h=36.0, colours=("b8603c", "e0b070", "d8d0b0", "7a8a5a", "a04838"), folds=5, seed=1):
    """A hill painted in slanting bands, as at Purmamarca, Humahuaca or Landmannalaugar."""
    m, rng = Mesh(), rng_of(seed)
    nx, ny = 6 * folds, 16
    faces = {}
    xs = np.linspace(-r, r, nx + 1)
    crest = h * (1 - 0.55 * np.abs(np.linspace(-1, 1, nx + 1)) ** 2.2) * (1 + 0.16 * np.sin(np.arange(nx + 1) * 1.05 + rng.uniform(0, 6)))
    front = np.zeros((ny + 1, nx + 1, 3))
    for j in range(ny + 1):
        f = j / ny
        fold = np.cos(np.arange(nx + 1) * 2 * math.pi / 6) * r * 0.10 * (1 - f)
        chevron = h * 0.11 * np.cos(np.arange(nx + 1) * 2 * math.pi / 6) * min(4 * f * (1 - f), 1)  # each bed dips on the spurs
        front[j] = np.stack([xs * (1 - 0.06 * f), crest * f - (3 if j == 0 else 0) - chevron, r * 0.5 * (1 - f) + fold], 1)
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = front[j, i], front[j, i + 1], front[j + 1, i + 1], front[j + 1, i]
            faces.setdefault(colours[(j // 2) % len(colours)], []).extend([[a, b, c], [a, c, d]])
    for colour, tris in faces.items():
        m.tris(tris, colour)
    back = [[front[-1, i], front[-1, i + 1], [xs[i + 1], -3, -r * 0.5]] for i in range(nx)] + [[front[-1, i], [xs[i + 1], -3, -r * 0.5], [xs[i], -3, -r * 0.5]] for i in range(nx)]
    return m.tris(back, tone(colours[0], 0.8))


@builder("rock")
def mushroom_rock(h=5.0, colour="9a6a4a", cap=None, seed=1):
    m = Mesh()
    m.rings(0, 0, [(-0.2, h * 0.3), (h * 0.12, h * 0.19), (h * 0.34, h * 0.12), (h * 0.55, h * 0.13), (h * 0.62, h * 0.2)],
            [tone(colour, 0.9), colour, tone(colour, 1.08), tone(colour, 0.85)], 10, 0.12, seed)
    m.rings(0, 0, [(h * 0.58, h * 0.2), (h * 0.66, h * 0.42), (h * 0.76, h * 0.46), (h * 0.9, h * 0.3), (h, 0.0)],
            [tone(cap or colour, 0.8), cap or colour, tone(cap or colour, 1.05), tone(cap or colour, 1.15)], 11, 0.16, seed + 1)
    return m


@builder("rock")
def stacks(h=25.0, n=3, colour="4a4642", spread=12.0, cap=None, layers=True, slim=1.0, seed=1):
    """Sea stacks, karst towers, rock spires or fairy chimneys; `layers` paints the bedding, `cap` greens the top."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = (0.0, 0.0) if k == 0 else (spread * (-1) ** k * (0.35 + 0.65 * k / n) + rng.uniform(-0.1, 0.1) * spread, rng.uniform(-0.45, 0.45) * spread)
        tall = h * (1.0 if k == 0 else rng.uniform(0.42, 0.85))
        r = tall * 0.17 * slim * rng.uniform(0.85, 1.15)
        rings = [(-1.0, r * 1.45)] + [(tall * f, r * w * rng.uniform(0.92, 1.08)) for f, w in ((0.1, 1.15), (0.26, 1.0), (0.42, 0.94), (0.58, 0.86), (0.74, 0.8), (0.88, 0.62), (1.0, 0.22))]
        tints = [tone(colour, (0.86, 1.06, 0.94, 1.12)[i % 4] if layers else 0.9 + 0.04 * i) for i in range(len(rings) - 1)]
        m.rings(x, z, rings, tints, 10, 0.17, seed + k)
        if cap:
            for a in range(4):
                m.ball(x + math.cos(a * 1.6) * r * 0.4, tall * rng.uniform(0.92, 1.0), z + math.sin(a * 1.6) * r * 0.4, r * rng.uniform(0.35, 0.5), tone(cap, rng.uniform(0.85, 1.15)), 6, 0.7, 0.2, seed + a)
    return m


@builder("rock")
def rock_arch(span=16.0, h=14.0, thick=4.0, depth=5.0, colour="b8704a", cap=None, seed=1):
    """A natural arch: a hole worn through a slab of layered rock."""
    m, rng = Mesh(), rng_of(seed)
    n, crown = 14, h - thick
    turn = np.linspace(0, math.pi, n + 1)
    inner = np.stack([-span / 2 * np.cos(turn), crown * np.sin(turn) ** 0.75], 1)
    lift = thick * (1 + rng.uniform(-0.25, 0.45, n + 1))
    outer = np.stack([inner[:, 0] * 1.0 - np.cos(turn) * thick * 1.9, np.maximum(inner[:, 1] + lift * (0.5 + 0.5 * np.sin(turn)), 0)], 1)
    outer[[0, -1], 1] = inner[[0, -1], 1] = -1.0
    deep = depth / 2 * (1 + rng.uniform(-0.2, 0.2, n + 1)) * (1.35 - 0.45 * np.sin(turn))
    for k in range(n):
        a, b, c, d = inner[k], inner[k + 1], outer[k + 1], outer[k]
        colr = tone(colour, (0.9, 1.05, 0.97, 1.12)[k % 4])
        v = [(p[0], p[1], s * deep[i]) for s in (-1, 1) for p, i in ((a, k), (b, k + 1), (c, k + 1), (d, k))]
        quads = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)]
        m.solid([[v[q[0]], v[q[1]], v[q[2]]] for q in quads] + [[v[q[0]], v[q[2]], v[q[3]]] for q in quads], np.mean(v, 0), colr)
    for s in (-1, 1):
        m.rock(s * (span / 2 + thick * 1.4), -0.5, depth * 0.35, thick * 0.9, tone(colour, 0.92), 0.6, seed + s + 2)
    if cap:
        for k in range(2, n - 1, 2):
            m.ball(outer[k][0], outer[k][1], 0, thick * 0.55, tone(cap, rng.uniform(0.85, 1.12)), 6, 0.7, 0.2, seed + k)
    return m


@builder("rock")
def hex_columns(w=14.0, h=10.0, colour="2e2c30", top="4a4850", n=None, seed=1):
    """Basalt columns, stepping up to the back."""
    m, rng = Mesh(), rng_of(seed)
    r, rows = w / 16, 4
    for row in range(rows):
        for k in range(8 + row % 2):
            x = (k - 3.5 - 0.5 * (row % 2)) * r * 1.9
            tall = h * (0.22 + 0.78 * (row + 0.5) / rows) * rng.uniform(0.72, 1.1)
            m.cyl(x, -0.5, 1.5 - row * r * 1.65, r * 1.08, r * 1.04, tall + 0.5, tone(colour, rng.uniform(0.85, 1.3)), 6)
            m.cyl(x, tall, 1.5 - row * r * 1.65, r * 1.0, r * 0.94, 0.08, top, 6)
    return m


@builder("rock")
def dune(r=30.0, h=10.0, colour="e8c890", shade=None, seed=1):
    """A crescent dune: a long windward slope in the light, a steep slip face in shade, one sharp crest."""
    m, rng = Mesh(), rng_of(seed)
    n = 16
    f = np.linspace(-1, 1, n + 1)
    crest = np.stack([f * r * 0.94, h * np.cos(f * math.pi / 2) ** 0.8 * (1 + 0.05 * np.sin(f * 7 + seed)), np.sin(f * 2.6 + rng.uniform(-0.4, 0.4)) * r * 0.13], 1)
    wind = np.stack([f * r, np.full(n + 1, -1.5), np.sqrt(np.maximum(1 - f * f, 0)) * r * 0.62], 1)
    slip = np.stack([f * r, np.full(n + 1, -1.5), -np.sqrt(np.maximum(1 - f * f, 0)) * r * 0.42], 1)
    mid = crest * 0.52 + wind * 0.48 + [0, h * 0.07, 0] * np.cos(f * math.pi / 2)[:, None]
    dark = shade or blend(tone(colour, 0.72), "6a4a5a", 0.18)
    for lo, hi, colr in ((wind, mid, tone(colour, 0.97)), (mid, crest, tone(colour, 1.08)), (slip, crest, dark)):
        m.solid([t for k in range(n) for t in ([lo[k], lo[k + 1], hi[k + 1]], [lo[k], hi[k + 1], hi[k]])], (0, -h, 0), colr)
    return m


@builder("rock")
def cliff(w=30.0, h=20.0, colours=("7a6a58", "8a7a66", "6a5c4c"), depth=8.0, lip=None, seed=1):
    """A wall of rock in layers: ledges, buttresses, a broken top and rubble at the foot."""
    m, rng = Mesh(), rng_of(seed)
    nx, ny = max(int(w / 3.2), 5), 7
    xs = np.linspace(-w / 2, w / 2, nx + 1)
    butt = np.convolve(rng.uniform(-1, 1, nx + 3), [0.25, 0.5, 0.25], "valid") * min(depth * 0.42, 3.5)
    top = 1 + np.convolve(rng.uniform(-0.2, 0.16, nx + 3), [0.25, 0.5, 0.25], "valid")
    front = np.zeros((ny + 1, nx + 1, 3))
    for j in range(ny + 1):
        f = j / ny
        ledge = depth * (0.5 - 0.42 * f) - (0.10 * depth if j % 2 else 0)
        front[j] = np.stack([xs + rng.uniform(-0.5, 0.5, nx + 1) * (np.abs(xs) < w / 2 - 0.1), h * f * top - (1.0 if j == 0 else 0),
                             ledge + butt * (1 - 0.4 * f) + rng.uniform(-0.3, 0.3, nx + 1)], 1)
    back = front.copy()
    back[..., 2] = -depth / 2
    faces = {}
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = front[j, i], front[j, i + 1], front[j + 1, i + 1], front[j + 1, i]
            colr = tone(colours[j % len(colours)], rng.uniform(0.93, 1.07))
            faces.setdefault(colr, []).extend([[a, b, c], [a, c, d]] if (i + j) % 2 else [[a, b, d], [b, c, d]])
        for i, flip in ((0, False), (nx, True)):
            a, b, c, d = back[j, i], front[j, i], front[j + 1, i], back[j + 1, i]
            faces.setdefault(tone(colours[j % len(colours)], 0.9), []).extend([[a, c, b], [a, d, c]] if flip else [[a, b, c], [a, c, d]])
    for colr, tris in faces.items():
        m.tris(tris, colr)
    for i in range(nx):
        a, b, c, d = front[ny, i], front[ny, i + 1], back[ny, i + 1], back[ny, i]
        m.tris([[a, b, c], [a, c, d]], lip or tone(colours[0], 1.12))
        a, b, c, d = back[0, i], back[ny, i], back[ny, i + 1], back[0, i + 1]
        m.tris([[a, b, c], [a, c, d]], tone(colours[-1], 0.85))
    for k in range(int(w / 5)):
        m.rock(rng.uniform(-w / 2, w / 2), -0.4, depth / 2 + rng.uniform(0.4, 1.8), rng.uniform(0.6, 1.5), colours[k % len(colours)], 0.7, seed + k, bands=3, sides=6)
    if lip:
        for k in range(int(w / 3)):
            i = int(rng.integers(nx + 1))
            m.ball(front[ny, i, 0], front[ny, i, 1] + 0.3, front[ny, i, 2] - 0.6, rng.uniform(0.9, 1.8), tone(lip, rng.uniform(0.8, 1.15)), 6, 0.6, 0.25, seed + k)
    return m


@builder("rock")
def ice(h=20.0, w=40.0, colour="bfe0f0", deep="6aa8d8", jag=True, seed=1):
    """An ice wall with blue clefts (jag), or a floating berg with a flat broken top."""
    m, rng = Mesh(), rng_of(seed)
    if jag:
        n = max(int(w / 5), 7)
        for row, share in ((0, 1.0), (1, 0.72)):
            for k in range(n):
                x = -w / 2 + w * (k + 0.5 + 0.5 * row) / n
                tall, r = h * share * rng.uniform(0.68, 1.1), w / n * rng.uniform(0.62, 0.78)
                turn = rng.uniform(0, 1.5)
                plan = [(x + r * math.cos(turn + a) * rng.uniform(0.8, 1.1), row * r * 1.1 + r * math.sin(turn + a) * rng.uniform(0.8, 1.1)) for a in np.arange(5) * 1.257]
                m.prism(plan, -1, tall * 0.3, blend(deep, colour, 0.35), inset=0.94)
                m.prism([(x + (p[0] - x) * 0.94, p[1]) for p in plan], tall * 0.3, tall, colour, tone(colour, 1.1), rng.uniform(0.35, 0.8))
        return m
    plan = [(w / 2 * math.cos(a) * rng.uniform(0.8, 1.05), w * 0.33 * math.sin(a) * rng.uniform(0.8, 1.05)) for a in np.arange(9) * 0.698]
    m.prism(plan, -1.0, h * 0.18, deep, inset=0.96)
    m.prism([(x * 0.96, z * 0.96) for x, z in plan], h * 0.18, h * 0.62, colour, tone(colour, 1.12), 0.86)
    side = rng.choice([-1, 1])
    m.prism([(x * 0.42 + side * w * 0.16, z * 0.55) for x, z in plan], h * 0.6, h, tone(colour, 1.06), tone(colour, 1.15), 0.5)
    return m


@builder("rock")
def mounds(n=9, r=1.0, h=0.8, colour="f4f4f0", spread=8.0, seed=1):
    """Salt cones, snow heaps, ant hills, haystacks."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, s = -spread + 2 * spread * k / max(n - 1, 1), rng.uniform(-spread, spread) * 0.3, rng.uniform(0.7, 1.2)
        m.rings(x, z, [(-0.1, r * s), (h * s * 0.35, r * s * 0.8), (h * s * 0.75, r * s * 0.4), (h * s, 0.0)], [tone(colour, 0.92), colour, tone(colour, 1.08)], 9, 0.1, seed + k)
    return m
