"""Makers of things that belong to a mood and not to a place: the generator's landmarks and its fantasy worlds."""
import math

import numpy as np

from buildings import battlements, house, pane, tiles
from kit import Mesh, blend, builder, rng_of, tone
from landmarks_asia import ring
from monuments import write

TURN = 2 * math.pi


@builder("rock")
def crystals(n=7, h=6.0, spread=3.0, colours=("9a6ae8", "6a8af0", "c88af4"), base="5a5068", glow=False, seed=1):
    """A burst of six-sided crystals out of a dark rock."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -0.4, 0, spread * 0.8, base, 0.45, seed, bands=3, sides=9)
    for k in range(n):
        a, out = k * 2.4, spread * (0.75 * k / n)
        tall, r = h * (1 - 0.62 * k / n) * rng.uniform(0.85, 1.1), h * rng.uniform(0.07, 0.1)
        foot = np.array([math.cos(a) * out, 0, math.sin(a) * out])
        way = np.array([math.cos(a) * 0.12 * k ** 0.7, 1, math.sin(a) * 0.12 * k ** 0.7])
        way /= np.linalg.norm(way)
        c = colours[k % len(colours)]
        m.tube([foot - way * 0.4, foot + way * tall * 0.74], [r * 0.8, r], c, 6).tube([foot + way * tall * 0.735, foot + way * tall], [r, 0.02], tone(c, 1.35), 6)
        if glow:
            m.tube([foot + way * tall * 0.1, foot + way * tall * 0.6], [r * 0.3, r * 0.2], "ffe080", 4)
    return m


@builder("plant")
def toadstools(n=5, h=5.0, spread=4.0, cap="d83a34", spots="f8f0e0", stem="efe4cc", seed=1):
    """Toadstools as tall as houses, white spots on a round cap, frills under it."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = (0, 0) if k == 0 else (math.cos(k * 2.4) * spread * rng.uniform(0.6, 1), math.sin(k * 2.4) * spread * rng.uniform(0.5, 0.9))
        t = h * (1 if k == 0 else rng.uniform(0.22, 0.55))
        r = t * rng.uniform(0.4, 0.5)
        m.rings(x, z, [(-0.2, t * 0.13), (t * 0.12, t * 0.085), (t * 0.6, t * 0.065), (t * 0.74, t * 0.08)], stem, 9)
        m.rings(x, z, [(t * 0.6, t * 0.1), (t * 0.57, t * 0.17)], tone(stem, 0.9), 10)
        m.rings(x, z, [(t * 0.72, t * 0.07), (t * 0.68, r), (t * 0.76, r * 1.02), (t * 0.9, r * 0.74), (t * 0.98, r * 0.36), (t, 0)], [tone(stem, 0.8), cap, cap, tone(cap, 1.08), tone(cap, 1.14)], 12)
        for j in range(8):
            a, up = j * 2.4, 0.25 + 0.6 * ((j * 0.37) % 1)
            q = r * math.cos(up * 1.5)
            m.ball(x + math.cos(a) * q, t * (0.76 + 0.24 * math.sin(up * 1.5)), z + math.sin(a) * q, t * rng.uniform(0.03, 0.055), spots, 6, 0.5)
    return m


@builder("rock")
def cloud_bank(n=6, r=4.0, spread=8.0, colour="fbf4f8", shade="cfc4e4", seed=1):
    """Heaped flat-bottomed clouds, lying on the ground of a land above them."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x = -spread + 2 * spread * k / max(n - 1, 1)
        size = r * (1.1 - 0.55 * abs(2 * k / max(n - 1, 1) - 1)) * rng.uniform(0.85, 1.15)
        m.dome(x, -0.2, rng.uniform(-0.4, 0.4) * r, size, blend(colour, shade, rng.uniform(0, 0.3)), size * 0.9, 11, 4)
        m.dome(x + size * 0.6, -0.2, size * 0.7, size * 0.55, blend(colour, shade, 0.35), size * 0.45, 9, 3)
    return m


@builder("structure")
def pearl_gate(span=44.0, h=17.0, stone="f8f2ea", gold="f0c040", seed=1):
    """A white gate over the road: fluted columns with golden heads, a curved gable, a sun on it."""
    m = Mesh()
    for s in (-1, 1):
        for dx in (0, 3.4):
            x = s * (span / 2 + dx)
            m.cyl(x, -0.4, 0, 1.5, 1.4, 1.3, stone, 12).cyl(x, 0.9, 0, 0.95, 0.8, h * 0.7, stone, 12).cyl(x, 0.9 + h * 0.7, 0, 0.9, 1.4, 0.9, gold, 12).box(x, 1.8 + h * 0.7, 0, 3.0, 0.5, 3.0, stone)
        for k in range(3):
            m.tube([(s * (span / 2 + 5.4), 1.0 + h * 0.75, 0), (s * (span / 2 + 7 + k), h * (0.95 + 0.12 * k), 0), (s * (span / 2 + 9 + k * 0.8), h * (0.86 + 0.18 * k), -0.4)], [0.55, 0.4, 0.05], tone(stone, 1 - 0.05 * k), 6)
    y = 2.2 + h * 0.7
    m.box(0, y, 0, span + 11, 1.3, 2.6, stone).box(0, y + 1.3, 0, span + 12, 0.35, 3.1, gold)
    m.arch(0, y + 1.6, 0, span * 0.5, h * 0.2, 1.0, 1.8, stone, 14).ball(0, y + 2.4 + h * 0.1, 0.4, h * 0.13, gold, 12)
    for k in range(12):
        a = k * TURN / 12
        c, sn = math.cos(a), math.sin(a)
        m.rod((c * h * 0.16, y + 2.4 + h * 0.1 + sn * h * 0.16, 0.4), (c * h * 0.24, y + 2.4 + h * 0.1 + sn * h * 0.24, 0.4), 0.2, 0.02, gold, 4)
    return m


@builder("monument")
def winged_statue(h=11.0, stone="f4eee6", gold="f0c040", seed=1):
    """A robed figure with great spread wings and a golden ring over its head, on a round plinth."""
    m = Mesh()
    p = h * 0.2
    m.cyl(0, -0.3, 0, h * 0.24, h * 0.22, p * 0.5, tone(stone, 0.86), 14).cyl(0, p * 0.45, 0, h * 0.17, h * 0.16, p * 0.6, stone, 14)
    m.tube([(0, p, 0), (0, h * 0.42, 0.02), (0, h * 0.62, 0.05), (0, h * 0.7, 0.05)], [h * 0.12, h * 0.075, h * 0.09, h * 0.035], stone, 10).ball(0, h * 0.77, h * 0.01, h * 0.05, stone, 9, 1.15)
    m.tube([(math.cos(a) * h * 0.075, h * 0.87, math.sin(a) * h * 0.075) for a in np.linspace(0, TURN, 13)], h * 0.011, gold, 5)
    for s in (-1, 1):
        m.tube([(s * h * 0.07, h * 0.64, 0.05), (s * h * 0.13, h * 0.52, h * 0.07), (s * h * 0.02, h * 0.58, h * 0.13)], [h * 0.035, h * 0.03, h * 0.022], stone, 6)
        for k in range(6):
            reach, rise = h * (0.42 - 0.045 * k), h * (0.98 - 0.115 * k)
            m.tube([(s * h * 0.05, h * (0.64 - 0.02 * k), -h * 0.05), (s * reach * 0.55, (h * 0.66 + rise) / 2 + h * 0.03, -h * 0.09), (s * reach, rise, -h * 0.1)], [h * 0.03, h * 0.045, h * 0.008], tone(stone, 1.04 - 0.04 * k), 5)
    return m


@builder("rock")
def lava_vent(h=6.0, r=4.0, rock="2a2224", seed=1):
    """A black cone of spatter with molten rock in its mouth and running down its side, smoke over it."""
    m = Mesh()
    m.rings(0, 0, [(-0.3, r), (h * 0.4, r * 0.62), (h * 0.8, r * 0.36), (h, r * 0.3), (h * 0.9, r * 0.2)], [rock, tone(rock, 1.2), rock, tone(rock, 1.3)], 11, 0.16, seed)
    m.cyl(0, h * 0.88, 0, r * 0.24, r * 0.24, 0.2, "ff9a20", 9)
    for a, w in ((1.45, 0.42), (2.3, 0.26), (0.5, 0.24)):
        c, s = math.cos(a), math.sin(a)
        m.tube([(c * r * 0.3, h * 0.99, s * r * 0.3), (c * r * 0.42, h * 0.74, s * r * 0.42), (c * r * 0.7, h * 0.38, s * r * 0.7), (c * r * 1.08, 0.05, s * r * 1.08), (c * r * 1.5, 0.05, s * r * 1.42)], [w, w * 0.9, w, w * 1.4, w * 0.5], "ff7a18", 5)
    return m.plume(0, h * 0.95, 0, h * 1.8, r * 0.24, "6a6264")


@builder("rock")
def horn_rocks(n=5, h=11.0, spread=8.0, rock="3a2a2c", vein="ff6a18", seed=1):
    """Curved black horns of rock clawing out of the ground, cracks glowing in them."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-2, 2), h * rng.uniform(0.5, 1.0)
        lean = (1 if x < 0 else -1) * tall * rng.uniform(0.2, 0.42)
        path = [np.array([x + lean * abs(t) ** 2.2, tall * t, z]) for t in (-0.05, 0.3, 0.6, 0.85, 1.0)]
        r = tall * 0.13
        m.tube(path, [r * 1.35, r, r * 0.66, r * 0.32, 0.02], tone(rock, rng.uniform(0.85, 1.25)), 8)
        m.tube([p + [0, 0, q] for p, q in zip(path[:4], (r * 1.24, r * 0.92, r * 0.6, r * 0.28))], [0.05, 0.17, 0.12, 0.03], vein, 4)
    return m


@builder("monument")
def gravestones(n=7, spread=6.0, stone="8a8a92", seed=1):
    """Leaning old gravestones, round heads and crosses, moss at their feet, one lantern."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        one, c, h = Mesh(), tone(stone, rng.uniform(0.8, 1.15)), rng.uniform(1.1, 1.8)
        if k % 3 == 2:
            one.box(0, -0.2, 0, 0.3, h * 1.2, 0.24, c).box(0, h * 0.62, 0, h * 0.7, 0.3, 0.24, c)
        else:
            one.plate([(-0.45, -0.2), (0.45, -0.2), (0.45, h * 0.7), (0.32, h * 0.9), (0, h), (-0.32, h * 0.9), (-0.45, h * 0.7)], 0, 0.24, c).box(0, h * 0.5, 0.13, 0.5, 0.06, 0.03, tone(c, 0.6)).box(0, h * 0.36, 0.13, 0.4, 0.06, 0.03, tone(c, 0.6))
        one.box(0, -0.2, 0, 1.2, 0.36, 0.6, tone(c, 0.78)).ball(0.4, 0.1, 0.3, 0.2, "4a5a34", 6, 0.6)
        m.add(one, (-spread + 2 * spread * (k + 0.5) / n, 0, rng.uniform(-1.6, 1.6)), rng.uniform(-0.35, 0.35))
    return m.box(0, 0, 2.2, 0.36, 0.5, 0.36, "ffc860").box(0, 0.5, 2.2, 0.5, 0.12, 0.5, "26262c")


@builder("building")
def crooked_house(wall="4a4452", roof="26222e", glow="ffb840", seed=1):
    """A tall old house gone crooked: a leaning tower, a broken porch, yellow light in the windows."""
    m = Mesh()
    m.box(0, -0.4, 0, 9, 7.4, 7, wall)
    for k in range(13):
        m.box(0, 0.3 + 0.52 * k, 3.52, 9, 0.07, 0.04, tone(wall, 0.75))
    m.roof(0, 7.0, 0, 10, 8.4, 5.0, roof)
    m.plate([(-2.2, 7.0), (2.2, 7.0), (0, 11.0)], 3.6, 0.5, tone(wall, 1.1))
    lean = lambda y: 5.4 + 0.07 * y
    for k in range(4):
        y = 2.7 * k
        m.box(lean(y), y - 0.4 * (k == 0), 0.6, 4.0, 2.75 + 0.4 * (k == 0), 4.0, tone(wall, 0.92 + 0.05 * (k % 2)))
        pane(m, lean(y), y + 0.8, 2.65, 1.0, 1.5, glow if k % 2 else "1a1820", tone(wall, 1.5))
    m.rings(lean(12), 0.6, [(10.7, 3.4), (12.4, 2.0), (17.5, 0.0)], [roof, tone(roof, 1.25)], 4)
    for x in (-3.0, 0.4):
        pane(m, x, 4.2, 3.56, 1.2, 1.7, glow, tone(wall, 1.5))
    pane(m, -3.0, 1.0, 3.56, 1.2, 1.7, "1a1820", tone(wall, 1.5))
    pane(m, 0, 8.0, 3.9, 1.0, 1.2, glow, tone(wall, 1.5))
    m.box(0.5, 0, 3.6, 1.5, 2.6, 0.14, "2a1c18").box(-0.5, -0.1, 4.9, 7, 0.35, 2.6, tone(wall, 0.7))
    for x in (-3.8, -1.6, 0.6, 2.8):
        m.rod((x, 0.2, 6.0), (x + 0.15 * math.sin(x), 3.0, 6.0), 0.12, 0.1, tone(wall, 0.8), 5)
    m.quad((-4.2, 3.7, 3.6), (3.2, 3.6, 3.6), (3.4, 2.9, 6.4), (-4.4, 3.1, 6.4), roof)
    return m.box(-2.6, 9.4, -1.4, 1.0, 4.0, 1.0, "3a2c2c")


@builder("structure")
def carousel(r=6.5, colours=("d83a4a", "f8f0dc"), gold="f0c040", seed=1):
    """A merry-go-round: a striped tent roof with lights, horses on golden poles, a mirrored drum."""
    m = Mesh()
    m.cyl(0, -0.2, 0, r, r, 0.7, "a8644a", 18).cyl(0, 0.5, 0, r * 0.97, r * 0.97, 0.1, "e8d8b8", 18).cyl(0, 0.6, 0, r * 0.26, r * 0.26, 4.6, "b8d0e0", 10)
    for k in range(18):
        a, b = k * TURN / 18, (k + 1) * TURN / 18
        p = lambda t, q, y: (math.cos(t) * q, y, math.sin(t) * q)
        c = colours[k % 2]
        m.solid([[p(a, r * 1.08, 5.4), p(b, r * 1.08, 5.4), (0, 8.6, 0)]], (0, 4, 0), c).solid([[p(a, r * 1.08, 4.6), p(b, r * 1.08, 4.6), p(b, r * 1.08, 5.4)], [p(a, r * 1.08, 4.6), p(b, r * 1.08, 5.4), p(a, r * 1.08, 5.4)]], (0, 5, 0), colours[(k + 1) % 2])
        m.ball(*p(a, r * 1.1, 5.4), 0.16, "ffe080", 5)
    m.ball(0, 8.8, 0, 0.45, gold, 8)
    for k in range(9):
        a = k * TURN / 9
        x, z, y = math.cos(a) * r * 0.76, math.sin(a) * r * 0.76, 1.6 + 0.45 * math.sin(k * 2.1)
        c = ("f8f4ec", "8a5a3c", "3a3438", "d8a86a")[k % 4]
        one = Mesh().rod((0, -y + 0.6, 0), (0, 5.0 - y, 0), 0.06, 0.06, gold, 5).tube([(0, 0, -0.65), (0, 0.05, 0), (0, 0.08, 0.5)], [0.24, 0.28, 0.24], c, 7)
        one.tube([(0, 0.15, 0.5), (0, 0.62, 0.78), (0, 0.72, 0.95)], [0.19, 0.13, 0.11], c, 6).tube([(0, 0.72, 0.9), (0, 0.55, 1.2)], [0.11, 0.07], c, 5).box(0, 0.25, 0, 0.62, 0.12, 0.6, ("d83a4a", "2a6ac0", "f0c040")[k % 3])
        for s in (-1, 1):
            one.tube([(s * 0.15, -0.1, 0.45), (s * 0.15, -0.45, 0.8), (s * 0.15, -0.75, 0.6)], 0.07, c, 4).tube([(s * 0.15, -0.1, -0.5), (s * 0.15, -0.5, -0.8), (s * 0.15, -0.8, -0.95)], 0.07, c, 4)
        m.add(one, (x, y, z), math.atan2(-math.sin(a), math.cos(a)) + math.pi / 2)
    return m


@builder("building")
def big_top(r=13.0, h=13.0, colours=("d8323a", "f8f0e0"), seed=1):
    """A circus tent: red and white stripes, two peaks with flags, a lit doorway, bunting."""
    m = Mesh()
    n = 24
    for k in range(n):
        a, b = k * TURN / n, (k + 1) * TURN / n
        p = lambda t, q, y: np.array([math.cos(t) * q * 1.25, y, math.sin(t) * q * 0.8])
        c = colours[k % 2]
        for (q0, y0), (q1, y1) in (((r, -0.2), (r * 1.04, h * 0.32)), ((r * 1.04, h * 0.32), (r * 0.52, h * 0.58)), ((r * 0.52, h * 0.58), (0.4, h))):
            m.solid([[p(a, q0, y0), p(b, q0, y0), p(b, q1, y1)], [p(a, q0, y0), p(b, q1, y1), p(a, q1, y1)]], (0, h * 0.1, 0), c)
        m.ball(*p(a, r * 1.05, h * 0.32), 0.2, "ffe080", 5)
    m.rod((0, h - 0.4, 0), (0, h * 1.24, 0), 0.1, 0.08, "e8e0d0", 5).quad((0, h * 1.24, 0), (2.2, h * 1.19, 0), (2.2, h * 1.12, 0), (0, h * 1.09, 0), "f0c040")
    z = r * 0.8
    m.box(0, -0.2, z - 0.2, 4.4, 4.2, 1.4, "2a1c2a").box(0, 0, z + 0.52, 3.0, 3.2, 0.05, "ffd070").box(0, 4.0, z, 5.4, 1.1, 1.6, "f0c040")
    write(m, "CIRCUS", 0, 4.25, z + 0.86, 0.62, "a81c2c")
    return m


@builder("building")
def dutch_mill(h=15.0, body="6a5442", cap="4a5a3a", brick="a85a40", sail="f0e8d8", seed=1):
    """A thatched windmill on a brick foot, a gallery round it, four lattice sails."""
    m = Mesh()
    m.cyl(0, -0.3, 0, h * 0.24, h * 0.215, h * 0.3, brick, 8).cyl(0, h * 0.29, 0, h * 0.31, h * 0.31, 0.25, "8a6a4a", 12)
    for k in range(12):
        a = k * TURN / 12
        x, z = math.cos(a) * h * 0.3, math.sin(a) * h * 0.3
        m.rod((x, h * 0.3, z), (x, h * 0.37, z), 0.06, 0.06, "f0e8d8", 4).rod((x * 0.68, h * 0.18, z * 0.68), (x, h * 0.29, z), 0.08, 0.08, "8a6a4a", 4)
    m.tube([(math.cos(a) * h * 0.3, h * 0.37, math.sin(a) * h * 0.3) for a in np.linspace(0, TURN, 13)], 0.06, "f0e8d8", 4)
    m.rings(0, 0, [(h * 0.3, h * 0.2), (h * 0.78, h * 0.115)], body, 8).rings(0, 0, [(h * 0.78, h * 0.135), (h * 0.86, h * 0.13), (h * 0.96, h * 0.05), (h * 0.98, 0)], cap, 9)
    pane(m, 0, h * 0.08, h * 0.225, 1.3, 2.2, "2c4a38", "f0e8d8")
    for y in (0.42, 0.58):
        pane(m, 0, h * y, h * (0.21 - 0.177 * (y - 0.3)), 0.8, 1.0, "2c3c58", "f0e8d8")
    c = np.array([0, h * 0.84, h * 0.19])
    m.rod(c - [0, 0, h * 0.1], c + [0, 0, 0.3], 0.25, 0.25, "4a3a2c", 7)
    for k in range(4):
        a = 0.4 + k * TURN / 4
        u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        l = h * 0.52
        m.rod(c, c + u * l, 0.15, 0.09, "5a4634", 5)
        q = [c + u * l * f + v * w for f, w in ((0.16, 0.1), (0.98, 0.1), (0.98, h * 0.1), (0.16, h * 0.1))]
        m.quad(*q, sail)
        for j in range(6):
            f = 0.16 + 0.82 * j / 5
            m.rod(c + u * l * f + [0, 0, 0.06], c + u * l * f + v * h * 0.1 + [0, 0, 0.06], 0.05, 0.05, "5a4634", 3)
    return m


@builder("plant")
def pumpkins(n=8, spread=4.0, colour="e87a1c", seed=1):
    """A patch of ribbed pumpkins, two with carved faces lit from inside."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, r = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-1.4, 1.4), rng.uniform(0.4, 0.8)
        c = tone(colour, rng.uniform(0.85, 1.12))
        for j in range(8):
            a = j * TURN / 8
            m.ball(x + math.cos(a) * r * 0.45, r * 0.62, z + math.sin(a) * r * 0.45, r * 0.58, tone(c, 0.94 + 0.1 * (j % 2)), 7, 1.05)
        m.rod((x, r * 1.1, z), (x + 0.1, r * 1.5, z), 0.09, 0.06, "5a6a34", 5)
        if k % 4 == 1:
            f = z + r * 1.04
            for s in (-1, 1):
                m.plate([(x + s * r * 0.3 - r * 0.16, r * 0.72), (x + s * r * 0.3 + r * 0.16, r * 0.72), (x + s * r * 0.3, r * 0.98)], f, 0.05, "ffd050")
            m.plate([(x - r * 0.5, r * 0.5), (x - r * 0.25, r * 0.32), (x + r * 0.25, r * 0.32), (x + r * 0.5, r * 0.5), (x, r * 0.44)], f, 0.05, "ffd050")
    return m


@builder("building")
def keep(h=22.0, stone="a8a298", roof="4a5a80", flag="c83038", seed=1):
    """A castle: a gatehouse with a portcullis, walls, four round towers with pointed roofs, a high keep."""
    m = Mesh()
    w = h * 1.1
    for s in (-1, 1):
        m.box(s * w * 0.28, -0.4, 0, w * 0.34, h * 0.34, 2.2, stone)
        battlements(m, s * w * 0.28, h * 0.34 - 0.4, 0, w * 0.34, 2.2, stone)
        for x, z, k in ((s * w * 0.48, 0, 0.5), (s * w * 0.13, 0.6, 0.44)):
            r = h * 0.09
            m.cyl(x, -0.4, z, r * 1.08, r, h * k, tone(stone, 0.96), 12).cyl(x, h * k - 0.6, z, r * 1.18, r * 1.18, 1.0, tone(stone, 1.06), 12).rings(x, z, [(h * k + 0.4, r * 1.3), (h * (k + 0.24), 0)], roof, 12)
            for y in (0.16, 0.32):
                m.box(x, h * y, z + r * 1.03, 0.5, 1.4, 0.2, "26262e")
    m.box(0, -0.4, 0, w * 0.2, h * 0.38, 2.6, stone).arch(0, h * 0.13, 1.4, h * 0.13, h * 0.065, 0.5, 0.5, tone(stone, 0.8), 9).box(0, 0, 1.36, h * 0.13, h * 0.13, 0.1, "1c1a20")
    for k in range(5):
        m.box((k - 2) * h * 0.026, 0, 1.46, 0.14, h * 0.17, 0.08, "4a4a52")
    m.box(0, 0, -h * 0.3, h * 0.36, h * 0.72, h * 0.3, tone(stone, 0.94))
    battlements(m, 0, h * 0.72, -h * 0.3, h * 0.36, h * 0.3, stone)
    m.cyl(h * 0.14, h * 0.6, -h * 0.2, h * 0.06, h * 0.06, h * 0.26, stone, 10).rings(h * 0.14, -h * 0.2, [(h * 0.86, h * 0.08), (h * 1.05, 0)], roof, 10)
    m.rod((h * 0.14, h * 1.03, -h * 0.2), (h * 0.14, h * 1.18, -h * 0.2), 0.08, 0.06, "e8e0d0", 4).quad((h * 0.14, h * 1.17, -h * 0.2), (h * 0.27, h * 1.15, -h * 0.2), (h * 0.27, h * 1.09, -h * 0.2), (h * 0.14, h * 1.08, -h * 0.2), flag)
    for x in (-0.09, 0.05):
        for y in (0.42, 0.56):
            m.box(x * h, h * y, -h * 0.145, 0.9, 1.9, 0.12, "ffd070")
    return m


@builder("furniture")
def neon_sign(text="PALACE", frame="ff4aa0", ink="40e8f8", h=11.0, seed=1):
    """A tall sign on two posts: a dark board, a tube of light round it, letters one over the other, an arrow."""
    m = Mesh()
    n, size = len(text), h * 0.62 / max(len(text), 4)
    y0 = h * 0.28
    m.rod((-0.7, -0.3, 0), (-0.7, h, 0), 0.13, 0.13, "3a3e48", 6).rod((0.7, -0.3, 0), (0.7, h, 0), 0.13, 0.13, "3a3e48", 6)
    m.box(0, y0, 0, size * 1.7 + 0.9, n * size * 1.12 + 0.8, 0.5, "1c1c28")
    w, t = (size * 1.7 + 0.9) / 2, n * size * 1.12 + 0.8
    edge = [(-w, y0), (w, y0), (w, y0 + t), (-w, y0 + t), (-w, y0)]
    for z in (0.3, -0.3):
        m.tube([(x, y, z) for x, y in edge], 0.09, frame, 5)
    for k, letter in enumerate(text):
        write(m, letter, 0, y0 + 0.45 + (n - 1 - k) * size * 1.12, 0.32, size * 0.9, ink)
    return m.plate([(w + 0.1, y0 + t * 0.5 + 0.9), (w + 1.9, y0 + t * 0.5), (w + 0.1, y0 + t * 0.5 - 0.9)], 0.1, 0.3, "ffd040")


@builder("structure")
def light_arch(span=42.0, h=11.0, colours=("ff3ea0", "40e8f8"), post="2a2a3c", seed=1):
    """A gate of light over the road: two nested angular hoops on dark feet."""
    m = Mesh()
    for k, c in enumerate(colours):
        s, t = span / 2 + 1.4 * k, h + 1.4 * k
        path = [(-s, 0, 0), (-s, t * 0.62, 0), (-s * 0.72, t, 0), (s * 0.72, t, 0), (s, t * 0.62, 0), (s, 0, 0)]
        for a, b in zip(path, path[1:]):
            m.rod(a, b, 0.24, 0.24, c, 6)
    for s in (-1, 1):
        m.bevel_box(s * (span / 2 + 0.7), -0.4, 0, 4.0, 2.2, 2.2, post, 0.2)
    return m


@builder("structure")
def string_lights(n=4, step=9.0, h=5.0, bulbs=("ffe080", "ffb860"), post="4a3a2c", seed=1):
    """Posts with bulbs strung between them."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * step
        m.rod((x, -0.3, 0), (x, h, 0), 0.1, 0.08, post, 5)
        if k < n - 1:
            line = [(x + step * t, h - 1.2 * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, 8)]
            m.tube(line, 0.03, "2a2a2c", 3)
            for j, p in enumerate(line[1:-1]):
                m.ball(p[0], p[1] - 0.18, 0, 0.16, bulbs[j % len(bulbs)], 5)
    return m


@builder("building")
def saloon(name="SALOON", wall="a8744a", trim="f0e0c0", w=11.0, seed=1):
    """A frontier shop: a tall false front with its name, a boardwalk, a porch roof on posts, swing doors."""
    m = Mesh()
    m.box(0, -0.3, -4, w, 5.6, 8, tone(wall, 0.9)).box(0, 0, 0.06, w + 0.3, 7.4, 0.3, wall).box(0, 7.3, 0.1, w * 0.6, 1.1, 0.3, wall).box(0, 7.3, 0.12, w + 0.7, 0.25, 0.5, trim).box(0, 8.3, 0.12, w * 0.64, 0.25, 0.5, trim)
    for k in range(int(w / 0.8)):
        m.box(-w / 2 + 0.4 + 0.8 * k, 0, 0.23, 0.06, 7.2, 0.03, tone(wall, 0.78))
    m.box(0, 5.7, 0.3, w * 0.72, 1.3, 0.12, "3a2418")
    write(m, name, 0, 5.98, 0.38, 0.75, "f0c860")
    m.box(0, -0.1, 1.7, w + 0.4, 0.35, 3.2, tone(wall, 0.72)).quad((-w / 2 - 0.3, 3.9, 0.2), (w / 2 + 0.3, 3.9, 0.2), (w / 2 + 0.3, 3.3, 3.3), (-w / 2 - 0.3, 3.3, 3.3), tone(wall, 0.65))
    for x in np.linspace(-w / 2, w / 2, 5):
        m.box(x, 0.2, 3.1, 0.18, 3.2, 0.18, trim)
    for s in (-1, 1):
        m.box(s * 0.5, 0.9, 0.3, 0.85, 1.4, 0.1, "7a4a28")
        pane(m, s * w * 0.31, 1.0, 0.24, 1.9, 1.7, "ffd080", trim)
    return m.box(0, 0.2, 0.24, 2.0, 2.5, 0.04, "20140e")


@builder("structure")
def temple_ruin(n=6, h=8.0, stone="d8ccb0", moss="7a8a4a", seed=1):
    """Broken columns on a cracked floor, two still carrying their beam, drums lying about."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.5, 0, n * 2.6 + 2, 0.9, 7, tone(stone, 0.86)).box(0, 0.3, -0.4, n * 2.6, 0.4, 5.6, stone)
    for k in range(n):
        x = (k - (n - 1) / 2) * 2.6
        full = k in (1, 2)
        tall = h if full else h * rng.uniform(0.25, 0.8)
        for j in range(max(int(tall / 1.6), 1)):
            m.cyl(x, 0.7 + 1.6 * j, 0, 0.72, 0.68, 1.58, tone(stone, rng.uniform(0.9, 1.06)), 10)
        if full:
            top = 0.7 + 1.6 * int(tall / 1.6)
            m.cyl(x, top, 0, 0.75, 1.05, 0.5, stone, 10).box(x, top + 0.5, 0, 2.2, 0.35, 2.0, stone)
        m.ball(x + 0.6, 0.7, 0.7, 0.4, moss, 6, 0.4)
    m.box(-(n - 1) * 1.3 + 3.9, 0.7 + 1.6 * int(h / 1.6) + 0.85, 0, 5.2, 1.1, 1.8, tone(stone, 0.95))
    for k in range(3):
        x = rng.uniform(-n, n)
        m.rod((x, 0.6, 3.6), (x + 1.7, 0.6, 4.0 + 0.3 * k), 0.7, 0.68, tone(stone, 0.93), 10)
    return m


@builder("rock")
def knoll(r=11.0, h=5.0, top="559a3a", leaf="5c9a3a", stones="8a857c", seed=1):
    """A soft green hillock of two or three humps that runs out into the land, trees on its crown and bushes and
    a few stones on its sides."""
    from plants import bush, tree
    m, rng = Mesh(), rng_of(seed)
    humps = [(0.0, 0.0, r * 0.62, h)]  # x, z, how far it reaches, how high
    for k in range(int(rng.integers(1, 3))):
        a = rng.uniform(0, TURN)
        humps.append((math.cos(a) * r * 0.42, math.sin(a) * r * 0.34, r * rng.uniform(0.4, 0.52), h * rng.uniform(0.45, 0.65)))

    def lie(x, z):
        return max(high * math.exp(-1.6 * (math.hypot(x - u, z - v) / reach) ** 2) for u, v, reach, high in humps)
    sides, bands = 22, 8
    foot = 1 + 0.12 * np.convolve(np.tile(rng.uniform(-1, 1, sides), 3), [0.25, 0.5, 0.25], "same")[sides:2 * sides]
    grid = [[(0.0, lie(0, 0), 0.0)] * sides]
    for j in range(1, bands + 1):
        ring = [(r * j / bands * foot[i] * math.cos(i * TURN / sides), r * j / bands * foot[i] * math.sin(i * TURN / sides)) for i in range(sides)]
        grid.append([(x, lie(x, z) - 0.9 * (j / bands) ** 4 * (1 + 0.12 * h), z) for x, z in ring])
    skin = [t for j in range(bands) for i in range(sides) for k in [(i + 1) % sides]
            for t in ([grid[j][i], grid[j + 1][k], grid[j + 1][i]], [grid[j][i], grid[j][k], grid[j + 1][k]])]
    m.solid(skin, (0, -4 * r, 0), top)
    for k, (u, v, _, high) in enumerate(humps):  # the tallest hump has the great tree
        tall = h * (1.7 if k == 0 else 1.0) * rng.uniform(0.9, 1.1)
        m.add(tree(tall, tall * 0.42, tone(leaf, 1.0 + 0.08 * k), seed=seed + k), (u, lie(u, v) - 0.15, v))
    for k in range(6):
        a, out = rng.uniform(0, TURN), r * rng.uniform(0.3, 0.72)
        x, z = math.cos(a) * out, math.sin(a) * out
        if k < 4:
            m.add(bush(r * rng.uniform(0.045, 0.075), tone(leaf, 0.85), 2, seed=seed + k), (x, lie(x, z) - 0.2, z))
        else:
            m.rock(x, lie(x, z) - 0.3, z, r * rng.uniform(0.05, 0.08), stones, 0.7, seed + k, bands=3, sides=7)
    return m


@builder("building")
def dome_city(n=4, r=5.0, shell="d8dce8", glow="40e8f8", seed=1):
    """Houses of a time to come: smooth domes and a needle, bands of light round them."""
    m = Mesh()
    for k in range(n):
        x, s = (k - (n - 1) / 2) * r * 1.7, r * (1.0, 0.7, 0.85, 0.6)[k % 4]
        z = -r * 0.5 * (k % 2)
        m.cyl(x, -0.3, z, s * 1.05, s, s * 0.5, tone(shell, 0.7), 16).dome(x, s * 0.45, z, s, shell, s * 0.95, 16, 5)
        for y, q in ((0.5, 1.02), (0.95, 0.88)):
            m.tube([(x + math.cos(a) * s * q, s * y, z + math.sin(a) * s * q) for a in np.linspace(0, TURN, 17)], 0.14, glow, 4)
    m.rings(r * 0.3, -r * 1.2, [(-0.3, r * 0.34), (r * 1.8, r * 0.12), (r * 3.4, r * 0.06), (r * 4.2, 0)], shell, 10).cyl(r * 0.3, r * 2.5, -r * 1.2, r * 0.55, r * 0.75, 0.5, tone(shell, 0.8), 14).cyl(r * 0.3, r * 2.6, -r * 1.2, r * 0.78, r * 0.78, 0.18, "ff4aa0", 14)
    return m
