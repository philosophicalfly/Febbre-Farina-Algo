"""Trees, bushes, crops and flowers."""
import math

import numpy as np

from kit import Mesh, blend, builder, rng_of, tone


def crown(m, blobs, leaf, rng, sides=8):
    """Clumps of leaves [(x, y, z, radius, squash)]: the low ones in shade, the high ones in the sun."""
    ys = [b[1] for b in blobs]
    low, high = min(ys), max(max(ys), min(ys) + 1e-3)
    for x, y, z, r, squash in blobs:
        t = (y - low) / (high - low)
        m.ball(x, y, z, r, tone(leaf, 0.82 + 0.34 * t), sides, squash, 0.2, int(rng.integers(1 << 30)))


def roots(m, r, trunk, n=4):
    """The flare where a trunk meets the ground."""
    for a in range(n):
        d = (math.cos(a * 6.28 / n + 0.4), math.sin(a * 6.28 / n + 0.4))
        m.rod((d[0] * r * 0.5, r * 1.6, d[1] * r * 0.5), (d[0] * r * 2.1, -0.1, d[1] * r * 2.1), r * 0.55, r * 0.2, trunk, 4)


@builder("plant")
def tree(h=9.0, r=3.0, leaf="4c7a28", trunk="4a3524", shape="broad", seed=1):
    """shape: broad, umbrella, flat, conifer, poplar, willow, gum (bare trunk, high loose crown), giant (redwood)."""
    m, rng = Mesh(), rng_of(seed)
    if shape in ("conifer", "giant"):
        bare = 0.42 if shape == "giant" else 0.14
        thick = r * (0.22 if shape == "giant" else 0.12)
        m.rings(0, 0, [(-0.2, thick * 1.5), (h * 0.04, thick), (h * 0.9, thick * 0.25)], trunk, 7, 0.08, seed)
        if shape == "giant":
            roots(m, thick, trunk, 5)
        tiers = 6
        for k in range(tiers):
            t = k / (tiers - 1)
            y, wide = h * (bare + (0.86 - bare) * t), r * (1.0 - 0.78 * t) * rng.uniform(0.92, 1.08)
            tall = h * (1 - bare) / (tiers * 0.66)
            m.rings(rng.uniform(-0.05, 0.05) * r, 0, [(y - tall * 0.12, wide * 0.72), (y, wide), (y + tall, wide * 0.12)],
                    [tone(leaf, 0.62), tone(leaf, 0.86 + 0.26 * t)], 9, 0.14, seed + k)
        m.cyl(0, h * 0.88, 0, r * 0.12, 0.0, h * 0.12, tone(leaf, 1.15), 5)
    elif shape == "poplar":
        m.cyl(0, -0.1, 0, r * 0.13, r * 0.09, h * 0.3, trunk, 6)
        m.rings(0, 0, [(h * 0.12, r * 0.2), (h * 0.3, r * 0.5), (h * 0.55, r * 0.55), (h * 0.8, r * 0.36), (h, 0.0)],
                [tone(leaf, 0.75), tone(leaf, 0.92), leaf, tone(leaf, 1.16)], 8, 0.14, seed)
    elif shape == "umbrella":
        m.tube([(0, -0.1, 0), (r * 0.06, h * 0.4, 0), (0, h * 0.72, 0)], [r * 0.14, r * 0.1, r * 0.08], trunk, 6)
        roots(m, r * 0.12, trunk)
        blobs = [(0, h * 0.95, 0, r * 0.55, 0.36)]
        for a in range(6):
            x, z = math.cos(a * 1.05) * r * 0.68, math.sin(a * 1.05) * r * 0.68
            y = h * rng.uniform(0.85, 0.91)
            m.rod((0, h * 0.68, 0), (x, y - r * 0.08, z), r * 0.055, r * 0.025, trunk, 4)
            blobs.append((x, y, z, r * rng.uniform(0.38, 0.5), 0.36))
        crown(m, blobs, leaf, rng)
    elif shape == "flat":  # acacia: thin tables of leaves
        fork = (r * 0.12, h * 0.5, 0)
        m.tube([(0, -0.1, 0), (-r * 0.05, h * 0.25, 0), fork], [r * 0.09, r * 0.07, r * 0.055], trunk, 6)
        for a, size in ((0.3, 0.72), (2.5, 0.66), (4.4, 0.6)):
            x, z, y = math.cos(a) * r * 0.5, math.sin(a) * r * 0.42, h * rng.uniform(0.82, 0.93)
            m.rod(fork, (x, y, z), r * 0.045, r * 0.02, trunk, 4)
            m.rings(x, z, [(y - h * 0.03, r * size * 0.6), (y + h * 0.02, r * size), (y + h * 0.08, r * size * 0.45)],
                    [tone(leaf, 0.68), tone(leaf, 1.08)], 9, 0.2, seed + int(a * 9))
    elif shape == "gum":
        top = h * 0.68
        m.tube([(0, -0.1, 0), (r * 0.1, h * 0.35, 0), (-r * 0.05, top, 0)], [r * 0.15, r * 0.11, r * 0.07], trunk, 7)
        blobs = []
        for a in range(5):
            x, z, y = math.cos(a * 1.3) * r * 0.6, math.sin(a * 1.3) * r * 0.6, h * rng.uniform(0.72, 0.95)
            m.rod((0, h * rng.uniform(0.5, 0.66), 0), (x, y, z), r * 0.05, r * 0.02, trunk, 4)
            blobs.append((x, y, z, r * rng.uniform(0.36, 0.5), 0.7))
        crown(m, blobs + [(0, h * 0.95, 0, r * 0.4, 0.7)], leaf, rng, 7)
    elif shape == "willow":
        m.tube([(0, -0.1, 0), (r * 0.08, h * 0.35, 0), (0, h * 0.62, 0)], [r * 0.16, r * 0.12, r * 0.07], trunk, 6)
        crown(m, [(0, h * 0.82, 0, r * 0.72, 0.62), (-r * 0.42, h * 0.74, 0.1 * r, r * 0.5, 0.6), (r * 0.42, h * 0.75, -0.1 * r, r * 0.5, 0.6)], leaf, rng)
        for a in range(12):
            d = (math.cos(a * 0.524), math.sin(a * 0.524))
            foot = h * rng.uniform(0.18, 0.4)
            m.rod((d[0] * r * 0.72, h * 0.76, d[1] * r * 0.72), (d[0] * r * 0.98, foot, d[1] * r * 0.98), r * 0.15, r * 0.02, tone(leaf, rng.uniform(0.8, 1.1)), 4)
    else:
        m.tube([(0, -0.1, 0), (r * 0.05, h * 0.3, 0), (0, h * 0.55, 0)], [r * 0.15, r * 0.11, r * 0.07], trunk, 7)
        roots(m, r * 0.12, trunk)
        blobs = [(0, h * 0.76, 0, r * 0.62, 0.8), (r * 0.08, h * 0.9, 0, r * 0.4, 0.75)]
        for a in range(5):
            turn = a * 1.257 + rng.uniform(-0.25, 0.25)
            x, z, y = math.cos(turn) * r * 0.56, math.sin(turn) * r * 0.56, h * rng.uniform(0.56, 0.74)
            m.rod((0, h * 0.42, 0), (x * 0.8, y, z * 0.8), r * 0.06, r * 0.03, trunk, 4)
            blobs.append((x, y, z, r * rng.uniform(0.38, 0.5), 0.78))
        crown(m, blobs, leaf, rng)
    return m


def frond(m, top, yaw, length, rise, drop, wide, leaf, notch=0.0):
    """One palm leaf in three folded pieces, arching out and down."""
    d, side = np.array([math.cos(yaw), 0, math.sin(yaw)]), np.array([-math.sin(yaw), 0, math.cos(yaw)])
    pts = [np.asarray(top, float), top + d * length * 0.36 + [0, rise, 0], top + d * length * 0.74 + [0, rise * 0.4 - drop * 0.4, 0],
           top + d * length + [0, -drop, 0]]
    widths = [wide * 0.25, wide, wide * 0.7, 0.0]
    for k in range(3):
        for s in (-1, 1):
            a, b = pts[k], pts[k + 1]
            c, e = b + side * s * widths[k + 1] - [0, widths[k + 1] * 0.45, 0], a + side * s * widths[k] - [0, widths[k] * 0.45, 0]
            m.quad(a, b, c, e, tone(leaf, (1.1 if s > 0 else 0.86) * (1.08 - 0.08 * k)))


@builder("plant")
def palm(h=9.0, leaf="3a8434", trunk="8a6a44", kind="coconut", lean=1.0, seed=1):
    """kind: coconut, date, fan, royal, fern (tree fern)."""
    m, rng = Mesh(), rng_of(seed)
    top = np.array([lean * h * 0.12, h, 0.0])
    thick = {"royal": 0.36, "date": 0.3, "fern": 0.22}.get(kind, 0.22) * max(h / 10, 0.7)
    bark = "cbc5b4" if kind == "royal" else trunk
    curve = [np.array([top[0] * f * f, h * f, 0.0]) for f in np.linspace(0, 1, 6)]
    m.rings(0, 0, [(-0.2, thick * 1.9), (h * 0.05, thick * 1.1)], bark, 7)
    for k in range(5):
        m.rod(curve[k], curve[k + 1], thick * (1.12 - 0.09 * k), thick * (0.92 - 0.09 * k), tone(bark, 0.92 if k % 2 else 1.04), 7)
    if kind == "royal":
        m.cyl(top[0], h * 0.9, 0, thick * 0.8, thick * 0.55, h * 0.12, "6f9a48", 7)
        top = top + [0, h * 0.02, 0]
    if kind == "fan":
        for a in range(13):
            yaw, up = a * 2.4, rng.uniform(-0.35, 0.9)
            d = np.array([math.cos(yaw), up, math.sin(yaw)])
            d /= np.linalg.norm(d)
            side = np.cross(d, [0, 1, 0])
            side /= np.linalg.norm(side)
            hub = top + d * h * 0.09
            m.rod(top, hub, 0.05, 0.04, bark, 3)
            tips = [hub + (d * math.cos(t) + side * math.sin(t)) * h * 0.13 for t in np.linspace(-1.2, 1.2, 6)]
            for k in range(5):
                m.tris([[hub, tips[k], tips[k + 1]], [hub, tips[k + 1], tips[k]]], tone(leaf, 0.85 + 0.25 * (k % 2)))
        return m
    count, length, rise, drop = {"date": (15, 0.36, 0.13, 0.05), "royal": (11, 0.36, 0.1, 0.1), "fern": (13, 0.62, 0.16, 0.14)}.get(kind, (11, 0.42, 0.07, 0.17))
    for a in range(count):
        frond(m, top, a * 6.283 / count + rng.uniform(-0.15, 0.15), h * length * rng.uniform(0.88, 1.08), h * rise * rng.uniform(0.4, 1.3),
              h * drop * rng.uniform(0.7, 1.2), h * (0.045 if kind == "date" else 0.055), leaf)
    if kind != "fern":
        fruit, n = ("b8742c", 5) if kind == "date" else ("6a4a26", 4)
        for a in range(n):
            m.ball(top[0] + 0.32 * math.cos(a * 1.5), top[1] - h * 0.03, 0.32 * math.sin(a * 1.5), 0.2 * max(h / 10, 0.8), fruit, 5)
    return m


@builder("plant")
def cactus(h=6.0, kind="saguaro", green="4a7038", seed=1):
    """kind: saguaro, cardon, prickly. Ribs are painted in two greens."""
    m, rng = Mesh(), rng_of(seed)

    def column(points, r):
        for k in range(8):  # ribs
            a = k * math.pi / 4
            off = np.array([math.cos(a), 0, math.sin(a)]) * r * 0.55
            m.tube([np.asarray(p) + off for p in points], [r * 0.5] * len(points), tone(green, 0.86 if k % 2 else 1.1), 4)
        m.ball(*np.asarray(points[-1], float), r * 0.92, tone(green, 1.12), 7, 0.7)
    if kind == "prickly":
        pads = [(0, 0.24, 0, 0.0, 0.26)]
        for k in range(7):
            x, y, _, _, size = pads[int(rng.integers(len(pads)))]
            tilt = rng.uniform(-0.9, 0.9)
            pads.append((x + math.sin(tilt) * h * 0.24 / h, y + math.cos(tilt) * 0.3, rng.uniform(-0.1, 0.1), tilt, size * 0.92))
        for k, (x, y, z, tilt, size) in enumerate(pads):
            up, side = np.array([math.sin(tilt), math.cos(tilt)]), np.array([math.cos(tilt), -math.sin(tilt)])
            rim = [np.array([x, y]) * h + (up * math.sin(a) * 1.25 + side * math.cos(a)) * size * h * 0.72 for a in np.linspace(0, 6.283, 9)[:-1]]
            m.plate(rim, z * h, h * 0.07, tone(green, 0.88 + 0.05 * k))
            if k > 2:
                tip = np.array([x, y]) * h + up * size * h * 0.95
                m.ball(tip[0], tip[1], z * h, h * 0.05, "d03a62", 5, 1.2)
        return m
    column([(0, -0.1, 0), (0, h * 0.5, 0), (0, h * 0.95, 0)], h * 0.062)
    arms = [(1, 0.0, 0.42), (-1, 0.3, 0.52)] if kind == "saguaro" else [(1, 0.0, 0.26), (-1, 0.4, 0.3), (0.6, 1.4, 0.42), (-0.6, -1.0, 0.46)]
    for side, turn, at in arms:
        d = np.array([side * math.cos(turn), 0, math.sin(turn)])
        reach, tall = h * 0.17, h * rng.uniform(0.24, 0.38)
        column([np.array([0, h * at, 0]), d * reach * 0.8 + [0, h * at + h * 0.02, 0], d * reach + [0, h * at + h * 0.08, 0], d * reach + [0, h * at + tall, 0]], h * 0.042)
    return m


@builder("plant")
def bamboo(h=10.0, n=12, spread=2.5, stem="7a9a3c", leaf="5c8a30", seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = rng.uniform(-spread, spread, 2)
        tall, bend = h * rng.uniform(0.75, 1.0), rng.uniform(-0.09, 0.09, 2) * h
        at = lambda f: np.array([x + bend[0] * f * f, tall * f, z + bend[1] * f * f])
        colour = blend(stem, "b8b45a", rng.uniform(0, 0.4))
        for i in range(4):  # the joints show as steps in the stem
            m.rod(at(i / 4), at((i + 1) / 4), 0.12 - 0.015 * i, 0.105 - 0.015 * i, tone(colour, 0.9 + 0.1 * (i % 2)), 5)
        for f, r in ((0.98, 0.62), (0.84, 0.85), (0.7, 0.6)):
            p = at(f)
            m.ball(p[0] + rng.uniform(-0.4, 0.4), p[1], p[2] + rng.uniform(-0.4, 0.4), r, tone(leaf, 0.75 + 0.4 * f * rng.uniform(0.8, 1.1)), 5, 0.6, 0.35, int(rng.integers(1 << 30)))
    return m


@builder("plant")
def bush(r=1.0, leaf="55702c", n=3, flower=None, seed=1):
    m, rng = Mesh(), rng_of(seed)
    blobs = [(0, r * 0.62, 0, r * 0.75, 0.8)]
    blobs += [(rng.uniform(-r, r), r * rng.uniform(0.36, 0.55), rng.uniform(-r, r) * 0.6, r * rng.uniform(0.45, 0.65), 0.8) for _ in range(n)]
    crown(m, blobs, leaf, rng, 7)
    if flower:
        for k in range(4 * n):
            x, y, z, br, _ = blobs[k % len(blobs)]
            a, e = rng.uniform(0, 6.28), rng.uniform(0.15, 1.3)
            m.ball(x + br * math.cos(a) * math.cos(e), y + br * 0.8 * math.sin(e), z + br * math.sin(a) * math.cos(e), r * 0.13, flower, 5)
    return m


@builder("plant")
def tuft(r=0.5, h=0.7, colour="c8a840", n=9, seed=1):
    """A clump of grass, reeds or crops: flat blades leaning out, pale at the tip."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        a = k * 2.4
        d = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-d[2], 0, d[0]]) * 0.05 * max(r / 0.5, 1)
        foot, tip = d * r * 0.25, d * r * rng.uniform(0.7, 1.4) + [0, h * rng.uniform(0.7, 1.15), 0]
        m.tris([[foot - side, foot + side, tip], [foot + side, foot - side, tip]], tone(colour, rng.uniform(0.8, 1.15)))
    return m


@builder("plant")
def flowers(w=6.0, d=4.0, colours=("e04060", "f0c030", "f4f4f4"), stem="4c7a28", n=30, h=0.45, kind="daisy", seed=1):
    """kind: daisy (flat heads), spike (lupin, lavender), tulip (cups)."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = rng.uniform(-w / 2, w / 2), rng.uniform(-d / 2, d / 2)
        tall, colour = h * rng.uniform(0.8, 1.15), colours[k % len(colours)]
        if kind == "spike":
            m.rod((x, 0, z), (x, tall * 0.4, z), 0.09, 0.05, stem, 3)
            m.rod((x, tall * 0.3, z), (x, tall * 1.3, z), h * 0.17, 0.0, colour, 4)
        else:
            m.rod((x, 0, z), (x, tall, z), 0.1, 0.03, stem, 3)
            m.rod((x, tall * (0.62 if kind == "tulip" else 1.12), z), (x, tall * (1.2 if kind == "tulip" else 0.86), z), h * (0.12 if kind == "tulip" else 0.4),
                  h * 0.2 if kind == "tulip" else 0.0, colour, 4)
    return m


@builder("plant")
def rows(w=14.0, d=10.0, colour="55802c", h=1.0, n=6, soil="7a5434", post=None, fruit=None, seed=1):
    """A planted field or vineyard in rows."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.4, 0, w, 0.44, d, soil)
    for k in range(n):
        z = -d / 2 + (k + 0.5) * d / n
        m.roof(0, 0.04, z, w, d / n * 0.7, 0.18, tone(soil, 1.12))
        for i in range(int(w / 1.6)):
            x = -w / 2 + 0.8 + i * 1.6
            m.ball(x, h * 0.6, z, h * 0.52, tone(colour, rng.uniform(0.86, 1.14)), 6, 0.85, 0.22, seed + i + k * 31)
            if fruit:
                m.ball(x + 0.25, h * 0.75, z + h * 0.42, h * 0.14, fruit, 4)
        if post:
            for x in (-w / 2, 0, w / 2):
                m.box(x, 0, z, 0.12, h * 1.5, 0.12, post)
            m.box(0, h * 1.32, z, w, 0.05, 0.05, tone(post, 0.7))
    return m


@builder("plant")
def banana(h=3.0, leaf="4f9a34", fruit="d8c030", seed=1):
    m, rng = Mesh(), rng_of(seed)
    m.rings(0, 0, [(-0.1, 0.26), (h * 0.35, 0.2), (h * 0.68, 0.13)], ["7a7a40", "8a9a4c"], 7)
    top = np.array([0, h * 0.64, 0])
    for a in range(9):
        frond(m, top, a * 2.4 + rng.uniform(-0.2, 0.2), h * rng.uniform(0.5, 0.75), h * rng.uniform(0.15, 0.42), h * rng.uniform(0.0, 0.2), h * 0.13, leaf)
    for k in range(6):
        m.rod((0.3, h * (0.42 + 0.035 * k), 0.12 * (k % 3 - 1)), (0.55, h * (0.48 + 0.035 * k), 0.12 * (k % 3 - 1)), 0.06, 0.03, fruit, 4)
    return m


@builder("plant")
def deadtree(h=7.0, colour="4a3a32", seed=1):
    m, rng = Mesh(), rng_of(seed)

    def grow(foot, way, length, r, depth):
        tip = foot + way * length
        m.rod(foot, tip, r, r * 0.62, colour, 6 if depth == 2 else 4)
        if depth:
            for _ in range(3 if depth == 2 else 2):
                turn = way + rng.uniform(-0.85, 0.85, 3) * [1, 0.3, 1]
                grow(foot + way * length * rng.uniform(0.65, 1.0), turn / np.linalg.norm(turn), length * rng.uniform(0.5, 0.72), r * 0.55, depth - 1)
    lean = np.array([rng.uniform(-0.15, 0.15), 1.0, rng.uniform(-0.1, 0.1)])
    grow(np.array([0, -0.1, 0]), lean / np.linalg.norm(lean), h * 0.46, h * 0.05, 2)
    roots(m, h * 0.045, colour)
    return m
