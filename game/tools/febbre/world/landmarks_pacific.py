"""Makers for the places of Australia, New Zealand and Antarctica."""
import math

import numpy as np

from animals import person
from buildings import pane
from kit import Mesh, blend, builder, rng_of, tone
from landmarks_asia import ring
from landmarks_europe_africa import cut_cliff, disc
from monuments import write
from plants import tree
from waters import falling

TURN = 2 * math.pi


# ---------------------------------------------------------------- Australia

@builder("monument")
def timber_arch(w=15.0, h=7.5, wood="8a6440", text="GREAT OCEAN ROAD", seed=1):
    """The road's memorial gate: log posts on stone feet, a double beam of logs with the name on a board."""
    m = Mesh()
    for s in (-1, 1):
        x = s * w / 2
        m.bevel_box(x, -0.3, 0, 2.6, 2.4, 2.4, "9a9284", 0.2)
        for k in range(4):
            m.box(x, 0.2 + 0.5 * k, 1.21, 2.3, 0.08, 0.06, "726a5e")
        for dx in (-0.6, 0.6):
            m.rod((x + dx, 1.9, 0), (x + dx, h, 0), 0.34, 0.3, wood, 9)
        m.rod((x - 0.6, h * 0.55, 0), (x - s * 2.8, h - 0.3, 0), 0.2, 0.2, tone(wood, 0.85), 7)
    for y in (h, h + 1.7):
        m.rod((-w / 2 - 1.8, y, 0), (w / 2 + 1.8, y, 0), 0.36, 0.34, tone(wood, 1.08), 9)
    for x in np.linspace(-w * 0.45, w * 0.45, 7):
        m.rod((x, h + 0.2, 0), (x, h + 1.6, 0), 0.17, 0.17, tone(wood, 0.8), 6)
    m.box(0, h + 0.34, 0.42, w * 0.86, 1.05, 0.16, "3a2a1c").box(0, h + 0.34, -0.42, w * 0.86, 1.05, 0.16, "3a2a1c")
    write(m, text, 0, h + 0.6, 0.53, 0.55, "f4e8c8")
    return m


@builder("animal")
def koala(h=5.0, fur="9a9a9c", bark="d0c4b0", leaf="6a8a58", n=2, seed=1):
    """Koalas hugging the forks of a gum tree."""
    m = Mesh()
    m.tube([(0, -0.3, 0), (0.1, h * 0.45, 0), (0, h, 0)], [0.36, 0.28, 0.2], bark, 8)
    for s, y, out in ((-1, 0.55, 0.42), (1, 0.75, 0.48)):
        m.tube([(0, h * y, 0), (s * h * out * 0.6, h * (y + 0.2), 0), (s * h * out, h * (y + 0.42), 0)], [0.2, 0.14, 0.06], bark, 6)
    for k, (x, y, z, r) in enumerate(((-0.45, 1.05, 0, 0.27), (0.5, 1.22, 0, 0.29), (0, 1.3, 0.15, 0.26), (0.05, 1.12, -0.2, 0.25))):
        m.ball(x * h, y * h, z * h, r * h, tone(leaf, 0.86 + 0.09 * k), 9, 0.62, 0.22, seed + k)
    for k in range(n):
        one = Mesh()
        one.tube([(0, 0, 0.36), (0, 0.38, 0.42), (0, 0.72, 0.36)], [0.26, 0.31, 0.22], fur, 9).tube([(0, 0.1, 0.56), (0, 0.5, 0.66)], [0.14, 0.13], "e4e2de", 7)
        one.ball(0, 1.0, 0.42, 0.29, tone(fur, 1.06), 10, 0.92).ball(0, 0.96, 0.7, 0.085, "1e1c1e", 7, 1.35)
        for s in (-1, 1):
            one.ball(s * 0.3, 1.2, 0.36, 0.16, tone(fur, 0.94), 8).ball(s * 0.31, 1.2, 0.46, 0.09, "e8d8d4", 7).ball(s * 0.12, 1.07, 0.67, 0.035, "141214", 5)
            one.tube([(s * 0.22, 0.62, 0.36), (s * 0.36, 0.72, 0.1), (s * 0.18, 0.84, -0.14)], [0.11, 0.1, 0.07], tone(fur, 0.9), 6).tube([(s * 0.22, 0.12, 0.38), (s * 0.4, 0.26, 0.14), (s * 0.2, 0.12, -0.1)], [0.14, 0.12, 0.07], tone(fur, 0.88), 6)
        m.add(one, (0.04, h * (0.28 + 0.3 * k), 0), (0.35, -0.7)[k % 2], 1 - 0.18 * k)
    return m


@builder("plant")
def gum_giant(h=42.0, bark="d8cfc0", foot="7a5a40", leaf="5a7a48", seed=1):
    """A mountain ash: a smooth pale trunk straight up out of a rough brown foot, ribbons of bark, a small high crown."""
    m, rng = Mesh(), rng_of(seed)
    r = h * 0.032
    m.rings(0, 0, [(-0.4, r * 1.7), (h * 0.05, r * 1.15), (h * 0.18, r)], foot, 10, 0.1, seed)
    m.tube([(0, h * 0.17, 0), (0.1, h * 0.45, 0), (0, h * 0.72, 0.1), (0.2, h * 0.88, 0)], [r, r * 0.86, r * 0.62, r * 0.3], bark, 10)
    for k in range(7):
        a = k * 0.9
        y = h * rng.uniform(0.2, 0.42)
        m.tube([(math.cos(a) * r, y, math.sin(a) * r), (math.cos(a) * r * 1.35, y - h * 0.05, math.sin(a) * r * 1.35), (math.cos(a) * r * 1.1, y - h * 0.11, math.sin(a) * r * 1.1)], [0.12, 0.1, 0.02], tone(foot, 1.2), 4)
    for k in range(8):
        a, y, out = k * 2.4, h * rng.uniform(0.66, 0.9), h * rng.uniform(0.07, 0.14)
        tip = (math.cos(a) * out, y + h * 0.07, math.sin(a) * out)
        m.tube([(0, y - h * 0.05, 0), tip], [r * 0.3, r * 0.1], bark, 5)
        m.ball(tip[0], tip[1], tip[2], h * rng.uniform(0.055, 0.085), tone(leaf, rng.uniform(0.85, 1.2)), 8, 0.6, 0.22, seed + k)
    return m.ball(0.2, h * 0.94, 0, h * 0.085, tone(leaf, 1.1), 9, 0.65, 0.22, seed + 20)


@builder("plant")
def tree_fern(n=3, h=5.0, spread=4.0, leaf="4a8a3a", under=None, trunk="4a3426", seed=1):
    """Tree ferns: a shaggy dark stem under a wheel of arching feathered fronds; `under` colours their backs
    (New Zealand's silver fern)."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = 0 if n == 1 else -spread + 2 * spread * k / (n - 1), rng.uniform(-1, 1)
        tall = h * rng.uniform(0.7, 1.05)
        m.rings(x, z, [(-0.2, 0.34), (tall * 0.3, 0.24), (tall * 0.7, 0.2), (tall, 0.26)], tone(trunk, rng.uniform(0.9, 1.1)), 8, 0.16, seed + k)
        for j in range(11):
            a = j * TURN / 11 + rng.uniform(-0.12, 0.12)
            way, side = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
            reach = tall * 0.52
            spine = [np.array([x, tall, z]) + way * reach * t + np.array([0, tall * (0.62 * t - 0.72 * t * t), 0]) for t in (0, 0.35, 0.7, 1.0)]
            wide = [0.04, 0.42, 0.34, 0.0]
            c = tone(leaf, rng.uniform(0.85, 1.2))
            for i in range(3):
                for s in (-1, 1):
                    droop = np.array([0, -0.16, 0])
                    p, q = spine[i], spine[i + 1]
                    u, v = p + side * s * wide[i] + droop * (i > 0), q + side * s * wide[i + 1] + droop * (i < 2)
                    m.solid([[p, q, v], [p, v, u]], (p + q) / 2 - [0, 9, 0], c).solid([[p, q, v], [p, v, u]], (p + q) / 2 + [0, 9, 0], under or tone(c, 0.72))
    return m


@builder("rock")
def sea_stacks(n=6, h=42.0, spread=75.0, rock=("d8b078", "c89a60", "e4c490"), top="8a9a58", water="2a8a9a", seed=1):
    """Limestone stacks standing in the surf, banded, undercut by the waves, white water at their feet."""
    m, rng = Mesh(), rng_of(seed)
    m.prism(ring(18, spread * 1.25, spread * 0.5), -0.6, 0.0, water)
    for k in range(n):
        x, z = -spread + 2 * spread * (k + 0.5) / n + rng.uniform(-4, 4), rng.uniform(-0.3, 0.2) * spread
        tall, r = h * rng.uniform(0.5, 1.0), h * rng.uniform(0.16, 0.24)
        shape = [(-0.5, r * 0.86), (tall * 0.09, r * 0.84), (tall * 0.17, r * 1.08), (tall * 0.4, r * 1.0), (tall * 0.62, r * 0.84), (tall * 0.84, r * 0.72), (tall * 0.96, r * 0.52), (tall, 0.0)]
        m.rings(x, z, shape, [tone(rock[1], 0.72)] + [tone(rock[j % 3], rng.uniform(0.92, 1.06)) for j in range(5)] + [top], 10, 0.13, seed + k)
        for j in range(9):
            a = j * TURN / 9
            m.ball(x + math.cos(a) * r * 1.2, 0, z + math.sin(a) * r * 1.2, r * rng.uniform(0.18, 0.32), "f4f8f8", 6, 0.35, 0.2, j)
    return m


@builder("rock")
def london_arch(h=30.0, rock=("d8b078", "c89a60", "e4c490"), top="8a9a58", water="2a8a9a", seed=1):
    """A broken headland cut off in the sea: a thick slab of banded rock with one arch through it."""
    m, rng = Mesh(), rng_of(seed)
    m.prism(ring(18, h * 2.1, h * 0.9), -0.6, 0.0, water)
    d, span = h * 0.55, h * 0.72
    rows = (0.0, 0.2, 0.42, 0.62, 0.82, 1.0)
    for s in (-1, 1):
        x, w = s * (span / 2 + h * 0.3), h * 0.6
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            grow = 1 + 0.05 * math.sin(i * 2.3 + s)
            m.prism([(x - w / 2 * grow, -d / 2 * grow), (x + w / 2 * grow, -d / 2 * grow), (x + w / 2 * grow, d / 2 * grow), (x - w / 2 * grow, d / 2 * grow)], h * a - 0.5 * (i == 0), h * b, tone(rock[i % 3], rng.uniform(0.94, 1.05)), inset=0.97)
    m.arch(0, h * 0.42, 0, span + 0.4, h * 0.2, h * 0.16, d * 0.98, rock[1], 9)
    m.box(0, h * 0.74, 0, span + 1.0, h * 0.26, d * 0.97, rock[2])
    m.box(0, h, 0, span + h * 1.14, h * 0.035, d * 0.94, top)
    for k in range(18):
        x = (k / 17 - 0.5) * h * 2.2
        m.ball(x, 0, d * 0.62 + rng.uniform(-0.5, 0.8), rng.uniform(0.9, 1.8), "f4f8f8", 6, 0.4, 0.2, k)
    return m


@builder("animal")
def kangaroos(n=4, spread=6.0, fur="b8784a", seed=1):
    """Red kangaroos: big back legs and tail, small arms, tall ears, some up to look, some leaping."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        one, hop = Mesh(), k % 3 == 1
        c = tone(fur, rng.uniform(0.88, 1.12))
        body = [(0, 0.75, -0.25), (0, 0.95, 0.0), (0, 1.3, 0.14), (0, 1.62, 0.24)] if not hop else [(0, 1.0, -0.4), (0, 1.15, -0.08), (0, 1.35, 0.3), (0, 1.55, 0.58)]
        one.tube(body, [0.3, 0.34, 0.22, 0.12], c, 9)
        hx = np.array(body[-1]) + [0, 0.16, 0.08]
        one.ball(*hx, 0.14, tone(c, 1.05), 8).tube([hx + [0, -0.01, 0.06], hx + [0, -0.07, 0.27]], [0.11, 0.055], tone(c, 1.1), 6).ball(*(hx + [0, -0.06, 0.3]), 0.04, "1e1614", 5)
        for s in (-1, 1):
            one.tube([hx + [s * 0.08, 0.1, -0.02], hx + [s * 0.13, 0.26, -0.03], hx + [s * 0.12, 0.38, -0.03]], [0.04, 0.055, 0.01], tone(c, 0.9), 5).ball(*(hx + [s * 0.1, 0.03, 0.09]), 0.025, "120e0c", 4)
            arm = np.array(body[2])
            one.tube([arm + [s * 0.16, 0.05, 0.05], arm + [s * 0.2, -0.16, 0.2], arm + [s * 0.12, -0.24, 0.34]], [0.06, 0.045, 0.035], tone(c, 0.92), 5)
            hip = np.array(body[0])
            if hop:
                one.tube([hip + [s * 0.2, 0, 0.1], hip + [s * 0.24, -0.32, 0.05], hip + [s * 0.2, -0.5, -0.4], hip + [s * 0.2, -0.75, -0.55]], [0.22, 0.15, 0.07, 0.05], tone(c, 0.94), 7)
            else:
                one.tube([hip + [s * 0.2, 0.05, 0.05], hip + [s * 0.24, -0.25, 0.3], hip + [s * 0.2, -0.66, -0.1]], [0.24, 0.16, 0.06], tone(c, 0.94), 7).tube([(s * 0.2, 0.06, -0.35), (s * 0.2, 0.06, 0.3)], [0.05, 0.06], tone(c, 0.7), 5)
        tail = [(0, 0.72, -0.4), (0, 0.35, -0.85), (0, 0.08, -1.3), (0, 0.07, -1.7)] if not hop else [(0, 0.95, -0.6), (0, 0.85, -1.1), (0, 1.0, -1.6), (0, 1.15, -1.9)]
        one.tube(tail, [0.2, 0.13, 0.08, 0.03], c, 7).ball(0, body[1][1] - 0.08, body[1][2] + 0.2, 0.2, tone(c, 1.45), 7)
        m.add(one, (-spread + 2 * spread * (k + 0.5) / n, 0.35 if hop else 0, rng.uniform(-1.5, 1.5)), (1.2, 1.5, -1.0, 0.5)[k % 4], rng.uniform(0.85, 1.1))
    return m


@builder("vehicle")
def road_train(trailers=3, cab="c82a28", tank="d8dce0", seed=1):
    """An outback road train: a long-nosed truck with a bull bar and stacks, three steel trailers behind."""
    m = Mesh()
    m.bevel_box(0, 0.9, 0, 2.3, 1.7, 2.5, cab, 0.12).bevel_box(1.9, 0.9, 0, 1.7, 1.2, 1.9, cab, 0.15).bevel_box(-1.9, 0.9, 0, 1.6, 2.2, 2.5, tone(cab, 0.88), 0.12)
    m.box(0.55, 1.95, 0, 1.3, 0.6, 2.54, "2a3844").box(1.16, 1.95, 0, 0.1, 0.6, 2.1, "2a3844").box(2.78, 1.0, 0, 0.1, 0.95, 1.5, "c8ccd0")
    for z in (-0.95, -0.48, 0, 0.48, 0.95):
        m.rod((3.05, 0.45, z), (3.05, 1.95, z * 0.9), 0.06, 0.06, "e8ecee", 5)
    for y in (0.6, 1.25, 1.9):
        m.rod((3.05, y, -1.15), (3.05, y, 1.15), 0.07, 0.07, "e8ecee", 5)
    for z in (-1.38, 1.38):
        m.rod((-0.95, 1.0, z), (-0.95, 4.1, z), 0.11, 0.11, "e8ecee", 7).ball(2.72, 1.35, z * 0.55, 0.14, "fff4c8", 6)
    m.box(-1.0, 0.55, 0, 7, 0.3, 1.2, "2a2a2c").box(0.5, 2.6, 0, 1.6, 0.12, 2.2, tone(cab, 0.7))
    for j in range(5):
        m.ball(0.9, 2.78, -0.8 + 0.4 * j, 0.07, "ffb030", 5)

    def axle(x):
        for z in (-1.1, 1.1):
            m.rod((x, 0.5, z - 0.2), (x, 0.5, z + 0.2), 0.5, 0.5, "1c1c1e", 11).rod((x, 0.5, z + 0.2 * np.sign(z)), (x, 0.5, z + 0.24 * np.sign(z)), 0.24, 0.24, "c8ccd0", 8)
    for x in (2.0, -2.0, -3.1):
        axle(x)
    for k in range(trailers):
        x = -10.2 - 13.2 * k
        m.tube([(x - 5.9, 2.25, 0), (x - 5.6, 2.25, 0), (x + 5.6, 2.25, 0), (x + 5.9, 2.25, 0)], [0.75, 1.2, 1.2, 0.75], tank if k % 2 == 0 else tone(tank, 0.9), 12)
        for j in range(-2, 3):
            m.tube([(x + 2.4 * j, 2.25 + 1.23 * math.sin(a), 1.23 * math.cos(a)) for a in np.linspace(0, TURN, 13)], 0.05, tone(tank, 0.75), 4)
        m.box(x, 3.4, 0, 9.5, 0.1, 0.7, "8a8e94").box(x, 0.95, 0, 11, 0.25, 1.6, "2a2a2c").box(x, 1.7, 1.21, 5.0, 0.6, 0.04, cab)
        for dx in (-4.4, -3.3, 3.6, 4.7):
            axle(x + dx)
        m.rod((x + 5.5, 0.9, 0), (x + 7.2, 0.9, 0), 0.12, 0.12, "2a2a2c", 5)
    m.box(-10.2 - 13.2 * (trailers - 1) - 5.95, 1.0, 0, 0.1, 0.6, 2.4, "f8d020")
    write(back := Mesh(), "ROAD TRAIN", 0, 1.12, 0.03, 0.36, "141414")
    return m.add(back, (-10.2 - 13.2 * (trailers - 1) - 6.0, 0, 0), -math.pi / 2)


@builder("building")
def outback_pub(name="ROADHOUSE", wall="d8c4a0", roof="a84a34", seed=1):
    """A roadhouse in the red dust: iron roof, deep veranda, two fuel pumps, a water tank, a faded sign."""
    from things import car
    m = Mesh()
    m.box(0, -0.2, -4, 18, 3.8, 8, wall)
    for k in range(18):
        m.box(-8.5 + k, 0, 0.03, 0.05, 3.5, 0.05, tone(wall, 0.86))
    m.roof(0, 3.6, -4, 18.8, 8.8, 2.2, roof, True)
    m.quad((-9.4, 3.5, 0.3), (9.4, 3.5, 0.3), (9.4, 2.85, 3.4), (-9.4, 2.85, 3.4), tone(roof, 1.1)).quad((-9.4, 2.8, 3.4), (9.4, 2.8, 3.4), (9.4, 3.45, 0.3), (-9.4, 3.45, 0.3), "8a7a68")
    m.box(0, -0.1, 1.7, 18.6, 0.24, 3.4, "9a7a56")
    for x in np.linspace(-9, 9, 7):
        m.box(x, 0.1, 3.2, 0.16, 2.8, 0.16, "f0e8d8")
    pane(m, 0, 0.1, 0.03, 1.5, 2.4, "3a2c22", "f0e8d8")
    for x in (-6, -3, 3, 6):
        pane(m, x, 1.1, 0.03, 1.5, 1.3, "3a4c5a", "f0e8d8")
    m.box(0, 5.4, 0.4, 8.4, 1.5, 0.2, "f8f0dc").box(0, 5.2, 0.4, 0.2, 0.4, 0.2, "5a4a3a")
    write(m, name, 0, 5.75, 0.52, 0.85, "c83828")
    for x in (-4.5, 4.5):
        m.bevel_box(x, 0, 6.5, 0.75, 1.7, 0.55, "d83a2a", 0.06).box(x, 0.95, 6.8, 0.5, 0.45, 0.05, "f4f4ec").box(x, 1.7, 6.5, 0.85, 0.18, 0.65, "f4f4ec").tube([(x + 0.4, 1.2, 6.5), (x + 0.7, 0.5, 6.6), (x + 0.45, 0.9, 6.75)], 0.04, "1c1c1e", 5)
    m.box(0, -0.15, 6.5, 12, 0.3, 1.6, "b0a890")
    for x in (10.6, 13.0):
        for z in (-5.2, -2.8):
            m.box(x, 0, z, 0.18, 3.4, 0.18, "6a5a48")
    m.box(11.8, 3.3, -4, 3, 0.2, 3, "6a5a48").cyl(11.8, 3.5, -4, 1.4, 1.4, 2.1, "b8c0c4", 14).rings(11.8, -4, [(5.6, 1.5), (6.0, 0.0)], "98a0a4", 14)
    return m.add(car("e8e4d8", "van"), (-12.5, 0, 3), 0.5)


@builder("structure")
def wind_pump(h=11.0, steel="a8b0b4", vane="d84a34", seed=1):
    """A many-bladed wind pump on a lattice tower, its tail vane, a tank and a trough at its foot."""
    m = Mesh()
    top = 0.5
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.rod((sx * 1.5, -0.2, sz * 1.5), (sx * top * 0.5, h * 0.9, sz * top * 0.5), 0.08, 0.06, steel, 5)
    for j in range(5):
        f0, f1 = j / 5, (j + 1) / 5
        w0, w1 = 1.5 + (top * 0.5 - 1.5) * f0, 1.5 + (top * 0.5 - 1.5) * f1
        y0, y1 = h * 0.9 * f0, h * 0.9 * f1
        for a, b in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1))):
            m.rod((a[0] * w1, y1, a[1] * w1), (b[0] * w1, y1, b[1] * w1), 0.035, 0.035, steel, 3).rod((a[0] * w0, y0, a[1] * w0), (b[0] * w1, y1, b[1] * w1), 0.03, 0.03, steel, 3)
    c = np.array([0, h * 0.95, 0.7])
    m.rod(c - [0, 0, 0.9], c + [0, 0, 0.1], 0.14, 0.14, steel, 7).ball(*c, 0.24, tone(steel, 0.8), 7)
    r = h * 0.2
    for k in range(16):
        a = k * TURN / 16
        u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        q = [c + u * r * 0.32 - v * 0.09 * r, c + u * r - v * 0.17 * r + [0, 0, 0.09], c + u * r + v * 0.13 * r - [0, 0, 0.09], c + u * r * 0.32 + v * 0.07 * r]
        m.tris([[q[0], q[1], q[2]], [q[0], q[2], q[3]], [q[2], q[1], q[0]], [q[3], q[2], q[0]]], tone(steel, 1.0 + 0.12 * (k % 2)))
    for f in (0.42, 0.86):
        m.tube([c + [math.cos(a) * r * f, math.sin(a) * r * f, 0] for a in np.linspace(0, TURN, 17)], 0.03, steel, 3)
    m.rod(c - [0, 0, 0.8], c - [0, 0, 2.9], 0.05, 0.05, steel, 4)
    tail = [c + p for p in ((0, 0.05, -2.2), (0, 0.7, -3.6), (0, -0.7, -3.6))]
    m.tris([tail, tail[::-1]], vane)
    m.cyl(3.6, -0.1, -0.6, 1.7, 1.7, 2.0, "98a2a6", 14).cyl(3.6, 1.86, -0.6, 1.5, 1.5, 0.06, "3a8a9a", 12)
    return m.box(0.4, 0, 2.6, 3.2, 0.55, 0.9, "98a2a6").box(0.4, 0.5, 2.6, 2.9, 0.07, 0.66, "3a8a9a")


@builder("rock")
def termite_mounds(n=6, spread=7.0, h=3.4, clay="b8603c", seed=1):
    """Termite mounds: ribbed red towers like small cathedrals."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-2, 1.5), h * rng.uniform(0.45, 1.0)
        c = tone(clay, rng.uniform(0.88, 1.1))
        for j in range(5):
            a, out = j * TURN / 5 + rng.uniform(-0.3, 0.3), tall * (0.13 if j else 0)
            up = tall * (1.0 if j == 0 else rng.uniform(0.5, 0.86))
            m.rings(x + math.cos(a) * out, z + math.sin(a) * out, [(-0.2, tall * 0.2), (up * 0.35, tall * 0.16), (up * 0.75, tall * 0.09), (up, 0.0)], [tone(c, 0.88), c, tone(c, 1.12)], 7, 0.16, seed + 7 * k + j)
    return m


@builder("rock")
def red_monolith(length=300.0, h=62.0, stone=("b8502c", "a84424", "c86238"), seed=1):
    """The great red rock of the desert: one long smooth loaf, steep-sided, its top almost flat, fluted by rain."""
    m, rng = Mesh(), rng_of(seed)
    cols, rows = 40, 6
    d = length * 0.3
    levels = [(-0.02, 1.0), (0.22, 0.975), (0.5, 0.94), (0.75, 0.87), (0.91, 0.72), (0.99, 0.42)]
    loops = []
    for f, wide in levels:
        loop = []
        for k in range(cols):
            a = k * TURN / cols
            flute = 1 + (0.035 * math.sin(k * 2.9) + 0.02 * math.sin(k * 5.3 + 1)) * (1.2 - f)
            c, s = math.cos(a), math.sin(a)
            sag = 1 - 0.12 * max(c, 0) - 0.06 * math.sin(a * 2 + 1)
            sx, sz = np.sign(c) * abs(c) ** 0.72, np.sign(s) * abs(s) ** 0.8
            loop.append(np.array([sx * length / 2 * wide * flute, h * f * sag, sz * d / 2 * wide * flute]))
        loops.append(loop)
    centre = np.array([0, h * 0.4, 0])
    for j in range(rows - 1):
        for k in range(cols):
            q = (k + 1) % cols
            a, b, c, e = loops[j][k], loops[j][q], loops[j + 1][q], loops[j + 1][k]
            m.solid([[a, b, c], [a, c, e]], centre, tone(stone[(k // 2) % 3], rng.uniform(0.95, 1.05) * (0.88 + 0.05 * j)))
    top = np.array([-length * 0.04, h, 0])
    for k in range(cols):
        m.solid([[loops[-1][k], loops[-1][(k + 1) % cols], top]], centre, tone(stone[2], 1.05))
    return m


@builder("rock")
def red_domes(n=9, spread=130.0, h=75.0, stone=("b8583a", "a84a2e", "c46a48"), seed=1):
    """Kata Tjuta: a crowd of huge rounded red domes with deep valleys between."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x = -spread + 2 * spread * (k + 0.5) / n + rng.uniform(-6, 6)
        z, tall = rng.uniform(-0.3, 0.2) * spread, h * (1.0 - 0.5 * abs(k - n * 0.38) / n) * rng.uniform(0.75, 1.05)
        r, c = tall * rng.uniform(0.42, 0.56), stone[k % 3]
        m.rings(x, z, [(-1, r * 1.05), (tall * 0.3, r * 1.02), (tall * 0.58, r * 0.92), (tall * 0.8, r * 0.7), (tall * 0.94, r * 0.38), (tall, 0.0)], [tone(c, f) for f in (0.86, 0.94, 1.0, 1.07, 1.12)], 13, 0.05, seed + k)
    return m


@builder("structure")
def sea_pool(w=26.0, d=13.0, seed=1):
    """The ocean pool under the cliffs: white walls with waves breaking over the edge, swimmers, a white club above."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.6, 1, w * 1.6, 0.6, d * 2, "2a8aa0").box(0, -0.4, 0, w, 1.4, d, "f0f2ee").box(0, 0.92, 0, w - 1.2, 0.1, d - 1.2, "48c0d0")
    for k in range(7):
        m.box(-w / 2 + 3.2 + 3.3 * k, 1.0, 0, 0.16, 0.03, d - 1.6, "2a7a98")
    m.box(-w / 2 - 3.0, -0.4, -1, 4.6, 1.4, d - 2, "f0f2ee").box(-w / 2 - 3.0, 0.92, -1, 3.8, 0.1, d - 3, "48c0d0")
    for k in range(5):
        x, z = rng.uniform(-0.42, 0.42) * w, rng.uniform(-0.35, 0.35) * d
        m.ball(x, 1.12, z, 0.17, "d8a078", 7).rod((x, 1.05, z), (x + 0.7, 1.1, z + 0.3), 0.07, 0.05, "d8a078", 5)
        m.ball(x + 0.1, 1.2, z, 0.16, ("e84a3a", "f0c030", "3a5ac0")[k % 3], 6, 0.7)
    for k in range(22):
        x = -w * 0.62 + w * 1.24 * k / 21
        m.ball(x, rng.uniform(0.2, 1.1), d / 2 + rng.uniform(0, 1.2), rng.uniform(0.5, 1.1), "f8fcfc", 6, 0.8, 0.25, k)
    cut_cliff(m, w * 1.5, 8.5, "c8a878", seed, -d * 0.55)
    m.box(1, 6.5, -d * 0.62, w * 0.85, 7, 7, "f8f8f4")
    for y in (8, 11):
        m.box(1, y, -d * 0.62 + 3.55, w * 0.8, 1.7, 0.12, "3a5a70")
        for k in range(9):
            m.box(1 - w * 0.4 + w * 0.1 * k, y, -d * 0.62 + 3.62, 0.24, 1.7, 0.1, "f8f8f4")
    m.box(1, 10.2, -d * 0.62 + 4.1, w * 0.85, 0.16, 1.6, "e8ecea").box(1, 13.5, -d * 0.62, w * 0.88, 0.3, 7.6, "e8ecea")
    write(m, "ICEBERGS", 1, 13.95, -d * 0.62 + 3.6, 1.1, "2a5a9a")
    return m


@builder("monument")
def laughing_gate(h=17.0, seed=1):
    """A funfair gate: a huge laughing face with a wide open mouth to walk through, between two striped towers
    with scaled spires, lights all round."""
    m = Mesh()
    r = h * 0.3
    face = [(r * 1.05 * math.cos(a), h * 0.56 + r * 1.2 * math.sin(a)) for a in np.linspace(0, TURN, 21)[:-1]]
    m.plate(face, 0, 1.6, "f8d8a8")
    m.plate([(p[0] * 1.14, h * 0.56 + (p[1] - h * 0.56) * 1.12) for p in face], -0.6, 1.0, "f0b030")
    for k in range(20):
        p = face[k]
        m.ball(p[0] * 1.08, h * 0.56 + (p[1] - h * 0.56) * 1.06, 0.3, 0.2, "fff4b0", 5)
    m.plate([(r * 0.72 * math.cos(a), h * 0.42 + (r * 0.62 if math.sin(a) < 0 else r * 0.12) * math.sin(a) - 0.1) for a in np.linspace(0, TURN, 17)[:-1]], 0.75, 0.3, "a01828")
    m.box(0, 0, 0.7, r * 1.15, h * 0.4, 0.5, "2a1420").box(0, h * 0.4 - 0.15, 0.95, r * 1.15, r * 0.14, 0.2, "f8f8f4")
    for s in (-1, 1):
        x = s * r * 0.42
        m.ball(x, h * 0.68, 0.75, r * 0.24, "f8f8f4", 10, 1.15).ball(x + 0.1, h * 0.675, 0.75 + r * 0.17, r * 0.13, "2a6ac0", 8).ball(x + 0.1, h * 0.675, 0.75 + r * 0.27, r * 0.06, "101014", 6)
        m.tube([(x - r * 0.26, h * 0.77, 0.9), (x, h * 0.82, 1.0), (x + r * 0.26, h * 0.77, 0.9)], 0.17, "8a3a1c", 6).ball(s * r * 0.68, h * 0.53, 0.75, r * 0.2, "f09080", 9, 0.8)
        for k in range(3):
            m.ball(s * r * (0.3 + 0.32 * k), h * 0.56 + r * (1.3 - 0.14 * k * k), 0.2, r * 0.27, "e86a20", 8, 0.8)
        tx = s * h * 0.52
        for k in range(6):
            m.cyl(tx, k * h * 0.11 - 0.2 * (k == 0), 0, h * 0.09, h * 0.09, h * 0.11, "f8f0e0" if k % 2 else "3a8ac0", 12)
        m.cyl(tx, h * 0.66, 0, h * 0.115, h * 0.115, 0.4, "f0b030", 12)
        m.rings(tx, 0, [(h * 0.68, h * 0.105), (h * 0.78, h * 0.085), (h * 0.9, h * 0.05), (h * 1.05, h * 0.02), (h * 1.2, 0)], ["3ab0a0", "f0b030", "3ab0a0", "f0b030"], 12)
        for k in range(10):
            a = k * TURN / 10
            m.ball(tx + math.cos(a) * h * 0.118, h * 0.67, math.sin(a) * h * 0.118, 0.16, "fff4b0", 5)
        m.box(s * h * 0.36, 0, -0.4, h * 0.2, h * 0.36, 0.8, "3a8ac0").box(s * h * 0.36, h * 0.36, -0.4, h * 0.22, 0.4, 1.0, "f0b030")
    m.ball(0, h * 0.585, 1.05, r * 0.17, "f0a080", 8)
    return m


def shell(m, x, z, length, h, wide, colour, rim, yaw):
    """One pointed roof shell of the opera house, open to its front (+z before `yaw`)."""
    one = Mesh()
    n, rows = 6, 6
    for s in (-1, 1):
        grid = []
        for j in range(rows + 1):
            v = j / rows
            row = []
            for i in range(n + 1):
                u = i / n
                back = -length * (1 - u) * math.cos(v * math.pi / 2) ** 0.8
                y = h * math.sin(v * math.pi / 2) * (0.32 + 0.68 * u ** 0.8)
                row.append(np.array([s * wide / 2 * math.cos(v * math.pi / 2) ** 0.9 * (0.25 + 0.75 * u ** 0.6), y, back + length * 0.4 * v * u]))
            grid.append(row)
        for j in range(rows):
            for i in range(n):
                a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
                inside = (0, h * 0.15, -length * 0.3)
                one.solid([[a, b, c], [a, c, d]], inside, tone(colour, 0.96 + 0.04 * ((i + j) % 2)))
                one.solid([[a, b, c], [a, c, d]], np.array([s * wide * 3, h * 2, -length * 0.3]), tone(colour, 0.7))
        one.tube([grid[j][n] for j in range(rows + 1)], wide * 0.022, rim, 5)
        for j in range(rows - 1):
            a, b = grid[j][n] * [0.96, 0.97, 1] - [0, 0, length * 0.12], grid[j + 1][n] * [0.96, 0.97, 1] - [0, 0, length * 0.12]
            one.solid([[a, b, [0, b[1], b[2]]], [a, [0, b[1], b[2]], [0, a[1], a[2]]]], (0, 0, -length * 3), "5a4a48")
    m.add(one, (x, 0, z), yaw)


@builder("building")
def sails(length=120.0, white="f8f6ee", base="c8a898", water="2a6a9a", seed=1):
    """The opera house: two rows of white shells opening towards the water on a wide stepped base."""
    m = Mesh()
    m.box(0, -0.8, 0, length * 1.35, 0.6, length * 0.75, water).prism([(-length * 0.5, -length * 0.24), (length * 0.46, -length * 0.24), (length * 0.54, 0), (length * 0.46, length * 0.24), (-length * 0.5, length * 0.24)], -0.6, length * 0.065, base, inset=0.97)
    for k in range(5):
        m.box(-length * 0.5 - 1.6 * (5 - k), -0.4, 0, 1.7, length * 0.065 * (k + 1) / 5, length * 0.42, tone(base, 1.05 + 0.02 * k))
    m.box(0, length * 0.03, length * 0.236, length * 0.86, length * 0.012, 0.6, "3a3034")
    top = Mesh()
    for z, k in ((-length * 0.11, 1.0), (length * 0.11, 0.86)):
        for x, size, yaw in ((0.3, 0.8, 1), (0.13, 1.0, 1), (-0.05, 1.12, 1), (-0.22, 0.6, -1)):
            shell(top, x * length, z, length * 0.21 * size * k, length * 0.27 * size * k, length * 0.17 * size * k, white, "e8dcc8", yaw * math.pi / 2)
    shell(top, -length * 0.38, length * 0.15, length * 0.09, length * 0.1, length * 0.08, white, "e8dcc8", math.pi / 2)
    return m.add(top, (0, length * 0.065, 0))


# ---------------------------------------------------------------- New Zealand

@builder("structure")
def road_portal(rock="7a7a76", w=11.0, h=6.5, seed=1):
    """The rough mouth of a tunnel blasted through a mountain wall, waterfalls on the rock, a light by the road."""
    m, rng = Mesh(), rng_of(seed)
    cut_cliff(m, w * 3.2, h * 4.2, rock, seed, -2.0)
    m.box(0, -0.3, -0.6, w * 1.35, h * 1.3, 2.4, tone(rock, 0.8))
    m.box(0, 0, 0.66, w * 0.82, h * 0.6, 0.12, "121214")
    disc(m, 0, h * 0.6, 0.66, w * 0.41, "121214", 0.12, 18)
    m.arch(0, h * 0.6, 0.9, w * 0.82, w * 0.41, 0.9, 1.0, "a8a69e", 13).box(-w * 0.46, 0, 0.9, 0.9, h * 0.6, 1.0, "a8a69e").box(w * 0.46, 0, 0.9, 0.9, h * 0.6, 1.0, "a8a69e")
    for x in (-w * 1.15, w * 0.95):
        falling(m, [(x, h * 4.0, 1.2, 0.1), (x + 0.3, h * 2.5, 2.6, 0.3), (x - 0.2, h * 1.1, 3.0, 0.4), (x, 0, 3.6, 1.0)], [1.0, 1.4, 1.7, 2.3], 6)
        m.plume(x, 0.1, 4.0, 1.6, 0.6, "eef6f8", 2)
    m.box(w * 0.66, 0, 3, 0.16, 3.4, 0.16, "4a4e52").box(w * 0.66, 3.2, 3.1, 0.55, 1.3, 0.35, "1c1c1e").ball(w * 0.66, 4.15, 3.3, 0.17, "ff4030", 6).ball(w * 0.66, 3.55, 3.3, 0.17, "2a5a34", 6)
    for k in range(8):
        m.rock(rng.uniform(-1.4, 1.4) * w, -0.4, rng.uniform(3, 6) if k % 2 else 4, rng.uniform(0.7, 1.4), rock, 0.7, k, bands=2, sides=7)
    return m


@builder("animal")
def keas(n=4, spread=2.6, body="5a7a3a", rail=True, seed=1):
    """Keas: big olive parrots with hooked beaks and orange under the wing, cheeky on a rail; one is flapping."""
    m = Mesh()
    if rail:
        m.rod((-spread - 1, 0.95, 0), (spread + 1, 0.95, 0), 0.11, 0.11, "8a6a48", 7)
        for x in (-spread - 0.6, 0, spread + 0.6):
            m.box(x, -0.2, 0, 0.24, 1.2, 0.24, "7a5a3c")
    for k in range(n):
        one = Mesh()
        one.tube([(0, 0.18, -0.24), (0, 0.32, -0.04), (0, 0.52, 0.06), (0, 0.66, 0.1)], [0.1, 0.18, 0.13, 0.1], body, 8).ball(0, 0.74, 0.12, 0.125, tone(body, 1.1), 8)
        one.tube([(0, 0.76, 0.22), (0, 0.72, 0.34), (0, 0.6, 0.36)], [0.05, 0.035, 0.006], "3a3a38", 6).tube([(0, 0.2, -0.26), (0, 0.08, -0.62)], [0.09, 0.05], tone(body, 0.75), 5)
        for s in (-1, 1):
            one.ball(s * 0.09, 0.78, 0.2, 0.026, "101010", 4).rod((s * 0.07, 0, 0), (s * 0.07, 0.2, 0), 0.026, 0.03, "4a4a44", 4)
            if k == 1:
                a, b, c, d = (s * 0.1, 0.5, 0.06), (s * 0.55, 0.8, 0.02), (s * 0.9, 0.72, -0.14), (s * 0.2, 0.28, -0.16)
                for f in (1, -1):
                    m_col = "e87a28" if f < 0 else tone(body, 0.9)
                    one.solid([[a, b, d], [b, c, d]], (0, 0.5, -9 * f), m_col)
            else:
                one.tube([(s * 0.15, 0.5, 0.06), (s * 0.2, 0.34, -0.08), (s * 0.1, 0.16, -0.36)], [0.05, 0.1, 0.03], tone(body, 0.82), 6)
        m.add(one, (-spread + 2 * spread * k / max(n - 1, 1), 1.05 if rail else 0, 0), (0.4, -0.2, 0.9, -0.7)[k % 4], 1.35)
    return m


@builder("furniture")
def give_way_bridge(seed=1):
    """One-lane bridge sign: a big black arrow up, a small red one down."""
    m = Mesh()
    m.cyl(0, -0.2, 0, 0.07, 0.07, 2.2, "a8acb0", 6).box(0, 1.6, 0.08, 1.5, 1.9, 0.08, "f8f8f4")
    for x in (-0.79, 0.79):
        m.box(x, 1.55, 0.08, 0.07, 2.0, 0.09, "2a6ac0")
    m.box(0, 1.55, 0.08, 1.6, 0.07, 0.09, "2a6ac0").box(0, 3.48, 0.08, 1.6, 0.07, 0.09, "2a6ac0")
    m.box(-0.34, 1.85, 0.14, 0.24, 0.95, 0.03, "141416").plate([(-0.68, 2.75), (0.0, 2.75), (-0.34, 3.25)], 0.14, 0.03, "141416")
    return m.box(0.4, 2.3, 0.14, 0.13, 0.7, 0.03, "d82a28").plate([(0.18, 2.32), (0.4, 1.95), (0.62, 2.32)], 0.14, 0.03, "d82a28")


@builder("building")
def star_domes(n=3, spread=13.0, white="f0f2f4", seed=1):
    """An observatory on a bare hill: white drums with round domes, a slit open in each, a telescope in one."""
    m = Mesh()
    for k in range(n):
        x, r, z = (k - (n - 1) / 2) * spread, (3.6, 5.2, 4.2)[k % 3], -2.5 * (k % 2)
        one = Mesh()
        one.cyl(0, -0.3, 0, r, r, r * 0.85, white, 16).cyl(0, r * 0.8, 0, r * 1.07, r * 1.07, 0.35, "b8bec4", 16)
        one.dome(0, r * 0.88, 0, r * 1.02, tone(white, 0.97), r * 0.98, 16, 5)
        for j in range(9):
            a, b = 0.12 + 0.16 * j, 0.12 + 0.16 * (j + 1)
            p = lambda t, s: (s * r * 0.17, r * 0.88 + r * 1.0 * math.sin(t), r * 1.05 * math.cos(t))
            one.quad(p(a, -1), p(a, 1), p(b, 1), p(b, -1), "1a2230")
            for s in (-1, 1):
                one.rod(p(a, s * 1.15), p(b, s * 1.15), 0.09, 0.09, "b8bec4", 4)
        if k == 1:
            one.rod((0, r * 1.2, 0), (0, r * 1.75, r * 1.35), r * 0.13, r * 0.13, "3a4450", 9)
        one.box(0, 0, r - 0.02, 1.2, 2.2, 0.2, "4a5a68")
        m.add(one, (x, 0, z), 0.3 * (1 - k))
    return m


@builder("animal")
def black_swans(n=5, spread=6.0, colour="26262a", beak="d83028", seed=1):
    """Black swans on the water, red beaks, one with its neck down, grey young behind."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        young, one = k >= n - 2, Mesh()
        c = "a8a49c" if young else tone(colour, rng.uniform(0.9, 1.25))
        one.tube([(0, 0.24, -0.72), (0, 0.24, -0.35), (0, 0.24, 0.12), (0, 0.32, 0.46)], [0.06, 0.29, 0.33, 0.16], c, 9)
        for s in (-1, 1):
            one.tube([(s * 0.2, 0.42, 0.26), (s * 0.29, 0.46, -0.16), (s * 0.12, 0.54, -0.68)], [0.08, 0.18, 0.02], tone(c, 1.35), 6)
        neck = [(0, 0.34, 0.42), (0, 0.66, 0.62), (0, 1.0, 0.5), (0, 1.2, 0.58), (0, 1.16, 0.74)] if k != 1 else [(0, 0.34, 0.42), (0, 0.66, 0.66), (0, 0.6, 0.95), (0, 0.3, 1.02), (0, 0.16, 1.04)]
        one.tube(neck, [0.14, 0.085, 0.07, 0.08, 0.07], c, 7)
        h = np.array(neck[-1])
        way = np.array([0, -0.06, 0.2]) if k != 1 else np.array([0, -0.18, 0.04])
        one.rod(h, h + way, 0.05, 0.02, "4a4a48" if young else beak, 6).ball(*(h + way * 0.7), 0.036, "f4f4f0" if not young else "4a4a48", 5)
        m.add(one, (-spread + 2 * spread * (k + 0.5) / n, 0, rng.uniform(-2, 2)), rng.uniform(-1.4, 1.4), 0.62 if young else 1.25)
    return m


@builder("vehicle")
def paddle_boat(length=32.0, hull="f4f4f0", trim="c83028", seed=1):
    """A paddle steamer: two white decks with fretted rails, a red stern wheel, twin black funnels, bunting."""
    m = Mesh()
    w = length * 0.2
    plan = [(-length * 0.42, -w / 2), (length * 0.3, -w / 2), (length * 0.5, 0), (length * 0.3, w / 2), (-length * 0.42, w / 2)]
    m.prism(plan, 0, 1.3, hull, inset=1.04).prism([(p[0] * 1.02, p[1] * 1.04) for p in plan], 1.3, 1.6, trim)
    for lv, (y, l) in enumerate(((1.6, 0.68), (4.4, 0.56))):
        m.box(-length * 0.06, y, 0, length * l, 2.5, w * 0.72, "f8f6ee").box(-length * 0.06, y + 2.5, 0, length * (l + 0.08), 0.24, w * 1.02, trim if lv else "e8e4d8")
        for j in range(9):
            x = -length * 0.06 + length * l * (j - 4) / 9.4
            for s in (-1, 1):
                m.box(x, y + 0.8, s * w * 0.365, 1.0, 1.1, 0.08, "3a5668").box(x, y, s * w * 0.49, 0.12, 2.5, 0.12, "f8f6ee")
        for s in (-1, 1):
            m.box(-length * 0.06, y + 0.95, s * w * 0.49, length * (l + 0.06), 0.1, 0.1, "f8f6ee").box(-length * 0.06, y + 0.35, s * w * 0.49, length * (l + 0.06), 0.08, 0.08, trim)
    m.box(length * 0.12, 7.15, 0, 3.4, 2.2, 3.2, "f8f6ee").box(length * 0.12, 7.9, 0, 3.5, 0.95, 3.3, "3a5668").box(length * 0.12, 9.3, 0, 4.2, 0.24, 3.9, trim)
    for s in (-1, 1):
        x, z = length * 0.03, s * w * 0.24
        m.cyl(x, 7.1, z, 0.42, 0.38, 5.4, "1e1e22", 10).rings(x, z, [(12.3, 0.4), (12.8, 0.75), (13.1, 0.6)], "e8b030", 10)
    x, r = -length * 0.47, 2.7
    for s in (-1, 1):
        m.tube([(x + r * math.cos(a), 1.9 + r * math.sin(a), s * w * 0.42) for a in np.linspace(0, TURN, 17)], 0.13, trim, 5)
        m.box(x + 1.9, 1.6, s * w * 0.46, 4.4, 0.35, 0.24, hull)
        for k in range(8):
            a = k * TURN / 8
            m.rod((x, 1.9, s * w * 0.42), (x + r * math.cos(a), 1.9 + r * math.sin(a), s * w * 0.42), 0.08, 0.08, trim, 4)
    for k in range(12):
        a = k * TURN / 12
        m.box(x + r * 0.93 * math.cos(a), 1.9 + r * 0.93 * math.sin(a) - 0.3, 0, 0.16, 0.62, w * 0.82, tone(trim, 0.88 + 0.1 * (k % 2)))
    m.cyl(length * 0.42, 1.6, 0, 0.09, 0.06, 6, "e8e4d8", 6)
    for k in range(14):
        t = (k + 0.5) / 14
        px, py = length * 0.42 + (length * 0.12 - length * 0.42) * t, 7.5 + 1.9 * t - 1.0 * 4 * t * (1 - t)
        m.tris([[(px - 0.3, py, 0), (px + 0.3, py, 0), (px, py - 0.65, 0)], [(px + 0.3, py, 0), (px - 0.3, py, 0), (px, py - 0.65, 0)]], ("e83a3a", "f0c030", "3a7ac0", "f8f8f4")[k % 4])
    return m


@builder("structure")
def treetop_walk(n=4, step=15.0, h=9.0, wood="9a7450", seed=1):
    """Swing bridges between round platforms high on redwood trunks, walkers and lanterns on them."""
    m = Mesh()
    for k in range(n):
        x, z, y = (k - (n - 1) / 2) * step, 2.5 * (-1) ** k, h + 0.8 * (k % 2)
        m.add(tree(h * 3.2, h * 0.34, "3a6a3a", "8a4a30", "conifer", seed=seed + k), (x, 0, z))
        m.prism(ring(10, 2.5, x=x, z=z), y - 0.25, y, wood)
        for a in np.linspace(0, TURN, 9)[:-1]:
            m.rod((x + 2.3 * math.cos(a), y, z + 2.3 * math.sin(a)), (x + 2.3 * math.cos(a), y + 1.1, z + 2.3 * math.sin(a)), 0.05, 0.05, wood, 4).rod((x + 0.7 * math.cos(a), y - 2.0, z + 0.7 * math.sin(a)), (x + 2.2 * math.cos(a), y - 0.2, z + 2.2 * math.sin(a)), 0.07, 0.07, tone(wood, 0.75), 4)
        m.tube([(x + 2.3 * math.cos(a), y + 1.1, z + 2.3 * math.sin(a)) for a in np.linspace(0, TURN, 13)], 0.05, tone(wood, 1.2), 4)
        m.rings(x + 1.4, z + 1.9, [(y + 1.4, 0.18), (y + 1.7, 0.36), (y + 2.1, 0.34), (y + 2.3, 0.12)], "ffd880", 8)
        if k < n - 1:
            z2, y2 = -z, h + 0.8 * ((k + 1) % 2)
            line = lambda t, up, off: np.array([x + 2.4 + (step - 4.8) * t, y + (y2 - y) * t + up - (1.3 if up < 0.5 else 0.9) * 4 * t * (1 - t) * 0.8, z + (z2 - z) * t + off])
            for j in range(16):
                a, b = line(j / 16, 0, 0), line((j + 0.8) / 16, 0, 0)
                m.solid([[a - [0, 0, 0.6], b - [0, 0, 0.6], b + [0, 0, 0.6]], [a - [0, 0, 0.6], b + [0, 0, 0.6], a + [0, 0, 0.6]]], a - [0, 5, 0], wood).solid([[a - [0, 0, 0.6], b - [0, 0, 0.6], b + [0, 0, 0.6]], [a - [0, 0, 0.6], b + [0, 0, 0.6], a + [0, 0, 0.6]]], a + [0, 5, 0], tone(wood, 0.7))
            for s in (-0.65, 0.65):
                m.tube([line(t, 1.1, s) for t in np.linspace(0, 1, 8)], 0.045, "3a3a3c", 4)
                for t in np.linspace(0.06, 0.94, 8):
                    m.rod(line(t, 0, s), line(t, 1.1, s), 0.02, 0.02, "3a3a3c", 3)
            p = line(0.4 + 0.2 * (k % 2), 0, 0)
            person(m, *p, ("e84a3a", "3a7ac8", "f0c030")[k % 3], yaw=1.4)
    return m


@builder("water")
def hot_pool(r=9.0, water="3ab0b8", rim="e8883a", crust="d8ccb0", steam=True, seed=1):
    """A geothermal pool: turquoise water, a bright orange rim, cracked pale crust, steam drifting off it."""
    m, rng = Mesh(), rng_of(seed)
    wob = [rng.uniform(0.88, 1.12) for _ in range(18)]
    edge = lambda k: [(r * k * w * math.cos(i * TURN / 18), r * 0.62 * k * w * math.sin(i * TURN / 18)) for i, w in enumerate(wob)]
    m.prism(edge(1.32), -0.4, 0.1, crust).prism(edge(1.12), 0.05, 0.17, blend(crust, rim, 0.55)).prism(edge(1.03), 0.1, 0.22, rim).prism(edge(0.92), 0.15, 0.27, blend(rim, "f0e060", 0.6)).prism(edge(0.82), 0.2, 0.31, water).prism(edge(0.5), 0.25, 0.33, tone(water, 0.78))
    for k in range(9):
        a = rng.uniform(0, TURN)
        m.ball(math.cos(a) * r * 0.55, 0.32, math.sin(a) * r * 0.34, rng.uniform(0.12, 0.3), "e8fcfc", 6, 0.4)
    if steam:
        for k in range(3):
            m.plume(math.cos(k * 2.1) * r * 0.5, 0.3, math.sin(k * 2.1) * r * 0.25, r * 0.9, r * 0.13, "f4f8f8")
    return m


@builder("water")
def mud_pots(n=7, spread=5.5, mud="9a8c80", seed=1):
    """Boiling mud: grey pools ringed with drying mud, fat bubbles, one just bursting."""
    m, rng = Mesh(), rng_of(seed)
    m.prism(ring(15, spread * 1.3, spread * 0.8), -0.4, 0.12, tone(mud, 1.18), inset=0.94)
    for k in range(n):
        x, z, r = rng.uniform(-0.85, 0.85) * spread, rng.uniform(-0.45, 0.45) * spread, rng.uniform(0.5, 1.0)
        for j, f in enumerate((1.7, 1.3)):
            m.prism(ring(12, r * f, r * f * 0.8, x, z), 0.05, 0.15 + 0.04 * j, tone(mud, 0.95 - 0.1 * j))
        m.ball(x, 0.16, z, r * 0.8, tone(mud, 0.8), 10, 0.75)
        if k % 3 == 0:
            for j in range(6):
                a = j * TURN / 6
                m.tube([(x + math.cos(a) * r * 0.5, 0.5 * r, z + math.sin(a) * r * 0.5), (x + math.cos(a) * r * 0.9, 1.4 * r, z + math.sin(a) * r * 0.9), (x + math.cos(a) * r * 1.25, 1.2 * r, z + math.sin(a) * r * 1.25)], [0.13 * r, 0.1 * r, 0.12 * r], tone(mud, 0.86), 5)
    return m


# ---------------------------------------------------------------- Antarctica

@builder("rock")
def ash_cliffs(length=80.0, h=38.0, rock=("4a423c", "5e524a", "3c3632"), snow="f0f6fa", seed=1):
    """Black volcanic cliffs at a narrow sea gate, dusted with snow in checks where the ledges hold it."""
    m, rng = Mesh(), rng_of(seed)
    cols, rows = 15, 7
    grid = []
    for i in range(cols + 1):
        x = -length / 2 + length * i / cols
        top = h * (0.62 + 0.38 * math.sin(math.pi * i / cols)) * rng.uniform(0.86, 1.08)
        grid.append([np.array([x + rng.uniform(-1, 1) * (0 < i < cols), top * j / rows - (j == 0), -h * 0.45 * j / rows + rng.uniform(-1.4, 1.4)]) for j in range(rows + 1)])
    for i in range(cols):
        for j in range(rows):
            a, b, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
            white = rng.random() < 0.1 + 0.085 * j
            m.solid([[a, b, c], [a, c, d]], (a + c) / 2 - [0, 0, 60], snow if white else tone(rock[int(rng.integers(3))], rng.uniform(0.9, 1.12)))
        a, b = grid[i][rows], grid[i + 1][rows]
        m.solid([[a, b, b - [0, -2, 30]], [a, b - [0, -2, 30], a - [0, -2, 30]]], a - [0, 60, 0], snow)
    return m


@builder("building")
def whaling_station(rust="9a5236", seed=1):
    """A ruined whaling station: rusted tanks and boilers, a grey hut with its roof stove in, planks in black sand."""
    m, rng = Mesh(), rng_of(seed)
    for k, (x, r, h) in enumerate(((-13, 4.6, 7.0), (-3.4, 4.0, 6.2), (5.0, 3.4, 5.4))):
        c = tone(rust, rng.uniform(0.86, 1.14))
        for j in range(4):
            m.cyl(x, h * j / 4 - 0.2 * (j == 0), -5, r, r, h / 4, tone(c, (0.8, 1.0, 0.92, 1.08)[j]), 16)
            m.tube([(x + r * 1.01 * math.cos(a), h * (j + 1) / 4, -5 + r * 1.01 * math.sin(a)) for a in np.linspace(0, TURN, 17)], 0.09, tone(c, 0.65), 4)
        m.rings(x, -5, [(h, r * 1.02), (h * 1.12, r * 0.3), (h * 1.14, 0)], tone(c, 1.1), 16)
        for j in range(8):
            m.box(x + r * 0.7, 0.5 + 0.7 * j, -5 + r * 0.74, 0.7, 0.07, 0.07, "4a3a32", 0.8)
    for x, z, a in ((-7, 2.2, 0.2), (0.5, 3.0, -0.4)):
        one = Mesh().rod((-2.6, 1.1, 0), (2.6, 1.1, 0), 1.1, 1.1, rust, 12).rod((-2.7, 1.1, 0), (-2.55, 1.1, 0), 0.75, 0.75, "3a2a24", 10).cyl(0.6, 2.0, 0, 0.3, 0.3, 1.0, tone(rust, 0.7), 8)
        m.add(one, (x, -0.2, z), a)
    wood = "8a847a"
    for k in range(10):
        m.box(12 + 0.8 * k, -0.2, 0, 0.74, 2.6 + (k % 3) * 0.2, 0.16, tone(wood, rng.uniform(0.8, 1.15)))
    m.box(11.6, -0.2, -3, 0.16, 2.8, 6, tone(wood, 0.8)).box(19.6, -0.2, -3, 0.16, 2.2, 6, tone(wood, 0.85)).box(15, 0, 0.1, 1.2, 1.9, 0.1, "201c1a")
    for k in range(6):
        x = 12 + 1.5 * k
        m.rod((x, 2.7, 0.3), (x, 4.6, -3), 0.09, 0.09, wood, 4)
        if k % 5 < 3:
            m.quad((x - 0.7, 2.75, 0.35), (x + 0.7, 2.75, 0.35), (x + 0.7, 4.65, -3), (x - 0.7, 4.65, -3), tone(wood, 1.1)).quad((x + 0.7, 2.7, 0.35), (x - 0.7, 2.7, 0.35), (x - 0.7, 4.6, -3), (x + 0.7, 4.6, -3), tone(wood, 0.6))
    for k in range(9):
        m.box(rng.uniform(-14, 18), 0, rng.uniform(4, 6.5), rng.uniform(1.2, 2.8), 0.14, 0.26, tone(wood, rng.uniform(0.8, 1.2)), rng.uniform(0, 3))
    return m


@builder("monument")
def beached_hulls(n=2, wood="8a8074", seed=1):
    """Old water boats rotted open on black sand: ribs showing, planks gone, full of ash."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        one, l = Mesh(), 7.0
        half = lambda t: 1.15 * max(1 - abs(2 * t - 1) ** 2.6, 0.0) + 0.03
        for s in (-1, 1):
            for j in range(4):
                if (j + k) % 4 == 3 and s > 0:
                    continue
                y, f = 0.12 + 0.3 * j, 0.62 + 0.13 * j
                pts = [(l * (t - 0.5), y + 0.35 * (2 * t - 1) ** 2, s * half(t) * f) for t in np.linspace(0, 1, 9)]
                one.tube(pts, 0.14, tone(wood, rng.uniform(0.82, 1.15)), 4)
            for t in np.linspace(0.1, 0.9, 8):
                one.tube([(l * (t - 0.5), 0.0, 0), (l * (t - 0.5), 0.3, s * half(t) * 0.7), (l * (t - 0.5), 1.45, s * half(t) * 1.06)], 0.07, tone(wood, 0.7), 4)
        one.rod((-l / 2, 0, 0), (l / 2, 0, 0), 0.12, 0.12, tone(wood, 0.7), 5).rod((l / 2, 0, 0), (l / 2 + 0.25, 1.9, 0), 0.12, 0.09, tone(wood, 0.8), 5).rod((-l / 2, 0, 0), (-l / 2 - 0.15, 1.7, 0), 0.12, 0.09, tone(wood, 0.8), 5)
        one.ball(0, 0.05, 0, 1.3, "3a3634", 9, 0.28)
        m.add(one, ((k - (n - 1) / 2) * 9, -0.1, 1.5 * (k % 2)), 0.3 - 0.8 * k)
    return m


@builder("vehicle")
def snow_tractor(n=1, spread=8.0, colours=("e8501c", "f0b020"), seed=1):
    """A tracked polar vehicle: a bright cabin on four rubber tracks, roof lamps, a flag, a sledge behind."""
    m = Mesh()
    for k in range(n):
        one, c = Mesh(), colours[k % len(colours)]
        for x in (-1.45, 1.45):
            for z in (-1.15, 1.15):
                one.prism([(x - 1.25, z - 0.32), (x + 1.25, z - 0.32), (x + 1.25, z + 0.32), (x - 1.25, z + 0.32)], 0, 0.5, "1e1e20", inset=0.82).prism([(x - 1.0, z - 0.32), (x + 1.0, z - 0.32), (x + 1.0, z + 0.32), (x - 1.0, z + 0.32)], 0.5, 1.0, "1e1e20", inset=0.5)
                for dx in (-0.62, 0, 0.62):
                    one.rod((x + dx, 0.32, z + 0.33 * np.sign(z)), (x + dx, 0.32, z + 0.4 * np.sign(z)), 0.22, 0.22, "b8bcc0", 8)
                for j in range(8):
                    one.box(x - 1.1 + 0.31 * j, -0.05, z, 0.1, 0.1, 0.7, "3a3a3c")
        one.bevel_box(-0.4, 0.95, 0, 4.3, 1.9, 2.1, c, 0.18).bevel_box(2.2, 0.95, 0, 1.3, 0.9, 1.9, c, 0.15).box(-0.4, 1.75, 0, 3.7, 0.7, 2.16, "2a3a48").box(1.78, 1.85, 0, 0.06, 0.75, 1.7, "2a3a48")
        for x in (-1.6, -0.4, 0.8):
            one.box(x, 1.72, 0, 0.14, 0.78, 2.2, c)
        one.box(-0.4, 2.85, 0, 3.6, 0.12, 1.8, "3a3a3e")
        for j in range(4):
            one.ball(1.5, 3.08, -0.66 + 0.44 * j, 0.15, "fff4c0", 7)
        for z in (-0.65, 0.65):
            one.ball(2.87, 1.45, z, 0.16, "fff4c0", 7)
        one.rod((-2.2, 2.8, 0.8), (-2.2, 5.0, 0.8), 0.03, 0.03, "1c1c1e", 4).quad((-2.2, 4.4, 0.8), (-3.2, 4.35, 0.95), (-3.2, 4.95, 0.95), (-2.2, 5.0, 0.8), "f04020").quad((-3.2, 4.35, 0.95), (-2.2, 4.4, 0.8), (-2.2, 5.0, 0.8), (-3.2, 4.95, 0.95), "d03018")
        for z in (-0.75, 0.75):
            one.tube([(-7.4, 0.1, z), (-4.4, 0.08, z), (-3.9, 0.4, z)], 0.08, "c89a5c", 5)
        one.box(-5.9, 0.35, 0, 3.0, 0.14, 1.8, "a87a4c").rod((-3.9, 0.45, 0), (-2.5, 0.8, 0), 0.05, 0.05, "2a2a2c", 4)
        for j, col in enumerate(("e8c040", "3a6aa8", "d8d8d0")):
            one.bevel_box(-6.8 + 0.95 * j, 0.48, 0, 0.85, 0.75, 1.4, col, 0.06)
        m.add(one, ((k - (n - 1) / 2) * spread, 0, 0), 0.25 * (-1) ** k)
    return m


@builder("building")
def explorers_hut(wood="8a6a4c", seed=1):
    """An explorers' hut from 1911: weathered boards, a low felt roof, a veranda of crates, skis, a sledge, snow drifts."""
    m, rng = Mesh(), rng_of(seed)
    w, d, h = 14.0, 7.0, 2.7
    m.box(0, -0.2, -d / 2, w, h + 0.2, d, wood)
    for k in range(9):
        m.box(0, 0.1 + 0.3 * k, 0.02, w, 0.05, 0.05, tone(wood, 0.72))
    m.roof(0, h, -d / 2, w + 0.8, d + 1.0, 2.0, "5a5650")
    m.solid([[(-w / 2, h + 1.0, -1.7), (w / 2, h + 1.0, -1.7), (w * 0.4, h + 1.75, -3.1)], [(-w / 2, h + 1.0, -1.7), (w * 0.4, h + 1.75, -3.1), (-w * 0.4, h + 1.75, -3.1)]], (0, -9, -9), "f0f6fa")
    m.box(-w * 0.3, h + 0.9, -d / 2, 0.5, 2.4, 0.5, "3a3634").box(-w * 0.3, h + 3.2, -d / 2, 0.8, 0.16, 0.8, "3a3634")
    m.box(w * 0.32, -0.2, 1.3, 3.8, 2.2, 2.6, tone(wood, 0.9)).quad((w * 0.32 - 2.1, 2.1, 2.8), (w * 0.32 + 2.1, 2.1, 2.8), (w * 0.32 + 2.1, 2.8, 0), (w * 0.32 - 2.1, 2.8, 0), "5a5650")
    m.box(w * 0.32, 0, 2.62, 1.1, 1.8, 0.1, "4a3626")
    for x in (-5.2, -2.6, 0.2):
        pane(m, x, 1.0, 0.03, 1.2, 0.95, "3a4c58", "d8cfc0")
    for k in range(8):
        x, y = -6.2 + 0.85 * (k % 5), 0.6 * (k // 5)
        m.bevel_box(x, y, 0.8, 0.78, 0.58, 0.6, tone("c09a68", rng.uniform(0.85, 1.12)), 0.03)
    for dx in (0, 0.25, 0.7, 0.95):
        m.rod((1.2 + dx, 0, 0.75), (1.35 + dx, 2.5, 0.12), 0.05, 0.04, "c08a50", 4)
    for z in (3.4, 4.2):
        m.tube([(-4.6, 0.14, z), (-1.6, 0.12, z), (-1.0, 0.5, z)], 0.06, "b08450", 5)
    m.box(-3.1, 0.3, 3.8, 2.8, 0.08, 1.0, "a87a48").bevel_box(-3.4, 0.38, 3.8, 1.5, 0.5, 0.8, "d8d0bc", 0.12)
    for x, z, r in ((-7.6, 0.4, 1.6), (7.8, 1, 1.9), (3.0, 1.2, 1.0), (-7, -6, 2.2)):
        m.rock(x, -0.5, z, r, "f0f6fa", 0.42, int(r * 10), rough=0.1, bands=3, sides=10)
    return m


@builder("rock")
def red_falls(w=34.0, h=17.0, ice="dceaf2", stain="a8301c", rock="6a5444", seed=1):
    """The snout of a glacier with a rust-red stain running out of a crack and spreading over the ice below."""
    m, rng = Mesh(), rng_of(seed)
    cols, rows = 13, 5
    grid = []
    for i in range(cols + 1):
        x = -w / 2 + w * i / cols
        top = h * (0.7 + 0.3 * math.sin(math.pi * i / cols)) * rng.uniform(0.93, 1.05)
        grid.append([np.array([x, top * j / rows - 0.4 * (j == 0), -h * 0.36 * (j / rows) ** 1.6 + rng.uniform(-0.6, 0.6)]) for j in range(rows + 1)])
    for i in range(cols):
        for j in range(rows):
            a, b, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
            red = abs(i - 6 - (j - 2) * 0.35) <= 1.5 - 0.42 * j + 0.6 * (j == 0) and j < 4
            m.solid([[a, b, c], [a, c, d]], (a + c) / 2 - [0, 0, 40], tone(stain, rng.uniform(0.85, 1.2)) if red else tone(ice, rng.uniform(0.86, 1.04)))
        a, b = grid[i][rows], grid[i + 1][rows]
        m.solid([[a, b, b + [0, 3, -26]], [a, b + [0, 3, -26], a + [0, 3, -26]]], a - [0, 50, 0], "f0f6fa")
    fan = [(-3.4, 0.4), (3.0, 0.4), (5.6, 3.6), (3.2, 7.2), (-1.0, 6.4), (-5.2, 8.0), (-6.6, 4.0)]
    m.prism([(p[0] * 1.35, p[1] * 1.12) for p in fan], -0.3, 0.12, blend(stain, "e8a070", 0.5)).prism(fan, -0.2, 0.2, stain)
    for s in (-1, 1):
        for k in range(4):
            m.rock(s * (w / 2 + 1.5 + 2.4 * k), -0.6, -1 - k, 3.0 - 0.3 * k, rock, 0.75, seed + 5 * k + s, bands=3, sides=9)
    return m


@builder("rock")
def wind_rocks(n=5, spread=9.0, stone="8a5a40", seed=1):
    """Boulders carved hollow by polar wind: holes, fins and overhangs, polished red-brown."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, r = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-1.5, 1.5), rng.uniform(1.2, 2.2)
        c, turn = tone(stone, rng.uniform(0.86, 1.15)), rng.uniform(-0.5, 0.5)
        one = Mesh()
        one.rings(0, 0, [(-0.3, r * 0.62), (r * 0.4, r * 0.55), (r * 0.8, r * 1.0), (r * 1.25, r * 0.92), (r * 1.55, r * 0.5), (r * 1.62, 0.0)], [tone(c, 0.7), tone(c, 0.8), c, tone(c, 1.08), tone(c, 1.15)], 10, 0.16, seed + k)
        for j in range(4):
            a, y = -0.9 + 0.6 * j, r * (0.75 + 0.3 * (j % 2))
            one.ball(math.sin(a) * r * 0.86, y, math.cos(a) * r * 0.86, r * 0.24, "2e2018", 8, 0.85)
            one.tube([(math.sin(a) * r * 0.86 + r * 0.27 * math.cos(b), y + r * 0.23 * math.sin(b), math.cos(a) * r * 0.92) for b in np.linspace(0, TURN, 9)], r * 0.06, tone(c, 1.2), 4)
        one.tube([(-r * 0.7, r * 1.1, 0), (-r * 1.15, r * 1.35, 0.1), (-r * 1.4, r * 1.2, 0.1)], [r * 0.3, r * 0.2, r * 0.05], tone(c, 1.05), 6)
        m.add(one, (x, 0, z), turn)
    return m


@builder("rock")
def cracked_ice(w=40.0, d=16.0, ice="6ab8d8", line="e8f8fc", seed=1):
    """The frozen lake itself: a sheet of deep blue ice, white cracks through it, trapped bubbles, pressure ridges."""
    m, rng = Mesh(), rng_of(seed)
    m.prism(ring(20, w / 2, d / 2), -0.4, 0.1, ice)
    m.prism(ring(14, w * 0.3, d * 0.27, w * 0.05, 0.5), 0.0, 0.12, tone(ice, 0.82))
    for k in range(9):
        a, p = rng.uniform(0, TURN), np.array([rng.uniform(-0.36, 0.36) * w, 0.1, rng.uniform(-0.3, 0.3) * d])
        for _ in range(4):
            q = p + np.array([math.cos(a) * w * 0.09, 0, math.sin(a) * d * 0.11])
            if (q[0] / w * 2) ** 2 + (q[2] / d * 2) ** 2 > 0.85:
                break
            m.rod(p, q, 0.1, 0.07, line, 4)
            p, a = q, a + rng.uniform(-0.7, 0.7)
    for k in range(30):
        m.ball(rng.uniform(-0.3, 0.3) * w, 0.11, rng.uniform(-0.28, 0.28) * d, rng.uniform(0.1, 0.32), line, 7, 0.16)
    for k in range(14):
        a = k * TURN / 14 + rng.uniform(-0.1, 0.1)
        x, z = math.cos(a) * w * 0.47, math.sin(a) * d * 0.46
        m.prism([(x - 1.0, z - 0.3), (x + 1.0, z - 0.4), (x + 0.6, z + 0.4), (x - 0.7, z + 0.3)], -0.3, rng.uniform(0.6, 1.5), tone("c8e8f4", rng.uniform(0.9, 1.1)), inset=0.5)
    return m


@builder("monument")
def whale_bones(l=13.0, bone="e4dcc8", seed=1):
    """A whale's skeleton on a stony shore: the long skull and jaws, the arch of ribs, the spine running out."""
    m = Mesh()
    for k in range(17):
        x = -l / 2 + l * 0.72 * k / 16
        m.box(x, 0.25, 0, l * 0.032, 0.5 - 0.016 * (16 - k), 0.5 - 0.016 * (16 - k), tone(bone, 0.9 + 0.07 * (k % 2))).box(x, 0.6, 0, 0.12, 0.45, 0.16, bone).box(x, 0.4, 0, 0.12, 0.12, 1.1 - 0.05 * (16 - k), tone(bone, 0.95))
    for k in range(9):
        x, r = -l * 0.12 + l * 0.32 * k / 8, 1.0 + 0.75 * math.sin(math.pi * (k + 1) / 10)
        for s in (-1, 1):
            m.tube([(x, 0.55, 0.1 * s), (x - 0.1, 0.8 + r * 0.55, s * r * 0.75), (x - 0.25, 0.4 + r * 0.45, s * r * 1.1), (x - 0.4, 0, s * r * 1.05)], [0.1, 0.11, 0.1, 0.05], tone(bone, 0.95 + 0.06 * (k % 2)), 5)
    x = l * 0.26
    m.tube([(x, 0.7, 0), (x + 1.0, 0.85, 0), (x + 2.2, 0.6, 0), (x + 4.0, 0.3, 0)], [0.55, 0.75, 0.45, 0.12], bone, 8)
    for s in (-1, 1):
        m.tube([(x + 0.5, 0.35, s * 0.8), (x + 2.2, 0.3, s * 1.25), (x + 4.3, 0.22, s * 0.25)], [0.2, 0.19, 0.09], tone(bone, 0.92), 6).ball(x + 0.8, 0.9, s * 0.62, 0.2, "4a4238", 6)
    for k in range(12):
        m.rock(-l / 2 + l * k / 11, -0.25, (1.8 + 0.6 * (k % 3)) * (-1) ** k, 0.35 + 0.1 * (k % 3), "5a5652", 0.6, k, bands=2, sides=6)
    return m
