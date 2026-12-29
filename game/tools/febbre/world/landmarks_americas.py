"""Makers for the places of Brazil, Bolivia, Argentina, the United States and Mexico."""
import math

import numpy as np

from animals import person
from buildings import house, pane, tiles, tower
from kit import Mesh, blend, builder, rng_of, tone
from monuments import figure, head, write
from plants import cactus
from structures import steps
from things import barrels


# ---------------------------------------------------------------- Brazil

@builder("structure")
def lifeguard_post(number="6", seed=1):
    """The white concrete posts of Copacabana: a slim shaft, a glazed lookout and a round sign."""
    m = Mesh()
    m.box(0, -0.3, 0, 4.4, 0.6, 3.6, "b8b4ac").bevel_box(0, 0.3, 0, 3.4, 2.7, 2.8, "f0eee8")
    m.box(0, 0.3, 1.42, 1.1, 2.1, 0.08, "2a6a9a")
    m.prism([(-0.9, -0.8), (0.9, -0.8), (0.9, 0.8), (-0.9, 0.8)], 3.0, 5.6, "f6f4ee", inset=0.86)
    m.bevel_box(0, 5.6, 0, 3.6, 0.5, 3.0, "f0eee8").box(0, 6.1, 0, 3.0, 1.2, 2.4, "2c4a64").bevel_box(0, 7.3, 0, 4.0, 0.45, 3.4, "f6f4ee")
    for x in (-1.5, 1.5):
        m.box(x, 6.1, 1.2, 0.16, 1.2, 0.16, "f6f4ee")
    disc = [(math.cos(a) * 1.05, 4.35 + math.sin(a) * 1.05) for a in np.arange(14) * 2 * math.pi / 14]
    m.plate(disc, 1.0, 0.16, "d8302c").plate([(x * 0.84, 4.35 + (y - 4.35) * 0.84) for x, y in disc], 1.1, 0.12, "f8f6f0")
    write(m, number, 0, 3.75, 1.2, 1.2, "20242c")
    return m.cyl(1.4, 7.75, 0, 0.05, 0.03, 2.2, "d8d8d8", 5).quad((1.4, 9.9, 0), (2.6, 9.8, 0.2), (2.6, 9.1, 0.2), (1.4, 9.2, 0), "e8b020")


@builder("vehicle")
def open_tram(seed=1):
    """The yellow tram of Santa Teresa: open sides, benches, people on the running board."""
    m = Mesh()
    m.box(0, 0, 0, 12, 0.12, 2.6, "8a8078")
    for z in (-0.75, 0.75):
        m.box(0, 0.12, z, 12, 0.14, 0.1, "50483c")
    m.box(0, 0.75, 0, 8.6, 0.35, 2.3, "f0b820").box(0, 0.62, 0, 9.0, 0.14, 2.9, "7a5030")
    for x in np.linspace(-4.2, 4.2, 7):
        for z in (-1.1, 1.1):
            m.box(x, 1.1, z, 0.12, 1.9, 0.12, "f0b820")
        if abs(x) < 4:
            m.box(x, 1.1, 0, 0.5, 0.45, 2.0, "8a5a30").box(x - 0.22, 1.5, 0, 0.1, 0.5, 2.0, "a87040")
    for s in (-1, 1):
        m.bevel_box(s * 4.35, 1.05, 0, 0.4, 0.95, 2.4, "f0b820").box(s * 4.35, 2.0, 0, 0.1, 0.9, 2.2, "34506a").ball(s * 4.62, 1.5, 0, 0.17, "fff4c8", 7)
        for x in (-2.6, 2.6):
            m.rod((x, 0.55, s * 0.8 - 0.1), (x, 0.55, s * 0.8 + 0.1), 0.4, 0.4, "2a2a2c", 10)
    m.bevel_box(0, 3.0, 0, 9.4, 0.22, 2.9, "f4eedc").box(0, 3.2, 0, 7.6, 0.2, 1.4, "e4dcc4").box(0, 2.72, 1.2, 8.6, 0.28, 0.06, "2a4a9a")
    m.tube([(0, 3.4, 0), (0.9, 4.2, 0), (0.2, 5.0, 0)], 0.05, "303030", 4)
    for k, c in enumerate(("f4f4f4", "3a7ac0", "d84a3a", "50a060")):
        person(m, -3.0 + 2.0 * k, 0.76, 1.3 if k % 2 else 0.6, c, pose="stand" if k % 2 else "sit")
    return m


@builder("rock")
def sugarloaf(h=110.0, seed=1):
    """Sugarloaf with Urca at its shoulder: bare streaked granite, forest round the foot, the cable between."""
    m, rng = Mesh(), rng_of(seed)

    def dome(x, z, r, tall, lean):
        n = 18
        turn = np.arange(n) * 2 * math.pi / n
        rough = rng.uniform(0.94, 1.06, n)
        ring = lambda y, f: np.stack([x + lean * y / tall + f * r * rough * np.cos(turn), np.full(n, float(y)), z + f * r * 0.86 * rough * np.sin(turn)], 1)
        shape = [(-3, 1.0), (tall * 0.14, 0.9), (tall * 0.3, 0.8), (tall * 0.52, 0.68), (tall * 0.72, 0.52), (tall * 0.88, 0.33), (tall * 0.97, 0.15), (tall, 0.0)]
        rows = [ring(y, f) for y, f in shape]
        for k in range(len(rows) - 1):
            for i in range(n):
                j = (i + 1) % n
                stone = ("8a7868", "7c6c60", "988676", "6e6058")[(i * 5 + k // 4) % 4]
                m.solid([[rows[k][i], rows[k][j], rows[k + 1][j]], [rows[k][i], rows[k + 1][j], rows[k + 1][i]]], (x, tall * 0.4, z), stone)
        for a in np.arange(26) * 0.2417:  # the forest climbs the foot
            f = rng.uniform(0.86, 1.04)
            m.ball(x + f * r * math.cos(a), rng.uniform(0, tall * 0.13), z + f * r * 0.86 * math.sin(a), r * rng.uniform(0.12, 0.2), tone("3a6e2c", rng.uniform(0.8, 1.2)), 6, 0.8, 0.2, int(a * 9))
    dome(h * 0.18, 0, h * 0.44, h, h * 0.05)
    dome(-h * 0.72, h * 0.05, h * 0.42, h * 0.5, 0)
    top, low = (h * 0.23, h * 1.01, 0), (-h * 0.66, h * 0.52, 0)
    m.box(top[0], h * 0.98, 0, h * 0.09, h * 0.05, h * 0.07, "e8e4dc").box(low[0], h * 0.49, h * 0.05, h * 0.11, h * 0.05, h * 0.08, "e8e4dc")
    return m.rod(top, low, 0.22, 0.22, "303840", 4)


@builder("furniture")
def kite(kite_colour="f04080", second="ffd030", rider="2a5a8a", h=16.0, seed=1):
    """A kite surfer: the arched wing high above, its lines, and the rider leaning back on the board."""
    m = Mesh()
    n, wing = 10, []
    for k in range(n + 1):
        a = math.pi * (0.1 + 0.8 * k / n)
        wing.append((h * 0.5 + math.cos(a) * h * 0.32, h * 0.72 + math.sin(a) * h * 0.24, h * 0.1 * (1 - abs(2 * k / n - 1) ** 2)))
    for k in range(n):
        a, b = np.array(wing[k]), np.array(wing[k + 1])
        d = np.array([0, 0.0, -h * 0.13])
        m.quad(a, b, b + d * (1 - abs(2 * (k + 1) / n - 1) ** 2 * 0.6), a + d * (1 - abs(2 * k / n - 1) ** 2 * 0.6), kite_colour if (k // 2) % 2 == 0 else second)
    m.tube(wing, h * 0.012, tone(kite_colour, 0.8), 5)
    for k in (0, 3, 7, n):
        m.rod((0.35, 1.7, 0.2), wing[k], 0.02, 0.02, "f0f0f0", 3)
    rig = Mesh()
    person(rig, 0, 0.1, 0, rider, "202428", s=1.0)
    m.add(rig, (-0.3, 0.2, 0)).box(0, 0.12, 0, 1.6, 0.08, 0.5, "f4f4f0")
    for k in range(6):
        m.ball(-0.8 - 0.3 * k, 0.15, 0.2 * (k % 2), 0.2 + 0.03 * k, "f0f8fc", 5, 0.6)
    return m


@builder("building")
def open_hut(w=6.0, h=4.0, thatch="c8a058", post="6a4a2c", bench=True, rail=None, floor="b09468", seed=1):
    """A thatched roof on posts, open all round."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.2, 0, w, 0.35, w * 0.8, floor)
    for x in (-w * 0.42, 0, w * 0.42):
        for z in (-w * 0.32, w * 0.32):
            m.cyl(x, 0, z, 0.13, 0.1, h * 0.6, post, 6)
    layers = 4
    for k in range(layers):
        y, f = h * (0.5 + 0.12 * k), 1.18 - 0.27 * k
        m.rings(0, 0, [(y, w * 0.62 * f), (y + h * 0.17, w * 0.62 * (f - 0.3))], tone(thatch, 0.88 + 0.08 * k), 12, 0.05, seed + k, 0.82)
    m.box(0, h * 0.98, 0, w * 0.4, h * 0.05, 0.3, tone(thatch, 0.7))
    for a in np.arange(16) * math.pi / 8:  # loose straw at the eaves
        r = w * 0.72
        m.rod((r * math.cos(a), h * 0.52, r * 0.82 * math.sin(a)), (r * 1.06 * math.cos(a), h * (0.4 + rng.uniform(-0.02, 0.03)), r * 0.87 * math.sin(a)), 0.16, 0.02, tone(thatch, 0.8), 3)
    if bench:
        m.box(0, 0.45, -w * 0.2, w * 0.6, 0.1, 0.5, post).box(0, 0.75, w * 0.05, w * 0.4, 0.1, 0.8, tone(post, 1.3)).box(0, 0.1, w * 0.05, 0.3, 0.7, 0.3, post)
    if rail:
        for z in (-w * 0.38,):
            m.box(0, 0.95, z, w * 1.05, 0.09, 0.09, rail).box(0, 0.5, z, w * 1.05, 0.07, 0.07, rail)
    return m


@builder("vehicle")
def bench_truck(colour="d8d0b8", seats="3a6a9a", people_=4, seed=1):
    """A raised four-wheel drive with rows of open benches behind the cab, under a canvas shade."""
    from things import body, wheel
    m = Mesh()
    body(m, [(0.3, 0.85), (2.5, 0.85), (2.55, 1.35), (1.65, 1.5), (0.3, 1.5)], 1.8, colour)
    body(m, [(0.35, 1.5), (1.65, 1.5), (1.2, 2.2), (0.4, 2.2)], 1.66, "2a3c50", 0.9)
    m.box(0, 2.18, 0.78, 1.55, 0.1, 0.95, colour).box(0, 0.8, -1.2, 1.85, 0.3, 3.2, tone(colour, 0.8)).box(0, 0.78, 2.6, 1.7, 0.22, 0.12, "303234")
    for x in (-0.65, 0.65):
        m.box(x, 1.15, 2.55, 0.32, 0.2, 0.06, "fff4c8")
    for k in range(3):
        m.box(0, 1.35, -0.2 - k * 0.95, 1.8, 0.12, 0.5, seats).box(0, 1.45, -0.42 - k * 0.95, 1.8, 0.5, 0.08, seats)
    for x in (-0.88, 0.88):
        for z in (0.2, -2.7):
            m.box(x, 1.1, z, 0.07, 1.65, 0.07, "303234")
        for z in (-1.75, 1.6):
            wheel(m, x, 0.52, z, 0.52, 0.34)
    m.box(0, 2.72, -1.25, 1.95, 0.08, 3.2, "e8dcc0")
    for k in range(people_):
        person(m, (-0.45, 0.45)[k % 2], 1.47, -0.15 - (k // 2) * 0.95, ("f0f0f0", "e06a3a", "50a060", "f0c030")[k % 4], pose="sit")
    return m


# ---------------------------------------------------------------- Bolivia and Argentina

@builder("vehicle")
def dead_locomotive(rust="9a5230", seed=1):
    """A steam engine left to rust: boiler open to the sky, half its plates gone, sunk in the sand."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, 0.9, 0, 10.5, 0.35, 1.7, tone(rust, 0.6))
    m.rod((-1.0, 2.1, 0), (4.6, 2.1, 0), 0.95, 0.95, rust, 12).rod((4.6, 2.1, 0), (4.75, 2.1, 0), 0.78, 0.78, "1c1210", 12)
    for x in (0.2, 1.7, 3.2, 4.4):
        m.rod((x, 2.1, 0), (x + 0.14, 2.1, 0), 1.0, 1.0, tone(rust, 0.75), 12)
    m.cyl(3.6, 2.9, 0, 0.3, 0.36, 0.9, tone(rust, 0.8), 9).dome(1.4, 2.9, 0, 0.42, tone(rust, 1.15), 0.6, 9, 3)
    m.box(-3.0, 1.2, -0.95, 2.6, 2.0, 0.08, tone(rust, 1.1)).box(-4.25, 1.2, 0, 0.1, 2.0, 2.0, rust).box(-1.7, 1.2, 0, 0.1, 1.5, 2.0, tone(rust, 0.9))
    for k in range(6):  # the ribs of a cab roof
        a = np.linspace(0.2, math.pi - 0.2, 6)
        m.tube([(-4.2 + k * 0.5, 3.1 + 0.55 * math.sin(t), 1.0 * math.cos(t)) for t in a], 0.05, tone(rust, 0.85), 4)
    for x in (-3.6, -1.9, -0.2, 1.5):
        for z in (-0.85, 0.85):
            c, r = np.array([x, 0.75, z]), 0.8
            ring = [c + [r * math.cos(a), r * math.sin(a), 0] for a in np.linspace(0, 6.283, 13)]
            m.tube(ring, 0.09, tone(rust, 0.7), 4)
            for p in ring[:-1:2]:
                m.rod(c, p, 0.05, 0.05, tone(rust, 0.85), 3)
    for x in (3.2, 4.2):
        for z in (-0.8, 0.8):
            m.rod((x, 0.45, z - 0.08), (x, 0.45, z + 0.08), 0.45, 0.45, tone(rust, 0.65), 10)
    for k in range(5):
        m.box(rng.uniform(-5, 5), -0.05, rng.uniform(1.4, 2.4), rng.uniform(0.4, 1.4), 0.1, rng.uniform(0.2, 0.7), tone(rust, rng.uniform(0.7, 1.1)), rng.uniform(0, 3))
    for x in (-4.5, 0.0, 4.8):
        m.rock(x, -0.5, -1.0, 1.2, "c8a878", 0.35, seed + int(x) + 9, bands=2, sides=8)
    return m


@builder("building")
def salt_house(seed=1):
    """A house of salt blocks, their layers showing in stripes."""
    m = Mesh()
    w, d, h = 9.0, 6.0, 3.3
    rows = 9
    for r in range(rows):
        m.box(0, r * h / rows, 0, w - 0.03 * (r % 2), h / rows, d - 0.03 * (r % 2), ("f0ece2", "c8bca6", "e8e2d4")[r % 3])
    pane(m, 0, 0, d / 2, 1.2, 2.2, "4a3626", "b8a88c", False)
    for x in (-2.8, 2.8):
        pane(m, x, 1.0, d / 2, 1.0, 1.0, "26405a", "b8a88c")
    tiles(m, 0, h, 0, w + 0.8, d + 0.9, 1.7, "b89458")
    for x in (-5.6, 5.4, 6.4):
        m.rings(x, 2.2, [(0, 0.8), (0.9, 0.0)], "f8f8f6", 8, 0.1, 3)
    return m


@builder("monument")
def salt_monument(seed=1):
    """The carved block of salt on the flats: a robed rider's bust over raised letters, two flags."""
    m = Mesh()
    s = "e8e6de"
    m.box(0, -0.2, 0, 7.0, 0.7, 4.2, tone(s, 0.8)).box(0, 0.5, 0, 5.6, 0.5, 3.0, tone(s, 0.9)).bevel_box(0, 1.0, 0, 4.4, 2.6, 1.8, s, 0.3)
    write(m, "SALAR", 0, 2.35, 0.95, 0.85, tone(s, 0.62), 0.12)
    write(m, "UYUNI", 0, 1.3, 0.95, 0.85, tone(s, 0.62), 0.12)
    m.rings(0, 0, [(3.5, 1.5), (4.3, 1.35), (4.9, 0.5)], s, 9, 0.04, 2, 0.6)
    head(m, 0, 5.45, 0, 0.62, s)
    m.rings(0, -0.05, [(4.8, 0.72), (5.5, 0.86), (6.2, 0.7), (6.6, 0.0)], tone(s, 0.92), 10)
    for side, cols in ((-1, ("d83030", "f0c030", "30903c")), (1, ("d83030", "f4f4f4", "d83030"))):
        m.cyl(side * 3.1, 0.5, 1.2, 0.05, 0.04, 4.6, "7a5a3a", 5)
        for k, c in enumerate(cols):
            m.quad((side * 3.1, 5.0 - k * 0.3, 1.2), (side * 4.4, 4.9 - k * 0.3, 1.35), (side * 4.4, 4.6 - k * 0.3, 1.35), (side * 3.1, 4.7 - k * 0.3, 1.2), c)
    return m


@builder("furniture")
def flag_island(n=16, seed=1):
    """National flags crowded on a low ring of salt blocks."""
    m, rng = Mesh(), rng_of(seed)
    m.cyl(0, -0.2, 0, 4.2, 3.9, 0.9, "d8ccb4", 14)
    for k in range(18):
        a = k * 0.349
        m.box(4.1 * math.cos(a), 0.0, 4.1 * math.sin(a), 1.3, rng.uniform(0.6, 0.95), 0.8, tone("e8dcc4", rng.uniform(0.85, 1.1)), -a + 1.57)
    sets = (("30903c", "f0d030", "3050b0"), ("f4f4f4", "3a7ad0", "f4f4f4"), ("d83030", "f0c030", "30903c"), ("2050b0", "f4f4f4", "d83030"),
            ("30903c", "f4f4f4", "d83030"), ("202020", "d83030", "f0c030"), ("d83030", "f4f4f4", "d83030"), ("f0c030", "2050b0", "d83030"))
    for k in range(n):
        a, r = k * 2.4, 3.4 * math.sqrt((k + 0.5) / n)
        x, z, tall = r * math.cos(a), r * math.sin(a), rng.uniform(3.2, 6.0)
        m.cyl(x, 0.4, z, 0.05, 0.03, tall, "c8b898", 4)
        for j, c in enumerate(sets[k % len(sets)]):
            y = 0.4 + tall - j * 0.32
            m.quad((x, y, z), (x + 1.3, y - 0.12, z + 0.25), (x + 1.3, y - 0.44, z + 0.25), (x, y - 0.32, z), c)
    return m


@builder("rock")
def cactus_hill(r=34.0, h=17.0, stone="8a6448", n=26, seed=1):
    """A coral-rock island bristling with giant cacti."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -1.5, 0, r, stone, h / r * 0.55, seed, tone(stone, 1.2), 0.2, 5, 13)
    for k in range(12):
        a = k * 0.52
        m.rock(math.cos(a) * r * 0.84, -0.6, math.sin(a) * r * 0.78, r * rng.uniform(0.12, 0.24), tone(stone, rng.uniform(0.8, 1.15)), 0.7, k, bands=3, sides=7)
    for k in range(n):
        a, f = k * 2.4, math.sqrt((k + 0.6) / n)
        tall = rng.uniform(4.0, 7.5)
        ground = h * (1.02 - 0.86 * f ** 2.4) - 2.0
        x, z = math.cos(a) * r * 0.86 * f, math.sin(a) * r * 0.8 * f
        m.cyl(x, ground, z, 0.42, 0.36, tall, tone("6a7c3c", rng.uniform(0.85, 1.15)), 6).ball(x, ground + tall, z, 0.36, "8a9a50", 6)
        if k % 2:
            m.tube([(x, ground + tall * 0.45, z), (x + 0.9, ground + tall * 0.5, z), (x + 0.95, ground + tall * 0.85, z)], [0.24, 0.26, 0.22], "6a7c3c", 5)
    return m


@builder("rock")
def stone_tree(h=5.0, colour="a87858", seed=1):
    """Arbol de Piedra: a block carved by sand into a ragged crown on a thin leaning stem."""
    m, rng = Mesh(), rng_of(seed)
    m.rings(0, 0, [(-0.3, h * 0.34), (h * 0.08, h * 0.24), (h * 0.22, h * 0.12), (h * 0.4, h * 0.1), (h * 0.5, h * 0.17)], [tone(colour, 0.85), colour, tone(colour, 1.08), tone(colour, 0.95)], 9, 0.16, seed)
    for x, y, z, r, k in ((-0.02, 0.44, 0, 0.3, 0.6), (0.26, 0.56, 0.02, 0.27, 0.55), (-0.26, 0.6, 0.0, 0.25, 0.6), (0.02, 0.68, -0.04, 0.33, 0.5), (0.42, 0.7, 0, 0.17, 0.5)):
        m.rock(x * h, y * h, z * h, r * h, tone(colour, rng.uniform(0.9, 1.1)), k, seed + int(r * 100), tone(colour, 1.22), 0.24, 4, 9)
    m.rock(h * 0.75, -0.2, h * 0.2, h * 0.16, colour, 0.6, seed + 5)
    return m


@builder("building")
def pucara(seed=1):
    """A hill fort: low dry-stone rooms roofed with cactus wood and mud, stepping up a slope of cacti."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -2.5, -8, 17, "a07858", 0.42, seed, tone("a07858", 1.12), 0.16, 5, 12)
    for k, (x, y, z, w) in enumerate(((-9, 0.4, 5, 6), (-1, 0.8, 6.5, 7), (7.5, 0.5, 5, 6), (-6, 4.0, -0.5, 6), (3.5, 4.4, 0.5, 6.5), (-1, 7.8, -5, 6))):
        m.box(x, y - 3, z, w, 5.0, 4.6, "8c6e58")
        for j in range(12):
            m.box(x + rng.uniform(-0.46, 0.46) * w, y + rng.uniform(-0.6, 1.5), z + 2.33, rng.uniform(0.6, 1.1), 0.42, 0.16, tone("a88468", rng.uniform(0.85, 1.2)))
        m.box(x, y, z + 2.4, 0.9, 1.5, 0.12, "2a1c14").box(x, y + 2.0, z, w + 0.6, 0.35, 5.2, "c8a070")
        for j in range(4):
            m.rod((x - w / 2 + 0.6 + j * w / 4, y + 1.95, z + 2.9), (x - w / 2 + 0.6 + j * w / 4, y + 1.95, z + 1.9), 0.1, 0.1, "6a4a30", 5)
    for x, y, z, tall in ((-13, 0, 3, 5), (12, 0.5, 2, 6), (0.5, 4, 2.5, 4.5), (8, 5.5, -4, 5.5), (-9, 5, -5, 5)):
        m.add(cactus(tall, green="5c7440", seed=int(tall * 7)), (x, y, z))
    return m


@builder("monument")
def victory_stairs(bronze="5a4a34", stone="b89878", seed=1):
    """A bronze figure with raised arm over a sculpted base, at the top of broad stone stairs."""
    m = Mesh()
    m.add(steps(14, 14, 0.42, 0.75, stone, (tone(stone, 0.85), tone(stone, 0.95)), tone(stone, 1.1)))
    m.box(0, 0, -13.5, 15.4, 6.0, 7.0, tone(stone, 0.95)).bevel_box(0, 6.0, -13.5, 8.0, 4.0, 4.4, tone(stone, 0.9)).bevel_box(0, 10.0, -13.5, 4.4, 2.6, 3.2, stone)
    m.add(figure(9.0, bronze, 0, "raised", robe=False), (0, 12.6, -13.5))
    for s in (-1, 1):
        m.add(figure(4.0, bronze, 0, "still", robe=False), (s * 5.4, 6.0, -11.6)).add(figure(3.6, tone(bronze, 1.15), 0, "raised", robe=False), (s * 3.2, 10.0, -12.0))
    return m


@builder("rock")
def glacier_wall(w=70.0, h=26.0, light="dff0f8", deep="4a9ad8", seed=1, ash=None):
    """The broken front of a glacier: leaning ice towers, blue in the clefts, blocks fallen at its foot.
    `ash`: colour of the dark layers through it."""
    m, rng = Mesh(), rng_of(seed)
    n = int(w / 3.6)
    m.box(0, -2, -h * 0.4, w * 0.98, h * 0.72, h * 0.5, blend(deep, light, 0.25))
    for row in range(3):
        for k in range(n):
            x = -w / 2 + w * (k + 0.5 * (row % 2) + rng.uniform(0.2, 0.8)) / n
            tall, r = h * (0.62 + 0.2 * row) * rng.uniform(0.72, 1.08), w / n * rng.uniform(0.55, 0.85)
            z = (1 - row) * h * 0.14 + rng.uniform(-1, 1)
            lean, turn = rng.uniform(-0.1, 0.1) * tall, rng.uniform(0, 1.5)
            plan = np.array([(x + r * math.cos(turn + a) * rng.uniform(0.75, 1.1), z + r * math.sin(turn + a) * rng.uniform(0.75, 1.1)) for a in np.arange(5) * 1.257])
            cuts = [(-2, blend(deep, light, 0.12)), (0.3, blend(deep, light, 0.55)), (0.62, light)]
            for j, (f, c) in enumerate(cuts):
                y0, y1 = (f if f < 0 else f * tall), (cuts[j + 1][0] * tall if j < 2 else tall)
                if ash and j == 1:
                    m.prism(plan + [lean * f, 0], y0, y0 + tall * 0.05, ash)
                m.prism(plan + [lean * max(f, 0), 0], y0 + (tall * 0.05 if ash and j == 1 else 0), y1, tone(c, rng.uniform(0.95, 1.05)), "f8fcff", 0.9 if j < 2 else rng.uniform(0.3, 0.75))
    for k in range(12):
        m.rock(rng.uniform(-0.48, 0.48) * w, -0.4, h * rng.uniform(0.3, 0.5), rng.uniform(0.6, 2.0), blend(deep, light, rng.uniform(0.5, 1)), 0.6, seed + k, "f8fcff", 0.3, 3, 6)
    return m


# ---------------------------------------------------------------- United States

@builder("building")
def deco_hotel(name="OCEAN", wall="f4a8b8", band="f8f4ec", neon="40e0f0", second="ff5aa0", w=15.0, seed=1):
    """An Art Deco hotel: rounded corners, eyebrow ledges, a stepped centre with an upright neon sign, a terrace."""
    m = Mesh()
    d, h, floors = 10.0, 11.4, 3
    plan = lambda g=0.0: [(-w / 2 - g, -d / 2), (w / 2 + g, -d / 2), (w / 2 + g, d / 2 - 2), (w / 2 - 0.7 + g, d / 2 - 0.6), (w / 2 - 2 + g, d / 2 + g), (-w / 2 + 2 - g, d / 2 + g), (-w / 2 + 0.7 - g, d / 2 - 0.6), (-w / 2 - g, d / 2 - 2)]
    m.prism(plan(), -0.2, h, wall).prism(plan(0.15), h, h + 0.7, band).prism(plan(0.12), -0.2, 0.7, tone(wall, 0.7))
    for f in range(floors):
        y = 1.1 + f * 3.6
        for x in (-5.4, -3.2, 3.2, 5.4):
            m.box(x, y, d / 2, 1.6, 1.7, 0.14, "2a4c6c").box(x, y, d / 2 + 0.06, 0.08, 1.7, 0.1, band)
        m.prism([(-w / 2 - 0.4, 0), (w / 2 + 0.4, 0), (w / 2 + 0.4, d / 2 - 1.6), (w / 2 - 1.8, d / 2 + 0.7), (-w / 2 + 1.8, d / 2 + 0.7), (-w / 2 - 0.4, d / 2 - 1.6)], y + 1.8, y + 2.05, band)
        m.box(0, y + 1.72, d / 2 + 0.72, w - 4, 0.09, 0.06, second)
    for k, (cw, top) in enumerate(((4.2, h + 1.6), (3.0, h + 3.2), (1.7, h + 4.6))):
        m.box(0, 3.2 if k == 0 else h, d / 2 - 0.4, cw, top - (3.2 if k == 0 else h), 1.6 + 0.3 * k, band if k % 2 else wall)
    m.box(0, 3.6, d / 2 + 0.75, 1.25, h - 0.6, 0.5, "2a2440")
    high = (h - 1.2) / len(name)
    for k, letter in enumerate(name):
        write(m, letter, 0, 3.6 + h - 0.9 - (k + 1) * high, d / 2 + 1.05, high * 0.8, neon, 0.08)
    for s in (-1, 1):
        m.box(s * 0.75, 3.6, d / 2 + 1.0, 0.09, h - 0.6, 0.09, second)
    m.box(0, 2.9, d / 2 + 1.6, w - 2, 0.25, 3.4, band).box(0, 2.95, d / 2 + 3.32, w - 2, 0.12, 0.06, neon).box(0, 0, d / 2 + 0.05, 2.2, 2.6, 0.12, "2a4c6c")
    for x in (-5.8, -3.4, 3.4, 5.8):
        m.cyl(x, 0, d / 2 + 3.0, 0.1, 0.1, 2.9, band, 6).box(x, 0.6, d / 2 + 2.0, 0.8, 0.08, 0.8, "f4f0e4").cyl(x, 0, d / 2 + 2.0, 0.06, 0.06, 0.6, "9a9a9a", 4)
    return m


@builder("building")
def lifeguard_hut(wall="8a4ac0", trim="f88a30", roof="f0a0c8", seed=1):
    """A Miami Beach lifeguard hut: a painted cabin on splayed legs with a deck, a ramp and a flag."""
    m = Mesh()
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.rod((sx * 2.0, -0.3, sz * 1.9), (sx * 1.4, 1.9, sz * 1.3), 0.14, 0.14, trim, 5)
        m.rod((sx * 1.9, 0.3, -1.8), (-sx * 1.5, 1.7, -1.4), 0.07, 0.07, trim, 4)
    m.box(0, 1.85, 0.2, 4.6, 0.22, 4.4, roof)
    for z in (2.35,):
        for x in np.linspace(-2.25, 2.25, 6):
            m.box(x, 2.05, z, 0.09, 0.95, 0.09, trim)
        m.box(0, 2.95, z, 4.6, 0.1, 0.12, trim).box(0, 2.5, z, 4.6, 0.08, 0.08, trim)
    m.bevel_box(0, 2.07, -0.4, 3.3, 2.5, 2.6, wall, 0.12)
    for k in range(7):
        m.box(-1.5 + k * 0.5, 2.1, 0.93, 0.06, 2.4, 0.04, tone(wall, 0.8))
    m.box(0, 3.0, 0.93, 2.4, 1.0, 0.1, "2a4c6c").box(0, 2.95, 0.95, 2.6, 0.12, 0.14, trim).box(0, 4.0, 0.95, 2.6, 0.12, 0.14, trim)
    m.plate([(-2.2, 4.55), (2.2, 4.55), (2.2, 4.8), (1.1, 5.5), (0, 4.85), (-1.1, 5.5), (-2.2, 4.8)], -0.2, 3.6, roof)
    m.solid([[(2.3, 1.95, 0.9), (2.3, 1.95, 2.0), (5.4, 0, 2.0)], [(2.3, 1.95, 0.9), (5.4, 0, 2.0), (5.4, 0, 0.9)]], (3, -5, 1.4), roof)
    m.rod((2.3, 2.95, 2.0), (5.4, 1.0, 2.0), 0.06, 0.06, trim, 4)
    return m.cyl(-1.9, 4.0, 1.5, 0.05, 0.04, 2.6, "f0f0f0", 5).quad((-1.9, 6.5, 1.5), (-0.7, 6.4, 1.6), (-0.7, 5.8, 1.6), (-1.9, 5.8, 1.5), "f0c020")


@builder("structure")
def causeway(length=110.0, h=6.0, colour="d8d4cc", water="22b0c0", cars=True, palms=True, seed=1):
    """A long low bridge on pile rows over shallow water, cars crossing it."""
    from things import car
    m = Mesh()
    n = int(length / 9)
    for k in range(n + 1):
        x = -length / 2 + k * length / n
        for z in (-2.6, 2.6):
            m.cyl(x, -2, z, 0.55, 0.55, h + 1, tone(colour, 0.86), 8)
        m.box(x, h - 1.4, 0, 1.4, 0.8, 7.4, tone(colour, 0.92))
    m.box(0, h - 0.6, 0, length, 0.7, 8.0, colour).box(0, h + 0.1, 0, length, 0.06, 7.0, "5a5c62")
    for s in (-1, 1):
        m.box(0, h + 0.1, s * 3.8, length, 0.8, 0.3, tone(colour, 1.08))
    for k in range(int(length / 14)):
        m.box(-length / 2 + 7 + k * 14, h + 0.17, 0, 5, 0.03, 0.2, "f0ece0").cyl(-length / 2 + 7 + k * 14, h + 0.8, -3.8, 0.1, 0.07, 6.5, "9aa0a4", 5)
    if cars:
        for k, c in enumerate(("e04040", "f4f4f4", "30a0c0", "f0c030")):
            one = Mesh().add(car(c, "classic" if k % 2 else "sedan", seed=k).far(), yaw=math.pi / 2 * (1 if k % 2 else -1))
            m.add(one, (-length * 0.36 + k * length * 0.23, h + 0.12, 1.8 if k % 2 else -1.8))
    return m


@builder("building")
def freedom_tower(wall="f0d8a0", stone="f4ead0", roof="5a8a7a", h=46.0, seed=1):
    """A cream Mediterranean tower that narrows in ornate stages to a copper cupola."""
    m = Mesh()
    k = h / 46
    square = lambda s: [(-s, -s), (s, -s), (s, s), (-s, s)]
    m.box(0, -0.5, 0, 19 * k, 9 * k, 14 * k, wall).box(0, 8.5 * k, 0, 20 * k, 0.9 * k, 15 * k, stone)
    for turn in range(4):
        side = Mesh()
        for x in (-6, -3, 0, 3, 6):
            if turn % 2 == 0 or abs(x) < 6:
                pane(side, x * k, 1.0 * k, (7 if turn % 2 == 0 else 9.5) * k, 1.7 * k, 4.6 * k, "34506a", stone, False, True)
        for f in range(8):
            for x in (-2.7, 0, 2.7):
                pane(side, x * k, (10.5 + f * 2.35) * k, 4.6 * k, 1.1 * k, 1.4 * k, "34506a", stone, False)
        for x in (-4.4, 4.4):
            side.box(x * k, 9 * k, 4.5 * k, 0.8 * k, 20.5 * k, 0.5 * k, stone)
        for x in (-1.6, 1.6):
            pane(side, x * k, 31.5 * k, 3.4 * k, 1.3 * k, 3.4 * k, "34506a", stone, False, True)
        m.add(side, yaw=turn * math.pi / 2)
    m.prism(square(4.6 * k), 9 * k, 29.5 * k, wall).prism(square(5.2 * k), 29.5 * k, 30.6 * k, stone).prism(square(3.4 * k), 30.6 * k, 36 * k, wall).prism(square(3.9 * k), 36 * k, 36.8 * k, stone)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.cyl(sx * 4.5 * k, 30.6 * k, sz * 4.5 * k, 0.6 * k, 0.5 * k, 2.6 * k, stone, 6).cyl(sx * 4.5 * k, 33.2 * k, sz * 4.5 * k, 0.7 * k, 0, 1.4 * k, roof, 6)
            m.cyl(sx * 3.2 * k, 36.8 * k, sz * 3.2 * k, 0.4 * k, 0.35 * k, 1.7 * k, stone, 6).cyl(sx * 3.2 * k, 38.5 * k, sz * 3.2 * k, 0.5 * k, 0, 1.0 * k, roof, 6)
    for a in np.arange(8) * math.pi / 4:
        m.cyl(math.cos(a) * 2.2 * k, 36.8 * k, math.sin(a) * 2.2 * k, 0.32 * k, 0.28 * k, 3.6 * k, stone, 6)
    m.cyl(0, 36.8 * k, 0, 1.6 * k, 1.6 * k, 3.6 * k, "34506a", 8).cyl(0, 40.4 * k, 0, 2.7 * k, 2.7 * k, 0.5 * k, stone, 10).dome(0, 40.9 * k, 0, 2.3 * k, roof, 2.4 * k, 10, 4, tone(roof, 0.85))
    return m.cyl(0, 43.2 * k, 0, 0.5 * k, 0.4 * k, 1.0 * k, stone, 6).cyl(0, 44.2 * k, 0, 0.35 * k, 0.02, 1.9 * k, "e8c040", 5)


@builder("vehicle")
def raised_tram(length=90.0, h=8.0, car_="f06a30", seed=1):
    """A small driverless train on a slim concrete track over the street."""
    m = Mesh()
    for k in range(int(length / 15) + 1):
        x = -length / 2 + k * 15
        m.prism([(x - 0.7, -0.7), (x + 0.7, -0.7), (x + 0.7, 0.7), (x - 0.7, 0.7)], -0.5, h - 1.6, "c4c0b8", inset=0.85)
        m.solid([[(x - 0.8, h - 1.7, z0), (x + 0.8, h - 1.7, z0), (x + 0.8, h - 0.7, z1)] for z0, z1 in ((-0.8, -2.2), (0.8, 2.2))] + [[(x - 0.8, h - 1.7, z0), (x + 0.8, h - 0.7, z1), (x - 0.8, h - 0.7, z1)] for z0, z1 in ((-0.8, -2.2), (0.8, 2.2))], (x, h - 0.7, 0), "c4c0b8")
    for z in (-1.3, 1.3):
        m.box(0, h - 0.7, z, length, 0.9, 1.0, "d4d0c8")
    for k in range(2):
        x = -6.6 + k * 12.4
        m.bevel_box(x, h + 0.35, 0, 11.6, 3.0, 2.9, car_, 0.4).box(x, h + 1.6, 0, 10.6, 1.0, 2.96, "28384c").box(x, h + 0.9, 0, 11.4, 0.22, 2.98, "f8f4ec")
        m.box(x, h + 1.4, 0, 11.68, 1.3, 2.1, "28384c")
        for dx in (-3.6, 0, 3.6):
            m.box(x + dx, h + 0.6, 1.5, 1.6, 2.3, 0.05, tone(car_, 0.8))
    return m


@builder("building")
def gas_station(name="GAS", wall="f0ece0", trim="d03028", pumps=2, canopy=True, sand="b8a88c", seed=1):
    """An old filling station: office, flat canopy, upright pumps, a disc on a pole."""
    m = Mesh()
    m.box(0, -0.2, 1.5, 16, 0.3, 11, sand).bevel_box(-2.0, 0.1, -2.2, 9.5, 3.6, 4.6, wall, 0.15).box(-2.0, 3.5, -2.2, 10, 0.5, 5.1, trim).box(-2.0, 4.0, -2.2, 9.7, 0.15, 4.8, "e8e4d8")
    m.box(-3.6, 0.5, 0.12, 4.0, 2.1, 0.1, "34506a").box(-3.6, 0.5, 0.18, 0.1, 2.1, 0.1, wall).box(0.6, 0.1, 0.12, 1.2, 2.5, 0.12, tone(trim, 0.8))
    if canopy:
        for x in (-5.2, 3.2):
            m.box(x, 0.1, 5.2, 0.35, 3.8, 0.35, wall)
        m.bevel_box(-1.0, 3.9, 2.7, 11.5, 0.55, 6.6, wall, 0.12).box(-1.0, 4.0, 6.03, 11.5, 0.35, 0.08, trim)
        write(m, name, -1.0, 4.55, 5.8, 1.1, trim, 0.2)
    for k in range(pumps):
        x = -2.4 + k * 2.6
        m.box(x, 0.1, 4.4, 1.2, 0.2, 1.0, "9a968c").bevel_box(x, 0.3, 4.4, 0.75, 1.6, 0.55, trim, 0.1).box(x, 1.25, 4.69, 0.5, 0.42, 0.04, "f8f8f4")
        m.rod((x, 2.2, 4.3), (x, 2.2, 4.5), 0.34, 0.34, "f8f8f4", 12).tube([(x + 0.38, 1.4, 4.4), (x + 0.62, 0.7, 4.5), (x + 0.4, 1.0, 4.6)], 0.035, "202020", 4)
    disc = [(6.6 + math.cos(a) * 1.2, 6.0 + math.sin(a) * 1.2) for a in np.arange(14) * 0.4488]
    m.cyl(6.6, 0, 3.0, 0.12, 0.1, 5.2, "e8e4d8", 6).plate(disc, 3.0, 0.25, trim).plate([(6.6 + (p - 6.6) * 0.8, 6 + (q - 6) * 0.8) for p, q in disc], 3.1, 0.2, "f8f4e8")
    write(m, "66", 6.6, 5.45, 3.22, 1.05, trim, 0.05)
    return m.add(barrels(2, "3a7a8a", spread=0.8, kind="drum"), (5.0, 0.1, -2.2))


@builder("structure")
def water_tank(h=20.0, colour="b8b0a0", roof="8a4030", text=None, seed=1):
    """A round tank under a cone roof on four braced legs."""
    m = Mesh()
    r = h * 0.17
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.rod((sx * r * 1.15, -0.3, sz * r * 1.15), (sx * r * 0.72, h * 0.6, sz * r * 0.72), 0.2, 0.16, "6a625a", 5)
    for k in range(3):
        f0, f1 = 1.15 - 0.143 * k, 1.15 - 0.143 * (k + 1)
        y0, y1 = h * 0.2 * k, h * 0.2 * (k + 1)
        for s in (-1, 1):
            m.rod((-r * f0, y0, s * r * f0), (r * f1, y1, s * r * f1), 0.05, 0.05, "6a625a", 3).rod((r * f0, y0, s * r * f0), (-r * f1, y1, s * r * f1), 0.05, 0.05, "6a625a", 3)
            m.rod((s * r * f0, y0, -r * f0), (s * r * f1, y1, r * f1), 0.05, 0.05, "6a625a", 3).rod((-r * f1, y1, s * r * f1), (r * f1, y1, s * r * f1), 0.07, 0.07, "6a625a", 3)
    m.rings(0, 0, [(h * 0.56, r * 0.35), (h * 0.62, r * 0.98), (h * 0.64, r)], tone(colour, 0.75), 14).cyl(0, h * 0.6, 0, r * 1.18, r * 1.18, 0.18, "6a625a", 14)
    for k in range(4):
        m.cyl(0, h * (0.64 + 0.0625 * k), 0, r, r, h * 0.0625, tone(colour, 1.06 if k % 2 else 0.94), 14)
    m.cyl(0, h * 0.89, 0, r * 1.1, 0.05, h * 0.11, roof, 14).cyl(0, 0, 0, 0.22, 0.22, h * 0.6, "6a625a", 7)
    if text:
        write(m, text, 0, h * 0.72, r + 0.05, h * 0.09, "8a3028", 0.12)
    return m


@builder("rock")
def buttes(kind="mittens", h=70.0, colours=("b8552c", "c8643a", "a0451f"), seed=1):
    """Monument Valley: sheer red walls on a skirt of scree. kind: mittens (each with its thumb), broad, mesa."""
    m, rng = Mesh(), rng_of(seed)

    def butte(x, z, w, d, tall, thumb=0):
        n = 16
        turn = np.arange(n) * 2 * math.pi / n
        rough = rng.uniform(0.86, 1.08, n) * np.where(np.arange(n) % 2, 0.93, 1.03)
        ring = lambda y, f: np.stack([x + f * w * rough * np.sign(np.cos(turn)) * np.abs(np.cos(turn)) ** 0.7, np.full(n, float(y)) + rng.uniform(-0.012, 0.012, n) * tall, z + f * d * rough * np.sign(np.sin(turn)) * np.abs(np.sin(turn)) ** 0.7], 1)
        rows = [ring(y * tall, f) for y, f in ((-0.03, 2.05), (0.12, 1.72), (0.13, 1.66), (0.3, 1.2), (0.38, 1.04), (0.4, 0.98), (0.66, 0.95), (0.68, 0.92), (0.96, 0.88), (1.0, 0.8))]
        shades = (2, 1, 2, 0, 1, 1, 0, 1, 2)
        for k in range(len(rows) - 1):
            for i in range(n):
                j = (i + 1) % n
                m.solid([[rows[k][i], rows[k][j], rows[k + 1][j]], [rows[k][i], rows[k + 1][j], rows[k + 1][i]]], (x, tall * 0.3, z), tone(colours[shades[k]], 0.86 if i % 2 and k >= 4 else 1.05))
        m.solid([[rows[-1][i], rows[-1][(i + 1) % n], rows[-1].mean(0)] for i in range(n)], (x, 0, z), tone(colours[1], 1.15))
        if thumb:
            tx = x + thumb * w * 1.22
            m.rings(tx, z, [(tall * 0.2, w * 0.34), (tall * 0.45, w * 0.2), (tall * 0.7, w * 0.17), (tall * 0.84, w * 0.12), (tall * 0.88, w * 0.04)], [colours[0], colours[1], colours[0], colours[1]], 8, 0.12, seed)
    if kind == "mittens":
        butte(-h * 0.85, 0, h * 0.34, h * 0.28, h, 1)
        butte(h * 1.1, -h * 0.4, h * 0.32, h * 0.27, h * 0.94, -1)
    elif kind == "broad":
        butte(0, 0, h * 0.62, h * 0.5, h)
    else:
        for x, z, w, tall in ((-1.6, 0, 0.8, 0.7), (0.2, -0.3, 0.34, 1.0), (1.5, 0.1, 0.62, 0.82)):
            butte(x * h, z * h, w * h, h * 0.36, h * tall)
    return m


@builder("furniture")
def motel_sign(text="MOTEL", sub="VACANCY", h=11.0, seed=1):
    """A tall roadside sign of the fifties: a swept arrow with bulbs, a name board, a star."""
    m = Mesh()
    for x in (-1.2, 0.6):
        m.box(x, -0.3, 0, 0.3, h * 0.86, 0.3, "e8e0d0")
    m.bevel_box(0.2, h * 0.6, 0.1, 5.8, 2.2, 0.55, "d8302c", 0.15).box(0.2, h * 0.6 + 0.12, 0.36, 5.4, 1.96, 0.1, "241c2c")
    write(m, text, 0.2, h * 0.6 + 0.45, 0.45, 1.35, "ffd040", 0.08)
    m.bevel_box(-0.3, h * 0.42, 0.1, 4.2, 1.3, 0.4, "30a8b0", 0.12)
    write(m, sub, -0.3, h * 0.42 + 0.35, 0.34, 0.62, "f8f4e8", 0.06)
    arrow = [(-3.2, h * 0.86), (2.4, h * 0.95), (3.9, h * 0.8), (4.1, h * 0.55), (4.5, h * 0.55), (3.5, h * 0.4), (2.6, h * 0.56), (3.1, h * 0.56), (2.9, h * 0.74), (2.0, h * 0.82), (-3.2, h * 0.78)]
    for a, b, c, d in ((0, 1, 9, 10), (1, 2, 8, 9), (2, 3, 7, 8)):
        m.plate([arrow[a], arrow[b], arrow[c], arrow[d]], 0, 0.4, "f0b820")
    m.plate(arrow[4:7], 0, 0.4, "f0b820")
    for t in np.linspace(0, 1, 9):
        m.ball(-3.0 + 5.0 * t, h * (0.82 + 0.065 * t), 0.26, 0.13, "ffe060", 5)
    star = Mesh()
    for k in range(5):
        a = math.pi / 2 + k * 2 * math.pi / 5
        star.plate([(0.42 * math.cos(a - 0.63), 0.42 * math.sin(a - 0.63)), (1.1 * math.cos(a), 1.1 * math.sin(a)), (0.42 * math.cos(a + 0.63), 0.42 * math.sin(a + 0.63)), (0, 0)], 0, 0.3, "ff5060")
    return m.add(star, (-2.8, h * 0.93, 0.1))


@builder("plant")
def tumbleweed(r=0.8, colour="b8945c", seed=1):
    """A ball of tangled dry twigs."""
    m, rng = Mesh(), rng_of(seed)
    m.ball(0, r * 0.95, 0, r * 0.66, tone(colour, 0.62), 7, 0.95, 0.15, seed)
    for _ in range(11):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        u = np.cross(n, [0.3, 1, 0.2])
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        size = r * rng.uniform(0.82, 1.04)
        m.tube([np.array([0, r, 0]) + n * r * 0.12 + (u * math.cos(a) + v * math.sin(a)) * size for a in np.linspace(0, 5.6, 8)], r * 0.035, tone(colour, rng.uniform(0.8, 1.2)), 3)
    return m


@builder("plant")
def sagebrush(r=0.9, leaf="9aa888", seed=1):
    """A round grey-green shrub of upright sprigs."""
    m, rng = Mesh(), rng_of(seed)
    m.ball(0, r * 0.45, 0, r * 0.66, tone(leaf, 0.66), 8, 0.75, 0.15, seed)
    for k in range(22):
        a, f = k * 2.4, math.sqrt((k + 0.5) / 22)
        x, z = math.cos(a) * r * 0.75 * f, math.sin(a) * r * 0.75 * f
        m.rod((x * 0.7, r * 0.25, z * 0.7), (x * 1.3, r * (1.25 - 0.55 * f) * rng.uniform(0.85, 1.1), z * 1.3), r * 0.15, 0.0, tone(leaf, rng.uniform(0.85, 1.2)), 4)
    return m


# ---------------------------------------------------------------- Mexico

@builder("structure")
def road_tunnel(span=40.0, h=11.0, depth=9.0, stone="9a7c5c", glow="ffc050", seed=1):
    """The mouth of an old vaulted street tunnel: rough stones round the arch, a wall above with plants, lamps inside."""
    from structures import spandrel, voussoirs
    m, rng = Mesh(), rng_of(seed)
    rise, thick = 5.0, 1.6
    voussoirs(m, 0, 0, 0, span, rise, thick, depth, tone(stone, 1.05), h - rise, 21)
    spandrel(m, 0, h - rise, 0, span, rise, thick, h + 4.5, depth * 0.94, tone(stone, 0.9), 12)
    for s in (-1, 1):
        m.box(s * (span / 2 + 3.4), -0.4, 0, 5.2, h + 4.9, depth * 0.96, tone(stone, 0.92))
        for k in range(16):
            m.box(s * (span / 2 + rng.uniform(1.4, 5.4)), rng.uniform(0, h + 3), depth * 0.48, rng.uniform(0.9, 1.9), 0.65, 0.35, tone(stone, rng.uniform(0.85, 1.2)))
    m.box(0, h + 4.4, 0, span + 13, 0.7, depth * 1.05, tone(stone, 1.15))
    for k in range(9):
        m.ball(-span * 0.5 + k * span / 8, h + 5.0, depth * 0.3, rng.uniform(0.8, 1.5), tone("5a8a34", rng.uniform(0.8, 1.2)), 6, 0.7, 0.2, k)
    for k in range(5):
        a = math.pi * (0.2 + 0.15 * k)
        m.ball(math.cos(a) * (span / 2 - 0.8), h - rise + math.sin(a) * (rise - 0.7), depth * 0.3, 0.42, glow, 7)
    return m


@builder("building")
def kiss_alley(left="e8a030", right="d0485a", seed=1):
    """Two tall houses so close that their balconies almost touch over the lane."""
    m = Mesh()
    for s, wall, wid in ((-1, left, 7.0), (1, right, 7.0)):
        x = s * (wid / 2 + 0.85)
        m.add(house(wid, 9, 10.5, wall, "8a5038", "flat", 3, window="2c3c58", trim="f0e0c0", door="5a3a24"), (x, 0, 0))
        for y, z in ((4.0, 1.5), (7.4, 1.5), (5.6, -1.6)):
            bx = s * 0.55
            m.box(bx, y, z, 0.75, 0.16, 2.2, "6a4a34")
            for k in range(6):
                m.box(s * 0.2, y + 0.1, z - 1.0 + k * 0.4, 0.06, 0.95, 0.06, "202024")
            m.box(s * 0.2, y + 1.05, z, 0.08, 0.08, 2.2, "202024")
            for k in range(3):
                m.ball(s * 0.32, y + 0.35, z - 0.7 + 0.7 * k, 0.26, ("e83a6a", "f8d040", "50a040")[k], 5)
    for k in range(7):
        m.box(0, k * 0.24, -k * 0.7, 1.7, 0.24, 0.72, "a89078")
    return m.box(-0.55, 5.2, 4.7, 0.06, 0.06, 0.9, "202024").box(-0.55, 4.6, 5.1, 0.32, 0.5, 0.32, "ffd060")


@builder("building")
def basilica(wall="f0b830", trim="c84a30", dome="c84a30", h=10.0, seed=1):
    """A baroque basilica in yellow and red: two unequal bell towers, a scrolled front and a dome behind."""
    m = Mesh()
    m.box(0, -0.3, -3, 13, h + 0.3, 20, wall).box(0, h, -3, 13.6, 0.6, 20.6, trim)
    m.plate([(-5.0, h), (5.0, h), (4.4, h + 1.4), (2.6, h + 1.8), (1.6, h + 3.4), (0, h + 4.0), (-1.6, h + 3.4), (-2.6, h + 1.8), (-4.4, h + 1.4)], 7.0, 0.8, wall)
    m.plate([(-1.9, 0), (1.9, 0), (1.9, 3.8), (0, 5.4), (-1.9, 3.8)], 7.1, 0.4, trim)
    pane(m, 0, 0, 7.3, 2.4, 4.4, "4a2c1c", trim, False, True)
    pane(m, 0, 6.4, 7.0, 1.6, 2.2, "34506a", trim, False, True)
    for x in (-3.0, 3.0):
        m.box(x, 0, 7.05, 0.7, h, 0.35, trim)
    for s, tall in ((-1, h + 7), (1, h + 10)):
        x = s * 6.6
        m.box(x, -0.3, 5.2, 4.2, h + 1.0, 4.2, wall).box(x, h + 0.5, 5.2, 4.7, 0.5, 4.7, trim)
        m.add(tower(tall - h, 2.3, wall, dome, "dome", 8, "2a2430", trim), (x, h + 0.8, 5.2))
    m.cyl(0, h, -6.5, 4.4, 4.2, 3.0, wall, 12).dome(0, h + 3.0, -6.5, 4.4, dome, 4.2, 14, 5, tone(dome, 1.2))
    for a in np.arange(8) * math.pi / 4:
        m.box(math.cos(a) * 4.2, h + 0.9, -6.5 + math.sin(a) * 4.2, 0.9, 1.5, 0.9, "34506a", -a)
    m.cyl(0, h + 7.0, -6.5, 0.9, 0.8, 1.6, wall, 8).dome(0, h + 8.6, -6.5, 0.9, trim, None, 8, 3)
    for k in range(4):
        m.box(0, 0, 8.0 + k * 0.6, 10 - k * 0.2, 0.9 - k * 0.22, 0.62, "c8b498")
    return m


@builder("building")
def theatre(stone="b89c7c", bronze="4a3a28", seed=1):
    """A neoclassical theatre: a flight of steps, twelve columns, a flat balustraded top with a row of bronze muses."""
    m = Mesh()
    w, d, h = 22.0, 12.0, 9.0
    for k in range(6):
        m.box(0, 0.35 * k, d / 2 + 3.9 - 0.7 * k, w - 1, 0.35, 0.8, tone(stone, 1.05 if k % 2 else 0.95))
    m.box(0, -0.3, 0, w, 2.4, d, tone(stone, 0.85)).box(0, 2.1, -1.5, w, h, d - 3, stone)
    for k in range(8):
        x = -w / 2 + 1.2 + k * (w - 2.4) / 7
        m.box(x, 2.1, d / 2 - 0.4, 1.1, 0.5, 1.1, tone(stone, 0.9)).cyl(x, 2.6, d / 2 - 0.4, 0.42, 0.36, h - 1.7, tone(stone, 1.1), 10).box(x, h + 0.9, d / 2 - 0.4, 1.1, 0.5, 1.1, tone(stone, 1.12))
        if k < 7:
            pane(m, x + (w - 2.4) / 14, 2.1, d / 2 - 3.0, 1.6, 4.8, "3a2418", tone(stone, 1.15), False, True)
        m.add(figure(3.2, bronze, 0.5, "raised" if k % 2 else "still", stone), (x, h + 3.7, d / 2 - 0.6))
    m.box(0, h + 1.4, 0, w + 0.8, 1.3, d + 0.6, tone(stone, 1.08)).box(0, h + 2.7, 0, w + 1.4, 0.3, d + 1.2, tone(stone, 1.16)).box(0, h + 3.0, d / 2 - 0.6, w, 0.7, 0.6, stone)
    write(m, "TEATRO JUAREZ", 0, h + 1.65, d / 2 + 0.35, 0.85, "5a3c24", 0.08)
    for s in (-1, 1):
        m.add(figure(1.6, bronze, 1.6, "still", stone), (s * (w / 2 + 0.6), 0, d / 2 + 3))
    return m


@builder("building")
def university(wall="f4f2ec", seed=1):
    """A white crested university front above a very wide stair."""
    m = Mesh()
    m.add(steps(20, 22, 0.42, 0.55, "d8d0c0", ("c8beac", "c8beac"), wall), (0, 0, 10))
    y, z = 9.2, -9
    m.box(0, -0.3, z, 26, y + 0.3, 12, tone(wall, 0.85)).box(0, y, z, 26, 15, 11, wall)
    for f in range(4):
        for x in (-10.5, -7.5, -4.5, 4.5, 7.5, 10.5):
            pane(m, x, y + 1.0 + f * 3.5, z + 5.5, 1.3, 2.1, "34506a", tone(wall, 0.92), True, True)
    m.box(0, y, z + 5.9, 5.0, 17, 1.0, tone(wall, 1.05))
    pane(m, 0, y, z + 6.4, 2.8, 5.4, "4a3020", tone(wall, 0.85), False, True)
    for f in range(2):
        pane(m, 0, y + 7.0 + f * 4.4, z + 6.4, 1.8, 2.8, "34506a", tone(wall, 0.85), False, True)
    n = 17
    for k in range(n):  # the crest: pinnacles rising towards the middle
        x = -12.6 + 25.2 * k / (n - 1)
        rise = 1.4 + 3.4 * max(0, 1 - abs(x) / 5.5)
        m.box(x, y + 15, z + 5.2, 0.9, rise, 0.9, wall).cyl(x, y + 15 + rise, z + 5.2, 0.6, 0.0, 1.1, tone(wall, 1.05), 4)
    return m


@builder("monument")
def torch_giant(h=20.0, stone="d08a78", base="4a4644", seed=1):
    """El Pipila: a pink stone giant braced on one bent leg, torch held high, on a dark stepped base."""
    m = Mesh()
    m.box(0, -0.4, 0, h * 0.62, h * 0.12 + 0.4, h * 0.5, tone(base, 0.85)).box(0, h * 0.12, 0, h * 0.5, h * 0.12, h * 0.4, base).box(0, h * 0.12, -h * 0.16, h * 0.7, h * 0.42, h * 0.1, tone(base, 1.15))
    y = h * 0.24
    hip, chest = np.array([0, y + h * 0.36, 0]), np.array([-h * 0.02, y + h * 0.58, 0])
    m.tube([hip + [-h * 0.05, 0, 0], (-h * 0.09, y + h * 0.18, h * 0.02), (-h * 0.08, y, 0)], [h * 0.075, h * 0.055, h * 0.04], stone, 8)
    m.tube([hip + [h * 0.05, 0, 0], (h * 0.15, y + h * 0.27, h * 0.12), (h * 0.14, y + h * 0.1, h * 0.08)], [h * 0.075, h * 0.058, h * 0.042], stone, 8)
    m.box(-h * 0.08, y, h * 0.03, h * 0.09, h * 0.04, h * 0.17, stone).box(h * 0.14, y, h * 0.09, h * 0.12, h * 0.1, h * 0.14, tone(base, 1.1))
    m.tube([hip - [0, h * 0.02, 0], hip + [0, h * 0.1, 0], chest, chest + [0, h * 0.08, 0]], [h * 0.09, h * 0.085, h * 0.115, h * 0.05], stone, 10, 1.15)
    m.rings(0, 0, [(y + h * 0.3, h * 0.125), (y + h * 0.42, h * 0.1)], tone(stone, 0.85), 10, 0.06, 2, 0.75)
    head(m, chest[0], y + h * 0.71, h * 0.01, h * 0.055, stone, tone(stone, 0.8))
    m.tube([chest + [-h * 0.1, h * 0.03, 0], (-h * 0.2, y + h * 0.74, h * 0.02), (-h * 0.17, y + h * 0.92, h * 0.03)], [h * 0.046, h * 0.038, h * 0.03], stone, 7)
    m.tube([chest + [h * 0.1, h * 0.03, 0], (h * 0.2, y + h * 0.48, h * 0.06), (h * 0.16, y + h * 0.31, h * 0.14)], [h * 0.046, h * 0.038, h * 0.03], stone, 7)
    m.rod((-h * 0.17, y + h * 0.88, h * 0.03), (-h * 0.165, y + h * 1.04, h * 0.03), h * 0.014, h * 0.03, "8a6a3c", 7)
    return m.rings(-h * 0.165, h * 0.03, [(y + h * 1.03, h * 0.03), (y + h * 1.08, h * 0.05), (y + h * 1.14, h * 0.028), (y + h * 1.21, 0)], ["ff9a20", "ffb830", "ffd850"], 7, 0.15, 3)


@builder("people")
def mariachi(seed=1):
    """Five musicians in black and silver with wide hats, guitars, a violin and a trumpet."""
    m = Mesh()
    for k in range(5):
        x, z = -3.2 + k * 1.6, 0.4 * (k % 2)
        person(m, x, 0, z, "1c1c24", "1c1c24", 1.0, "f0e4c8" if k % 2 else "2a2430", brim=0.52)
        for side in (-1, 1):
            for j in range(4):
                m.ball(x + side * 0.2, 0.2 + j * 0.2, z + 0.04, 0.025, "e0e4e8", 4)
        m.box(x, 1.33, z + 0.17, 0.34, 0.1, 0.06, "d02c30")
        if k in (0, 2, 3):
            big = 1.35 if k == 2 else 1.0
            for dx, r in ((0.12, 0.2), (-0.12, 0.15)):
                m.rod((x + dx * big, 1.0, z + 0.26), (x + dx * big, 1.0, z + 0.4), r * big, r * big, "c07830", 10)
            m.rod((x - 0.1, 1.04, z + 0.34), (x - 0.75 * big, 1.32, z + 0.3), 0.035, 0.03, "5a3018", 4).rod((x + 0.05, 1.0, z + 0.39), (x + 0.05, 1.0, z + 0.42), 0.07, 0.07, "201410", 8)
        elif k == 1:
            m.box(x + 0.22, 1.42, z + 0.3, 0.16, 0.07, 0.42, "a85a24").rod((x + 0.05, 1.5, z + 0.5), (x + 0.75, 1.5, z + 0.35), 0.015, 0.015, "f0e4c8", 3)
        else:
            m.rod((x, 1.52, z + 0.16), (x, 1.56, z + 0.62), 0.03, 0.03, "e8c040", 5).rod((x, 1.56, z + 0.6), (x, 1.57, z + 0.78), 0.03, 0.13, "e8c040", 8)
    return m


@builder("plant")
def agave(r=1.3, leaf="5a9a9a", n=16, rows=1, step=3.4, seed=1):
    """Blue agave: rosettes of stiff pointed leaves, singly or in a planted block."""
    one, rng = Mesh(), rng_of(seed)
    for k in range(n):
        a, up = k * 2.4, 0.25 + 0.75 * (k / n)
        out = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-math.sin(a), 0, math.cos(a)])
        tip = out * r * (1.05 - 0.62 * up) * 1.15 + [0, r * (0.35 + 1.0 * up), 0]
        mid = tip * 0.5 + [0, -r * 0.04, 0]
        w = r * 0.13
        one.quad(side * w * 0.8, mid + side * w, tip, mid - side * w, tone(leaf, 0.8 + 0.4 * up * rng.uniform(0.85, 1.1)))
        one.tris([[side * w * 0.8, mid - side * w, -side * w * 0.8], [side * w * 0.8, -side * w * 0.8, mid - side * w]], tone(leaf, 0.75))
    one.ball(0, r * 0.2, 0, r * 0.3, tone(leaf, 0.7), 6)
    if rows == 1:
        return one
    m = Mesh()
    for i in range(rows):
        for j in range(rows):
            m.add(one, ((i - (rows - 1) / 2) * step + 0.5 * step * (j % 2), 0, (j - (rows - 1) / 2) * step), rng.uniform(0, 6), rng.uniform(0.85, 1.1))
    return m


@builder("structure")
def mezcal_yard(seed=1):
    """A mezcal palenque: a smoking stone pit, a donkey-drawn millstone, agave hearts and barrels under a roof."""
    from waters import steam
    m, rng = Mesh(), rng_of(seed)
    for k in range(14):
        a = k * 0.449
        m.rock(-4 + 2.4 * math.cos(a), -0.2, 1 + 2.4 * math.sin(a), 0.5, tone("8a7868", rng.uniform(0.85, 1.15)), 0.7, k, bands=3, sides=6)
    m.cyl(-4, 0.05, 1, 2.2, 2.2, 0.12, "2a1c14", 12)
    for k in range(7):
        m.ball(-4 + 1.2 * math.cos(k * 0.9), 0.4, 1 + 1.2 * math.sin(k * 0.9), 0.4, ("d8b068", "c89850")[k % 2], 6)
    m.add(steam(4.5, 0.6, None or "3a2a20", "e0dcd4", 1), (-4, 0.3, 1))
    m.cyl(3.2, 0, 2.2, 2.6, 2.6, 0.45, "a8947c", 14).cyl(3.2, 0.45, 2.2, 2.2, 2.2, 0.06, "7a5a3a", 14)
    m.rod((4.3, 1.45, 2.2), (4.85, 1.45, 2.2), 1.0, 1.0, "b8aa98", 14).rod((3.2, 1.45, 2.2), (6.8, 1.45, 2.2), 0.1, 0.1, "6a4a2c", 5).cyl(3.2, 0.4, 2.2, 0.14, 0.14, 2.2, "6a4a2c", 6)
    for x in (-1.5, 2, 5.5):
        for z in (-4.5, -1.6):
            m.cyl(x, 0, z, 0.12, 0.1, 3.0 if z < -3 else 2.5, "6a4a2c", 6)
    m.solid([[(-2.3, 3.1, -5.2), (6.3, 3.1, -5.2), (6.3, 2.4, -0.9)], [(-2.3, 3.1, -5.2), (6.3, 2.4, -0.9), (-2.3, 2.4, -0.9)]], (2, -9, -3), "b89458").solid([[(-2.3, 3.0, -5.2), (6.3, 3.0, -5.2), (6.3, 2.3, -0.9)], [(-2.3, 3.0, -5.2), (6.3, 2.3, -0.9), (-2.3, 2.3, -0.9)]], (2, 9, -3), "6a5030")
    return m.add(barrels(6, "9a6434", "3a3430", 2.8), (2, 0, -3.2))


@builder("plant")
def organ_pipe(h=5.0, green="4e7a44", n=13, seed=1):
    """Organ pipe cactus: many straight ribbed columns from one foot."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        a, f = k * 2.4, math.sqrt(k / n)
        x, z, tall = math.cos(a) * f * h * 0.26, math.sin(a) * f * h * 0.26, h * (1 - 0.4 * f) * rng.uniform(0.85, 1.1)
        r = h * 0.04
        for j in range(4):  # ribs
            m.box(x, 0, z, r * 1.9, tall, r * 0.55, tone(green, (0.85, 1.12)[j % 2]), j * math.pi / 4 + a)
        m.ball(x, tall, z, r, tone(green, 1.2), 6)
    return m


@builder("rock")
def petrified_falls(w=44.0, h=30.0, stone=("d8ccb0", "c4b494", "e4dcc6"), seed=1):
    """A frozen cascade of minerals: fluted white and ochre curtains hanging from a cliff, a few green tufts on top."""
    m, rng = Mesh(), rng_of(seed)
    m.rings(0, -8, [(-1, w * 0.62), (h * 0.5, w * 0.48), (h * 0.9, w * 0.36), (h * 0.96, w * 0.33)], "9a8a6c", 14, 0.05, seed, 0.4)
    n = 34
    for k in range(n):
        u = -1 + 2 * (k + 0.5) / n
        x, z = u * w * 0.42, 5.0 * math.cos(u * 1.45) - 1.0
        top, foot = h * (1 - 0.12 * u * u) * rng.uniform(0.94, 1.02), (0 if abs(u) < 0.75 else h * rng.uniform(0.0, 0.25))
        r = w / n * rng.uniform(0.62, 1.0)
        c = stone[int(rng.integers(3))]
        m.tube([(x * 0.86, top, z - 2.6), (x * 0.93, top * 0.93, z - 0.6), (x, top * 0.55, z + 0.5), (x * 1.06, foot, z + 1.8 + rng.uniform(0, 0.8))], [r * 0.8, r, r * 0.9, r * 1.25], tone(c, rng.uniform(0.92, 1.05)), 5)
    m.box(0, h * 0.93, -7, w * 0.62, h * 0.05, 9, "d8ccb0")
    for k in range(6):
        m.ball(rng.uniform(-0.3, 0.3) * w, h * 0.99, -7 + rng.uniform(-3, 2), rng.uniform(0.8, 1.6), "6a7a3c", 6, 0.8, 0.2, k)
    return m


@builder("water")
def edge_pool(seed=1):
    """A mineral pool that ends at the drop: turquoise water, pale stepped rims, a bare tree and two bathers."""
    from plants import deadtree
    m = Mesh()
    for k, (r, y, c) in enumerate(((12.0, 0.0, "c8b890"), (11.0, 0.35, "e0d4b4"), (10.0, 0.6, "f0e8d0"))):
        m.rings(0, 0, [(y - 0.8, r * 1.04), (y, r)], c, 16, 0.05, 3 + k, 0.6)
    m.rings(0, 0, [(0.55, 9.4), (0.66, 9.4)], "58c0b0", 16, 0.05, 5, 0.58).rings(0, 0, [(0.6, 7.2), (0.7, 7.2)], "2a9c9c", 16, 0.06, 6, 0.5)
    for x, z, s in ((-6, 3.6, 1.8), (2, 4.4, 1.3), (8, -1.8, 1.6)):
        m.rings(x, z, [(0.4, s), (0.72, s * 0.9)], "d8c8a0", 10, 0.1, int(s * 9), 0.7).rings(x, z, [(0.7, s * 0.7), (0.76, s * 0.7)], "7ad0b8", 10, 0.1, 4, 0.7)
    m.add(deadtree(5.5, "8a7058", 4), (-9.6, 0.3, -2.5))
    person(m, 3.0, 0.1, 1.0, "c89068", "2a6ab0", pose="sit")
    return person(m, -1.5, 0.05, -1.4, "e04a5a", "e04a5a", pose="sit")


@builder("rock")
def knob_stones(h=12.0, colour="a08468", seed=1):
    """Tall stone pillars like stacked knobs, as in the valleys by Creel."""
    m, rng = Mesh(), rng_of(seed)
    for k, (x, z, tall) in enumerate(((0, 0, 1.0), (-5.0, -1.5, 0.76), (4.6, -1.0, 0.86), (8.8, 0.8, 0.5), (-9.0, 0.6, 0.45))):
        y, n = -0.3, 4
        lean = rng.uniform(-0.3, 0.3)
        for j in range(n):
            r = h * tall * (0.2, 0.15, 0.13, 0.17)[j] * rng.uniform(0.9, 1.1)
            high = h * tall * 0.27
            m.rock(x + lean * j, y, z, r, tone(colour, rng.uniform(0.88, 1.12)), high / r * 0.54, seed + k * 7 + j, tone(colour, 1.18), 0.14, 4, 9)
            y += high
    return m
