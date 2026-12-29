"""Pieces of a landscape: villages on a hill, roads winding up a slope, rivers, shores, waves, caves."""
import math

import numpy as np

from buildings import battlements, house, pane, tower
from kit import Mesh, blend, builder, rng_of, tone
from rocks import cliff


@builder("building")
def hill_village(rows=4, cols=5, walls=("e8c890",), roof="b8a078", style="flat", w=5.0, rise=2.8, hill="8a7a5c", green=None, towers=0,
                 window="2c3c58", door="5a3a24", awnings=(), bend=0.5, seed=1):
    """Houses stacked up a rounded hillside, each row behind and above the last."""
    m, rng = Mesh(), rng_of(seed)
    for r in range(rows):
        n, y = max(cols - r, 1), r * rise
        half = (n * w * 1.12) / 2
        m.prism([(-half - 2, -r * w - w * 0.62), (half + 2, -r * w - w * 0.62), (half + 1, -r * w + w * 0.62), (half * 0.4, -r * w + w * 0.85), (-half * 0.4, -r * w + w * 0.85), (-half - 1, -r * w + w * 0.62)],
                y - rise - 1, y + 0.05, tone(hill, 0.95 + 0.05 * (r % 2)))
        for k in range(n):
            x = (k - (n - 1) / 2) * w * 1.12 + rng.uniform(-0.3, 0.3)
            z = -r * w - bend * (x / max(half, 1)) ** 2 * w * 0.8 + rng.uniform(-0.4, 0.4)
            two = rng.random() < 0.4
            one = house(w * rng.uniform(0.86, 1.05), w * 0.9, 5.4 if two else 3.1, walls[int(rng.integers(len(walls)))], roof, style, 2 if two else 1, door, window,
                        awning=awnings[int(rng.integers(len(awnings)))] if awnings and r == 0 else None, seed=int(rng.integers(1, 99))).far()
            m.add(one, (x, y, z), rng.uniform(-0.12, 0.12))
            if green and rng.random() < 0.55:
                m.ball(x + w * 0.52, y + 0.7, z + w * 0.35, rng.uniform(0.6, 1.1), tone(green, rng.uniform(0.85, 1.15)), 6, 0.9, 0.2, k + r * 9)
    for k in range(towers):
        t = tower(rows * rise * 0.55 + 6, w * 0.42, walls[k % len(walls)], roof, "battlement", 4, window, taper=0.84)
        side = (-1) ** k
        m.add(t, (side * (cols * w * 0.5 - k * w * 0.7), max(k - 1, 0) * rise * 0.6, -k * w * 0.55))
    return m


@builder("rock")
def switchbacks(w=70.0, h=45.0, bends=6, road="7a766e", slope=("6a7a48", "5c6c40"), edge="e8e4dc", line=None, wide=3.4, seed=1):
    """A hillside with a road folded up it in hairpins, a low wall along its outer edge."""
    m, rng = Mesh(), rng_of(seed)
    deep = h * 0.75
    at = lambda u, f: np.array([u * w / 2 * (1 - 0.38 * f), h * f, deep / 2 - deep * f + 2.0 * math.sin(u * 5 + f * 9)])
    nx, ny = 14, bends * 2
    for j in range(ny):
        for i in range(nx):
            u0, u1, f0, f1 = -1 + 2 * i / nx, -1 + 2 * (i + 1) / nx, j / ny, (j + 1) / ny
            a, b, c, d = at(u0, f0), at(u1, f0), at(u1, f1), at(u0, f1)
            if j == 0:
                a[1] = b[1] = -2.0
            m.solid([[a, b, c], [a, c, d]], a - [0, 99, 99], tone(slope[(i * 3 + j) % len(slope)], rng.uniform(0.9, 1.1)))
    m.tris([[at(-1, 1), at(1, 1), (0, -2, -deep / 2 - 6)], [at(-1, 1), (0, -2, -deep / 2 - 6), (-w / 2, -2, -deep / 2)], [at(1, 1), (w / 2, -2, -deep / 2), (0, -2, -deep / 2 - 6)],
            [at(1, 0), (w / 2, -2, -deep / 2), at(1, 1)], [at(-1, 0), at(-1, 1), (-w / 2, -2, -deep / 2)]], tone(slope[0], 0.8))
    path = []
    for k in range(bends):
        ends = (-0.82, 0.82) if k % 2 == 0 else (0.82, -0.82)
        for t in np.linspace(0, 1, 7):
            path.append((ends[0] + (ends[1] - ends[0]) * t, (k + 0.12 + t * 0.62) / bends))
        path.append((ends[1] * 1.08, (k + 0.93) / bends))
    pts = [at(u, min(f, 0.99)) + [0, 0.35, 0.5] for u, f in path]
    for a, b in zip(pts, pts[1:]):
        out = np.array([0, 0, wide])
        m.solid([[a, a + out, b + out], [a, b + out, b]], a - [0, 99, 0], road)
        m.solid([[a + out, a + out - [0, wide * 0.9, 0], b + out - [0, wide * 0.9, 0]], [a + out, b + out - [0, wide * 0.9, 0], b + out]], a - [0, 0, 99], tone(slope[-1], 0.72))
        m.rod(a + out + [0, 0.35, 0], b + out + [0, 0.35, 0], 0.4, 0.4, edge, 4)
        if line:
            m.rod(a + out / 2 + [0, 0.06, 0], b + out / 2 + [0, 0.06, 0], 0.14, 0.14, line, 4)
    return m


@builder("rock")
def cliff_road(w=26.0, h=26.0, colours=("8a8880", "7a786e", "96948c"), road="7a6a54", green=None, seed=1):
    """A shelf of road cut across the face of a cliff, rock hanging over it."""
    m = Mesh()
    m.add(cliff(w, h * 0.42, colours, 9.0, None, seed), (0, 0, 2.5))
    m.box(0, h * 0.42 - 0.3, 3.2, w, 0.6, 7.0, road)
    for k in range(int(w / 1.7)):
        m.box(-w / 2 + (k + 0.5) * 1.7, h * 0.42 + 0.3, 6.5, 0.7, 0.55, 0.5, "e8e4dc")
    m.add(cliff(w, h * 0.6, colours, 7.0, green, seed + 1), (0, h * 0.42, -4.2))
    for x in np.linspace(-w * 0.4, w * 0.4, 4):  # the overhang
        m.rock(x, h * 0.74, -0.8, w * 0.1, colours[0], 0.6, seed + int(x) + 40)
    return m


@builder("structure")
def long_road(length=160.0, wide=7.0, road="3e4046", line="f0c030", edge="f4f4f0", poles="7a5a3c", side="d0a070", seed=1):
    """A straight road running away from ours to the horizon, with its lines and telegraph poles."""
    m = Mesh()
    n = 16
    for k in range(n):
        z0, z1 = -length * k / n, -length * (k + 1) / n
        y0, y1 = 0.12 + 1.4 * math.sin(k * 0.8), 0.12 + 1.4 * math.sin((k + 1) * 0.8)
        y0, y1 = max(y0, 0.12), max(y1, 0.12)

        def ribbon(x0, x1, lift, colour):
            m.solid([[(x0, y0 + lift, z0), (x1, y0 + lift, z0), (x1, y1 + lift, z1)], [(x0, y0 + lift, z0), (x1, y1 + lift, z1), (x0, y1 + lift, z1)]], (0, -9, (z0 + z1) / 2), colour)
        ribbon(-wide * 0.85, wide * 0.85, -0.06, side)
        ribbon(-wide / 2, wide / 2, 0, tone(road, 0.96 + 0.06 * (k % 2)))
        for x in (-0.22, 0.22):
            ribbon(x - 0.08, x + 0.08, 0.04, line)
        for x in (-wide * 0.46, wide * 0.46):
            ribbon(x - 0.07, x + 0.07, 0.04, edge)
        if poles and k % 2:
            m.cyl(wide, y0 - 1, z0, 0.14, 0.1, 8.5, poles, 5).box(wide, y0 + 6.6, z0, 1.9, 0.14, 0.14, poles)
    return m


@builder("water")
def river(length=24.0, w=11.0, water="1c9a98", bank="9a8a70", rocks=4, rapids=True, seed=1):
    """A stretch of running water beside the road; stretches in a row join up."""
    m, rng = Mesh(), rng_of(seed)
    n = 8
    xs = np.linspace(-length / 2, length / 2, n + 1)
    bow = 0.9 * np.sin(np.linspace(0, 2 * math.pi, n + 1))  # both ends meet the next stretch
    for lo, hi, y, colour in ((-0.62, 0.62, 0.02, bank), (-0.52, 0.52, 0.09, blend(water, "d8f4f0", 0.4)), (-0.42, 0.42, 0.14, water), (-0.2, 0.22, 0.17, tone(water, 0.82))):
        for k in range(n):
            a, b = (xs[k], y, bow[k] + lo * w), (xs[k + 1], y, bow[k + 1] + lo * w)
            c, d = (xs[k + 1], y, bow[k + 1] + hi * w), (xs[k], y, bow[k] + hi * w)
            m.solid([[a, b, c], [a, c, d]], (0, -9, 0), colour)
    for k in range(rocks):
        x, z = rng.uniform(-0.46, 0.46) * length, rng.choice([-1, 1]) * w * rng.uniform(0.32, 0.56)
        m.rock(x, -0.2, z, rng.uniform(0.5, 1.2), tone(bank, rng.uniform(0.7, 0.95)), 0.7, seed + k, bands=3, sides=7)
    if rapids:
        for k in range(9):
            x, z = rng.uniform(-0.45, 0.45) * length, rng.uniform(-0.36, 0.36) * w
            m.box(x, 0.17, z, rng.uniform(1.0, 3.0), 0.05, 0.16, blend(water, "ffffff", 0.75), rng.uniform(-0.15, 0.15))
    return m


@builder("water")
def shore(length=26.0, water="3aa8b0", beach="c8b488", foam="f4fbfb", stones="8a8478", w=14.0, seed=1):
    """The edge of a lake or a sea: beach, wet sand, foam lines, shallows and deep water."""
    m, rng = Mesh(), rng_of(seed)
    n = 10
    xs = np.linspace(-length / 2, length / 2, n + 1)
    wave = 0.6 * np.sin(np.linspace(0, 4 * math.pi, n + 1))
    bands = [(0.5, 0.3, 0.14, beach), (0.3, 0.2, 0.1, tone(beach, 0.72)), (0.2, 0.15, 0.12, foam), (0.15, 0.0, 0.08, blend(water, "e0f8f4", 0.5)),
             (0.0, -0.05, 0.11, foam), (-0.05, -0.26, 0.07, blend(water, "e0f8f4", 0.22)), (-0.26, -0.5, 0.06, water)]
    for near, far, y, colour in bands:
        for k in range(n):
            a, b = (xs[k], y, near * w + wave[k]), (xs[k + 1], y, near * w + wave[k + 1])
            c, d = (xs[k + 1], y, far * w + wave[k + 1]), (xs[k], y, far * w + wave[k])
            m.solid([[a, b, c], [a, c, d]], (0, -9, 0), colour)
    for k in range(8 if stones else 0):
        m.rock(rng.uniform(-0.48, 0.48) * length, -0.1, w * rng.uniform(0.16, 0.44), rng.uniform(0.2, 0.55), tone(stones, rng.uniform(0.8, 1.2)), 0.6, seed + k, bands=2, sides=6)
    return m


@builder("water")
def breaker(w=13.0, h=5.0, water="3a7a94", foam="f4f8fa", rock="3e3e42", seed=1):
    """A storm wave curling over dark rocks, spray thrown up behind it."""
    m, rng = Mesh(), rng_of(seed)
    n, curl = 9, [(0.0, 0.0), (0.25, 0.42), (0.42, 0.82), (0.72, 1.0), (1.0, 0.9), (1.08, 0.68)]  # out, up
    for k in range(n):
        u0, u1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
        s0, s1 = 1 - 0.55 * u0 * u0, 1 - 0.55 * u1 * u1
        for j in range(5):
            (o0, y0), (o1, y1) = curl[j], curl[j + 1]
            a, b = (u0 * w / 2, y0 * h * s0 - 0.3, o0 * h * 0.8 * s0), (u1 * w / 2, y0 * h * s1 - 0.3, o0 * h * 0.8 * s1)
            c, d = (u1 * w / 2, y1 * h * s1 - 0.3, o1 * h * 0.8 * s1), (u0 * w / 2, y1 * h * s0 - 0.3, o1 * h * 0.8 * s0)
            m.quad(a, b, c, d, foam if j > 2 or (j == 2 and k % 2) else blend(water, "c8ecec", 0.2 * j))
        m.ball((u0 + u1) / 2 * w / 2, h * s0 * rng.uniform(0.85, 1.15), h * 0.7 * s0, rng.uniform(0.09, 0.16) * h, foam, 6, 0.8, 0.3, seed + k)
        m.ball((u0 + u1) / 2 * w / 2, 0.1, h * rng.uniform(0.9, 1.4), rng.uniform(0.12, 0.2) * h, foam, 6, 0.4, 0.3, seed + k + 20)
    for k in range(5):
        m.rock(rng.uniform(-0.5, 0.5) * w, -0.4, h * rng.uniform(1.0, 1.7), rng.uniform(0.16, 0.3) * h, rock, 0.7, seed + k, tone(rock, 1.25), bands=3, sides=7)
    for k in range(10):  # spray
        x, y = rng.uniform(-0.4, 0.4) * w, h * rng.uniform(1.0, 1.7)
        m.rod((x, y, h * 0.4), (x * 1.1, y + h * 0.22, h * 0.3), h * 0.03, 0.0, foam, 3)
    return m


@builder("rock")
def cave_cliff(w=30.0, h=22.0, colours=("8a867a", "7a766c", "969284"), lip=None, mouth=5.0, light=None, hanging=True, road=None, seed=1):
    """A dark opening at the foot of a rock wall: a cave, or a rough tunnel mouth with `road` going in."""
    m, rng = Mesh(), rng_of(seed)
    m.add(cliff(w, h, colours, 8.0, lip, seed))
    rim = [(-mouth, 0)] + [(-mouth * math.cos(a) * rng.uniform(0.92, 1.05), mouth * 1.25 * math.sin(a) * rng.uniform(0.92, 1.05)) for a in np.linspace(0.12, math.pi - 0.12, 9)] + [(mouth, 0)]
    m.plate([(x * 1.18, y * 1.14 - 0.1) for x, y in rim], 5.2, 1.4, tone(colours[0], 0.72)).plate(rim, 5.9, 0.3, "100e10")
    for k in range(len(rim) - 1):
        m.rock((rim[k][0] + rim[k + 1][0]) / 2 * 1.12, (rim[k][1] + rim[k + 1][1]) / 2 * 1.08 - 0.5, 5.6, mouth * 0.24, colours[k % len(colours)], 0.7, seed + k, bands=3, sides=6)
    if hanging:
        for k in range(6):
            x = (k - 2.5) * mouth * 0.28
            m.rod((x, mouth * 1.18 - abs(k - 2.5) * 0.3, 6.1), (x, mouth * (0.72 + 0.09 * (k % 3)), 6.1), mouth * 0.05, 0.0, colours[1], 5)
    if road:
        m.box(0, 0, 8, mouth * 1.5, 0.12, 6.0, road).box(0, 0.1, 8, 0.2, 0.05, 6.0, "f0e8c0")
    if light:
        for s in (-1, 1):
            m.box(s * mouth * 0.7, mouth * 0.8, 6.15, 0.5, 0.35, 0.2, light)
    return m


@builder("building")
def rock_facade(w=16.0, h=13.0, rock=("e0c498", "d4b688", "c8a878"), doors=3, windows=4, cross=None, columns=0, depth=8.0, lip=None, seed=1):
    """A church, tomb or home cut into the living rock: arched doors, blind niches, a carved cornice."""
    m = Mesh()
    m.add(cliff(w * 1.35, h, rock, depth, lip, seed))
    face, z = tone(rock[0], 1.08), depth / 2 + 0.7
    m.box(0, -0.2, depth / 2 - 0.5, w * 0.86, h * 0.72, 2.2, face).box(0, h * 0.7, depth / 2 - 0.4, w * 0.92, h * 0.05, 2.6, tone(face, 1.08))
    for k in range(doors):
        pane(m, (k - (doors - 1) / 2) * w * 0.27, 0.15, z - 0.12, w * (0.13 if k != doors // 2 else 0.17), h * (0.3 if k != doors // 2 else 0.38), "20140c", tone(face, 0.86), False, True)
    for k in range(windows):
        pane(m, (k - (windows - 1) / 2) * w * 0.18, h * 0.47, z - 0.12, w * 0.075, h * 0.13, "2a1c12", tone(face, 0.86), False, True)
    for k in range(columns):
        x = (k - (columns - 1) / 2) * w * 0.8 / max(columns - 1, 1)
        m.cyl(x, 0, z + 0.2, 0.32, 0.27, h * 0.68, tone(face, 1.06), 9).box(x, h * 0.66, z + 0.2, 0.95, 0.35, 0.9, tone(face, 1.1))
    if cross:
        m.box(0, h * 0.77, z, 0.24, 1.9, 0.2, cross).box(0, h * 0.77 + 1.1, z, 1.1, 0.24, 0.2, cross)
    return m


@builder("building")
def kasbah(w=16.0, d=12.0, h=10.0, wall="b06c44", trim=None, floors=3, towers=4, tower_h=14.0, door=True, seed=1):
    """An earthen fortress: tapering corner towers cut with diamond reliefs, stepped battlements, small dark windows."""
    m = Mesh()
    trim = trim or tone(wall, 1.22)
    m.prism([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], -0.4, h, wall, inset=0.95)
    battlements(m, 0, h, 0, w * 0.92, d * 0.92, tone(wall, 1.06), 0.75)
    for f in range(floors):
        n = max(int(w / 3.4), 2)
        for k in range(n):
            if f or abs(k - (n - 1) / 2) > 0.6:
                pane(m, (k - (n - 1) / 2) * w * 0.82 / n, h * (0.16 + 0.27 * f), d / 2 * (1 - 0.05 * (0.2 + 0.27 * f)), 0.7, 1.15, "2a1810", trim, False, f == floors - 1)
    if door:
        m.plate([(-1.9, 0), (1.9, 0), (1.9, 3.4), (0, 4.8), (-1.9, 3.4)], d / 2 + 0.05, 0.5, trim).plate([(-1.3, 0), (1.3, 0), (1.3, 2.9), (0, 4.0), (-1.3, 2.9)], d / 2 + 0.28, 0.2, "3a2414")
    spots = [(-1, 1), (1, 1), (-1, -1), (1, -1)][:towers]
    r = w * 0.115
    for sx, sz in spots:
        x, z = sx * w / 2, sz * d / 2
        m.prism([(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)], -0.4, tower_h, tone(wall, 1.05), inset=0.8)
        battlements(m, x, tower_h, z, r * 1.5, r * 1.5, trim, r * 0.3)
        for turn in (0, 1 if sx > 0 else 3):
            face = Mesh()
            for f in (0.58, 0.72, 0.86):  # rows of diamonds
                out = r * (1 - 0.2 * f) + 0.02
                for u in (-0.45, 0, 0.45):
                    c, s = (u * r, tower_h * f), r * 0.2
                    face.plate([(c[0], c[1] - s * 1.5), (c[0] + s, c[1]), (c[0], c[1] + s * 1.5), (c[0] - s, c[1])], out, 0.12, trim)
                face.box(0, tower_h * f - r * 0.46, out, r * 1.55, 0.12, 0.12, trim)
            pane(face, 0, tower_h * 0.36, r * 0.93, r * 0.45, r * 0.9, "2a1810", trim, False, True)
            m.add(face, (x, 0, z), turn * math.pi / 2)
    return m


@builder("building")
def mosque(w=26.0, h=16.0, wall="e8dcc8", dome="7a8a94", minarets=4, minaret_h=40.0, domes=4, small=True, glass="3a4a6a", gold="e0b040", seed=1):
    """A great mosque: a main dome on its drum, half domes stepping down round it, pencil minarets."""
    m = Mesh()
    d, r = w * 0.86, w * 0.3
    m.box(0, -0.5, 0, w * 1.05, 1.0, d * 1.05, tone(wall, 0.75)).box(0, 0, 0, w, h * 0.62, d, wall).box(0, h * 0.62, 0, w * 1.03, 0.5, d * 1.03, tone(wall, 1.1))
    m.box(0, h * 0.62, 0, w * 0.72, h * 0.3, d * 0.72, tone(wall, 0.97)).box(0, h * 0.92, 0, w * 0.75, 0.4, d * 0.75, tone(wall, 1.1))
    for turn in range(4):
        side, span, out = Mesh(), (w if turn % 2 == 0 else d), (d if turn % 2 == 0 else w) / 2
        n = 7
        for k in range(n):
            for row in range(2):
                pane(side, (k - (n - 1) / 2) * span * 0.9 / n, h * (0.09 + 0.27 * row), out, span * 0.06, h * 0.17, glass, tone(wall, 1.14), False, True)
        side.plate([(math.cos(a) * r * 0.95, h * 0.62 + math.sin(a) * r * 0.62) for a in np.linspace(0, math.pi, 9)], out * 0.74, 0.6, tone(wall, 1.06))
        for k in range(5):
            pane(side, (k - 2) * r * 0.3, h * 0.66, out * 0.74 + 0.3, r * 0.17, h * 0.13, glass, tone(wall, 1.16), False, True)
        if domes:
            side.dome(0, h * 0.64, out * 0.74, r * 0.62, dome, r * 0.46, 12, 4, tone(dome, 0.86))
            side.dome(w * 0.36, h * 0.62, d * 0.36, r * 0.34, dome, None, 10, 3, tone(dome, 0.86), h * 0.05) if turn % 2 == 0 or domes >= 4 else None
        m.add(side, yaw=turn * math.pi / 2)
    m.cyl(0, h * 0.94, 0, r * 1.02, r * 1.0, h * 0.13, wall, 16)
    for a in np.arange(16) * math.pi / 8:
        m.box(math.cos(a) * r * 0.99, h * 0.97, math.sin(a) * r * 0.99, r * 0.13, h * 0.08, r * 0.13, glass, -a)
    m.dome(0, h * 1.07, 0, r * 1.02, dome, r * 0.78, 18, 6, tone(dome, 0.88))
    top = h * 1.07 + r * 0.78
    m.cyl(0, top - 0.1, 0, r * 0.05, 0.02, r * 0.34, gold, 6).ball(0, top + r * 0.12, 0, r * 0.06, gold, 6)
    spots = [(-1, 1), (1, 1), (-1, -1), (1, -1), (-1, 0), (1, 0)][:minarets]
    if minarets == 2 and small:
        spots = [(-1, 1), (1, 1)]
    for sx, sz in spots:
        x, z, q = sx * w * 0.66, sz * d * 0.58, minaret_h
        m.box(x, -0.4, z, q * 0.075, q * 0.17, q * 0.075, tone(wall, 0.95)).cyl(x, q * 0.16, z, q * 0.028, q * 0.022, q * 0.66, tone(wall, 1.05), 12)
        for f in (0.42, 0.6, 0.76)[:3 if q > 30 else 2]:
            m.cyl(x, q * f, z, q * 0.024, q * 0.043, q * 0.02, tone(wall, 0.9), 12).cyl(x, q * (f + 0.02), z, q * 0.045, q * 0.045, q * 0.014, tone(wall, 1.12), 12)
        m.cyl(x, q * 0.82, z, q * 0.03, 0.02, q * 0.17, dome, 12).cyl(x, q * 0.985, z, 0.1, 0.02, q * 0.03, gold, 4)
    m.plate([(-w * 0.1, 0), (w * 0.1, 0), (w * 0.1, h * 0.3), (0, h * 0.42), (-w * 0.1, h * 0.3)], d / 2 + 0.35, 0.6, tone(wall, 1.1)).plate([(-w * 0.06, 0), (w * 0.06, 0), (w * 0.06, h * 0.22), (0, h * 0.32), (-w * 0.06, h * 0.22)], d / 2 + 0.62, 0.2, "3a2c24")
    return m


@builder("structure")
def arch_bridge(length=110.0, h=42.0, colour="d8d4c4", n=1, piers=None, wide=7.0, seed=1):
    """An open-spandrel concrete bridge: slim arches with columns standing on them up to a level deck."""
    m = Mesh()
    piers = piers or tone(colour, 0.9)
    span = length * (0.72 if n == 1 else 0.92 / n)
    for k in range(n):
        cx = (k - (n - 1) / 2) * span
        steps = 14
        curve = [(cx - span / 2 + span * i / steps, h * (0.08 + 0.8 * (1 - (2 * i / steps - 1) ** 2))) for i in range(steps + 1)]
        for z in (-wide * 0.3, wide * 0.3):
            for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
                t0, t1 = h * 0.035 * (1 + abs(x0 - cx) / span), h * 0.035 * (1 + abs(x1 - cx) / span)
                v = [(x0, y0 - t0, z - 0.7), (x1, y1 - t1, z - 0.7), (x1, y1 + t1, z - 0.7), (x0, y0 + t0, z - 0.7), (x0, y0 - t0, z + 0.7), (x1, y1 - t1, z + 0.7), (x1, y1 + t1, z + 0.7), (x0, y0 + t0, z + 0.7)]
                m.solid([[v[a], v[b], v[c]] for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)) for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))], np.mean(v, 0), colour)
            for x, y in curve[1:-1]:
                if y < h * 0.86:
                    m.box(x, y, z, 0.9, h * 0.94 - y, 1.0, tone(colour, 0.95))
    for x in [(k - n / 2) * span for k in range(n + 1)]:
        m.prism([(x - h * 0.05, -wide * 0.6), (x + h * 0.05, -wide * 0.6), (x + h * 0.05, wide * 0.6), (x - h * 0.05, wide * 0.6)], -2, h * 0.95, piers, inset=0.78)
    if n == 1:
        for s in (-1, 1):
            for k in range(1, 3):
                m.box(s * (span / 2 + (length - span) / 2 * k / 2.4), -2, 0, 1.4, h * 0.95 + 2, wide * 0.8, tone(piers, 0.96))
    m.box(0, h * 0.94, 0, length, h * 0.035, wide, tone(colour, 1.05)).box(0, h * 0.975, 0, length, 0.12, wide * 0.86, "5a5a5e")
    for s in (-1, 1):
        m.box(0, h * 0.975 + 0.7, s * wide * 0.48, length, 0.2, 0.3, tone(colour, 1.1))
        for x in np.linspace(-length / 2, length / 2, int(length / 2.6)):
            m.box(x, h * 0.975, s * wide * 0.48, 0.3, 0.75, 0.25, colour)
    return m


@builder("structure")
def hump_bridge(length=70.0, h=20.0, colour="d0ccc4", bend=8.0, wide=4.6, n=16, seed=1):
    """A slender concrete road bridge that rises in one steep curve and swings to the side, as over a sound."""
    m = Mesh()
    f = np.linspace(-1, 1, n + 1)
    x, y, z = f * length / 2, h * np.exp(-(f * 2.1) ** 2) + 1.2, bend * np.sin(f * 2.2)
    for k in range(n):
        deep0, deep1 = 0.6 + 1.6 * abs(math.sin(k * math.pi / 5.33)), 0.6 + 1.6 * abs(math.sin((k + 1) * math.pi / 5.33))
        v = []
        for i, deep in ((k, deep0), (k + 1, deep1)):
            v += [(x[i], y[i], z[i] - wide / 2), (x[i], y[i], z[i] + wide / 2), (x[i], y[i] - deep, z[i] + wide * 0.3), (x[i], y[i] - deep, z[i] - wide * 0.3)]
        m.solid([[v[a], v[b], v[c]] for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)) for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))], np.mean(v, 0), tone(colour, 0.97 + 0.05 * (k % 2)))
        m.solid([[(x[k], y[k] + 0.05, z[k] - wide * 0.42), (x[k], y[k] + 0.05, z[k] + wide * 0.42), (x[k + 1], y[k + 1] + 0.05, z[k + 1] + wide * 0.42)], [(x[k], y[k] + 0.05, z[k] - wide * 0.42), (x[k + 1], y[k + 1] + 0.05, z[k + 1] + wide * 0.42), (x[k + 1], y[k + 1] + 0.05, z[k + 1] - wide * 0.42)]], (x[k], -9, z[k]), "4a4c50")
        for s in (-1, 1):
            m.rod((x[k], y[k] + 0.75, z[k] + s * wide / 2), (x[k + 1], y[k + 1] + 0.75, z[k + 1] + s * wide / 2), 0.09, 0.09, "e8eaec", 4).box(x[k], y[k], z[k] + s * wide / 2, 0.12, 0.8, 0.12, "c8ccd0")
        if k and k % 4 == 0 or k in (2, n - 2):
            m.prism([(x[k] - 0.8, z[k] - wide * 0.24), (x[k] + 0.8, z[k] - wide * 0.24), (x[k] + 0.8, z[k] + wide * 0.24), (x[k] - 0.8, z[k] + wide * 0.24)], -2, y[k] - 0.6, colour, inset=0.8)
    return m


@builder("building")
def skyline(n=9, spread=60.0, h=70.0, walls=("3a4a68", "5a6a84", "7a8494"), glass="7ae0f0", crowns=("ff4a9a", "40d0f0"), seed=1):
    """A cluster of glass towers of many heights, with lit crowns."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = -spread / 2 + spread * (k + 0.5) / n + rng.uniform(-2, 2), rng.uniform(-14, 6)
        tall, w, wall = h * rng.uniform(0.45, 1.0) * (1.1 - 0.5 * abs(2 * k / n - 1)), rng.uniform(0.6, 0.95) * spread / n * 1.4, walls[k % len(walls)]
        kind = int(rng.integers(3))
        plan = [(x + w / 2 * math.cos(a), z + w / 2 * math.sin(a)) for a in np.arange(8) * math.pi / 4 + 0.39] if kind == 2 else [(x - w / 2, z - w / 2), (x + w / 2, z - w / 2), (x + w / 2, z + w / 2), (x - w / 2, z + w / 2)]
        floors = max(int(tall / 5), 4)
        for f in range(floors):
            y0, y1 = tall * f / floors, tall * (f + 1) / floors
            m.prism(plan, y0, y0 + (y1 - y0) * 0.62, tone(glass, rng.uniform(0.5, 0.75)))
            m.prism([(x + (p - x) * 1.03, z + (q - z) * 1.03) for p, q in plan], y0 + (y1 - y0) * 0.62, y1, wall)
        c = crowns[k % len(crowns)]
        if kind == 0:
            m.box(x, tall, z, w * 0.6, tall * 0.07, w * 0.6, wall).box(x, tall * 1.07, z, w * 0.62, 0.5, w * 0.62, c).cyl(x, tall * 1.07, z, 0.25, 0.05, tall * 0.18, "d8dce0", 4)
        elif kind == 1:
            m.prism(plan, tall, tall * 1.14, wall, inset=0.1).box(x, tall - 0.2, z, w * 1.05, 0.5, w * 1.05, c)
        else:
            m.prism([(x + (p - x) * 1.05, z + (q - z) * 1.05) for p, q in plan], tall, tall + 0.6, c).cyl(x, tall, z, w * 0.3, w * 0.3, 2.5, wall, 8)
    return m


@builder("structure")
def ferris_wheel(h=40.0, colour="e8e8f0", cabins=("e04050", "f0c030", "3a8ad0", "40b070"), glow="ffd870", hill=None, seed=1):
    """A big wheel with spokes, cabins and rows of lamps."""
    m = Mesh()
    r, cy = h * 0.44, h * 0.54
    if hill:
        m.rock(0, -h * 0.3, -2, h * 0.6, hill, 0.42, seed, tone(hill, 1.2))
    n = 20
    for z in (-1.1, 1.1):
        ring = [(math.cos(a) * r, cy + math.sin(a) * r, z) for a in np.arange(n + 1) * 2 * math.pi / n]
        m.tube(ring, h * 0.008, colour, 4).tube([(p[0] * 0.86, cy + (p[1] - cy) * 0.86, z) for p in ring], h * 0.004, colour, 4)
        for p in ring[:-1:2]:
            m.rod((0, cy, z), p, h * 0.004, h * 0.004, tone(colour, 0.9), 3)
    for k in range(n):
        a = k * 2 * math.pi / n
        x, y = math.cos(a) * r, cy + math.sin(a) * r
        m.ball(x * 0.93, cy + (y - cy) * 0.93, 1.25, h * 0.007, glow, 5).rod((x, y, -1.1), (x, y, 1.1), h * 0.004, h * 0.004, colour, 3)
        m.bevel_box(x * 1.04, y - h * 0.055, 0, h * 0.045, h * 0.045, 2.0, cabins[k % len(cabins)], h * 0.008)
    for s in (-1, 1):
        for z in (-2.6, 2.6):
            m.rod((s * h * 0.24, -1, z), (0, cy, z * 0.55), h * 0.014, h * 0.01, tone(colour, 0.85), 6)
    return m.rod((0, cy, -1.8), (0, cy, 1.8), h * 0.022, h * 0.022, tone(colour, 0.8), 9)


@builder("furniture")
def fireworks(n=7, h=70.0, spread=50.0, colours=("ff4060", "40d0ff", "ffd030", "60ff70", "ff70f0"), seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        c, x, y, z, r = colours[k % len(colours)], (k - (n - 1) / 2) * spread * 2 / n, h * rng.uniform(0.65, 1.0), rng.uniform(-10, 10), rng.uniform(8, 15)
        for i in range(26):
            up = 1 - 2 * (i + 0.5) / 26
            a, out = i * 2.4, math.sqrt(1 - up * up)
            d = np.array([math.cos(a) * out, up, math.sin(a) * out])
            at = np.array([x, y, z])
            m.rod(at + d * r * 0.35, at + d * r - [0, r * 0.08, 0], 0.08, 0.3, c, 3).ball(*(at + d * r * 1.06 - [0, r * 0.1, 0]), 0.42, blend(c, "ffffff", 0.6), 4)
        m.rod((x, 0, z), (x, y * 0.8, z), 0.1, 0.02, tone(c, 0.6), 3)
    return m
