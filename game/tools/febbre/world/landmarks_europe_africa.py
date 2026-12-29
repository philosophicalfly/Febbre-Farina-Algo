"""Makers for the places of Italy, Norway, Iceland, Montenegro, Egypt, Morocco and Namibia."""
import math

import numpy as np

from animals import person
from buildings import battlements, chimney, church, house, pane, tiles, tower
from kit import Mesh, blend, builder, rng_of, tone
from monuments import figure, head, write
from plants import tree
from structures import steps
from things import wheel


def disc(m, x, y, z, r, colour, depth=0.1, sides=14):
    """A round plate facing the road."""
    return m.plate([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.arange(sides) * 2 * math.pi / sides], z, depth, colour)


def two_wheeler(m, r, gauge, thick=0.05, tyre="1c1c1e", hub="b8bcc0"):
    """Two spoked wheels in line along z, `gauge` apart."""
    for z in (-gauge / 2, gauge / 2):
        m.tube([(0, r + r * 0.92 * math.sin(a), z + r * 0.92 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 13)], thick, tyre, 5)
        m.rod((-0.05, r, z), (0.05, r, z), r * 0.14, r * 0.14, hub, 6)
        for k in range(4):
            a = k * math.pi / 4
            m.rod((0, r - r * 0.86 * math.sin(a), z - r * 0.86 * math.cos(a)), (0, r + r * 0.86 * math.sin(a), z + r * 0.86 * math.cos(a)), 0.012, 0.012, hub, 3)


# ---------------------------------------------------------------- Italy

@builder("building")
def tiled_dome(wall="f4e8cc", tiles_=("e0b030", "3a8a5a", "2a6ab0"), h=15.0, seed=1):
    """A seaside church under a great dome of patterned majolica, its bell tower beside it."""
    m = Mesh()
    m.bevel_box(0, -0.4, 0, 13, 8.4, 14, wall).box(0, 7.8, 0, 13.6, 0.5, 14.6, "fff8e8")
    m.box(0, 0, 7.05, 2.4, 4.2, 0.2, "fff8e8").box(0, 0, 7.12, 1.7, 3.6, 0.2, "6a4028")
    for x in (-4.2, 4.2):
        m.box(x, 0, 7.05, 0.8, 7.8, 0.3, "fff8e8")
        pane(m, x * 0.58, 4.4, 7.05, 1.0, 2.0, "34506a", "fff8e8", arched=True)
    m.plate([(-3.4, 8.3), (3.4, 8.3), (0, 10.6)], 7.0, 0.5, "fff8e8")
    m.cyl(0, 8.2, -1, 4.8, 4.7, 2.2, wall, 16)
    for a in np.arange(8) * math.pi / 4:
        m.box(math.cos(a) * 4.7, 8.8, -1 + math.sin(a) * 4.7, 0.8, 1.2, 0.8, "34506a", -a)
    rings = [(10.4 + 5.2 * math.sin(a), 5.0 * math.cos(a)) for a in np.linspace(0, math.pi / 2 - 0.12, 8)]
    m.rings(0, -1, rings, [tiles_[k % 3] for k in range(7)], 18)
    m.cyl(0, 15.5, -1, 0.7, 0.6, 1.4, "fff8e8", 8).dome(0, 16.9, -1, 0.75, tiles_[1], sides=8, bands=2).cyl(0, 17.5, -1, 0.05, 0.05, 1.2, "8a7a40", 4)
    return m.add(tower(h, 1.7, wall, tiles_[0], "dome", 4), (-9.0, 0, -3.5))


@builder("vehicle")
def scooter(colour="6ac0b0", rider=False, helmet="f4f4f0", shirt="3a6aa8", cargo=None, seed=1):
    """A rounded 1950s motor scooter: leg shield, step-through floor, swelling flanks; with a rider if asked."""
    m = Mesh()
    for z in (-0.62, 0.66):
        m.rod((-0.05, 0.24, z), (0.05, 0.24, z), 0.24, 0.24, "1c1c1e", 12).rod((-0.06, 0.24, z), (0.06, 0.24, z), 0.13, 0.13, "d8dce0", 8)
    m.tube([(0, 0.44, -0.92), (0, 0.6, -0.72), (0, 0.63, -0.42), (0, 0.5, -0.12)], [0.1, 0.22, 0.24, 0.12], colour, 9)
    for s in (-1, 1):
        m.ball(s * 0.17, 0.46, -0.56, 0.2, tone(colour, 1.06), 8, 0.9)
        m.rod((s * 0.06, 0.95, 0.5), (s * 0.34, 1.0, 0.44), 0.025, 0.03, "2a2a2c", 5).rod((s * 0.3, 1.0, 0.47), (s * 0.36, 1.2, 0.5), 0.012, 0.012, "b0b4b8", 3).ball(s * 0.37, 1.24, 0.5, 0.055, "c8d0d8", 6)
    m.box(0, 0.26, 0.1, 0.36, 0.07, 0.6, tone(colour, 0.85))
    m.tube([(0, 0.3, 0.36), (0, 0.62, 0.5), (0, 0.98, 0.48)], [0.2, 0.22, 0.12], colour, 8).tube([(0, 0.24, 0.66), (0, 0.5, 0.62), (0, 0.9, 0.5)], 0.035, "c8ccd0", 5)
    m.ball(0, 0.47, 0.72, 0.15, colour, 7, 0.7).ball(0, 1.0, 0.56, 0.1, "fff0b8", 8).bevel_box(0, 0.8, -0.44, 0.28, 0.1, 0.66, "3a2a22").box(0, 0.5, -0.99, 0.12, 0.08, 0.04, "e03a2a")
    if rider:
        person(m, 0, 0.88, -0.32, shirt, "30384a", 0.92, pose="ride")
        m.ball(0, 1.64, -0.31, 0.17, helmet, 9, 1.0)
    if cargo:
        m.bevel_box(0, 0.86, -0.92, 0.6, 0.5, 0.5, cargo)
    return m


@builder("structure")
def lemon_pergola(length=16.0, d=5.0, seed=1):
    """Chestnut poles carrying a roof of lemon leaves, the yellow fruit hanging through."""
    m, rng = Mesh(), rng_of(seed)
    n = int(length / 4) + 1
    for k in range(n):
        x = -length / 2 + k * length / (n - 1)
        for z in (-d / 2, d / 2):
            m.rod((x, -0.3, z), (x + rng.uniform(-0.1, 0.1), 3.1, z), 0.09, 0.07, "7a5636", 5)
        m.rod((x, 3.05, -d / 2 - 0.4), (x, 3.12, d / 2 + 0.4), 0.06, 0.06, "8a6440", 5)
        if k < n - 1:
            m.tube([(x + 2, -0.2, 0), (x + 1.8, 1.4, 0.1), (x + 2.2, 2.8, 0)], [0.16, 0.12, 0.09], "6a5038", 6)
    for z in (-d / 2, 0, d / 2):
        m.rod((-length / 2 - 0.4, 3.2, z), (length / 2 + 0.4, 3.2, z), 0.05, 0.05, "8a6440", 4)
    for k in range(int(length * 1.5)):
        x, z = rng.uniform(-0.5, 0.5) * length, rng.uniform(-0.5, 0.5) * d
        m.ball(x, 3.35 + rng.uniform(-0.05, 0.25), z, rng.uniform(0.6, 1.0), tone("3f7a2c", rng.uniform(0.85, 1.25)), 6, 0.45, 0.2, seed + k)
    for k in range(int(length * 2)):
        m.ball(rng.uniform(-0.48, 0.48) * length, rng.uniform(2.65, 2.95), rng.uniform(-0.5, 0.55) * d, 0.13, "f8d020", 5, 1.25)
    return m


@builder("building")
def striped_cathedral(seed=1):
    """Amalfi's cathedral: bands of light and dark stone, a porch of pointed arches, gold mosaic in the
    gable, all at the top of a broad stair."""
    m = Mesh()
    pale, dark = "f0e6d0", "6a5a50"
    m.add(steps(12, 14, 0.4, 0.7, "d8d0c0", ("c8bca8", "d8d0c0"), "e8e0d0"), (0, 0, 9.5))
    m.box(0, -0.4, -9, 18, 6.0, 20, "b8a890")
    for k in range(8):
        m.box(0, 5.6 + k * 0.9, -8.5, 15.0, 0.9, 16, pale if k % 2 else dark)
    for x in np.linspace(-6, 6, 5):
        m.box(x, 5.6, 0.7, 2.0, 4.6, 0.3, "2a2430").plate([(x - 1, 10.2), (x + 1, 10.2), (x, 11.6)], 0.7, 0.3, "2a2430")
        for s in (-1, 1):
            m.cyl(x + s * 1.25, 5.6, 1.0, 0.16, 0.14, 4.4, "fff8e8", 6)
    m.box(0, 12.6, -0.2, 15.6, 0.5, 1.6, "fff8e8")
    m.plate([(-7.4, 13.0), (7.4, 13.0), (0, 18.6)], -0.4, 0.8, "e0a830").plate([(-6.0, 13.4), (6.0, 13.4), (0, 17.6)], 0.1, 0.2, "f0c850")
    for x, h, c in ((0, 2.6, "3a5a9a"), (-2, 2.0, "a83a34"), (2, 2.0, "3a7a5a"), (-3.8, 1.4, "6a4a8a"), (3.8, 1.4, "a83a34")):
        m.box(x, 13.6, 0.25, 0.7, h, 0.1, c).ball(x, 13.8 + h, 0.25, 0.3, "f8e0a0", 6)
    tiles(m, 0, 12.8, -9, 15.4, 15, 4.6, "a86a48")
    return m


@builder("building")
def majolica_tower(h=30.0, wall="e8dcc4", seed=1):
    """A square bell tower with arched floors, crowned by a drum and four turrets in green and yellow tiles."""
    m = Mesh()
    half = 3.2
    for k in range(3):
        y, w = k * h * 0.2, half * 2 - k * 0.3
        m.box(0, y - 0.3 * (k == 0), 0, w, h * 0.2, w, tone(wall, 0.94 + 0.04 * k)).box(0, y + h * 0.2 - 0.3, 0, w + 0.5, 0.4, w + 0.5, "fff8e8")
        for turn in range(4):
            for x in (-1.1, 1.1) if k else (0,):
                pane(m, x, y + h * 0.05, w / 2, 1.2, h * 0.11, "2c3448", "fff8e8", arched=True, turn=turn)
    y = h * 0.6

    def drum(x, z, y0, r, tall):
        m.rings(x, z, [(y0 + tall * f, r) for f in (0, 0.16, 0.32, 0.48, 0.64)], ["2f7a4c", "e8c040", "2f7a4c", "e8c040"], 12)
        m.dome(x, y0 + tall * 0.64, z, r * 1.04, "e8c040", tall * 0.36, 12, 3, ribs="2f7a4c")
    drum(0, 0, y, 2.4, h * 0.34)
    for x in (-2.3, 2.3):
        for z in (-2.3, 2.3):
            drum(x, z, y, 0.85, h * 0.2)
    return m.cyl(0, y + h * 0.34, 0, 0.05, 0.05, 1.6, "8a7a40", 4)


@builder("furniture")
def ceramics(seed=1):
    """A potter's door: plates hung over a white wall, a striped awning, lemon jars and bowls on steps."""
    m = Mesh()
    m.bevel_box(0, -0.2, -1.4, 8.0, 4.4, 2.0, "f8f0e0").box(-1.0, 0, -0.38, 1.7, 2.6, 0.1, "2a6a9a").box(-1.0, 0, -0.33, 1.3, 2.4, 0.1, "3a2a22")
    for k in range(5):
        m.plate([(-3.4 + 0.96 * k, 3.6), (-2.44 + 0.96 * k, 3.6), (-2.44 + 0.96 * k, 3.45), (-3.4 + 0.96 * k, 3.45)], 0.1, 1.5, "f8d030" if k % 2 else "f8f4ea")
    inks = ("2a6ab0", "e8b020", "3a9a6a", "d85a3a")
    for k in range(14):
        x, y = 1.0 + (k % 5) * 0.62, 0.95 + (k // 5) * 0.78
        disc(m, x, y, -0.36, 0.28, "fbf6ea", 0.06, 10)
        disc(m, x, y, -0.31, 0.2, inks[k % 4], 0.05, 8)
        disc(m, x, y, -0.28, 0.08, "fbe070", 0.04, 6)
    for step in range(3):
        m.box(1.9, 0, 0.1 + step * 0.45, 3.6, 0.75 - step * 0.25, 0.45, "9a6a40")
        for k in range(5):
            x, y, z = 0.4 + k * 0.72, 0.75 - step * 0.25, 0.1 + step * 0.45
            m.rings(x, z, [(y, 0.1), (y + 0.2, 0.2), (y + 0.34, 0.14), (y + 0.4, 0.17)], [inks[(k + step) % 4], "fbf6ea", inks[(k + step) % 4]], 8)
            if k % 2:
                m.ball(x, y + 0.42, z, 0.13, "f8d020", 5)
    return m


@builder("furniture")
def number_sign(text="48", sub="TORNANTE", face="f4f4f0", ink="1a1a1c", stone=True, seed=1):
    """The bend number of a mountain road on a small stone pillar."""
    m = Mesh()
    if stone:
        for k in range(4):
            m.bevel_box((k % 2) * 0.05, k * 0.34 - 0.1, 0, 0.8 - 0.03 * k, 0.34, 0.6, tone("9a948a", 0.9 + 0.08 * (k % 3)))
    m.bevel_box(0, 1.3 if stone else 1.0, 0, 1.7, 1.15, 0.12, face)
    write(m, text, 0, 1.75, 0.07, 0.56, ink)
    write(m, sub, 0, 1.44, 0.07, 0.17, ink)
    return m if stone else m.cyl(0, -0.2, -0.08, 0.06, 0.06, 2.0, "8a9094", 6)


@builder("people")
def cyclist(shirt="f0c020", helmet="f4f4f4", frame="d83030", n=1, spread=3.0, seed=1):
    """Someone climbing on a racing bicycle, bent over dropped handlebars."""
    m = Mesh()
    for k in range(n):
        one = Mesh()
        two_wheeler(one, 0.34, 1.0, 0.03)
        seat, bracket, bars = (0, 0.9, -0.3), (0, 0.3, -0.06), (0, 0.88, 0.38)
        for a, b in ((seat, bracket), (bracket, (0, 0.78, 0.36)), ((0, 0.8, -0.27), (0, 0.82, 0.36)), (bracket, (0, 0.34, -0.5)), ((0, 0.8, -0.27), (0, 0.34, -0.5)), (bars, (0, 0.34, 0.5))):
            one.rod(a, b, 0.025, 0.025, frame, 5)
        one.box(0, 0.92, -0.34, 0.12, 0.05, 0.28, "1c1c1e")
        cloth = (shirt, "3a8ad0", "e85a8a")[k % 3]
        one.tube([(0, 0.98, -0.3), (0, 1.22, -0.08), (0, 1.32, 0.16)], [0.15, 0.17, 0.12], cloth, 7)
        one.ball(0, 1.45, 0.3, 0.11, "c89068", 7).ball(0, 1.51, 0.28, 0.135, helmet, 8, 0.75)
        for s in (-1, 1):
            foot = (s * 0.1, 0.3 + s * 0.15, -0.06 + s * 0.05)
            one.tube([(s * 0.09, 0.95, -0.26), (s * 0.1, 0.78 + s * 0.08, 0.12), foot], [0.09, 0.07, 0.045], "20242c", 5)
            one.tube([(s * 0.15, 1.28, 0.12), (s * 0.19, 1.05, 0.28), (s * 0.17, 0.92, 0.44)], [0.055, 0.045, 0.04], "c89068", 5)
            one.tube([(0, 0.92, 0.38), (s * 0.19, 0.92, 0.4), (s * 0.19, 0.86, 0.5), (s * 0.19, 0.76, 0.42)], 0.018, "1c1c1e", 4)
        m.add(one, (k * 0.9 - (n - 1) * 0.45, 0, -k * spread * 0.6))
    return m


@builder("vehicle")
def three_wheeler(colour="5a9a7a", load="f0c030", seed=1):
    """The little Italian three-wheeled van: a pointed cab, one headlamp, a tiny drop-side bed of crates."""
    m = Mesh()
    for x, z in ((0, 0.95), (-0.56, -0.75), (0.56, -0.75)):
        wheel(m, x, 0.24, z, 0.24, 0.14)
    side = [(-0.42, 0.34), (1.0, 0.34), (1.22, 0.62), (1.02, 0.98), (0.72, 1.62), (-0.36, 1.66)]
    for s in (-1, 1):
        for i in range(len(side)):
            pass
    lo = [(-0.62, -0.05), (0.62, -0.05), (0.58, 0.7), (0.26, 1.24), (-0.26, 1.24), (-0.58, 0.7)]
    m.prism(lo, 0.32, 0.95, colour).prism([(p[0] * 0.98, p[1] * 0.97) for p in lo], 0.95, 1.64, colour, tone(colour, 1.12), 0.8)
    m.quad((-0.42, 1.02, 0.86), (0.42, 1.02, 0.86), (0.36, 1.5, 0.68), (-0.36, 1.5, 0.68), "2c4058")
    for s in (-1, 1):
        m.box(s * 0.575, 1.02, 0.28, 0.05, 0.42, 0.5, "2c4058")
    m.ball(0, 0.78, 1.16, 0.13, "fff0b8", 8)
    m.box(0, 0.44, -0.75, 1.3, 0.1, 1.4, tone(colour, 0.7))
    for x, z, w, d in ((-0.63, -0.75, 0.06, 1.4), (0.63, -0.75, 0.06, 1.4), (0, -1.42, 1.3, 0.06)):
        m.box(x, 0.5, z, w, 0.34, d, colour)
    for k in range(4):
        x, z = -0.3 + 0.6 * (k % 2), -0.45 - 0.55 * (k // 2)
        m.box(x, 0.54, z, 0.5, 0.36, 0.46, "a87a48")
        for j in range(3):
            m.ball(x - 0.14 + 0.14 * j, 0.95, z, 0.11, load, 5)
    return m


@builder("building")
def rose_cathedral(stone="e4cca0", seed=1):
    """Matera's cathedral: a plain Romanesque gable with a wheel window, blind arches, a tall square tower."""
    m = Mesh()
    w, h = 14.0, 11.0
    m.box(0, -0.4, -8, w, h, 18, stone)
    m.plate([(-w / 2, h - 0.4), (w / 2, h - 0.4), (0, h + 4.6)], 0.8, 0.8, tone(stone, 1.05))
    tiles(m, 0, h - 0.4, -8.3, w + 0.6, 17.6, 4.4, "b07a50")
    for x in (-w / 2, -w / 4, w / 4, w / 2):
        m.box(x, 0, 1.1, 0.7, h + (3.4 if abs(x) < 5 else 0) - 0.6, 0.5, tone(stone, 1.1))
    for k in range(7):
        x = -5.4 + k * 1.8
        m.arch(x, h - 2.0, 1.15, 1.3, 0.65, 0.2, 0.3, tone(stone, 0.86), 5)
    disc(m, 0, h - 0.6 + 1.4, 1.25, 1.9, tone(stone, 1.12), 0.3, 16)
    disc(m, 0, h + 0.8, 1.42, 1.5, "2c3a58", 0.1, 16)
    for k in range(8):
        a = k * math.pi / 4
        m.rod((0, h + 0.8, 1.5), (math.cos(a) * 1.5, h + 0.8 + math.sin(a) * 1.5, 1.5), 0.08, 0.08, tone(stone, 1.15), 4)
    disc(m, 0, h + 0.8, 1.55, 0.36, tone(stone, 1.15), 0.12, 10)
    m.box(0, 0, 1.0, 3.0, 4.8, 0.7, tone(stone, 1.12)).box(0, 0, 1.3, 1.9, 3.6, 0.2, "5a3a24")
    for x in (-4.6, 4.6):
        m.box(x, 0, 1.0, 1.4, 2.8, 0.3, "5a3a24")
    return m.add(tower(27, 2.6, stone, "b07a50", "pyramid", 4), (-10.2, 0, -8))


@builder("monument")
def wall_fountain(stone="dcc69c", seed=1):
    """A baroque fountain: a carved backdrop with scrolls and a niche, water falling into basins."""
    m = Mesh()
    m.bevel_box(0, -0.2, -0.6, 7.0, 4.6, 1.0, stone).box(0, 4.3, -0.5, 7.6, 0.4, 1.3, tone(stone, 1.1))
    m.plate([(-2.6, 4.7), (2.6, 4.7), (1.5, 6.2), (0, 6.9), (-1.5, 6.2)], -0.5, 0.8, tone(stone, 1.04))
    for s in (-1, 1):
        m.box(s * 2.9, 0, 0.0, 0.7, 4.3, 0.4, tone(stone, 1.1)).ball(s * 3.2, 5.2, -0.5, 0.42, tone(stone, 1.06), 8).cyl(s * 3.2, 4.7, -0.5, 0.2, 0.14, 0.3, stone, 6)
        m.tube([(s * 2.4, 4.8, -0.3), (s * 2.0, 5.8, -0.3), (s * 1.3, 5.6, -0.3), (s * 1.6, 5.1, -0.3)], 0.14, tone(stone, 1.15), 5)
    m.box(0, 1.5, -0.08, 2.0, 2.0, 0.1, "8a7858")
    disc(m, 0, 3.5, -0.08, 1.0, "8a7858", 0.1)
    disc(m, 0, 5.5, -0.05, 0.55, "f0e0b8", 0.12)
    head(m, 0, 2.7, 0.1, 0.42, tone(stone, 1.12))
    m.tube([(0, 2.4, 0.5), (0, 2.2, 0.9), (0, 1.5, 1.05)], 0.09, "b8e4f0", 5)
    m.rings(0, 0.9, [(1.1, 0.3), (1.35, 1.0), (1.5, 1.05)], tone(stone, 1.08), 12).cyl(0, 1.42, 0.9, 0.9, 0.9, 0.06, "58b0c8", 12).cyl(0, 0, 0.9, 0.34, 0.24, 1.1, stone, 8)
    for a in (-0.9, 0, 0.9):
        m.tube([(math.sin(a) * 1.0, 1.5, 0.9 + math.cos(a)), (math.sin(a) * 1.4, 1.2, 0.9 + math.cos(a) * 1.4), (math.sin(a) * 1.5, 0.6, 0.9 + math.cos(a) * 1.5)], 0.06, "b8e4f0", 4)
    rim = [(2.9 * math.cos(a), 0.9 + 2.1 * math.sin(a)) for a in np.arange(12) * math.pi / 6]
    return m.prism(rim, -0.2, 0.62, tone(stone, 0.95)).prism([(p[0] * 0.88, 0.9 + (p[1] - 0.9) * 0.86) for p in rim], 0.6, 0.66, "4aa4c0")


@builder("furniture")
def wall_lantern(stone="dcc69c", seed=1):
    """A wrought-iron lantern on a scrolled bracket, on a corner of old stone wall."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(9):
        for j in range(2):
            m.bevel_box(-0.42 + 0.85 * j + 0.2 * (k % 2) - 0.1, k * 0.5 - 0.1, 0, 0.84, 0.5, 0.7, tone(stone, rng.uniform(0.88, 1.1)), 0.05)
    iron = "26262a"
    m.rod((0, 3.4, 0.3), (0, 3.5, 1.3), 0.035, 0.03, iron, 5)
    m.tube([(0, 2.7, 0.36), (0, 2.8, 0.7), (0, 3.1, 0.86), (0, 3.36, 0.66), (0, 3.24, 0.5)], 0.03, iron, 5)
    m.rod((0, 3.5, 1.2), (0, 3.3, 1.2), 0.015, 0.015, iron, 4)
    hexa = lambda r: [(r * math.cos(a), 1.2 + r * math.sin(a)) for a in np.arange(6) * math.pi / 3]
    m.prism(hexa(0.13), 2.62, 3.05, "ffd060", inset=1.5).prism(hexa(0.24), 3.05, 3.12, iron).prism(hexa(0.23), 3.12, 3.32, iron, inset=0.15).prism(hexa(0.14), 2.56, 2.62, iron)
    for a in np.arange(6) * math.pi / 3:
        m.rod((0.135 * math.cos(a), 2.62, 1.2 + 0.135 * math.sin(a)), (0.2 * math.cos(a), 3.05, 1.2 + 0.2 * math.sin(a)), 0.012, 0.012, iron, 3)
    return m


# ---------------------------------------------------------------- Norway

@builder("structure")
def cod_rack(length=14.0, h=5.0, wood="8a6a4c", seed=1):
    """An A-shaped drying rack, rows of split cod hanging by their tails."""
    m, rng = Mesh(), rng_of(seed)
    n = int(length / 3.5) + 1
    for k in range(n):
        x = -length / 2 + k * length / (n - 1)
        for s in (-1, 1):
            m.rod((x, -0.3, s * h * 0.5), (x, h + 0.4, -s * 0.2), 0.09, 0.07, tone(wood, rng.uniform(0.85, 1.1)), 5)
        m.rod((x, h * 0.42, -h * 0.32), (x, h * 0.42, h * 0.32), 0.06, 0.06, wood, 5)
    for y, z in ((h * 0.42, 0.62), (h * 0.62, 0.42), (h * 0.82, 0.22), (h, 0.0)):
        for s in ((-1, 1) if z else (1,)):
            at = s * z * h * 0.5
            m.rod((-length / 2 - 0.5, y, at), (length / 2 + 0.5, y, at), 0.055, 0.055, tone(wood, 1.1), 4)
            for k in range(int(length / 0.55)):
                x, long = -length / 2 + 0.3 + k * 0.55, rng.uniform(0.6, 0.8)
                m.tris([[(x, y, at + 0.04), (x - 0.12, y - long * 0.6, at + 0.06), (x + 0.12, y - long * 0.6, at + 0.06)], [(x - 0.12, y - long * 0.6, at + 0.06), (x, y - long, at + 0.05), (x + 0.12, y - long * 0.6, at + 0.06)]], tone("d8c49c", rng.uniform(0.85, 1.1)))
                m.tris([[(x, y, at - 0.04), (x + 0.12, y - long * 0.6, at - 0.02), (x - 0.12, y - long * 0.6, at - 0.02)], [(x - 0.12, y - long * 0.6, at - 0.02), (x + 0.12, y - long * 0.6, at - 0.02), (x, y - long, at - 0.03)]], "b89c70")
    return m


@builder("building")
def boathouse(wall="b03028", roof="4a4e54", seed=1):
    """A red boat shed on stone feet, doors open on a rowing boat, its slipway running into the water."""
    m = Mesh()
    w, d, h = 6.0, 9.0, 3.4
    for x in (-w / 2, w / 2):
        for z in (-4, 0, 4):
            m.rock(x, -0.8, z, 0.6, "7a766e", 0.7, 3 + int(z), bands=2, sides=6)
    m.box(-w / 2, 0.2, 0, 0.2, h, d, wall).box(w / 2, 0.2, 0, 0.2, h, d, wall).box(0, 0.2, -d / 2, w, h, 0.2, wall).box(0, 0.1, 0, w, 0.14, d, "6a5a48")
    m.plate([(-w / 2, h + 0.2), (w / 2, h + 0.2), (0, h + 3.4)], d / 2, 0.16, tone(wall, 1.06)).plate([(-w / 2, h + 0.2), (w / 2, h + 0.2), (0, h + 3.4)], -d / 2, 0.16, wall)
    for s in (-1, 1):
        a, b = (s * (w / 2 + 0.4), h - 0.2), (0, h + 3.5)
        m.solid([[(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], -z0)] for z0 in (5, -5)] + [[(a[0], a[1], z0), (b[0], b[1], z0), (a[0], a[1], -z0)] for z0 in (5, -5)]
                + [[(a[0], a[1] - 0.2, z0), (b[0], b[1] - 0.2, z0), (b[0], b[1] - 0.2, -z0)] for z0 in (5, -5)] + [[(a[0], a[1] - 0.2, z0), (b[0], b[1] - 0.2, z0), (a[0], a[1] - 0.2, -z0)] for z0 in (5, -5)], (0, h + 1, 0), roof)
        m.box(s * w / 2, 0.2, d / 2 + 0.06, 0.24, h, 0.12, "f4f0e8")
        m.box(s * (w / 2 + 0.75), 0.25, d / 2 + 0.7, 0.12, h - 0.2, 1.7, tone(wall, 0.9), s * 0.7)  # the open doors
        m.rod((s * (w / 2 + 0.3), h - 0.1, d / 2 + 0.12), (0, h + 3.35, d / 2 + 0.12), 0.1, 0.1, "f4f0e8", 4)
    for k in range(9):
        m.box(0, 0.1 - 0.14 * k, d / 2 + 0.6 + k * 0.8, 3.6, 0.12, 0.3, "8a7458")
    for s in (-1, 1):
        m.rod((s * 1.3, 0.05, d / 2), (s * 1.3, -1.2, d / 2 + 7.4), 0.1, 0.1, "6a563e", 5)
    hull = Mesh()
    hull.tube([(0, 0.5, -2.0), (0, 0.32, -1.2), (0, 0.3, 0.2), (0, 0.4, 1.4), (0, 0.72, 2.2)], [0.24, 0.55, 0.66, 0.5, 0.08], "f4f0e4", 8)
    hull.bevel_box(0, 0.62, -0.1, 1.0, 0.18, 3.0, "7a5030").box(0, 0.78, 0.2, 1.2, 0.08, 0.3, "a87848").box(0, 0.78, -0.9, 1.1, 0.08, 0.3, "a87848")
    return m.add(hull, (0, 0.15, 2.6))


@builder("animal")
def seals(colour="8a8c90", spots="5a5c62", n=3, spread=4.0, rock="6a665e", pale=None, seed=1):
    """Seals lying with head and tail up, on stones, or on floes of ice if `rock` is a pale colour."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x = 0 if n == 1 else -spread + 2 * spread * k / (n - 1)
        z, s, yaw = rng.uniform(-1, 1), rng.uniform(0.85, 1.15), rng.uniform(-0.9, 0.9)
        one = Mesh()
        if rock:
            one.rock(0, -0.2, 0, 1.35, rock, 0.33, seed + k, tone(rock, 1.12), 0.14, 3, 9)
        y = 0.72 if rock else 0.0
        one.tube([(-1.15, y + 0.28, 0.05), (-0.8, y + 0.14, 0), (-0.25, y + 0.26, 0), (0.3, y + 0.32, 0), (0.62, y + 0.5, 0.02), (0.78, y + 0.72, 0.05)], [0.05, 0.14, 0.27, 0.29, 0.2, 0.14], colour, 9)
        one.ball(0.86, y + 0.8, 0.07, 0.155, tone(colour, 1.08), 8, 0.95).ball(0.99, y + 0.76, 0.09, 0.085, tone(colour, 1.2), 6, 0.8).ball(1.07, y + 0.78, 0.1, 0.03, "1a1a1c", 4)
        for side in (-1, 1):
            one.ball(0.93, y + 0.85, 0.07 + side * 0.1, 0.03, "141416", 4)
            one.tube([(0.35, y + 0.2, side * 0.24), (0.42, y + 0.06, side * 0.48)], [0.09, 0.04], tone(colour, 0.8), 5)
            one.tris([[(-1.1, y + 0.3, side * 0.03), (-1.45, y + 0.42, side * 0.22), (-1.38, y + 0.28, side * 0.02)], [(-1.1, y + 0.3, side * 0.03), (-1.38, y + 0.28, side * 0.02), (-1.45, y + 0.42, side * 0.22)]], tone(colour, 0.75))
        for j in range(5):
            one.ball(-0.6 + 0.24 * j, y + 0.42 + 0.03 * j, 0.12 * (-1) ** j, 0.07, spots, 5, 0.6)
        if pale:
            one.tube([(-0.6, y + 0.1, 0), (0.0, y + 0.16, 0.02), (0.5, y + 0.36, 0.03)], [0.1, 0.24, 0.16], pale, 7)
        m.add(one, (x, 0, z), yaw, s)
    return m


@builder("structure")
def walkway_loop(r=16.0, steel="9aa2a8", rock="7a766c", seed=1):
    """Eldhusoya's raised path: a grated steel walk curving round a rocky islet."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -1.6, -2, r * 0.7, rock, 0.26, seed, "7a8a4a", 0.2, 4, 12)
    for k in range(5):
        m.rock(rng.uniform(-r, r), -0.6, rng.uniform(-6, 4), rng.uniform(1, 2.4), tone(rock, rng.uniform(0.85, 1.1)), 0.5, k, bands=2, sides=7)
    at = lambda a, out: (math.sin(a) * (r + out), 2.0 + 0.7 * math.sin(a * 1.7), -4 + math.cos(a) * (r + out) * 0.55)
    turns = np.linspace(-2.1, 2.1, 27)
    for a, b in zip(turns, turns[1:]):
        p, q, s, t = at(a, -0.9), at(a, 0.9), at(b, 0.9), at(b, -0.9)
        down = lambda v: (v[0], v[1] - 0.16, v[2])
        m.solid([[p, q, s], [p, s, t], [down(p), down(q), down(s)], [down(p), down(s), down(t)], [p, t, down(t)], [p, down(t), down(p)], [q, s, down(s)], [q, down(s), down(q)]], np.mean([p, q, s, t], 0) - [0, 0.08, 0], tone(steel, 0.85))
        for out in (-0.9, 0.9):
            u, v = np.array(at(a, out)), np.array(at(b, out))
            m.rod(u, u + [0, 1.05, 0], 0.035, 0.035, steel, 4)
            for up in (0.55, 1.05):
                m.rod(u + [0, up, 0], v + [0, up, 0], 0.03, 0.03, steel, 3)
    for a in turns[::3]:
        p = at(a, 0)
        m.rod((p[0], -1, p[2]), (p[0], p[1] - 0.1, p[2]), 0.08, 0.08, tone(steel, 0.75), 5)
    return m


@builder("structure")
def sea_beacon(h=7.0, paint=("f4f4f0", "d83028"), rock="5e5c58", seed=1):
    """A banded iron beacon with a cage on top, on a wave-washed skerry."""
    m = Mesh()
    m.rock(0, -1.6, 0, 3.6, rock, 0.42, seed, "6a6a4c", 0.2, 3, 10).rock(3.4, -1.2, 0.8, 1.7, tone(rock, 0.9), 0.5, seed + 1, bands=2, sides=7)
    y = 1.0
    m.cyl(0, y - 0.6, 0, 1.0, 0.9, 1.0, "b8b4a8", 10)
    m.rings(0, 0, [(y + 0.4 + (h - 2.4) * k / 5, 0.55 - 0.06 * k) for k in range(6)], [paint[k % 2] for k in range(5)], 10)
    top = y + h - 2.0
    m.cyl(0, top, 0, 0.62, 0.62, 0.12, "3a3c40", 10)
    for a in np.arange(6) * math.pi / 3:
        m.rod((0.5 * math.cos(a), top, 0.5 * math.sin(a)), (0.14 * math.cos(a), top + 1.3, 0.14 * math.sin(a)), 0.035, 0.03, paint[1], 4)
    return m.cyl(0, top + 0.1, 0, 0.2, 0.2, 0.45, "ffd84a", 8).cyl(0, top + 1.25, 0, 0.2, 0.0, 0.5, paint[1], 8)


@builder("furniture")
def troll_sign(seed=1):
    """The road's red triangle with a hunched troll in it: big nose, wild hair, a tail."""
    m = Mesh()
    m.cyl(0, -0.2, -0.1, 0.06, 0.06, 2.0, "9098a0", 6)
    tri = lambda k, cy=2.35: [(-1.1 * k, cy - 0.62 * k), (1.1 * k, cy - 0.62 * k), (0, cy + 1.3 * k)]
    m.plate(tri(1.0), 0, 0.1, "d82a24").plate(tri(0.8), 0.07, 0.06, "f8f6ee")
    ink, z = "16161a", 0.13
    for part in ([(-0.32, 1.9), (0.22, 1.9), (0.3, 2.25), (0.12, 2.52), (-0.2, 2.5), (-0.36, 2.25)], [(0.0, 2.42), (0.3, 2.42), (0.3, 2.74), (0.12, 2.88), (-0.06, 2.74)],
                 [(0.28, 2.56), (0.52, 2.48), (0.3, 2.66)], [(-0.04, 2.7), (-0.18, 3.0), (0.06, 2.84)], [(0.04, 2.8), (0.1, 3.08), (0.18, 2.82)], [(0.16, 2.8), (0.32, 2.98), (0.27, 2.74)],
                 [(-0.3, 2.35), (-0.5, 2.0), (-0.42, 1.98), (-0.22, 2.2)], [(-0.3, 1.94), (-0.64, 1.98), (-0.72, 2.12), (-0.6, 1.9), (-0.3, 1.86)], [(0.16, 2.3), (0.46, 2.14), (0.42, 2.06), (0.14, 2.16)]):
        m.plate(part, z, 0.05, ink)
    return m


@builder("rock")
def guard_stones(n=8, step=2.6, stone="8e8c88", moss=None, seed=1):
    """A row of rough granite blocks along the edge of a mountain road."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, w, h = (k - (n - 1) / 2) * step, rng.uniform(1.1, 1.5), rng.uniform(0.75, 1.05)
        plan = np.array([(-w / 2, -0.35), (-w * 0.3, -0.45), (w * 0.4, -0.42), (w / 2, 0.1), (w * 0.36, 0.42), (-w * 0.42, 0.38)]) * rng.uniform(0.88, 1.12, (6, 2)) + [x, 0]
        m.prism(plan, -0.3, h, tone(stone, rng.uniform(0.86, 1.1)), moss or tone(stone, 1.18), rng.uniform(0.74, 0.9))
    return m


@builder("structure")
def viewing_deck(rust="9a5030", seed=1):
    """Trollstigen's platform: rust-red steel zigzagging out from the rock, its last part of clear glass."""
    m = Mesh()
    m.rock(0, -7.5, -9, 9, "6a6c6a", 0.44, seed, "7a8450", 0.18, 4, 11)
    path = [((-3.0, -8), (3.0, -8)), ((-4.0, -2), (2.0, -2)), ((-1.0, 3), (4.5, 3)), ((-0.5, 8), (3.5, 8))]
    for k, ((a, b), (d, c)) in enumerate(zip(path, path[1:])):
        quad = [a, b, c, d]
        m.prism(quad, 0.8, 1.05, tone(rust, 0.9 + 0.1 * k))
        for p, q in ((a, d), (b, c)):
            m.solid([[(p[0], 1.05, p[1]), (q[0], 1.05, q[1]), (q[0], 2.15, q[1])], [(p[0], 1.05, p[1]), (q[0], 2.15, q[1]), (p[0], 2.15, p[1])]], ((p[0] + q[0]) / 2 * 0.5, 1.6, (p[1] + q[1]) / 2), rust if k < 2 else "9ad0e0")
            m.quad((p[0], 1.05, p[1]), (q[0], 1.05, q[1]), (q[0], 2.15, q[1]), (p[0], 2.15, p[1]), rust if k < 2 else "9ad0e0")
            m.rod((p[0], 2.2, p[1]), (q[0], 2.2, q[1]), 0.07, 0.07, tone(rust, 1.2), 4)
    (a, b) = path[-1]
    m.quad((a[0], 1.05, a[1]), (b[0], 1.05, b[1]), (b[0], 2.15, b[1]), (a[0], 2.15, a[1]), "9ad0e0").rod((a[0], 2.2, a[1]), (b[0], 2.2, b[1]), 0.07, 0.07, tone(rust, 1.2), 4)
    for x, z in ((0, 0), (2, 4)):
        m.rod((x, 0.8, z), (x - 1, -6, -6), 0.22, 0.28, tone(rust, 0.75), 5)
    person(m, 1.2, 1.05, 6.6, "d83a30").box(0, -8, -10, 4, 2, 2, "6a6c6a")
    return person(m, 2.4, 1.05, 6.2, "2a5a9a", yaw=2.8)


@builder("building")
def angular_centre(concrete="b4b4ae", steel="8a5238", glass="4a7488", seed=1):
    """A mountain centre of folded concrete roofs over glass, standing in shallow pools."""
    m = Mesh()
    m.prism([(-17, -8), (17, -8), (19, 7), (-19, 7)], -0.5, 0.12, "8a8c88").prism([(-15, 2.5), (-3, 2.5), (-4, 6.4), (-16, 6.4)], 0.1, 0.18, "5a9ab0").prism([(4, 3.5), (16, 3.5), (17, 6.4), (3, 6.4)], 0.1, 0.18, "5a9ab0")
    for x0, x1, h0, h1, d in ((-14, -4, 3.0, 6.4, 8), (-4, 6, 6.4, 3.4, 9), (7, 15, 3.0, 5.2, 7)):
        front, back = d / 2 - 2, -d / 2 - 2
        for z, c in ((front, glass), (back, concrete)):
            m.solid([[(x0, 0, z), (x1, 0, z), (x1, h1, z)], [(x0, 0, z), (x1, h1, z), (x0, h0, z)]], ((x0 + x1) / 2, 2, -2), c)
        for x, h in ((x0, h0), (x1, h1)):
            m.solid([[(x, 0, back), (x, 0, front), (x, h, front)], [(x, 0, back), (x, h, front), (x, h, back)]], ((x0 + x1) / 2, 2, -2), concrete)
        top = [(x0 - 0.8, h0, back - 0.6), (x1 + 0.8, h1, back - 0.6), (x1 + 0.8, h1, front + 1.4), (x0 - 0.8, h0, front + 1.4)]
        up = [(p[0], p[1] + 0.6, p[2]) for p in top]
        m.solid([[up[0], up[1], up[2]], [up[0], up[2], up[3]], [top[0], top[1], top[2]], [top[0], top[2], top[3]]] + [t for i in range(4) for j in [(i + 1) % 4] for t in ([top[i], top[j], up[j]], [top[i], up[j], up[i]])], np.mean(top + up, 0), tone(concrete, 1.12))
        for x in np.linspace(x0 + 0.4, x1 - 0.4, 6):
            m.box(x, 0, front + 0.05, 0.16, h0 + (h1 - h0) * (x - x0) / (x1 - x0), 0.16, steel)
    return m


@builder("rock")
def cairns(n=7, h=1.0, stone="8a8880", spread=8.0, seed=1):
    """Small towers of flat stones that walkers leave."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = -spread + 2 * spread * (k + 0.5) / n + rng.uniform(-0.6, 0.6), rng.uniform(-1.6, 1.6), h * rng.uniform(0.6, 1.4)
        y, r = -0.05, 0.42 * tall
        while y < tall:
            thick = tall * rng.uniform(0.09, 0.16)
            plan = [(x + r * math.cos(a) * rng.uniform(0.8, 1.15), z + r * math.sin(a) * rng.uniform(0.75, 1.1)) for a in np.arange(6) * math.pi / 3]
            m.prism(plan, y, y + thick, tone(stone, rng.uniform(0.82, 1.18)), inset=0.92)
            y, r = y + thick, r * rng.uniform(0.8, 0.93)
            x += rng.uniform(-0.03, 0.03)
    return m


# ---------------------------------------------------------------- Iceland

@builder("building")
def turf_houses(n=4, wall="5a4a34", gable="3a2c22", trim="f4f0e8", cross=False, seed=1):
    """Icelandic turf houses: white-edged wooden gables in a row between banks of grass."""
    m, rng = Mesh(), rng_of(seed)
    grass = "5f8f38"
    for k in range(n):
        w, h = 4.6, 2.2 + 0.5 * ((k + 1) % 2)
        x, top = (k - (n - 1) / 2) * 5.6, h + 3.0
        shape = [(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, h), (x, top), (x - w / 2, h)]
        m.plate(shape, 0, 0.3, gable)
        for s in (-1, 1):
            m.rod((x + s * (w / 2 + 0.12), h - 0.1, 0.22), (x, top + 0.1, 0.22), 0.12, 0.12, trim, 4)
            a, b = (x + s * (w / 2 + 0.9), h - 1.0), (x, top + 0.45)
            lower = (x + s * (w / 2 + 1.2), -0.4)
            bank = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], -9), (a[0], a[1], -9)]
            m.solid([[bank[0], bank[1], bank[2]], [bank[0], bank[2], bank[3]]], (x, 0, -4), tone(grass, rng.uniform(0.94, 1.1)))
            m.solid([[bank[0], (lower[0], lower[1], 0.3), (lower[0], lower[1], -9)], [bank[0], (lower[0], lower[1], -9), bank[3]]], (x, 0, -4), tone(grass, 0.85))
            m.solid([[(x + s * w / 2, 0, 0.05), (lower[0], lower[1], 0.3), bank[0]], [(x + s * w / 2, 0, 0.05), bank[0], (x + s * w / 2, h, 0.05)], [(x + s * w / 2, h, 0.05), bank[0], bank[1]], [(x + s * w / 2, h, 0.05), bank[1], (x, top, 0.05)]], (x, 1, -4), wall)
        m.box(x, 0, 0.2, 1.3, 2.1, 0.12, trim).box(x, 0, 0.27, 1.0, 1.95, 0.1, ("3a6a4a", "a83a2c", "2c4a78", "3a6a4a")[k % 4])
        pane(m, x, h + 0.5, 0.18, 0.9, 1.0, "34465a", trim)
        for j in range(9):
            s, f = rng.choice([-1, 1]), rng.uniform(0.1, 0.9)
            p = np.array([x + s * (w / 2 + 0.9) * f, top + 0.45 - (top - h + 1.45) * f, -rng.uniform(0.3, 8.5)])
            m.rod(p, p + [rng.uniform(-0.1, 0.1), rng.uniform(0.35, 0.6), 0], 0.1, 0.0, tone(grass, rng.uniform(1.0, 1.3)), 3)
        if cross:
            m.box(x, top + 0.3, 0.2, 0.14, 1.5, 0.14, trim).box(x, top + 1.1, 0.2, 0.8, 0.14, 0.14, trim)
    return m


@builder("rock")
def sea_needles(h=60.0, n=3, colour="2a2826", seed=1):
    """Black pillars of rock standing in the sea off a point, ragged and leaning, white water at their feet."""
    m, rng = Mesh(), rng_of(seed)
    for k, (x, share) in enumerate(((-0.55, 0.72), (0.0, 1.0), (0.42, 0.55), (0.75, 0.32))[:n + 1]):
        x, tall, r = x * h, h * share, h * share * 0.17
        for j, (dx, f) in enumerate(((0, 1.0), (-0.8, 0.66), (0.75, 0.5))):
            top = tall * f
            rings = [(-3, r * 1.25), (top * 0.12, r * 1.05), (top * 0.4, r * 0.8), (top * 0.7, r * 0.52), (top * 0.9, r * 0.28), (top, 0.0)]
            m.rings(x + dx * r, rng.uniform(-1, 1) * r * 0.4, rings, [tone(colour, 0.8 + 0.12 * i) for i in range(5)], 8, 0.24, seed + 7 * k + j)
        for j in range(7):
            a = j * 0.9
            m.ball(x + math.cos(a) * r * 1.7, 0.1, math.sin(a) * r * 1.4, r * rng.uniform(0.16, 0.3), "e8f2f4", 6, 0.3, 0.2, j)
    return m


@builder("building")
def turf_church(seed=1):
    """Hof's little church: a cream wooden gable with a white cross, the rest of it under grass to the ground."""
    m = turf_houses(1, "5a4a34", "f0e4c0", "f8f4ea", True, seed)
    m.box(0, 5.4, 0.4, 1.2, 0.9, 0.9, "f8f4ea").box(0, 5.5, 0.88, 0.6, 0.7, 0.06, "2c3444").roof(0, 6.3, 0.4, 1.3, 1.5, 0.7, "a83a2c")
    for k in range(6):
        x = -7.5 + 3.0 * k
        if abs(x) > 3:
            m.box(x, -0.2, 3.5, 0.12, 1.2, 0.12, "f8f4ea").box(x, 0.55, 3.5, 0.55, 0.12, 0.12, "f8f4ea")
    return m


@builder("rock")
def icebergs(n=5, h=6.0, spread=22.0, ash="3a3c40", light="eaf6fa", deep="58b0dc", clear=False, seed=1):
    """Floating ice of every shape: blue at the waterline, streaked with ash. `clear`: glassy lumps on a beach."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = 0 if n == 1 else -spread + 2 * spread * (k + 0.5) / n + rng.uniform(-2, 2), rng.uniform(-0.3, 0.3) * spread * (n > 1)
        size = h * rng.uniform(0.45, 1.1) if n > 1 else h
        sides = int(rng.integers(6, 9))
        turn, tilt = rng.uniform(0, 6), rng.uniform(-0.35, 0.35)
        cut = np.array([(math.cos(turn + a) * rng.uniform(0.7, 1.25), math.sin(turn + a) * rng.uniform(0.5, 0.95)) for a in np.arange(sides) * 2 * math.pi / sides]) * size
        levels = [(-0.35, 0.92, deep), (0.1, 1.0, blend(deep, light, 0.6)), (0.34, 0.86, light), (0.42, 0.82, ash or light), (0.72, 0.56, light), (1.0, 0.2, light)]
        for (f0, s0, c), (f1, s1, _) in zip(levels, levels[1:]):
            lean = lambda f: np.array([tilt * f * size, 0])
            lo = [(x + p[0] * s0 + lean(f0)[0], f0 * size + 0.14 * p[0] * f0, z + p[1] * s0) for p in cut]
            hi = [(x + p[0] * s1 + lean(f1)[0], f1 * size + 0.14 * p[0] * f1, z + p[1] * s1) for p in cut]
            tris = [t for i in range(sides) for j in [(i + 1) % sides] for t in ([lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]])]
            if f1 == 1.0:
                tris += [[hi[0], hi[i], hi[i + 1]] for i in range(1, sides - 1)]
            m.solid(tris, (x + tilt * size * (f0 + f1) / 2, (f0 + f1) / 2 * size, z), blend(c, "8ae0f4", 0.35) if clear else c)
        if not clear:
            for j in range(3):
                m.rock(x + rng.uniform(-1.6, 1.6) * size, -0.3, z + rng.uniform(0.8, 1.5) * size, size * rng.uniform(0.08, 0.2), blend(light, deep, 0.25), 0.5, j, light, 0.3, 2, 6)
    return m


@builder("vehicle")
def amphibious(colour="f0c020", hull_="3a6a9a", seed=1):
    """A lagoon tour boat with wheels: a high boat's bow, benches under rails, an engine house behind."""
    m = Mesh()
    for f, c in ((0.0, hull_), (1.0, colour)):
        lo = 0.9 if not f else 1.7
        hi = 1.7 if not f else 2.6
        plan = [(-1.25, -4.6), (1.25, -4.6), (1.3, 2.6), (0.7, 4.4 + f * 0.4), (0, 5.0 + f * 0.5), (-0.7, 4.4 + f * 0.4), (-1.3, 2.6)]
        m.prism(plan if f else [(p[0] * 0.92, p[1] * 0.94) for p in plan], lo, hi, c, inset=1.04)
    for s in (-1, 1):
        for z in (-3.2, -1.9, 2.4):
            wheel(m, s * 1.3, 0.62, z, 0.62, 0.36)
        for z in np.linspace(-1.8, 4.2, 6):
            m.rod((s * (1.25 if z < 3 else 0.8), 2.6, z), (s * (1.25 if z < 3 else 0.8), 3.5, z), 0.04, 0.04, "f4f4f4", 4)
        m.rod((s * 1.25, 3.5, -1.8), (s * 1.25, 3.5, 3), 0.05, 0.05, "f4f4f4", 4).rod((s * 1.25, 3.5, 3), (0, 3.5, 5.2), 0.05, 0.05, "f4f4f4", 4)
    m.bevel_box(0, 2.6, -3.2, 2.3, 1.7, 1.7, "f4f4f0").box(0, 3.3, -2.32, 1.9, 0.7, 0.06, "2c4058").box(0, 4.3, -3.2, 2.5, 0.14, 2.0, colour)
    for k in range(5):
        person(m, -0.6 + 1.2 * (k % 2), 2.7, -1.0 + 1.5 * (k // 2), ("e85a20", "d83030", "f07020")[k % 3], "2a3a5a", 0.9, pose="sit")
    return m


@builder("vehicle")
def super_jeep(colour="d83028", seed=1):
    """An Icelandic four-by-four: lifted high on enormous tyres, snorkel, lamps on a roof rack."""
    m = Mesh()
    for s in (-1, 1):
        for z in (-1.55, 1.55):
            m.rod((s * 0.85, 0.78, z), (s * 1.42, 0.78, z), 0.78, 0.78, "1a1a1c", 14).rod((s * 1.4, 0.78, z), (s * 1.46, 0.78, z), 0.36, 0.36, "c0c4c8", 9)
            m.bevel_box(s * 1.05, 1.45, z, 0.62, 0.2, 1.8, "2a2a2c")
    m.bevel_box(0, 1.1, 0, 1.9, 0.85, 4.7, colour, 0.12).prism([(-0.92, -2.25), (0.92, -2.25), (0.92, 0.85), (-0.92, 0.85)], 1.9, 2.75, "2c3c50", colour, 0.86)
    m.box(0, 2.72, -0.7, 1.66, 0.1, 2.7, colour).box(0, 1.2, 2.42, 2.0, 0.3, 0.24, "2a2a2c").box(0, 1.55, 2.37, 1.3, 0.3, 0.06, "2a2a2c")
    for s in (-1, 1):
        m.ball(s * 0.72, 1.7, 2.38, 0.14, "fff0b8", 7).box(s * 0.9, 1.95, 0.1, 0.08, 0.75, 0.1, colour).box(s * 0.9, 1.95, -1.1, 0.08, 0.75, 0.1, colour)
        m.box(s * 0.78, 2.92, -0.7, 0.06, 0.06, 2.6, "2a2a2c")
    for k in range(4):
        m.ball(-0.6 + 0.4 * k, 3.05, 0.7, 0.14, "fff0b8", 7).box(-0.6 + 0.4 * k, 2.8, 0.66, 0.06, 0.2, 0.06, "2a2a2c")
    m.tube([(0.98, 1.6, 1.4), (1.02, 2.3, 1.0), (1.0, 3.0, 0.8)], 0.07, "2a2a2c", 6).bevel_box(1.0, 2.95, 0.84, 0.18, 0.24, 0.2, "2a2a2c")
    m.box(0, 2.9, -1.2, 1.5, 0.36, 1.3, "3a6a4a").rod((-0.1, 1.7, -2.42), (-0.1, 1.7, -2.62), 0.42, 0.42, "1a1a1c", 12)
    return m


# ---------------------------------------------------------------- Montenegro

@builder("structure")
def mountain_walls(h=120.0, w=170.0, stone="b4aa98", hill=("6a7a4c", "8a8678"), seed=1):
    """Kotor: grey walls climbing a crag in zigzags from the town to the fort on its crest."""
    m, rng = Mesh(), rng_of(seed)
    rows = [(0.0, 0.0), (0.3, -0.16), (0.55, -0.3), (0.8, -0.42), (1.0, -0.5)]
    n = 13
    grid = []
    for f, back in rows:
        line = []
        for k in range(n):
            u = k / (n - 1) * 2 - 1
            peak = max(1 - abs(u) ** 1.7, 0.02)
            line.append((u * w / 2 * (1 - 0.25 * f), h * f * peak * rng.uniform(0.92, 1.08) - 2 * (f == 0), back * h * 0.9 - rng.uniform(0, 5)))
        grid.append(line)
    for r in range(len(rows) - 1):
        for k in range(n - 1):
            a, b, c, d = grid[r][k], grid[r][k + 1], grid[r + 1][k + 1], grid[r + 1][k]
            m.solid([[a, b, c], [a, c, d]], (0, -h, -h * 2), tone(hill[0] if r < 1 or (k + r) % 3 == 0 else hill[1], rng.uniform(0.88, 1.1)))

    def on(u, f):
        """A point of the crag: u across it, f up its front."""
        r = min(int(np.searchsorted([x[0] for x in rows], f, "right")) - 1, len(rows) - 2)
        t = (f - rows[r][0]) / (rows[r + 1][0] - rows[r][0])
        k = (u + 1) / 2 * (n - 1)
        i = min(int(k), n - 2)
        g = lambda line: np.array(line[i]) * (1 - k + i) + np.array(line[i + 1]) * (k - i)
        return g(grid[r]) * (1 - t) + g(grid[r + 1]) * t + [0, 0, 1.0]
    way = [(-0.55, 0.02), (-0.5, 0.2), (0.3, 0.32), (-0.35, 0.46), (0.22, 0.6), (-0.2, 0.74), (0.1, 0.88), (0.0, 0.98)]
    for (u0, f0), (u1, f1) in zip(way, way[1:]):
        pts = [on(u0 + (u1 - u0) * t, f0 + (f1 - f0) * t) for t in np.linspace(0, 1, 7)]
        for p, q in zip(pts, pts[1:]):
            lift, thick = np.array([0, 4.2, 0]), np.array([0, 0, 1.6])
            m.solid([[p, q, q + lift], [p, q + lift, p + lift], [p + lift, q + lift, q + lift - thick], [p + lift, q + lift - thick, p + lift - thick]], (p + q) / 2 - thick * 3, stone)
        p = pts[-1]
        m.box(p[0], p[1] - 2, p[2], 5, 9, 5, tone(stone, 1.1)).box(p[0], p[1] + 7, p[2], 5.8, 1, 5.8, tone(stone, 0.9))
    p = on(0.0, 1.0)
    m.box(p[0], p[1] - 3, p[2] - 2, 22, 9, 8, tone(stone, 1.05)).box(p[0] - 6, p[1] + 4, p[2] - 2, 6, 7, 6, stone).quad((p[0] - 6, p[1] + 20, p[2]), (p[0], p[1] + 19, p[2]), (p[0], p[1] + 16, p[2]), (p[0] - 6, p[1] + 16.5, p[2]), "c83028")
    return m.cyl(p[0] - 6, p[1] + 10, p[2], 0.2, 0.2, 10, "e8e4d8", 5)


@builder("structure")
def sea_gate(span=22.0, h=11.0, stone="c4b8a0", seed=1):
    """An old town's gate over the road: rough blocks round a wide arch, a carved lion, a clock above."""
    m, rng = Mesh(), rng_of(seed)
    thick, side = 3.4, 5.0
    r = span / 2
    for s in (-1, 1):
        for k in range(6):
            for j in range(2):
                m.bevel_box(s * (r + 1.3 + 2.4 * j), k * h / 6 - 0.2 * (k == 0), 0, 2.4, h / 6, thick - 0.3 * (k % 2), tone(stone, rng.uniform(0.88, 1.08)), 0.1)
        m.cyl(s * (r + 0.4), 0, thick / 2 + 0.3, 0.45, 0.4, h * 0.62, tone(stone, 1.12), 9)
    low, rise = h * 0.5, h * 0.3
    n = 13
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n
        p = [(r * math.cos(t), low + rise * math.sin(t)) for t in (a, b)]
        tris = []
        for z in (-thick / 2, thick / 2):
            q = [(x, y, z) for x, y in p] + [(p[1][0], h, z), (p[0][0], h, z)]
            tris += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        tris += [[(p[0][0], p[0][1], -thick / 2), (p[1][0], p[1][1], -thick / 2), (p[1][0], p[1][1], thick / 2)], [(p[0][0], p[0][1], -thick / 2), (p[1][0], p[1][1], thick / 2), (p[0][0], p[0][1], thick / 2)]]
        m.solid(tris, ((p[0][0] + p[1][0]) / 2, h - 0.3, 0), tone(stone, 0.92 + 0.07 * (i % 2)))
    wide = span + 2 * side
    m.box(0, h, 0, wide + 0.6, 0.6, thick + 0.8, tone(stone, 1.12))
    battlements(m, 0, h + 0.6, 0, wide, thick, stone, 0.9)
    m.bevel_box(0, h + 0.6, 0, 6.5, 4.2, 2.6, tone(stone, 1.04)).roof(0, h + 4.8, 0, 7.4, 3.6, 1.8, "a8583c")
    disc(m, 0, h + 2.8, 1.36, 1.3, "f8f4e4", 0.14, 16)
    m.box(0, h + 2.8, 1.46, 0.12, 0.9, 0.06, "20242c").box(0.3, h + 2.74, 1.46, 0.7, 0.12, 0.06, "20242c")
    return m.bevel_box(0, h - 1.7, thick / 2 + 0.05, 3.0, 1.5, 0.3, tone(stone, 1.2)).ball(0.6, h - 0.8, thick / 2 + 0.3, 0.42, tone(stone, 0.85), 8).box(-0.3, h - 1.3, thick / 2 + 0.25, 1.4, 0.6, 0.2, tone(stone, 0.85))


@builder("building")
def island_church(dome="3f9a94", wall="f0e4cc", trees=True, seed=1):
    """A church with a coloured dome and round bell tower on a flat stone island, cypresses beside it."""
    m = Mesh()
    rim = [(24 * math.cos(a) * (1 + 0.08 * math.sin(3 * a)), 13 * math.sin(a)) for a in np.arange(16) * math.pi / 8]
    m.prism(rim, -2.5, 1.0, "a8a090", "c8bea4", 0.97)
    m.box(0, 1.0, -1, 13, 7.0, 8.5, wall)
    tiles(m, 0, 8.0, -1, 13.6, 9.4, 2.8, "b8603c")
    m.cyl(-4.6, 7.4, -1, 3.0, 2.9, 3.4, wall, 14).dome(-4.6, 10.8, -1, 3.15, dome, 3.6, 14, 4, tone(dome, 0.85)).cyl(-4.6, 14.2, -1, 0.3, 0.2, 1.0, wall, 6)
    for x in (-3.5, 0, 3.5):
        pane(m, x, 3.6, 3.25, 1.0, 2.6, "34506a", "fff8e8", arched=True)
    m.add(tower(15, 1.7, wall, dome, "dome", 10), (8.4, 1.0, -1)).box(15.5, 1.0, -1.5, 7, 4.2, 6, tone(wall, 0.95))
    tiles(m, 15.5, 5.2, -1.5, 7.8, 6.8, 1.8, "b8603c")
    if trees:
        for x, z, h in ((-12, -2, 9), (-14.5, 2, 7), (-17, -3, 8)):
            m.add(tree(h, 1.2, "2c5230", shape="cypress", seed=int(h)), (x, 1.0, z))
    return m


@builder("building")
def campanile(h=40.0, stone="d8ccb4", seed=1):
    """A tall Baroque bell tower: plain shaft, an open belfry, an eight-sided top under a pointed cap, a clock."""
    m = Mesh()
    half = h * 0.075
    for k in range(4):
        w = 2 * half - 0.12 * k
        m.box(0, h * 0.15 * k - 0.4 * (k == 0), 0, w, h * 0.15 + 0.4 * (k == 0), w, tone(stone, 0.93 + 0.04 * k)).box(0, h * 0.15 * (k + 1) - 0.3, 0, w + 0.5, 0.35, w + 0.5, tone(stone, 1.14))
        if k:
            for turn in range(4):
                pane(m, 0, h * 0.15 * k + h * 0.04, w / 2, 0.8, h * 0.07, "2c3448", tone(stone, 1.15), arched=True, turn=turn)
    disc(m, 0, h * 0.535, half + 0.02, half * 0.62, "f8f4e4", 0.14, 16)
    m.box(0, h * 0.535, half + 0.12, 0.12, half * 0.45, 0.06, "20242c").box(half * 0.16, h * 0.53, half + 0.12, half * 0.36, 0.1, 0.06, "20242c")
    y = h * 0.6
    for x in (-1, 1):
        for z in (-1, 1):
            m.box(x * half * 0.72, y, z * half * 0.72, half * 0.5, h * 0.13, half * 0.5, stone)
    m.box(0, y, 0, half * 0.9, h * 0.12, half * 0.9, "2c3040").ball(0, y + h * 0.05, half * 0.6, half * 0.3, "b88a3a", 8, 1.1)
    m.box(0, y + h * 0.13, 0, half * 2.2, 0.5, half * 2.2, tone(stone, 1.14))
    octo = [(half * 0.9 * math.cos(a), half * 0.9 * math.sin(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8]
    m.prism(octo, y + h * 0.14, y + h * 0.24, stone).prism([(p[0] * 1.15, p[1] * 1.15) for p in octo], y + h * 0.24, y + h * 0.25, tone(stone, 1.14))
    return m.prism([(p[0] * 1.05, p[1] * 1.05) for p in octo], y + h * 0.25, h * 1.02, tone(stone, 0.82), inset=0.06).cyl(0, h * 1.02, 0, 0.06, 0.06, 2.0, "8a7a40", 4)


@builder("structure")
def citadel(length=46.0, h=11.0, stone="d0bc94", seed=1):
    """A walled town at the water: battered walls of big stones, towers, a gate, roofs and a church behind."""
    m, rng = Mesh(), rng_of(seed)
    m.prism([(-length / 2, -2), (length / 2, -2), (length / 2, 3), (-length / 2, 3)], -2.5, h, stone, tone(stone, 0.9), 0.96)
    for k in range(60):
        x, y = rng.uniform(-0.46, 0.46) * length, rng.uniform(0, 0.88) * h
        m.box(x, y, 2.95 - 0.12 * y / h, rng.uniform(0.9, 1.9), 0.55, 0.14, tone(stone, rng.uniform(0.86, 1.14)))
    battlements(m, 0, h, 0.5, length * 0.95, 4.6, stone, 1.0)
    for x, r, tall in ((-length / 2, 3.6, 1.35), (length / 2, 3.2, 1.2), (length * 0.18, 2.8, 1.15)):
        m.add(tower(h * tall, r, tone(stone, 1.05), "a8583c", "battlement", 10, taper=0.9), (x, -1, 1.5))
    m.box(-4, 0, 3.0, 3.4, 4.0, 0.2, tone(stone, 1.15)).box(-4, 0, 3.08, 2.4, 3.4, 0.2, "3a2a20")
    for k in range(7):
        x, w = -length * 0.38 + k * length * 0.125, rng.uniform(5, 7)
        m.box(x, h - 4, -7, w, 7 + rng.uniform(0, 3), 6, tone("ecdcbc", rng.uniform(0.92, 1.06)))
        tiles(m, x, h + 3 + (k % 3), -7, w + 0.6, 6.8, 2.0, tone("b8603c", rng.uniform(0.9, 1.1)), courses=2)
        for j in (-1, 1):
            m.box(x + j * w * 0.22, h + 1.0, -3.95, 0.8, 1.2, 0.1, "34465a")
    return m.add(tower(h + 14, 2.0, "ecdcbc", "a8583c", "pyramid", 4), (length * 0.08, 0, -11))


@builder("monument")
def dancer(bronze="5a5040", rock="b4a48c", seed=1):
    """A bronze girl on one leg, the other foot held high behind her, arms above her head, on a sea rock."""
    m = Mesh()
    m.rock(0, -0.5, 0, 1.9, rock, 0.48, seed, tone(rock, 1.12), 0.2, 4, 10)
    y = 1.3
    m.tube([(0, y, 0), (0.02, y + 0.55, 0.06), (0, y + 1.15, 0)], [0.07, 0.1, 0.15], bronze, 7).tube([(0, y, 0), (0.2, y + 0.02, 0.06)], [0.06, 0.03], bronze, 5)
    m.tube([(0, y + 1.15, 0), (0.05, y + 1.55, 0.02), (-0.12, y + 1.95, 0), (-0.28, y + 2.15, 0)], [0.17, 0.12, 0.17, 0.08], bronze, 8)
    m.tube([(0, y + 1.18, 0), (-0.62, y + 1.0, -0.12), (-0.98, y + 1.6, -0.1), (-1.0, y + 2.1, -0.02)], [0.15, 0.1, 0.07, 0.04], bronze, 6)
    m.ball(-0.38, y + 2.35, 0.02, 0.17, bronze, 8, 1.15).ball(-0.55, y + 2.38, -0.08, 0.12, tone(bronze, 0.8), 6)
    m.tube([(-0.12, y + 2.02, 0.14), (0.05, y + 2.5, 0.18), (-0.3, y + 2.95, 0.08)], [0.07, 0.055, 0.035], bronze, 5)
    return m.tube([(-0.3, y + 1.98, -0.14), (-0.8, y + 2.4, -0.1), (-1.0, y + 2.15, -0.03)], [0.07, 0.055, 0.035], bronze, 5)


@builder("plant")
def old_olive(h=6.0, leaf="8a9a6a", trunk="7a6a54", seed=1):
    """A thousand-year olive: a hollow trunk of twisted cords, a low silver crown."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(6):
        a = k * math.pi / 3 + rng.uniform(-0.2, 0.2)
        pts = [(math.cos(a + 0.55 * j) * r, y * h, math.sin(a + 0.55 * j) * r) for j, (y, r) in enumerate(((-0.04, h * 0.17), (0.12, h * 0.1), (0.27, h * 0.085), (0.42, h * 0.15), (0.58, h * 0.26)))]
        m.tube(pts, [h * 0.075, h * 0.06, h * 0.05, h * 0.036, h * 0.015], tone(trunk, rng.uniform(0.82, 1.15)), 6)
    m.ball(0, h * 0.17, h * 0.1, h * 0.05, "3a2e26", 6, 1.6)
    for k in range(13):
        a, out = k * 2.4, h * (0.1 + 0.42 * math.sqrt(k / 13))
        m.ball(math.cos(a) * out, h * (0.86 - 0.3 * (k / 13)) + rng.uniform(-0.2, 0.2), math.sin(a) * out * 0.9, h * rng.uniform(0.15, 0.22), tone(leaf, rng.uniform(0.86, 1.2)), 7, 0.72, 0.2, seed + k)
    return m


@builder("building")
def island_village(stone="c89878", wall="e8d4b4", roof="c05a38", seed=1):
    """Sveti Stefan: a rock in the sea packed with red-roofed stone houses, a church on top, a causeway to it."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -4, 0, 30, stone, 0.32, seed, "7a8a50", 0.12, 5, 15)
    spots = [(r * math.cos(a), r * 0.82 * math.sin(a), y) for r, y, n in ((25.5, 5.2, 13), (17.5, 9.5, 9), (9.5, 13.0, 5)) for a in np.arange(n) * 2 * math.pi / n + r]
    for x, z, y in spots:
        w, d, h = rng.uniform(4.4, 6.4), rng.uniform(4, 5), rng.uniform(4.0, 6.0)
        yaw = math.atan2(x, z)
        one = Mesh().box(0, -4, 0, w, h + 4, d, tone(wall, rng.uniform(0.9, 1.08)))
        tiles(one, 0, h, 0, w + 0.5, d + 0.7, 1.5, tone(roof, rng.uniform(0.9, 1.12)), courses=1)
        for k in (-1, 1):
            one.box(k * w * 0.23, h * 0.5, d / 2 + 0.02, 0.8, 1.2, 0.08, "34465a")
        m.add(one, (x, y, z), yaw)
    m.add(church(5, 7, 4, wall, roof, 1, 9), (0, 15, 0))
    for x, z, y in ((13, 14, 10), (-13, 13, 10), (-6, 21, 8), (20, 4, 9), (-20, -4, 9)):
        m.add(tree(6, 1.8, "3a6a38", shape="cypress" if x > 0 else "pine", seed=int(x + 30)), (x, y - 1, z))
    m.prism([(28, -4), (70, -3), (70, 3), (28, 4)], -3, 1.4, "e8cc9c", "d8c4a0", 0.98)
    return m.box(48, 1.2, -2.4, 42, 0.8, 0.5, wall).box(48, 1.2, 2.4, 42, 0.8, 0.5, wall)


@builder("building")
def steep_cabin(w=6.0, d=7.0, h=7.0, roof="6a5a48", wall="8a6844", seed=1):
    """A katun: a shingle roof steep as a tent, down to the ground, a plank front under it."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.3, 0, w * 0.94, 0.7, d, "8a867c")
    m.plate([(-w * 0.44, 0.3), (w * 0.44, 0.3), (0, h * 0.94)], d * 0.42, 0.2, wall).plate([(-w * 0.44, 0.3), (w * 0.44, 0.3), (0, h * 0.94)], -d * 0.42, 0.2, wall)
    for x in np.linspace(-0.36, 0.36, 7):
        m.box(x * w, 0.3, d * 0.42 + 0.12, 0.07, h * 0.92 * (1 - abs(x) / 0.46), 0.05, tone(wall, 0.75))
    m.box(0, 0.3, d * 0.42 + 0.16, 1.2, 2.0, 0.1, "4a3220").box(0, h * 0.48, d * 0.42 + 0.16, 0.9, 0.9, 0.1, "f4ecd8").box(0, h * 0.5, d * 0.42 + 0.2, 0.66, 0.66, 0.1, "34465a")
    courses = 7
    for s in (-1, 1):
        for k in range(courses):
            f, g = k / courses, (k + 1) / courses
            a, b = (s * (w / 2 + 0.3) * (1 - f) + s * 0.12, h * f + 0.05), (s * (w / 2 + 0.3) * (1 - g), h * g + 0.02)
            z = d / 2 + 0.35
            m.solid([[(a[0], a[1], -z), (a[0], a[1], z), (b[0], b[1], z)], [(a[0], a[1], -z), (b[0], b[1], z), (b[0], b[1], -z)], [(a[0], a[1], z), (b[0], b[1], z), (a[0] - s * 0.22, a[1], z)], [(a[0], a[1], -z), (b[0], b[1], -z), (a[0] - s * 0.22, a[1], -z)]], (0, h * f, 0), tone(roof, rng.uniform(0.85, 1.12)))
    return m.box(0, h - 0.05, 0, 0.36, 0.2, d + 0.9, tone(roof, 0.7))


@builder("vehicle")
def dinghy(colour="d83a2a", floor="3a3e44", crew=6, helmet="f0c020", n=1, spread=7.0, paddles=True, motor=False, vest="f07020", seed=1):
    """An inflatable: fat tubes with a raised bow, people in vests; rafting, or with an outboard motor."""
    m = Mesh()
    for k in range(n):
        one = Mesh()
        for s in (-1, 1):
            one.tube([(s * 0.95, 0.34, -2.2), (s * 1.0, 0.32, -0.6), (s * 0.98, 0.34, 0.9), (s * 0.62, 0.5, 1.9), (0, 0.66, 2.3)], [0.24, 0.29, 0.29, 0.27, 0.25], colour if k % 2 == 0 else "2a6ab0", 8)
            one.rod((s * 0.95, 0.36, -2.2), (s * 0.95, 0.36, -2.5), 0.24, 0.05, tone(colour, 0.7), 8)
        one.box(0, 0.14, -0.2, 1.7, 0.12, 4.0, floor).tube([(-0.95, 0.36, -2.0), (0.95, 0.36, -2.0)], 0.22, tone(colour, 0.9), 7).tube([(-0.95, 0.38, 0.2), (0.95, 0.38, 0.2)], 0.17, tone(colour, 0.9), 7)
        for j in range(crew):
            s, z = (-1, 1)[j % 2], 1.2 - 1.05 * (j // 2)
            person(one, s * 0.72, 0.6, z, vest, "2a3040", 0.82, pose="sit")
            one.ball(s * 0.72, 1.25, z, 0.14, helmet, 7)
            if paddles:
                one.rod((s * 0.6, 1.15, z + 0.35), (s * 1.75, 0.0, z + 0.2), 0.025, 0.025, "e8e4d8", 4).box(s * 1.7, -0.12, z + 0.2, 0.08, 0.42, 0.22, helmet)
        if motor:
            one.bevel_box(0, 0.55, -2.35, 0.34, 0.5, 0.42, "1c1e22").box(0, -0.2, -2.35, 0.1, 0.8, 0.14, "3a3c40")
        m.add(one, ((k - (n - 1) / 2) * spread, 0, (k % 2) * 2.0), 0.3 * (-1) ** k)
    return m


@builder("structure")
def zip_line(length=46.0, h=13.0, seed=1):
    """A timber tower at a canyon's edge and someone flying down the wire under a pulley."""
    m = Mesh()
    top = np.array([-length / 2, h, 0.0])
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            m.rod(top + [x * 1.3, -h - 0.4, z * 1.3], top + [x, 0, z], 0.16, 0.14, "8a6440", 6)
    for y in (0.3, 0.6):
        m.rod(top + [-2, -h * (1 - y), 1.9], top + [1.8, -h * (0.75 - y), 1.8], 0.08, 0.08, "7a5636", 4).rod(top + [1.9, -h * (1 - y), 1.9], top + [1.8, -h * (0.75 - y), -1.8], 0.08, 0.08, "7a5636", 4)
    m.box(top[0], h, 0, 4.2, 0.2, 4.2, "a87a4c")
    for x in (-2, 2):
        m.rod(top + [x, 0.2, 2], top + [x, 3.2, 2], 0.08, 0.08, "8a6440", 5).rod(top + [x, 0.2, -2], top + [x, 3.2, -2], 0.08, 0.08, "8a6440", 5)
    m.roof(top[0], h + 3.1, 0, 5.2, 5.2, 1.4, "a83a2c")
    end = np.array([length / 2, h * 0.45, 0.0])
    m.tube([top + [0, 2.8, 0], (top + end) / 2 + [0, 0.2, 0], end], 0.05, "2a2c30", 4)
    p = top * 0.42 + end * 0.58 + [0, 0.4, 0]
    m.box(p[0], p[1] + 0.05, 0, 0.5, 0.2, 0.1, "c0c4c8").rod(p, p - [0, 1.0, 0], 0.03, 0.03, "e8e4d8", 4)
    person(m, p[0], p[1] - 2.0, 0, "f07020", "2a3a5a", 1.0, pose="sit", yaw=math.pi / 2)
    m.ball(p[0], p[1] - 1.2, 0, 0.16, "f0c020", 7)
    return m.rock(end[0], -1, 0, 5, "8a8c80", 0.55, seed, "6a7a48").rod((end[0], 2, 0), end + [0, 0.6, 0], 0.18, 0.16, "8a6440", 6)


# ---------------------------------------------------------------- Egypt

@builder("monument")
def sphinx(stone="d8b878", h=20.0, seed=1):
    """The Great Sphinx: a lion lying with its paws out, a king's head in a striped headcloth, worn in layers."""
    m = Mesh()
    u = h / 20
    worn = lambda k: tone(stone, (0.86, 1.04, 0.94, 1.1)[k % 4])
    for k in range(5):
        y0, w, z0, z1 = k * 2.1 * u, (11 - 0.9 * k) * u, -30 + 1.3 * k, 6 - 0.9 * k
        m.bevel_box(0, y0 - 0.3 * (k == 0), (z0 + z1) / 2 * u, w, 2.15 * u, (z1 - z0) * u, worn(k), 0.5 * u)
    for s in (-1, 1):
        m.bevel_box(s * 4.0 * u, -0.3, 13 * u, 3.0 * u, 3.2 * u, 18 * u, worn(1), 0.8 * u)
        for j in range(3):
            m.bevel_box(s * 4.0 * u + (j - 1) * 0.95 * u, 0, 22.3 * u, 0.85 * u, 2.4 * u, 1.6 * u, worn(j), 0.35 * u)
        m.rock(s * 5.6 * u, -0.5, -22 * u, 5.0 * u, worn(2), 0.62, seed + s, rough=0.08, bands=4, sides=10)  # the haunches
    m.tube([(6.5 * u, 1 * u, -28 * u), (8 * u, 0.8 * u, -20 * u), (7.6 * u, 0.8 * u, -13 * u)], 0.7 * u, worn(0), 6)
    m.prism([(-3.8 * u, -2.5 * u), (3.8 * u, -2.5 * u), (3.4 * u, 5.2 * u), (-3.4 * u, 5.2 * u)], 8 * u, 13 * u, worn(3), inset=0.72)
    y = 15.6 * u
    for k in range(6):  # the headcloth, in bands
        f = k / 6
        m.prism([(-(4.3 - 2.0 * f ** 2) * u, -2.4 * u), ((4.3 - 2.0 * f ** 2) * u, -2.4 * u), ((3.8 - 2.0 * f ** 2) * u, 1.8 * u), (-(3.8 - 2.0 * f ** 2) * u, 1.8 * u)], (11.6 + 1.4 * k) * u, (13.05 + 1.4 * k) * u, worn(k), inset=0.96)
    m.rings(0, 1.6 * u, [(y - 2.9 * u, 1.3 * u), (y - 1.6 * u, 2.2 * u), (y + 0.6 * u, 2.35 * u), (y + 2.2 * u, 2.1 * u), (y + 3.0 * u, 1.2 * u)], tone(stone, 1.1), 10, squash=0.95)
    for s in (-1, 1):
        m.box(s * 0.95 * u, y + 0.75 * u, 3.62 * u, 0.95 * u, 0.42 * u, 0.3 * u, tone(stone, 0.5)).box(s * 0.95 * u, y + 1.25 * u, 3.6 * u, 1.2 * u, 0.24 * u, 0.4 * u, tone(stone, 0.85))
        m.bevel_box(s * 2.5 * u, y - 0.2 * u, 1.7 * u, 0.4 * u, 1.5 * u, 0.9 * u, tone(stone, 0.98))
    m.box(0, y - 0.5 * u, 3.7 * u, 0.85 * u, 0.9 * u, 0.4 * u, tone(stone, 0.78))  # the lost nose
    return m.box(0, y - 1.45 * u, 3.55 * u, 1.6 * u, 0.26 * u, 0.4 * u, tone(stone, 0.6)).box(0, y - 1.75 * u, 3.55 * u, 1.3 * u, 0.24 * u, 0.4 * u, tone(stone, 1.15))


@builder("building")
def glass_museum(w=110.0, h=24.0, stone="e0cfa8", glass="6aa0b0", seed=1):
    """A vast slanting front of stone and glass triangles: the new museum at the pyramids."""
    m = Mesh()
    n = 11
    for k in range(n):
        x0, x1 = -w / 2 + w * k / n, -w / 2 + w * (k + 1) / n
        f0, f1 = 0.62 + 0.38 * k / n, 0.62 + 0.38 * (k + 1) / n
        a, b, c, d = (x0, -0.4, 6.0), (x1, -0.4, 6.0), (x1, h * f1, 1.0), (x0, h * f0, 1.0)
        mid = ((x0 + x1) / 2, h * 0.32, 3.9)
        for i, (p, q) in enumerate(((a, b), (b, c), (c, d), (d, a))):
            m.solid([[p, q, mid]], ((x0 + x1) / 2, 0, -20), (tone(stone, 0.92), glass, stone, tone(glass, 1.25))[(i + k) % 4])
        for p, q in ((a, mid), (b, mid), (c, mid), (d, mid), (a, d)):
            m.rod(p, q, 0.22, 0.22, "f4ead0", 4)
    m.solid([[(-w / 2, h * 0.62, 1), (w / 2, h, 1), (w / 2, h, -34)], [(-w / 2, h * 0.62, 1), (w / 2, h, -34), (-w / 2, h * 0.62, -34)]], (0, 0, -17), tone(stone, 1.06))
    m.solid([[(w / 2, 0, 6), (w / 2, 0, -34), (w / 2, h, -34)], [(w / 2, 0, 6), (w / 2, h, -34), (w / 2, h, 1)], [(-w / 2, 0, 6), (-w / 2, 0, -34), (-w / 2, h * 0.62, 1)], [(-w / 2, 0, -34), (-w / 2, h * 0.62, -34), (-w / 2, h * 0.62, 1)]], (0, h * 0.3, -14), tone(stone, 0.9))
    m.box(8, 0, 6.4, 15, 9.5, 1.6, "f4ead0").box(8, 0, 7.3, 12, 8.2, 0.2, "2c3c48")
    for x in (-16, 30):
        m.add(figure(7, "c8a878", 1.5, "still", "b89868"), (x, 0, 12))
    return m


@builder("building")
def nubian_house(wall="3a8ac8", second="f0c030", seed=1):
    """A domed Nubian house: thick painted walls, a barrel room, triangles and stars, plates let into the plaster."""
    m = Mesh()
    white = "f8f4ea"
    m.bevel_box(0, -0.3, 0, 10, 4.0, 6.5, wall).box(0, 0, 0, 10.15, 0.8, 6.65, second)
    m.dome(-2.4, 3.6, 0, 2.5, white, 2.3, 14, 4, second)
    for k in range(6):
        a0, a1 = math.pi * k / 6, math.pi * (k + 1) / 6
        p, q = (2.6 + 2.1 * math.cos(a0), 3.6 + 1.7 * math.sin(a0)), (2.6 + 2.1 * math.cos(a1), 3.6 + 1.7 * math.sin(a1))
        m.solid([[(*p, -3), (*q, -3), (*q, 3)], [(*p, -3), (*q, 3), (*p, 3)], [(2.6, 3.6, 3), (*p, 3), (*q, 3)]], (2.6, 3.6, 0), white if k % 2 else tone(second, 1.05))
    for k in range(9):
        x = -4.4 + 1.1 * k
        m.plate([(x - 0.5, 3.0), (x + 0.5, 3.0), (x, 3.65)], 3.28, 0.08, (second, white, "d85a3a")[k % 3])
    m.box(0, 0, 3.28, 2.2, 2.9, 0.14, white).box(0, 0, 3.36, 1.5, 2.4, 0.12, "8a4a28")
    disc(m, 0, 3.0, 3.36, 0.7, second, 0.1)
    for s in (-1, 1):
        pane(m, s * 3.1, 1.3, 3.25, 1.1, 1.2, "2c3c58", second)
        disc(m, s * 1.9, 2.5, 3.32, 0.24, "d85a3a", 0.08, 8)
        m.box(s * 4.3, 0, 4.1, 1.2, 0.6, 1.5, white)
    return m.box(-3.1, 0, 4.3, 2.6, 0.5, 0.8, second)


@builder("animal")
def crocodile(length=4.0, colour="5a6638", n=2, spread=5.0, seed=1):
    """A Nile crocodile hauled out on the sand, jaws open, ridges down its back and tail."""
    m = Mesh()
    for k in range(n):
        one, s = Mesh(), length / 4
        one.tube([(-2.1, 0.12, 0.35), (-1.4, 0.2, 0.12), (-0.7, 0.3, 0), (0.1, 0.36, 0), (0.75, 0.34, 0), (1.05, 0.36, 0)], [0.03, 0.12, 0.24, 0.33, 0.27, 0.19], colour, 8)
        one.tube([(-0.6, 0.18, 0), (0.1, 0.2, 0), (0.9, 0.22, 0)], [0.17, 0.27, 0.18], "c8bc80", 7)
        one.tube([(1.0, 0.44, 0), (1.35, 0.56, 0), (1.95, 0.76, 0)], [0.17, 0.13, 0.08], tone(colour, 1.08), 6).tube([(1.0, 0.26, 0), (1.4, 0.2, 0), (1.95, 0.18, 0)], [0.15, 0.11, 0.07], tone(colour, 0.9), 6)
        one.tris([[(1.1, 0.34, -0.1), (1.85, 0.3, 0), (1.1, 0.34, 0.1)], [(1.1, 0.34, 0.1), (1.85, 0.3, 0), (1.1, 0.34, -0.1)]], "d87a6a")
        for side in (-1, 1):
            one.ball(1.12, 0.62, side * 0.11, 0.055, "e8c830", 5).ball(1.15, 0.63, side * 0.13, 0.025, "141414", 3)
            for j in range(4):
                one.rod((1.4 + 0.15 * j, 0.5 + 0.05 * j, side * 0.09), (1.42 + 0.15 * j, 0.4 + 0.05 * j, side * 0.09), 0.025, 0.0, "f8f4e8", 3)
            for x in (-0.45, 0.6):
                one.tube([(x, 0.26, side * 0.26), (x + 0.1, 0.24, side * 0.52), (x + 0.24, 0.03, side * 0.56)], [0.1, 0.07, 0.05], tone(colour, 0.92), 5)
        for j in range(13):
            x = 0.7 - 0.2 * j
            y = float(np.interp(x, [-2.1, -1.4, -0.7, 0.1, 0.75], [0.14, 0.31, 0.53, 0.68, 0.6]))
            z = float(np.interp(x, [-2.1, -1.4, -0.7], [0.35, 0.12, 0]))
            one.rod((x, y - 0.03, z), (x - 0.05, y + 0.1, z), 0.06, 0.0, tone(colour, 0.7), 3)
        m.add(one, ((k - (n - 1) / 2) * spread, 0, 0.8 * (k % 2)), 0.5 - 0.9 * k, s * (1 - 0.15 * k))
    return m


def pylon(m, x, z, w, h, d, stone, glyphs=True):
    """One tower of an Egyptian temple gate, leaning in, with a flared cornice and carved figures."""
    plan = [(x - w / 2, z - d / 2), (x + w / 2, z - d / 2), (x + w / 2, z + d / 2), (x - w / 2, z + d / 2)]
    m.prism(plan, -0.4, h, stone, inset=0.86)
    mid = lambda k: [(x + (p[0] - x) * k, z + (p[1] - z) * k) for p in plan]
    m.prism(mid(0.87), h, h + 0.4, tone(stone, 0.85)).prism(mid(0.86), h + 0.4, h + 1.5, tone(stone, 1.1), inset=1.13)
    if glyphs:
        ink, face = tone(stone, 0.72), z + d / 2
        for k in range(2):
            fx, lean = x + (k - 0.5) * w * 0.4, 0.07 * d
            y = h * 0.14
            for part in ([(-0.5, 0), (-0.2, 0), (0.05, 1.7), (-0.25, 1.7)], [(0.2, 0), (0.5, 0), (0.25, 1.7), (-0.05, 1.7)], [(-0.4, 1.7), (0.4, 1.7), (0.55, 3.0), (-0.55, 3.0)], [(-0.2, 3.1), (0.25, 3.1), (0.25, 3.7), (-0.1, 3.8)], [(0.5, 2.8), (1.2, 3.4), (1.1, 3.6), (0.4, 3.0)]):
                s = h / 9
                m.plate([(fx + p[0] * s, y + p[1] * s) for p in part], face - lean * (0.3 + y / h), 0.4, ink)


@builder("building")
def water_temple(stone="d8b47c", seed=1):
    """Philae: a gate between two carved towers at the water, columns with flower capitals behind."""
    m = Mesh()
    m.prism([(-24, -26), (24, -26), (26, 9), (-26, 9)], -2.5, 0.2, tone(stone, 0.85))
    for s in (-1, 1):
        pylon(m, s * 9.6, 0, 13, 15, 5, stone)
        for k in range(6):
            x, z = s * (12.5 + 0.4 * k), -7 - 3.2 * k
            m.cyl(x, 0.2, z, 0.85, 0.8, 6.4, tone(stone, 0.95 + 0.05 * (k % 2)), 9).rings(x, z, [(6.4, 0.8), (7.2, 1.1), (7.9, 1.5)], tone(stone, 1.12), 9)
        m.box(s * 13.5, 7.9, -15, 3.4, 1.2, 19.5, tone(stone, 1.06))
    m.box(0, 9.0, 0, 6.4, 2.6, 3.6, tone(stone, 1.05)).box(0, 11.4, 0.2, 7.0, 0.8, 4.4, tone(stone, 1.14)).box(0, 0, -0.5, 6.2, 9.0, 1.0, "4a3a28")
    disc(m, 0, 10.4, 1.95, 0.6, "d87a3a", 0.2, 10)
    for s in (-1, 1):
        m.plate([(s * 0.6, 10.3), (s * 2.8, 10.7), (s * 2.6, 10.2), (s * 0.6, 10.0)], 1.95, 0.14, "c89a50")
        m.add(figure(4.0, tone(stone, 0.9), 0.8, "seated", tone(stone, 0.8)), (s * 4.6, 0.2, 5.2))
    for s in (-1, 1):
        m.box(s * 3.2, -2.4, 11, 0.8, 1.6, 6, tone(stone, 0.8))
    for k in range(5):
        m.box(0, -0.3 - 0.45 * k, 9.4 + 0.9 * k, 5.6, 0.45, 1.0, tone(stone, 0.9))
    return m


def cut_cliff(m, w, h, stone, seed, back=-7.0):
    """A bluff with a smoothed, leaning front in the middle for something carved."""
    rng = rng_of(seed)
    n = 9
    top = [h * (1.12 + 0.16 * math.sin(k * 1.3 + seed)) * (1 - 0.5 * abs(2 * k / n - 1) ** 5) for k in range(n + 1)]
    for k in range(n):
        x0, x1 = -w * 0.8 + 1.6 * w * k / n, -w * 0.8 + 1.6 * w * (k + 1) / n
        for j in range(4):
            f, g = j / 4, (j + 1) / 4
            z = lambda x, t: back + 4.0 * (1 - t) + (3.0 if abs(x) > w * 0.55 else 0.0) - 12 * (abs(x) / w / 0.8) ** 5 + 1.4 * math.sin(x * 0.7 + t * 5)
            a, b, c, d = (x0, top[k] * f - 0.4, z(x0, f)), (x1, top[k + 1] * f - 0.4, z(x1, f)), (x1, top[k + 1] * g, z(x1, g)), (x0, top[k] * g, z(x0, g))
            m.solid([[a, b, c], [a, c, d]], (0, 0, back - 40), tone(stone, rng.uniform(0.84, 1.02)))
        m.solid([[(x0, top[k], z(x0, 1)), (x1, top[k + 1], z(x1, 1)), (x1, top[k + 1] * 0.8, back - 16)], [(x0, top[k], z(x0, 1)), (x1, top[k + 1] * 0.8, back - 16), (x0, top[k] * 0.8, back - 16)]], (0, -20, back - 8), tone(stone, 1.08))


@builder("monument")
def four_colossi(stone="d8a868", h=20.0, seed=1):
    """Abu Simbel: four seated kings before a leaning front cut into the cliff, the second one's head fallen."""
    m = Mesh()
    w = h * 1.9
    cut_cliff(m, w, h * 1.2, tone(stone, 0.92), seed, -h * 0.35)
    m.prism([(-w / 2, -h * 0.3), (w / 2, -h * 0.3), (w / 2, h * 0.02), (-w / 2, h * 0.02)], -0.3, h * 1.3, tone(stone, 0.9), inset=0.9)
    m.box(0, h * 1.3, -h * 0.13, w * 0.94, h * 0.07, h * 0.3, tone(stone, 1.12))
    for k in range(17):
        m.bevel_box(-w * 0.44 + k * w * 0.055, h * 1.37, -h * 0.05, w * 0.034, h * 0.09, h * 0.08, tone(stone, 0.98))
    m.box(0, 0, h * 0.02, h * 0.22, h * 0.42, h * 0.1, tone(stone, 1.1)).box(0, 0, h * 0.06, h * 0.13, h * 0.35, h * 0.08, "2a1e14")
    m.add(figure(h * 0.24, stone, 0, "still", robe=False), (0, h * 0.56, h * 0.05))
    m.box(0, -0.3, h * 0.24, w * 0.98, h * 0.09, h * 0.42, tone(stone, 0.84))
    for k, x in enumerate((-0.38, -0.17, 0.17, 0.38)):
        king = figure(h * 0.95, tone(stone, 1.0 + 0.04 * (k % 2)), 0, "seated")
        if k == 1:  # broken at the waist by an earthquake
            king.parts = [(t, c) for t, c in king.parts if t[..., 1].min() < h * 0.5]
            m.rock(x * w + 1, -0.2, h * 0.52, h * 0.1, stone, 0.7, 4).rock(x * w - 2, -0.2, h * 0.58, h * 0.07, stone, 0.7, 5)
        m.add(king, (x * w, h * 0.06, h * 0.24))
        m.add(figure(h * 0.2, tone(stone, 0.95), 0, "still"), (x * w + h * 0.13, h * 0.06, h * 0.5))
    return m


@builder("monument")
def niche_statues(stone="d8a868", h=11.0, n=6, seed=1):
    """Nefertari's temple: six standing figures striding out of deep niches in the cliff."""
    m = Mesh()
    w = h * 2.3
    cut_cliff(m, w, h * 1.15, tone(stone, 0.92), seed, -h * 0.4)
    m.prism([(-w / 2, -h * 0.4), (w / 2, -h * 0.4), (w / 2, -h * 0.05), (-w / 2, -h * 0.05)], -0.3, h * 1.16, tone(stone, 0.95), inset=0.93)
    m.box(0, h * 1.14, -h * 0.2, w * 0.96, h * 0.09, h * 0.34, tone(stone, 1.12)).box(0, 0, -h * 0.03, h * 0.2, h * 0.42, h * 0.08, "2a1e14")
    for k in range(n):
        x = (k - (n - 1) / 2) * w * 0.155 + (0.04 if k >= n / 2 else -0.04) * w
        m.box(x, 0.2, -h * 0.07, w * 0.095, h * 0.98, h * 0.1, tone(stone, 0.58))
        m.add(figure(h * 0.86, tone(stone, 1.08), 0, "still", robe=k % 3 == 1), (x, 0.2, h * 0.04))
        m.box(x + w * 0.068, 0, h * 0.0, w * 0.03, h * 1.06, h * 0.16, stone).box(x - w * 0.068, 0, h * 0.0, w * 0.03, h * 1.06, h * 0.16, stone)
    return m


@builder("monument")
def ram_sphinxes(n=4, step=4.5, stone="d0ac74", seed=1):
    """A row of lions with rams' heads and curled horns, a small king standing under each chin."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * step
        m.bevel_box(x, -0.2, 0, 1.7, 1.2, 4.2, tone(stone, 0.85)).box(x, 0.95, 0, 1.85, 0.14, 4.35, tone(stone, 1.1))
        m.tube([(x, 1.75, -1.6), (x, 1.72, -0.6), (x, 1.8, 0.4), (x, 2.25, 0.95)], [0.5, 0.52, 0.52, 0.4], stone, 8)
        for s in (-1, 1):
            m.tube([(x + s * 0.42, 1.5, 0.6), (x + s * 0.44, 1.2, 0.95), (x + s * 0.44, 1.22, 1.9)], [0.22, 0.18, 0.15], stone, 6).ball(x + s * 0.45, 1.5, -1.3, 0.45, stone, 7)
            m.tube([(x + s * 0.2, 2.85, 0.95), (x + s * 0.5, 2.8, 0.75), (x + s * 0.56, 2.4, 0.85), (x + s * 0.5, 2.3, 1.2), (x + s * 0.46, 2.5, 1.3)], [0.13, 0.13, 0.11, 0.08, 0.04], tone(stone, 0.8), 6)
            m.ball(x + s * 0.2, 2.68, 1.35, 0.05, "3a2c1c", 4)
        m.tube([(x, 2.62, 0.8), (x, 2.62, 1.2), (x, 2.42, 1.75)], [0.32, 0.3, 0.17], tone(stone, 1.08), 8)
        m.add(figure(0.85, tone(stone, 1.12), 0, "still"), (x, 1.05, 1.55))
    return m


@builder("structure")
def melted_ruins(w=30.0, h=8.0, mud="d0a874", seed=1):
    """Old houses of salt and mud worn round by rain, their walls like dripping candles, black window holes."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(9):
        x, z = -w / 2 + w * (k + 0.5) / 9, (0, -4, -8)[k % 3]
        tall, wide = h * rng.uniform(0.45, 1.0) * (1.2 if z < -3 else 0.9), w / 9 * rng.uniform(1.1, 1.6)
        n = 7
        tops = [tall * (0.8 + 0.2 * math.sin(j * 0.95 + k * 1.7)) for j in range(n)]
        for j in range(n - 1):
            x0, x1 = x - wide / 2 + wide * j / (n - 1), x - wide / 2 + wide * (j + 1) / (n - 1)
            shade = tone(mud, rng.uniform(0.9, 1.1))
            m.solid([[(x0, -0.3, z + 1.1), (x1, -0.3, z + 1.1), (x1, tops[j + 1], z + 0.35)], [(x0, -0.3, z + 1.1), (x1, tops[j + 1], z + 0.35), (x0, tops[j], z + 0.35)],
                     [(x0, -0.3, z - 1.1), (x1, -0.3, z - 1.1), (x1, tops[j + 1], z - 0.35)], [(x0, -0.3, z - 1.1), (x1, tops[j + 1], z - 0.35), (x0, tops[j], z - 0.35)],
                     [(x0, tops[j], z + 0.35), (x1, tops[j + 1], z + 0.35), (x1, tops[j + 1], z - 0.35)], [(x0, tops[j], z + 0.35), (x1, tops[j + 1], z - 0.35), (x0, tops[j], z - 0.35)]], ((x0 + x1) / 2, tall * 0.3, z), shade)
        for e, j in ((x - wide / 2, 0), (x + wide / 2, n - 1)):
            m.solid([[(e, -0.3, z - 1.1), (e, -0.3, z + 1.1), (e, tops[j], z)]], (x, 1, z), tone(mud, 0.9))
        for j in range(2):
            m.box(x + (j - 0.5) * wide * 0.42, tall * rng.uniform(0.3, 0.5), z + 0.78, 0.7, 0.9, 0.24, "4a3420")
        m.rock(x + wide * 0.4, -0.4, z + 1.8, rng.uniform(0.6, 1.3), mud, 0.5, seed + k, bands=2, sides=7)
    return m.add(tower(h * 1.3, 1.4, mud, mud, "flat", 4, taper=0.7), (w * 0.12, 0, -7))


@builder("rock")
def chicken_rock(chalk="f4f0e6", seed=1):
    """The White Desert's pair: a chalk hen, and the domed tree of chalk she stands under."""
    m = Mesh()
    shade = tone(chalk, 0.88)
    m.rings(-3.4, 0, [(-0.2, 1.8), (0.6, 1.1), (1.8, 0.75), (2.6, 0.95)], [shade, chalk, shade], 9, 0.14, seed)
    m.rock(-3.4, 2.4, 0, 2.7, shade, 0.52, seed, chalk, 0.16, 5, 11)
    m.rings(2.0, 0, [(-0.2, 1.3), (0.5, 0.7), (1.1, 0.55)], [shade, chalk], 8, 0.12, seed + 2)
    m.tube([(3.6, 2.7, 0), (2.9, 2.2, 0), (1.9, 2.0, 0), (1.2, 2.3, 0), (0.85, 3.0, 0)], [0.25, 0.85, 1.05, 0.72, 0.4], chalk, 9)
    m.ball(0.72, 3.35, 0, 0.45, chalk, 8).rod((0.4, 3.35, 0), (-0.15, 3.2, 0), 0.17, 0.0, shade, 5)
    m.tube([(1.0, 3.7, 0), (0.75, 3.95, 0), (0.5, 3.75, 0)], [0.1, 0.16, 0.08], chalk, 5).tube([(3.3, 2.8, 0), (4.0, 3.4, 0), (4.1, 3.9, 0)], [0.4, 0.3, 0.1], shade, 6)
    return m.rock(5.4, -0.3, 1, 0.8, chalk, 0.5, 9)


@builder("rock")
def crystal_ridge(w=30.0, h=9.0, stone="d8ccb8", seed=1):
    """A low hill of quartz with a hole through it, white crystals standing out all over."""
    m, rng = Mesh(), rng_of(seed)
    for x, r, tall in ((-0.36, 0.2, 0.7), (0.34, 0.24, 1.0), (0.02, 0.18, 0.0), (0.44, 0.14, 0.5)):
        if tall:
            m.rock(x * w, -1, 0, r * w, stone, h * tall / (2 * r * w), seed + int(x * 100), "f0e8dc", 0.22, 4, 10)
    m.arch(-0.02 * w, -0.4, 0, w * 0.26, h * 0.5, h * 0.3, h * 0.5, stone, 7)
    for k in range(34):
        x = rng.uniform(-0.5, 0.5) * w
        top = h * float(np.interp(abs(x) / w, [0, 0.12, 0.34, 0.5], [0.8, 0.66, 0.7, 0.1]))
        p = np.array([x, max(top * rng.uniform(0.3, 1.0), 0.0), rng.uniform(0.1, 0.24) * h])
        way = np.array([rng.uniform(-0.5, 0.5), rng.uniform(0.6, 1.2), rng.uniform(0.2, 0.9)])
        m.rod(p - way * 0.3, p + way * rng.uniform(0.7, 1.5), rng.uniform(0.18, 0.34), 0.04, ("ffffff", "e4f4fa", "f8ecd8")[k % 3], 5)
    return m


# ---------------------------------------------------------------- Morocco

@builder("building")
def blue_alley(kind="stairs", blue="4a94dc", seed=1):
    """A washed-blue corner of Chefchaouen. kind: stairs, door, wares (rugs and pots on the wall)."""
    m, rng = Mesh(), rng_of(seed)
    deep, pale = tone(blue, 0.72), blend(blue, "ffffff", 0.55)
    pots = ("d85a3a", "e8b030", "3a9a6a", "c84a8a", "f0f0ea", "e87a30")
    if kind == "stairs":
        for k in range(12):
            m.bevel_box(0, 0.32 * k - 0.2, -0.62 * k, 4.2, 0.36, 1.0, pale if k % 2 else blue, 0.05)
            if k % 2 == 0:
                for s in (-1, 1):
                    m.rings(s * 1.8, -0.62 * k + 0.1, [(0.32 * k + 0.14, 0.12), (0.32 * k + 0.5, 0.2)], pots[(k + (s > 0)) % 6], 7).ball(s * 1.8, 0.32 * k + 0.66, -0.62 * k + 0.1, 0.24, "4a8a3a", 6, 0.8, 0.2, k)
        for s in (-1, 1):
            m.prism([(s * 2.1, 0.8), (s * 4.6, 0.8), (s * 4.6, -8), (s * 2.1, -8)], -0.3, 6.4 + (s > 0) * 1.2, blue)
            m.box(s * 3.35, 0, 0.82, 2.52, 1.7, 0.06, deep).box(s * 3.35, 6.4 + (s > 0) * 1.2, -3.6, 2.7, 0.24, 9.0, pale)
            pane(m, s * 3.35, 3.6, 0.82, 0.9, 1.2, "20406a", pale)
        return m.add(house(6, 4, 4.5, tone(blue, 1.1), pale, "flat", 1, deep, "20406a"), (0, 3.7, -10))
    m.box(0, -0.3, -0.5, 9, 6.0, 1.0, blue).box(0, 0, 0.02, 9.02, 1.5, 0.06, deep).box(0, 5.7, -0.4, 9.4, 0.3, 1.4, pale)
    for k in range(7):
        m.box(-4.2 + 1.4 * k, 5.3, 0.1, 0.8, 0.16, 0.5, "b8643c")
    door = -2.2 if kind == "wares" else 0.0
    m.box(door, 0, 0.08, 2.4, 2.7, 0.14, pale).arch(door, 2.7, 0.08, 1.7, 0.85, 0.35, 0.14, pale, 8).box(door, 0, 0.16, 1.7, 2.7, 0.1, deep)
    disc(m, door, 2.7, 0.16, 0.85, deep, 0.1, 16)
    for x in (-0.42, 0.42):
        for y in np.linspace(0.4, 2.9, 5):
            m.ball(door + x, y, 0.24, 0.06, "e8c050", 4).ball(door + x * 0.4, y, 0.24, 0.06, "e8c050", 4)
    m.tube([(door + 0.14, 1.5, 0.26), (door + 0.24, 1.38, 0.3), (door + 0.14, 1.26, 0.26)], 0.03, "e8c050", 4).box(door, -0.2, 0.7, 2.6, 0.35, 1.0, pale)
    if kind == "wares":
        for k in range(4):
            x, w, long = 0.0 + 1.15 * k, 0.95, 2.6 + 0.4 * (k % 2)
            stripes = [pots[(k + j) % 6] for j in range(5)]
            for j in range(9):
                m.box(x, 4.4 - long * (j + 1) / 9, 0.1, w, long / 9 + 0.01, 0.07, stripes[j % 5])
        for k in range(9):
            x, r = -0.6 + 0.58 * k, rng.uniform(0.18, 0.28)
            m.rings(x, 0.7 + 0.35 * (k % 2), [(0, r * 0.6), (r * 1.4, r), (r * 2.2, r * 0.6), (r * 2.5, r * 0.75)], pots[k % 6], 8)
    else:
        for s in (-1, 1):
            pane(m, s * 3.0, 2.2, 0.04, 1.1, 1.5, "20406a", pale)
            m.rings(s * 1.7, 0.7, [(0, 0.26), (0.55, 0.38), (0.62, 0.42)], pots[s], 9).ball(s * 1.7, 0.95, 0.7, 0.46, "4a8a3a", 7, 0.9, 0.2, 3)
            for j in range(4):
                m.ball(s * 1.7 + 0.25 * math.cos(j * 1.6), 1.2, 0.7 + 0.25 * math.sin(j * 1.6), 0.09, "f04a6a", 4)
    return m


@builder("building")
def octagon_minaret(h=22.0, wall="f0e4cc", band="c86a40", seed=1):
    """A tall eight-sided minaret with stacks of blind arches, a small lantern and three gold balls."""
    m = Mesh()
    octo = lambda r: [(r * math.cos(a), r * math.sin(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8]
    r = h * 0.1
    m.prism([(-r * 1.3, -r * 1.3), (r * 1.3, -r * 1.3), (r * 1.3, r * 1.3), (-r * 1.3, r * 1.3)], -0.4, h * 0.14, tone(wall, 0.9))
    for k in range(3):
        y = h * (0.14 + 0.2 * k)
        m.prism(octo(r), y, y + h * 0.2, wall).prism(octo(r * 1.07), y + h * 0.185, y + h * 0.2, band)
        for a in np.arange(8) * math.pi / 4:
            pane(one := Mesh(), 0, 0, 0, r * 0.4, h * 0.11, band if k % 2 else "3a7a8a", tone(wall, 1.1), False, True)
            m.add(one, (math.sin(a) * r * 0.93, y + h * 0.045, math.cos(a) * r * 0.93), a)
    y = h * 0.74
    m.prism(octo(r * 1.15), y, y + 0.4, band).prism(octo(r * 0.6), y + 0.4, h * 0.9, wall)
    for a in np.arange(8) * math.pi / 4 + math.pi / 8:
        m.box(math.cos(a) * r, y + 0.4, math.sin(a) * r, 0.4, 0.7, 0.4, wall)
    m.dome(0, h * 0.9, 0, r * 0.62, "3a8a6a", r * 0.7, 8, 3)
    for k in range(3):
        m.ball(0, h * 0.9 + r * 0.75 + 0.6 * k, 0, 0.3 - 0.06 * k, "e8c050", 6)
    return m


@builder("building")
def washhouse(seed=1):
    """Ras el-Maa: open shelters with tiled roofs over stone basins, a stream running through, women washing."""
    m = Mesh()
    m.box(0, -0.4, 1.2, 15, 0.6, 7, "b8ac98").box(0, 0.16, 3.2, 15, 0.08, 1.8, "5ab0c4")
    for k in range(5):
        m.tube([(-7 + 3 * k, 0.27, 3.0 + 0.3 * (k % 2)), (-5.6 + 3 * k, 0.27, 3.4 - 0.3 * (k % 2))], 0.04, "e4f6fa", 4)
    for x in (-6.5, -2.2, 2.2, 6.5):
        for z in (-1.8, 1.6):
            m.box(x, 0.2, z, 0.5, 2.7, 0.5, "f4f0e6")
    for x in (-4.35, 4.35):
        tiles(m, x, 2.9, -0.1, 5.8, 5.0, 1.7, "b8603c")
        for k in range(2):
            u = x - 1.0 + 2.0 * k
            m.bevel_box(u, 0.2, 0.7, 1.7, 0.7, 1.1, "d8ccb4").box(u, 0.84, 0.7, 1.4, 0.08, 0.8, "5ab0c4")
        person(m, x - 0.9, 0.2, -0.4, "d84a6a", s=0.95, hat="f4f0e0", robe="d84a6a")
    m.box(0, 0.2, -2.6, 15, 3.6, 0.5, "4a94dc").box(0, 0.2, -2.3, 15, 1.0, 0.1, "3570b0")
    for k in range(5):
        m.quad((-6 + 2.6 * k, 2.6, 1.9), (-4.4 + 2.6 * k, 2.5, 1.9), (-4.4 + 2.6 * k, 1.6, 2.0), (-6 + 2.6 * k, 1.7, 2.0), ("f4f0e0", "e8b030", "d85a3a", "f4f0e0", "3a9a6a")[k])
    return m


@builder("building")
def carved_tower(h=15.0, wall="b8744a", seed=1):
    """An earth tower of a kasbah: walls leaning in, rows of cut lozenges and arcades, horned corners."""
    m = Mesh()
    r, top = 3.0, 2.35
    for k in range(6):
        y0, y1 = h * k / 6, h * (k + 1) / 6
        a, b = r + (top - r) * k / 6, r + (top - r) * (k + 1) / 6
        m.prism([(-a, -a), (a, -a), (a, a), (-a, a)], y0 - 0.4 * (k == 0), y1, tone(wall, 0.94 + 0.03 * (k % 2)), inset=b / a)
    at = lambda y: r + (top - r) * y / h
    dark, light = tone(wall, 0.5), tone(wall, 1.2)
    for turn in range(4):
        side = Mesh()
        for row in range(3):
            y = h * (0.56 + 0.12 * row)
            for k in range(4):
                x, s = (k - 1.5) * 1.15, 0.42
                side.plate([(x, y - s), (x + s, y), (x, y + s), (x - s, y)], at(y) + 0.03, 0.1, dark if (k + row) % 2 else light)
        side.box(0, h * 0.48, at(h * 0.48) + 0.02, 5.0, 0.2, 0.14, light)
        for x in (-1.3, 0, 1.3):
            side.box(x, h * 0.26, at(h * 0.3) + 0.04, 0.55, 1.5, 0.14, dark)
        m.add(side, (0, 0, 0), turn * math.pi / 2)
    battlements(m, 0, h, 0, top * 2, top * 2, light, 0.5)
    for x in (-1, 1):
        for z in (-1, 1):
            m.prism([(x * top - 0.5, z * top - 0.5), (x * top + 0.5, z * top - 0.5), (x * top + 0.5, z * top + 0.5), (x * top - 0.5, z * top + 0.5)], h, h + 1.9, light, inset=0.3)
    return m.box(0, 0, r + 0.02, 1.5, 2.5, 0.2, "5a3a22")


@builder("building")
def cliff_cafe(wall="c07a50", seed=1):
    """A café hung over the bends: earth walls, a wide window, a terrace on posts with parasols and rail."""
    m = Mesh()
    m.rock(0, -9, -6, 11, "a85a3c", 0.45, seed, rough=0.14)
    m.bevel_box(0, -0.2, -4, 14, 4.2, 7, wall)
    battlements(m, 0, 4.0, -4, 14, 7, tone(wall, 1.1), 0.7)
    for x in (-4.6, -1.5, 1.6):
        pane(m, x, 1.0, -0.5, 2.3, 1.9, "3a5a70", tone(wall, 1.35))
    m.box(5.0, 0, -0.45, 1.6, 2.7, 0.16, "4a6a8a")
    write(m, "CAFE", -1.4, 3.15, -0.42, 0.62, "f8ecd0")
    m.box(0, -0.35, 3.2, 15, 0.3, 7.6, "a87a50")
    for x in (-7, -2.4, 2.4, 7):
        m.rod((x, -0.3, 6.6), (x * 0.8, -7.0, 0.5), 0.18, 0.2, "7a5636", 5).rod((x, 0, 6.9), (x, 1.1, 6.9), 0.06, 0.06, "f0e4cc", 4)
    m.rod((-7.4, 1.1, 6.9), (7.4, 1.1, 6.9), 0.06, 0.06, "f0e4cc", 4).rod((-7.4, 0.6, 6.9), (7.4, 0.6, 6.9), 0.04, 0.04, "f0e4cc", 4)
    for k, x in enumerate((-5, 0, 5)):
        m.cyl(x, 0, 3.4, 0.05, 0.05, 2.4, "f0e4cc", 5).rings(x, 3.4, [(2.2, 1.7), (2.8, 0.0)], ("d84a3a", "f0b830", "3a8ab0")[k], 8).cyl(x, 0, 3.4, 0.6, 0.6, 0.75, "8a5a34", 9)
        person(m, x + 1.0, 0.4, 3.4, ("3a6ab0", "e8e0d0", "c83a6a")[k], pose="sit", yaw=-1.6)
    return m


# ---------------------------------------------------------------- Namibia

@builder("vehicle")
def desert_wreck(rust="a8592e", kind=0, n=2, spread=6.0, sand="d8a868", seed=1):
    """A 1930s car body rusting in the sand: round wings, no glass, one wheel gone."""
    m = Mesh()
    for k in range(n):
        one, c = Mesh(), tone(rust, (1.0, 0.85, 1.15)[k % 3])
        one.bevel_box(0, 0.45, -0.75, 1.5, 0.6, 2.0, c, 0.14).prism([(-0.72, -1.6), (0.72, -1.6), (0.72, 0.2), (-0.72, 0.2)], 1.05, 1.7, "2a1c14", inset=0.9)
        one.bevel_box(0, 1.66, -0.72, 1.5, 0.16, 1.9, tone(c, 1.1), 0.07)
        for x in (-0.7, 0.7):
            for z in (-1.55, -0.65, 0.17):
                one.box(x, 1.0, z, 0.1, 0.72, 0.1, c)
        one.prism([(-0.5, 0.2), (0.5, 0.2), (0.34, 1.75), (-0.34, 1.75)], 0.5, 1.12, tone(c, 0.92), tone(c, 1.12), 0.92).box(0, 0.42, 1.78, 0.62, 0.7, 0.06, "3a241a")
        for s in (-1, 1):
            for z in (1.2, -1.3):
                one.tube([(s * 0.78, 0.4, z - 0.62), (s * 0.8, 0.74, z - 0.3), (s * 0.8, 0.78, z + 0.15), (s * 0.78, 0.42, z + 0.6)], [0.1, 0.17, 0.17, 0.1], tone(c, 1.05), 6)
                if not (s > 0 and z > 0):
                    one.rod((s * 0.7, 0.3, z), (s * 0.86, 0.3, z), 0.33, 0.33, "3a2a22", 10).rod((s * 0.68, 0.3, z), (s * 0.89, 0.3, z), 0.18, 0.18, tone(c, 0.8), 8)
            one.ball(s * 0.42, 0.98, 1.66, 0.14, "5a3a28", 7).box(s * 0.82, 0.36, 0, 0.26, 0.06, 1.5, tone(c, 0.8))
        one.rock(0.5, -0.6, 1.2, 1.2, sand, 0.4, k, rough=0.1, bands=2).rock(-0.7, -0.6, -1.4, 1.1, sand, 0.36, k + 3, rough=0.1, bands=2)
        m.add(one, ((k - (n - 1) / 2) * spread, -0.12, 1.2 * (k % 2)), 0.7 + 1.5 * k)
    return m


@builder("building")
def desert_station(name="SOLITAIRE", seed=1):
    """A lone fuel stop: a tin canopy over two round-topped pumps, a low shop, tyres and an old sign."""
    m = Mesh()
    m.box(0, -0.2, -4.5, 12, 3.6, 5.5, "ecdcc0").box(0, 3.35, -4.3, 12.8, 0.2, 6.6, "a8593a").box(0, 0, -1.72, 1.4, 2.4, 0.12, "3a6a7a")
    for x in (-4, 4):
        pane(m, x, 1.0, -1.75, 2.2, 1.4, "34506a", "f8f4e8")
    m.box(0, 3.5, -1.2, 8.5, 1.1, 0.16, "f4ecd8")
    write(m, name, 0, 3.7, -1.08, 0.72, "b8402c")
    for x in (-3.4, 3.4):
        m.cyl(x, -0.2, 3.4, 0.12, 0.12, 4.2, "8a5a3c", 6)
    m.bevel_box(0, 3.9, 1.5, 9, 0.3, 6.0, "c8a07a").box(0, -0.1, 2.2, 5.0, 0.3, 1.6, "c0b8a8")
    for x, c in ((-1.2, "d83a2c"), (1.2, "e8b030")):
        m.bevel_box(x, 0.2, 2.2, 0.7, 1.7, 0.5, c, 0.08).box(x, 1.2, 2.47, 0.5, 0.45, 0.06, "f8f4e8").ball(x, 2.2, 2.2, 0.32, "f8f4e8", 9)
        m.tube([(x + 0.36, 1.4, 2.2), (x + 0.75, 0.7, 2.3), (x + 0.4, 0.9, 2.45)], 0.04, "20201f", 5)
    for k in range(4):
        m.rings(5.2, 1.0, [(0.25 * k, 0.42), (0.25 * k + 0.12, 0.48), (0.25 * k + 0.25, 0.42)], "242426", 9)
    return m


@builder("plant")
def quiver_tree(h=6.0, n=1, spread=6.0, trunk="c8a468", leaf="8aa078", rocks=False, seed=1):
    """A kokerboom: a smooth golden trunk that forks and forks again into a round crown of stiff rosettes."""
    m, rng = Mesh(), rng_of(seed)

    def limb(p, way, length, r, depth):
        q = p + way * length
        m.tube([p, (p + q) / 2 + [rng.uniform(-0.05, 0.05) * length, 0, 0], q], [r, r * 0.86, r * 0.72], tone(trunk, 1.0 + 0.06 * depth), 6)
        if depth == 4:
            for j in range(6):
                a = j * 0.9
                m.rod(q, q + np.array([math.cos(a) * 0.6, 0.4, math.sin(a) * 0.6]) * tall * 0.13, tall * 0.02, 0.0, tone(leaf, rng.uniform(0.85, 1.2)), 3)
            return
        turn = rng.uniform(0, math.pi)
        for s in (-1, 1):
            out = np.array([math.cos(turn) * s, 0, math.sin(turn) * s])
            new = way * 0.8 + out * (0.55 + 0.1 * depth)
            limb(q, new / np.linalg.norm(new), length * 0.62, r * 0.68, depth + 1)
    for k in range(n):
        tall = h * (1.0 if n == 1 else rng.uniform(0.7, 1.05))
        x, z = (0, 0) if n == 1 else (-spread + 2 * spread * k / (n - 1), rng.uniform(-3, 3))
        limb(np.array([x, -0.2, z]), np.array([0, 1.0, 0]), tall * 0.4, tall * 0.075, 0)
        if rocks:
            for j in range(4):
                m.rock(x + rng.uniform(-3, 3), -0.4, z + rng.uniform(-2, 2), rng.uniform(0.5, 1.2), "5a4438", 0.6, seed + 9 * k + j, "7a5a48", bands=2, sides=7)
    return m


@builder("plant")
def thorn_tree(h=8.0, leaf="6a8a3c", trunk="4a3a2c", dead=False, n=1, spread=7.0, seed=1):
    """A camelthorn with a layered flat crown; `dead`: a black Deadvlei trunk with bare crooked arms."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = (0 if n == 1 else -spread + 2 * spread * k / (n - 1)), rng.uniform(-2, 2) * (n > 1), h * rng.uniform(0.85, 1.1)
        lean = rng.uniform(-0.1, 0.1) * tall
        fork = np.array([x + lean, tall * 0.4, z])
        m.tube([(x, -0.3, z), (x + lean * 0.3, tall * 0.16, z), fork], [tall * 0.075, tall * 0.05, tall * 0.045], trunk, 7)
        for j in range(5 if dead else 6):
            a, out = j * 2 * math.pi / 5 + rng.uniform(-0.3, 0.3), tall * rng.uniform(0.28, 0.44)
            tip = fork + [math.cos(a) * out, tall * rng.uniform(0.32, 0.52), math.sin(a) * out]
            knee = fork * 0.55 + tip * 0.45 + [rng.uniform(-0.05, 0.05) * tall, rng.uniform(-0.02, 0.08) * tall, 0]
            m.tube([fork, knee, tip], [tall * 0.035, tall * 0.024, tall * 0.008], trunk, 5)
            if dead:
                for s in (-1, 1):
                    end = knee + [math.cos(a + s) * out * 0.45, tall * rng.uniform(0.08, 0.24), math.sin(a + s) * out * 0.45]
                    m.tube([knee, (knee + end) / 2 + [0, tall * 0.02, 0], end], [tall * 0.017, tall * 0.012, 0.01], trunk, 4)
            else:
                m.rock(tip[0], tip[1] - tall * 0.03, tip[2], tall * rng.uniform(0.17, 0.25), tone(leaf, rng.uniform(0.85, 1.05)), 0.2, seed + 7 * j + k, tone(leaf, 1.18), 0.2, 3, 9)
        if not dead:
            m.rock(x + lean, tall * 0.84, z, tall * 0.27, leaf, 0.22, seed + 40, tone(leaf, 1.2), 0.16, 3, 10)
    return m


@builder("rock")
def star_dune(r=75.0, h=48.0, light="e8804a", shade="a8482c", seed=1):
    """A great red dune: one sharp winding ridge, sunlit on one side and in shadow on the other."""
    m = Mesh()
    n, bands = 26, 6
    ridge = [np.array([-r + 2 * r * k / n, h * max(math.sin(math.pi * k / n), 0) ** 0.85 * (0.86 + 0.14 * math.sin(k * 0.8)), r * 0.2 * math.sin(k * 0.55 + seed)]) for k in range(n + 1)]
    for side, colour in ((1, light), (-1, shade)):
        for k in range(n):
            for j in range(bands):
                f, g = j / bands, (j + 1) / bands
                foot = lambda p, t: np.array([p[0] * (1 + 0.06 * t), p[1] * (1 - t) ** (1.25 if side > 0 else 1.0) - 0.4 * t, p[2] + side * (p[1] * (1.65 if side > 0 else 1.2) + 2) * t])
                a, b, c, d = foot(ridge[k], f), foot(ridge[k + 1], f), foot(ridge[k + 1], g), foot(ridge[k], g)
                m.solid([[a, b, c], [a, c, d]], (0, -h, 0), tone(colour, 1.05 - 0.02 * j + 0.03 * math.sin(k * 1.7 + j)))
    return m


@builder("rock")
def slot_canyon(w=26.0, h=13.0, colours=("b89060", "a07848", "c8a478", "8a6640"), seed=1):
    """A narrow cleft between layered walls, dark at its bottom."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.4, -9, 5, h * 0.9, 1, "2a1c14")
    for s in (-1, 1):
        for k in range(8):
            y0, y1 = h * k / 8, h * (k + 1) / 8
            edge = 1.0 + 0.7 * math.sin(k * 1.4 + s) + 0.12 * k
            plan = [(s * edge, 2.2 + rng.uniform(-0.6, 0.6)), (s * (edge + w * 0.2), 3.2 + rng.uniform(-0.6, 0.9)), (s * w / 2, 1.6 + rng.uniform(-0.6, 0.6)), (s * w / 2, -9), (s * (edge + 0.4), -9)]
            m.prism(plan, y0 - 0.4 * (k == 0), y1, tone(colours[k % 4], rng.uniform(0.94, 1.06)), inset=0.985)
        for k in range(3):
            m.rock(s * rng.uniform(3, w * 0.4), -0.3, 4.2, rng.uniform(0.6, 1.3), colours[1], 0.6, k, bands=2, sides=7)
    return m


@builder("building")
def rock_villa(wall="f0c878", roof="a83c30", stone="6a6a6c", seed=1):
    """Goerke House: a turreted Art Nouveau villa of stone and plaster, growing out of a granite outcrop."""
    m = Mesh()
    m.rock(0, -3.2, -1, 13, stone, 0.3, seed, tone(stone, 1.15), 0.18, 4, 12)
    y = 3.4
    m.box(0, y - 2, -1, 14, 3.2, 9, "a09c94").box(0, y + 1.2, -1, 13.4, 4.6, 8.6, wall)
    tiles(m, 0, y + 5.8, -1, 14.4, 9.8, 4.0, roof, True)
    m.box(3.4, y + 1.2, 3.6, 4.6, 5.4, 1.4, tone(wall, 1.06)).plate([(1.0, y + 6.6), (5.8, y + 6.6), (4.8, y + 8.4), (3.4, y + 9.6), (2.0, y + 8.4)], 4.2, 0.4, "f8f0dc")
    for x in (-4.4, -1.6):
        pane(m, x, y + 2.6, 3.3, 1.1, 2.0, "34506a", "f8f0dc", arched=True)
    for x in (2.6, 4.2):
        pane(m, x, y + 2.4, 4.3, 1.0, 1.9, "34506a", "f8f0dc")
        pane(m, x, y - 0.8, 3.52, 0.8, 1.0, "34506a", "c8c4bc")
    pane(m, 3.4, y + 6.4, 4.42, 1.0, 1.3, "34506a", "f8f0dc", arched=True)
    m.box(-1.6, y - 2, 3.55, 1.6, 2.6, 0.2, "6a4028")
    m.add(tower(12, 1.9, wall, roof, "cone", 10), (-7.2, y - 2, 2.0))
    chimney(m, 4, y + 8, -2.4, "a09c94", 2.4)
    for k in range(7):
        m.box(-1.6, y - 2.4 - 0.42 * k, 4.2 + 0.6 * k, 2.6, 0.4, 0.8, "b4b0a8")
    return m


@builder("building")
def sunken_house(wall="e0c48c", roof="8a4a38", sand="e4c088", kind="house", seed=1):
    """Kolmanskop: an empty German house the desert is swallowing. kind: house, room (cut open, sand to the
    sills), manor (the big gabled manager's house)."""
    m = Mesh()
    hole = "2c2420"
    if kind == "room":
        paint = ("7ab8a8", "d8a0a0", "8ab0d0")
        for k in range(3):
            x, c = (k - 1) * 6.2, paint[k]
            m.box(x, -0.2, -5, 6.2, 5.0, 0.3, c).box(x, -0.2, -4.83, 6.2, 1.5, 0.06, tone(c, 0.72)).box(x, 2.2, -4.8, 6.2, 0.2, 0.08, "f0e8d8")
            m.box(x - 3.1, -0.2, -2.2, 0.3, 5.0 - 1.3 * (k % 2), 5.6, tone(c, 0.9))
            m.box(x + 0.6, 0, -4.8, 1.6, 3.4, 0.14, "f0e8d8").box(x + 0.6, 0, -4.74, 1.2, 3.2, 0.12, hole)
        m.box(9.3, -0.2, -2.2, 0.3, 4.4, 5.6, tone(paint[2], 0.9)).box(0, 4.8, -5, 18.8, 0.4, 0.5, "c8b490")
        for x, z, r in ((-6, -2.6, 3.6), (0.5, -3.4, 3.9), (6.6, -2.4, 3.7), (3, 0.4, 3.4), (-3, 0.6, 3.2)):
            m.rock(x, -1.6, z, r, sand, 0.42, seed + int(r * 10), tone(sand, 1.06), 0.06, 4, 11)
        return m
    big = kind == "manor"
    w, d, h = (17, 11, 8.4) if big else (12, 9, 7.0)
    m.box(0, -0.4, 0, w, h, d, wall).box(0, h * 0.48, 0, w + 0.2, 0.3, d + 0.2, tone(wall, 1.15))
    tiles(m, 0, h - 0.4, 0, w + 1.2, d + 1.2, 4.0, roof, not big)
    n = 5 if big else 4
    for f in range(2):
        for k in range(n):
            x = (k - (n - 1) / 2) * w / n
            m.box(x, h * (0.12 + 0.48 * f), d / 2 + 0.04, 1.5, 2.1, 0.12, tone(wall, 1.2)).box(x, h * (0.12 + 0.48 * f) + 0.1, d / 2 + 0.1, 1.15, 1.85, 0.1, hole)
            if (k + f) % 3 == 0:
                m.box(x, h * (0.12 + 0.48 * f) + 0.9, d / 2 + 0.16, 1.15, 0.12, 0.06, "f0e8d8", 0.0)
    if big:
        for s in (-1, 1):
            m.box(s * w * 0.32, h - 0.4, d / 2 - 0.4, 4.6, 1.6, 1.2, wall).plate([(s * w * 0.32 - 2.3, h + 1.2), (s * w * 0.32 + 2.3, h + 1.2), (s * w * 0.32 + 1.2, h + 2.8), (s * w * 0.32, h + 4.0), (s * w * 0.32 - 1.2, h + 2.8)], d / 2 - 0.1, 0.5, tone(wall, 1.1))
            m.box(s * w * 0.32, h + 0.4, d / 2 + 0.24, 1.0, 1.3, 0.1, hole)
        for x in np.linspace(-6, 6, 5):
            m.box(x, 0, d / 2 + 2.4, 0.24, 3.4, 0.24, "f0e8d8")
        m.box(0, 3.3, d / 2 + 1.3, 13.4, 0.24, 2.8, "f0e8d8")
    else:  # part of the roof has fallen in
        m.box(w * 0.18, h + 1.4, d * 0.3, 2.8, 0.2, 2.2, hole, 0.2)
    for x, z, r in ((-w * 0.42, d * 0.55, 4.2), (w * 0.1, d * 0.66, 3.2), (w * 0.5, d * 0.3, 3.8)):
        m.rock(x, -1.8, z, r, sand, 0.42, seed + int(r * 9), tone(sand, 1.06), 0.06, 4, 11)
    return m


@builder("vehicle")
def mine_cart(rust="9a5a34", n=3, step=3.4, seed=1):
    """Tipping tubs of a diamond field, rusted to their rails, one on its side in the sand."""
    m, rng = Mesh(), rng_of(seed)
    long = n * step + 2
    for z in (-0.4, 0.4):
        m.box(0, 0.06, z, long, 0.12, 0.09, "6a4430")
    for k in range(int(long / 1.1)):
        m.box(-long / 2 + 0.5 + 1.1 * k, 0, 0, 0.24, 0.08, 1.4, "6a5440")
    for k in range(n):
        one, c = Mesh(), tone(rust, rng.uniform(0.85, 1.15))
        one.box(0, 0.42, 0, 1.9, 0.14, 0.7, tone(c, 0.7))
        for x in (-0.6, 0.6):
            for z in (-0.4, 0.4):
                one.rod((x, 0.3, z - 0.05), (x, 0.3, z + 0.05), 0.22, 0.22, "4a3426", 9)
        lo = [(-0.8, 0.62, -0.25), (0.8, 0.62, -0.25), (0.8, 0.62, 0.25), (-0.8, 0.62, 0.25)]
        hi = [(-1.0, 1.45, -0.75), (1.0, 1.45, -0.75), (1.0, 1.45, 0.75), (-1.0, 1.45, 0.75)]
        one.solid([[lo[0], lo[1], lo[2]], [lo[0], lo[2], lo[3]]] + [t for i in range(4) for j in [(i + 1) % 4] for t in ([lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]])], (0, 1.0, 0), c)
        one.quad(*[(p[0] * 0.92, 1.36, p[2] * 0.9) for p in hi], "d8b078" if k % 2 else "3a2820")
        for a, b in zip(hi, hi[1:] + hi[:1]):
            one.rod(a, b, 0.05, 0.05, tone(c, 1.2), 4)
        m.add(one, ((k - (n - 1) / 2) * step, 0.06, 0))
    return m.add(barrels_of(rust, seed), (long / 2 + 1.6, 0, 0.4))


def barrels_of(rust, seed):
    from things import barrels
    return barrels(4, rust, tone(rust, 0.7), 1.2, "drum", seed)


@builder("rock")
def boulder_piles(n=3, spread=11.0, colour="8a5638", seed=1):
    """Giant's Playground: towers of rounded dolerite blocks balanced on each other."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, y = (k - (n - 1) / 2) * spread, rng.uniform(-2, 2), -0.5
        for j in range(int(rng.integers(3, 6))):
            w, h, d = rng.uniform(2.2, 3.6) * (1 - 0.1 * j), rng.uniform(1.3, 2.0), rng.uniform(2.0, 2.8) * (1 - 0.1 * j)
            m.bevel_box(x + rng.uniform(-0.4, 0.4), y, z + rng.uniform(-0.3, 0.3), w, h, d, tone(colour, rng.uniform(0.84, 1.16)), min(w, h, d) * 0.26, rng.uniform(-0.4, 0.4))
            y += h - 0.04
        for j in range(3):
            w = rng.uniform(1.0, 2.0)
            m.bevel_box(x + rng.uniform(-4.5, 4.5), -0.3, z + rng.uniform(1, 3), w, w * 0.8, w, tone(colour, rng.uniform(0.84, 1.1)), w * 0.24, rng.uniform(-0.6, 0.6))
    return m


@builder("rock")
def canyon_vista(w=220.0, d=120.0, h=46.0, colours=("a8805a", "8a6446", "b89470", "76543c"), water="5a8a84", seed=1):
    """A vast canyon seen from its rim: stepped buttes falling to a looping river."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -h - 1, -d / 2, w, 1, d, colours[1])
    m.tube([(-w / 2, -h + 0.4, -d * 0.3), (-w * 0.3, -h + 0.4, -d * 0.55), (-w * 0.1, -h + 0.4, -d * 0.25), (w * 0.08, -h + 0.4, -d * 0.6), (w * 0.28, -h + 0.4, -d * 0.3), (w / 2, -h + 0.4, -d * 0.5)], 4.0, water, 6)

    def butte(x, z, r, tall):
        n = 9
        plan = np.array([(math.cos(a) * rng.uniform(0.7, 1.2), math.sin(a) * rng.uniform(0.6, 1.0)) for a in np.arange(n) * 2 * math.pi / n]) * r
        y = -h - 0.5
        for j in range(5):
            up = tall / 5
            m.prism(plan * (1 - 0.13 * j) + [x, z], y, y + up, tone(colours[j % 4], rng.uniform(0.93, 1.07)), tone(colours[(j + 2) % 4], 1.1), 0.93)
            y += up
    for x, z, r, f in ((-0.36, -0.2, 0.09, 0.62), (-0.2, -0.72, 0.13, 0.95), (0.02, -0.42, 0.08, 0.5), (0.2, -0.75, 0.14, 1.0), (0.38, -0.7, 0.12, 0.9), (0.42, -0.18, 0.08, 0.6), (-0.42, -0.85, 0.12, 1.0), (0.0, -0.95, 0.13, 1.0), (0.17, -0.12, 0.06, 0.42), (-0.12, -0.1, 0.07, 0.5)):
        butte(x * w, z * d, r * w, h * f)
    return m


@builder("building")
def spa_lodge(wall="c8a884", roof="8a6a50", seed=1):
    """Ai-Ais: long low lodges round a steaming pool, palms, bare dark hills behind."""
    from plants import palm
    m = Mesh()
    for x, z, w in ((-11, -4, 14), (11, -4, 14), (0, -8, 10)):
        m.box(x, -0.3, z, w, 3.8, 6, wall).box(x, 3.4, z + 0.4, w + 1, 0.4, 7.4, roof)
        for k in range(int(w / 3)):
            u = x - w / 2 + 1.7 + 3 * k
            m.box(u, 0, z + 3.05, 1.9, 2.4, 0.12, "3a5a6a").box(u + 1.45, 0, z + 3.9, 0.3, 3.4, 0.3, "f0e4d0")
    rim = [(6.5 * math.cos(a), 5 + 3.4 * math.sin(a)) for a in np.arange(14) * 2 * math.pi / 14]
    m.prism(rim, -0.3, 0.3, "e8dcc4").prism([(p[0] * 0.9, 5 + (p[1] - 5) * 0.88) for p in rim], 0.28, 0.34, "4ab8c0")
    for x, h in ((-8.5, 9), (8, 10), (-3, 11)):
        m.add(palm(h, seed=int(h)), (x, 0, 3.2 if x != -3 else 0.4))
    for k, x in enumerate((-9, 9)):
        m.cyl(x, 0, 7, 0.05, 0.05, 2.3, "f0e4d0", 5).rings(x, 7, [(2.1, 1.6), (2.7, 0)], ("f0e4d0", "d87a4a")[k], 8)
    return m
