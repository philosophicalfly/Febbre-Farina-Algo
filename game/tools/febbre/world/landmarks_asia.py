"""Makers for the places of Japan, Vietnam, China, Jordan, Türkiye and Kyrgyzstan."""
import math

import numpy as np

from animals import person, quadruped, rider
from buildings import battlements, eaves, house, pane, tiles
from kit import Mesh, blend, builder, rng_of, tone
from landmarks_europe_africa import cut_cliff, disc
from monuments import figure, write
from things import wheel

TURN = 2 * math.pi


def ring(n, rx, rz=None, x=0.0, z=0.0, turn=0.0):
    """`n` points of an oval, as an outline for `prism`."""
    return [(x + rx * math.cos(turn + k * TURN / n), z + (rz or rx) * math.sin(turn + k * TURN / n)) for k in range(n)]


# ---------------------------------------------------------------- Japan

@builder("furniture")
def vending(n=3, colours=("d8282c", "2a6ac0", "f4f4f0"), seed=1):
    """Drinks machines side by side: rows of bright cans behind a lit window, buttons, a slot, a bin."""
    m, rng = Mesh(), rng_of(seed)
    cans = ("e84040", "40a050", "f0b020", "3a80d0", "f4f4f0", "8a4a2a", "e87ab0")
    for k in range(n):
        x, c = (k - (n - 1) / 2) * 1.12, colours[k % len(colours)]
        m.bevel_box(x, 0, 0, 1.05, 1.9, 0.75, c, 0.05).box(x, 0.88, 0.38, 0.9, 0.86, 0.04, "fff8d0")
        for row in range(3):
            m.box(x, 0.88 + row * 0.28, 0.41, 0.86, 0.03, 0.05, "c8c8c4")
            for j in range(6):
                m.cyl(x - 0.35 + 0.14 * j, 0.92 + row * 0.28, 0.42, 0.045, 0.045, 0.17, cans[int(rng.integers(7))], 6)
        m.box(x - 0.1, 0.24, 0.38, 0.62, 0.24, 0.05, "24262a").box(x + 0.34, 0.5, 0.39, 0.16, 0.26, 0.04, "24262a").box(x, 1.76, 0.39, 0.7, 0.08, 0.03, "f8f4e8")
    m.bevel_box(n * 0.56 + 0.45, 0, 0.05, 0.5, 0.95, 0.5, "3a70b8", 0.05)
    for s in (-1, 1):
        disc(m, n * 0.56 + 0.45 + s * 0.12, 0.76, 0.31, 0.08, "14181c", 0.03, 8)
    return m


@builder("building")
def shop_row(n=4, walls=("e8dcc4", "8a5a3a", "f0e8d8", "6a4a34"), roof="3a3e46", banners=("c83028", "2a4a8a", "3a7a4a"), lanterns=True, style="japan", seed=1):
    """A street of two-floor shops, open below behind goods and cloth. style: japan (tiled eaves, noren
    curtains) or china (curved roofs, hanging signs, red lanterns)."""
    m = Mesh()
    w = 6.4
    for k in range(n):
        x, wall, cloth = (k - (n - 1) / 2) * w, walls[k % len(walls)], banners[k % len(banners)]
        h = 6.0 + 0.5 * (k % 2)
        m.box(x, -0.2, -3, w - 0.1, h, 6, wall).box(x, 0.2, 0.02, w - 1.0, 2.6, 0.1, "2c2420")
        for s in (-1, 1):
            m.box(x + s * (w / 2 - 0.25), 0, 0.15, 0.34, h, 0.34, tone(wall, 0.6))
        for j in range(4):  # goods on trestles, under cloth
            m.box(x - 1.9 + 1.26 * j, 0, 0.75, 1.1, 0.75, 0.8, "8a6440")
            for i in range(3):
                m.ball(x - 2.25 + 1.26 * j + 0.34 * i, 0.86, 0.8, 0.17, ("e8803a", "d83a3a", "6aa040", "f0c84a", "f4ead8")[(i + j + k) % 5], 6)
            m.box(x - 1.9 + 1.26 * j, 2.15, 0.35, 1.16, 0.75, 0.05, cloth).ball(x - 1.9 + 1.26 * j, 2.5, 0.38, 0.17, "f8f4e8", 7, 1.0)
        if style == "china":
            eaves(m, x, 3.0, 0.4, w + 0.3, 2.4, roof)
            eaves(m, x, h, -3, w + 1.0, 7.4, roof)
            m.box(x - 2.4, 3.2, 1.0, 0.6, 1.9, 0.12, cloth).box(x - 2.4, 3.5, 1.08, 0.24, 1.2, 0.04, "f8d860")
        else:
            m.quad((x - w / 2, 3.35, 0.1), (x + w / 2, 3.35, 0.1), (x + w / 2, 2.95, 1.6), (x - w / 2, 2.95, 1.6), roof).box(x, 2.82, 1.55, w, 0.16, 0.14, tone(roof, 1.3))
            tiles(m, x, h - 0.2, -3, w + 0.5, 7.4, 1.7, roof)
            m.box(x + 2.2, 3.4, 0.7, 0.14, 1.9, 0.7, cloth)
        for j in (-1.5, 0, 1.5):
            m.box(x + j, 3.9, 0.05, 1.2, 1.3, 0.08, "f4e8c8")
            for i in range(4):
                m.box(x + j - 0.45 + 0.3 * i, 3.9, 0.1, 0.06, 1.3, 0.05, tone(wall, 0.5))
        if lanterns:
            for s in (-1, 1):
                m.rings(x + s * 1.6, 1.7, [(1.95, 0.14), (2.05, 0.28), (2.4, 0.32), (2.72, 0.26), (2.82, 0.14)], ["2a2420", "f04030", "f04030", "2a2420"], 8)
    return m


@builder("furniture")
def utility_pole(h=9.0, n=3, step=14.0, seed=1):
    """Concrete poles crowded with cross-arms, transformers and a web of sagging wires."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * step
        m.cyl(x, -0.3, 0, 0.2, 0.13, h, "a8a49c", 8)
        for y, w in ((h * 0.95, 2.2), (h * 0.83, 1.8)):
            m.box(x, y, 0, 0.12, 0.12, w, "8a8c8e")  # across the wires, so it faces along the road
            for j in range(4):
                m.cyl(x, y + 0.12, -w * 0.43 + w * 0.286 * j, 0.05, 0.05, 0.22, "e8e4d8", 5)
        for s in (-1, 1):
            m.cyl(x + 0.05, h * 0.62, s * 0.42, 0.27, 0.27, 0.95, "7a8288", 8).box(x + 0.05, h * 0.62 + 0.95, s * 0.42, 0.4, 0.06, 0.4, "5a6268")
        m.box(x + 0.16, h * 0.4, 0, 0.1, 1.1, 0.3, "f0c828").box(x + 0.18, 1.2, 0, 0.08, 0.9, 0.34, "2a5a9a")
        for j in range(int(h * 0.5)):
            m.rod((x - 0.28, 2.6 + j * 0.8, 0), (x + 0.28, 2.6 + j * 0.8, 0), 0.02, 0.02, "6a6e72", 3)
        if k < n - 1:
            for y, z in ((h * 0.99, -0.9), (h * 0.99, 0.9), (h * 0.86, -0.75), (h * 0.86, 0.75), (h * 0.66, 0.12)):
                m.tube([(x + step * t, y - 0.9 * 4 * t * (1 - t) * (1 if y > h * 0.8 else 1.4), z) for t in np.linspace(0, 1, 6)], 0.025, "202226", 3)
    return m


@builder("vehicle")
def swan_boat(n=3, spread=6.0, colours=("f8f8f4", "f8d8e0", "f8f8f4"), seed=1):
    """Pedal boats shaped like swans: a white body with wings, a tall curved neck, two seats under a canopy."""
    m = Mesh()
    for k in range(n):
        one, c = Mesh(), colours[k % len(colours)]
        one.tube([(0, 0.35, -1.7), (0, 0.32, -1.0), (0, 0.28, 0.2), (0, 0.36, 1.1), (0, 0.55, 1.6)], [0.2, 0.72, 0.85, 0.66, 0.3], c, 10)
        one.tube([(0, 0.6, 1.35), (0, 1.3, 1.85), (0, 2.05, 1.75), (0, 2.55, 1.55), (0, 2.75, 1.85), (0, 2.6, 2.1)], [0.32, 0.2, 0.17, 0.17, 0.2, 0.13], c, 8)
        one.rod((0, 2.6, 2.05), (0, 2.42, 2.45), 0.1, 0.03, "f08020", 6).ball(0, 2.74, 2.08, 0.08, "1c1c1e", 5)
        for s in (-1, 1):
            one.ball(s * 0.11, 2.8, 1.95, 0.04, "1c1c1e", 4)
            for j in range(3):
                one.tube([(s * 0.78, 0.62 + 0.12 * j, 0.7 - 0.2 * j), (s * 0.95, 0.85 + 0.16 * j, -0.4 - 0.2 * j), (s * 0.82, 1.0 + 0.2 * j, -1.5 - 0.1 * j)], [0.1, 0.2, 0.04], tone(c, 1.0 - 0.04 * j), 6)
            person(one, s * 0.32, 0.62, -0.1, ("d83a3a", "3a7ac0")[s > 0], pose="sit", s=0.85)
        one.box(0, 0.55, -0.3, 1.3, 0.14, 1.0, "3a7ac0").tube([(0, 0.6, -1.5), (0, 1.0, -1.9)], [0.2, 0.04], c, 6)
        m.add(one, ((k - (n - 1) / 2) * spread, 0, 1.2 * (k % 2)), 0.6 - 0.5 * k)
    return m


@builder("vehicle")
def bullet_train(cars=4, body="f6f8fa", stripe="1f4fa8", viaduct=True, seed=1):
    """A bullet train on its viaduct: a long duck-bill nose, a run of small windows, a blue line."""
    m = Mesh()
    base = 6.5 if viaduct else 0.4
    long, w = 17.0, 3.2
    total = cars * long + 9
    if viaduct:
        m.box(0, 5.5, 0, total + 6, 1.0, 5.0, "b4b2aa").box(0, 6.4, 2.35, total + 6, 0.7, 0.2, "c8c6be").box(0, 6.4, -2.35, total + 6, 0.7, 0.2, "c8c6be")
        for k in range(int(total / 12) + 1):
            m.prism([(-total / 2 + 12 * k - 0.9, -1.1), (-total / 2 + 12 * k + 0.9, -1.1), (-total / 2 + 12 * k + 0.9, 1.1), (-total / 2 + 12 * k - 0.9, 1.1)], -0.4, 5.6, "a4a29a", inset=1.25)
    for k in range(cars):
        x = -total / 2 + 9 + long * (k + 0.5)
        m.prism([(x - long / 2 + 0.15, -w / 2), (x + long / 2 - 0.15, -w / 2), (x + long / 2 - 0.15, w / 2), (x - long / 2 + 0.15, w / 2)], base + 0.4, base + 2.9, body)
        m.prism([(x - long / 2 + 0.15, -w / 2), (x + long / 2 - 0.15, -w / 2), (x + long / 2 - 0.15, w / 2), (x - long / 2 + 0.15, w / 2)], base + 2.9, base + 3.6, body, inset=0.8)
        for s in (-1, 1):
            m.box(x, base + 1.35, s * (w / 2 + 0.01), long - 0.4, 0.34, 0.06, stripe)
            for j in range(9):
                m.box(x - long / 2 + 1.9 + 1.65 * j, base + 1.9, s * (w / 2 + 0.01), 0.95, 0.62, 0.06, "2a3848")
        m.box(x, base, 0, long - 2, 0.45, 2.4, "4a4e54")
    x0 = -total / 2 + 9
    sections = [(0.0, 1.0, 0.4, 3.6), (-2.2, 0.98, 0.4, 3.45), (-4.2, 0.92, 0.42, 2.7), (-6.4, 0.8, 0.45, 1.85), (-8.3, 0.52, 0.5, 1.3), (-9.0, 0.16, 0.6, 0.9)]
    loops = [[(x0 + dx, base + low, -w / 2 * k), (x0 + dx, base + low + (high - low) * 0.7, -w / 2 * k), (x0 + dx, base + high, -w / 2 * k * 0.55), (x0 + dx, base + high, w / 2 * k * 0.55), (x0 + dx, base + low + (high - low) * 0.7, w / 2 * k), (x0 + dx, base + low, w / 2 * k)] for dx, k, low, high in sections]
    for i, (a, b) in enumerate(zip(loops, loops[1:])):
        mid = np.mean(a + b, 0)
        for j in range(6):
            n = (j + 1) % 6
            m.solid([[a[j], a[n], b[n]], [a[j], b[n], b[j]]], mid, "2a3848" if i == 1 and j in (1, 2, 3) else body)
        for s in (0, 5):
            p, q = np.array(a[s]), np.array(b[s])
            m.rod(p + [0, 0.95, 0], q + [0, 0.6 if i > 2 else 0.95, 0], 0.13, 0.13, stripe, 4)
    return m


@builder("building")
def town_house(n=3, wood="5a3a28", roof="3a3e46", noren=("2a4a8a", "a83028", "3a6a4a"), seed=1):
    """Old Kyoto town houses: dark timber lattices, a slatted upper window, deep tiled eaves, cloth at the door."""
    m = Mesh()
    w = 7.0
    for k in range(n):
        x = (k - (n - 1) / 2) * w
        m.box(x, -0.2, -4, w - 0.06, 5.6, 8, "e4d4b4").box(x, 0, 0.02, w - 0.1, 2.75, 0.1, tone(wood, 0.55))
        for j in range(17):
            u = x - w / 2 + 0.35 + 0.394 * j
            if abs(u - x - 1.6) > 0.8:
                m.box(u, 0.5, 0.12, 0.1, 2.2, 0.12, wood)
        m.box(x, 0, 0.12, w - 0.1, 0.5, 0.16, tone(wood, 0.8)).box(x, 2.7, 0.14, w, 0.22, 0.2, wood)
        for j in range(4):
            m.box(x + 1.12 + 0.33 * j, 1.75, 0.2, 0.31, 0.9, 0.05, noren[k % 3])
        m.quad((x - w / 2, 3.7, 0.1), (x + w / 2, 3.7, 0.1), (x + w / 2, 3.05, 1.7), (x - w / 2, 3.05, 1.7), roof).quad((x - w / 2, 3.0, 1.7), (x + w / 2, 3.0, 1.7), (x + w / 2, 3.6, 0.1), (x - w / 2, 3.6, 0.1), tone(wood, 0.7)).box(x, 2.95, 1.66, w, 0.16, 0.12, tone(roof, 1.35))
        m.box(x, 4.1, 0.05, w - 1.4, 0.95, 0.1, tone(wood, 0.5))
        for j in range(15):
            m.box(x - w / 2 + 0.9 + 0.37 * j, 4.1, 0.12, 0.13, 0.95, 0.08, "c8b48c")
        for u in (-w / 2, w / 2):
            m.box(x + u, 0, 0.12, 0.2, 5.4, 0.24, wood)
        tiles(m, x, 5.2, -4, w + 0.1, 9.6, 1.9, roof)
        m.rings(x - 0.1, 1.0, [(1.75, 0.12), (1.85, 0.24), (2.2, 0.26), (2.45, 0.12)], ["2a2420", "f8e4b0", "2a2420"], 8)
    return m


@builder("vehicle")
def rickshaw(seat="a82828", seed=1):
    """A two-wheeled rickshaw: black hood, red seat with passengers, a runner between the shafts."""
    m = Mesh()
    for s in (-1, 1):
        x = s * 0.72
        m.tube([(x, 0.62 + 0.6 * math.sin(a), 0.6 * math.cos(a)) for a in np.linspace(0, TURN, 15)], 0.035, "1c1c1e", 4)
        for k in range(6):
            a = k * math.pi / 3
            m.rod((x, 0.62, 0), (x, 0.62 + 0.58 * math.sin(a), 0.58 * math.cos(a)), 0.014, 0.014, "c8a868", 3)
        m.tube([(s * 0.5, 0.75, -0.3), (s * 0.5, 0.8, 0.8), (s * 0.36, 0.95, 2.3)], 0.04, "2a1c18", 5)
    m.rod((-0.72, 0.62, 0), (0.72, 0.62, 0), 0.04, 0.04, "2a2a2c", 5).bevel_box(0, 0.75, -0.1, 1.15, 0.3, 0.9, "1e1a1c").box(0, 1.05, -0.05, 1.0, 0.14, 0.7, seat).box(0, 1.1, -0.45, 1.05, 0.75, 0.14, seat)
    for k in range(5):  # the hood
        a, b = 0.15 + 0.36 * k, 0.15 + 0.36 * (k + 1)
        p = [(1.75 + 0.75 * math.sin(t), -0.55 + 0.05 - 0.75 * math.cos(t) + 0.55) for t in (a, b)]
        m.solid([[(-0.62, p[0][0], p[0][1]), (0.62, p[0][0], p[0][1]), (0.62, p[1][0], p[1][1])], [(-0.62, p[0][0], p[0][1]), (0.62, p[1][0], p[1][1]), (-0.62, p[1][0], p[1][1])]], (0, 1.4, 0), "1e1a1c")
    person(m, -0.25, 1.15, 0.0, "e88aa8", s=0.85, pose="sit", robe="e88aa8")
    person(m, 0.25, 1.15, 0.0, "3a5a9a", s=0.85, pose="sit")
    m.rod((-0.4, 0.95, 2.3), (0.4, 0.95, 2.3), 0.035, 0.035, "2a1c18", 5)
    return person(m, 0, 0, 2.1, "20242c", "20242c", 1.0, "e8d8a8", brim=0.4)


@builder("structure")
def torii_rows(n=12, step=1.6, w=4.0, h=4.2, colour="e8482a", foot="24201e", seed=1):
    """A tunnel of vermilion gates one behind another, black at their feet, winding away from the road."""
    m = Mesh()
    for k in range(n):
        z, x = -k * step, 1.6 * math.sin(k * 0.24)
        c = tone(colour, 0.92 + 0.08 * (k % 3))
        for s in (-1, 1):
            m.cyl(x + s * w / 2, -0.2, z, 0.3, 0.28, 0.75, foot, 8).cyl(x + s * w / 2, 0.5, z, 0.24, 0.2, h - 0.6, c, 8)
        m.box(x, h - 0.95, z, w + 0.5, 0.26, 0.2, c)
        for s in (-1, 1):
            m.plate([(x, h - 0.12), (x + s * (w / 2 + 0.75), h + 0.06), (x + s * (w / 2 + 0.85), h + 0.44), (x, h + 0.24)], z + 0.17, 0.34, c)
            m.plate([(x, h + 0.24), (x + s * (w / 2 + 0.85), h + 0.44), (x + s * (w / 2 + 0.95), h + 0.6), (x, h + 0.38)], z + 0.23, 0.46, foot)
    for k in range(n // 2):
        m.box(1.6 * math.sin(k * 0.48), -0.1, -k * step * 2, w * 0.7, 0.16 + 0.05 * k, step * 1.7, "a8a298")
    return m


@builder("monument")
def fox_statue(n=2, spread=3.4, stone="b8b4a8", bib="d82a2a", seed=1):
    """Shrine foxes sitting upright on plinths, tails raised, red bibs, a jewel or a scroll in the mouth."""
    m = Mesh()
    for k in range(n):
        x, one = (0 if n == 1 else -spread + 2 * spread * k / (n - 1)), Mesh()
        for j, (w, h) in enumerate(((1.6, 0.35), (1.2, 0.9), (1.45, 0.25))):
            one.bevel_box(0, (0, 0.35, 1.25)[j], 0, w, h, w, tone(stone, 0.86 + 0.08 * j))
        y = 1.5
        one.tube([(0, y + 0.25, -0.3), (0, y + 0.6, -0.12), (0, y + 1.1, 0.12), (0, y + 1.35, 0.16)], [0.33, 0.32, 0.22, 0.17], stone, 8)
        for s in (-1, 1):
            one.tube([(s * 0.14, y + 1.0, 0.24), (s * 0.15, y + 0.4, 0.36), (s * 0.15, y + 0.03, 0.42)], [0.1, 0.075, 0.09], stone, 6).ball(s * 0.27, y + 0.2, -0.12, 0.23, stone, 7)
            one.prism([(s * 0.13 - 0.07, 0.1), (s * 0.13 + 0.07, 0.1), (s * 0.13, 0.22)], y + 1.66, y + 2.0, stone, inset=0.1)
        one.ball(0, y + 1.55, 0.2, 0.22, stone, 8).rod((0, y + 1.52, 0.32), (0, y + 1.42, 0.68), 0.12, 0.04, tone(stone, 1.06), 6).ball(0, y + 1.36, 0.68, 0.07, "f0c030", 6)
        one.tube([(0, y + 0.15, -0.5), (0, y + 0.7, -0.75), (0, y + 1.4, -0.7), (0, y + 1.95, -0.42)], [0.1, 0.2, 0.23, 0.05], stone, 7)
        one.tris([[(-0.24, y + 1.28, 0.3), (0.24, y + 1.28, 0.3), (0, y + 0.72, 0.48)], [(0.24, y + 1.28, 0.3), (-0.24, y + 1.28, 0.3), (0, y + 0.72, 0.44)]], bib).tube([(-0.24, y + 1.3, 0.12), (0, y + 1.27, 0.38), (0.24, y + 1.3, 0.12)], 0.05, bib, 5)
        m.add(one, (x, 0, 0), 0.35 * (1 if x < 0 else -1))
    return m


@builder("furniture")
def snow_poles(n=5, step=7.0, h=4.6, seed=1):
    """Tall striped poles that show the snowplough where the road is, an arrow at the top."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * step
        for j in range(6):
            m.cyl(x, j * h / 6 - 0.1 * (j == 0), 0, 0.09, 0.09, h / 6, "e83028" if j % 2 else "f8f8f4", 7)
        m.plate([(x - 0.42, h), (x + 0.42, h), (x, h - 0.75)], 0.12, 0.08, "e83028").plate([(x - 0.24, h - 0.09), (x + 0.24, h - 0.09), (x, h - 0.5)], 0.17, 0.06, "f8f8f4")
        m.rock(x, -0.35, 0, 0.9, "f0f6fa", 0.5, seed + k, bands=2, sides=8)
    return m


@builder("animal")
def macaques(n=4, spread=3.0, fur="8a7a68", face="d8685a", pool=True, seed=1):
    """Snow monkeys: red faces, thick fur, sitting up to the chest in a steaming pool or on its rim."""
    m, rng = Mesh(), rng_of(seed)
    if pool:
        for k in range(13):
            a = k * TURN / 13
            m.rock((spread + 0.6) * math.cos(a), -0.3, 2.4 * math.sin(a), rng.uniform(0.55, 0.85), "6a6660", 0.65, seed + k, "e8f0f4", bands=2, sides=7)
        m.prism(ring(13, spread + 0.4, 2.2), 0.05, 0.2, "6ab0b8")
    for k in range(n):
        x, z = -spread * 0.75 + 1.5 * spread * k / max(n - 1, 1), (0.5, -0.6)[k % 2]
        one, s = Mesh(), 1.0 if k % 3 else 0.72
        low = -0.45 if pool and k % 3 != 2 else 0.45 * pool
        one.tube([(0, low + 0.05, -0.1), (0, low + 0.4, -0.05), (0, low + 0.85, 0.02), (0, low + 1.05, 0.06)], [0.36, 0.42, 0.33, 0.2], fur, 9)
        one.ball(0, low + 1.25, 0.08, 0.28, tone(fur, 1.1), 9, 0.95).ball(0, low + 1.22, 0.27, 0.17, face, 8, 1.05).ball(0, low + 1.15, 0.4, 0.09, tone(face, 1.12), 6, 0.7)
        for e in (-1, 1):
            one.ball(e * 0.07, low + 1.28, 0.42, 0.028, "161412", 4).ball(e * 0.28, low + 1.25, 0.05, 0.07, face, 5)
            one.tube([(e * 0.32, low + 0.85, 0.05), (e * 0.44, low + 0.5, 0.25), (e * 0.22, low + 0.38, 0.5)], [0.13, 0.11, 0.08], tone(fur, 0.92), 6)
            one.tube([(e * 0.24, low + 0.2, 0.1), (e * 0.36, low + 0.5, 0.42), (e * 0.24, low + 0.05, 0.55)], [0.16, 0.13, 0.08], tone(fur, 0.88), 6)
        one.ball(0, low + 1.46, 0.02, 0.17, "f4f8fa", 6, 0.35)
        m.add(one, (x, 0, z), rng.uniform(-0.5, 0.5), s)
    return m


@builder("furniture")
def snowman(n=1, spread=3.0, hat="2a4a8a", scarf="d82a2a", seed=1):
    """Two big snowballs, a bucket for a hat, coal eyes, a scarf and twig arms."""
    m = Mesh()
    for k in range(n):
        x, one = (0 if n == 1 else -spread + 2 * spread * k / (n - 1)), Mesh()
        one.rock(0, -0.15, 0, 0.85, "f4f8fb", 0.85, seed + k, rough=0.04, bands=5, sides=11).ball(0, 1.75, 0, 0.55, "f8fbfd", 11)
        one.cyl(0, 2.12, -0.03, 0.44, 0.34, 0.45, hat, 10).cyl(0, 2.1, -0.03, 0.47, 0.47, 0.07, tone(hat, 0.7), 10)
        one.rod((0, 1.75, 0.5), (0, 1.7, 1.0), 0.08, 0.01, "f08020", 6)
        for s in (-1, 1):
            one.ball(s * 0.19, 1.93, 0.47, 0.06, "1a1a1c", 5).tube([(s * 0.7, 1.05, 0.05), (s * 1.15, 1.45, 0.1), (s * 1.4, 1.75, 0.1)], [0.04, 0.03, 0.015], "5a4030", 4).rod((s * 1.15, 1.45, 0.1), (s * 1.42, 1.42, 0.15), 0.02, 0.01, "5a4030", 4)
        for j in range(3):
            one.ball(-0.16 + 0.16 * j, 1.55 - 0.03 * (j == 1), 0.52, 0.03, "1a1a1c", 4).ball(0, 0.65 + 0.26 * j, 0.78 - 0.07 * abs(j - 0.5), 0.05, "1a1a1c", 5)
        one.tube([(0.45 * math.cos(a), 1.34, 0.45 * math.sin(a)) for a in np.linspace(0, TURN, 11)], 0.1, scarf, 5).box(0.3, 0.75, 0.62, 0.2, 0.65, 0.08, scarf)
        m.add(one, (x, 0, 0), 0.2 * (k % 2), 1 - 0.2 * (k % 2))
    return m


@builder("building")
def steep_thatch(n=1, spread=14.0, w=9.0, d=13.0, h=11.5, wood="6a4a34", thatch="7a6248", snow="f0f6fa", lit=True, seed=1):
    """A gassho farmhouse: a thatched roof like praying hands nearly to the ground, three attic floors of
    windows in the gable, snow on top."""
    m = Mesh()
    for k in range(n):
        one = Mesh()
        eave, side = 2.6, w / 2 + 1.0
        glow = "ffd070" if lit else "f4ecd8"
        one.box(0, -0.3, 0, w, eave + 0.7, d - 1.6, wood)
        for z in (d / 2 - 1.1, -d / 2 + 1.1):
            one.plate([(-w / 2, eave), (w / 2, eave), (0, h - 0.5)], z + 0.1 * (z > 0), 0.24, tone(wood, 1.15))
        for f, count in ((0.0, 3), (0.36, 2), (0.64, 1)):
            y = eave + (h - eave) * f + 0.35
            one.box(0, y - 0.35, d / 2 - 0.92, w * (1 - f) * 0.93, 0.16, 0.2, tone(wood, 0.65))
            for j in range(count):
                x = (j - (count - 1) / 2) * w * 0.27
                one.box(x, y, d / 2 - 0.9, 1.5, 1.35, 0.08, glow)
                for i in (-0.5, 0, 0.5):
                    one.box(x + i, y, d / 2 - 0.85, 0.07, 1.35, 0.06, tone(wood, 0.55))
                one.box(x, y + 0.65, d / 2 - 0.85, 1.5, 0.07, 0.06, tone(wood, 0.55))
        for j in range(4):
            one.box(-w * 0.36 + w * 0.24 * j, 0.3, d / 2 - 0.77, 1.5, 1.9, 0.08, glow if j % 2 else tone(wood, 0.7)).box(-w * 0.36 + w * 0.24 * j, 0.3, d / 2 - 0.72, 0.07, 1.9, 0.06, tone(wood, 0.55))
        zz = d / 2 + 0.2
        for s in (-1, 1):
            def slab(a, b, thick, colour, reach):
                """A slope from eave `a` to ridge `b`, `thick` deep."""
                p = [(s * a[0], a[1]), (s * b[0], b[1]), (s * b[0], b[1] + thick), (s * (a[0] + thick * 0.75), a[1] + thick * 0.35)]
                centre = (np.mean([q[0] for q in p]), np.mean([q[1] for q in p]), 0)
                tris = [t for i in range(4) for q in [(i + 1) % 4] for t in ([(*p[i], -reach), (*p[q], -reach), (*p[q], reach)], [(*p[i], -reach), (*p[q], reach), (*p[i], reach)])]
                tris += [t for e in (-reach, reach) for t in ([(*p[0], e), (*p[1], e), (*p[2], e)], [(*p[0], e), (*p[2], e), (*p[3], e)])]
                one.solid(tris, centre, colour)
            slab((side, eave - 0.9), (0, h), 0.8, thatch, zz)
            if snow:
                slab((side * 0.86, eave + 1.0), (0, h + 0.75), 0.5, snow, zz - 0.35)
        one.box(0, h + 0.65, 0, 0.9, 0.5, zz * 2 + 0.3, snow or tone(thatch, 0.7))
        m.add(one, ((k - (n - 1) / 2) * spread, 0, -4.0 * (k % 2)), 0.12 * (-1) ** k, 1 - 0.12 * (k % 2))
    return m


@builder("building")
def bell_gate(wood="5a4030", thatch="6a5640", snow="f0f6fa", seed=1):
    """A temple's bell gate, all thatch: an open base, a balcony with the bronze bell, a high steep roof."""
    m = Mesh()
    for x in (-2.4, 2.4):
        for z in (-1.9, 1.9):
            m.cyl(x, -0.2, z, 0.28, 0.26, 7.6, wood, 8)
        m.box(x, 1.2, 0, 0.3, 2.0, 3.8, tone(wood, 1.2))
    m.box(0, 3.4, 0, 5.6, 0.4, 4.6, wood)

    def cap(y, w, d, h, over):
        plan = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        m.prism(plan, y - 0.4, y, thatch, inset=1.03).prism([(p[0] * 1.03, p[1] * 1.03) for p in plan], y, y + h, thatch, inset=over)
        if snow:
            m.prism([(p[0] * 0.96, p[1] * 0.96) for p in plan], y + h * 0.18, y + h + 0.3, snow, inset=over + 0.02)
    cap(4.0, 8.0, 6.8, 1.4, 0.62)
    m.box(0, 5.4, 0, 5.4, 0.24, 4.6, wood)
    for x in np.linspace(-2.6, 2.6, 6):
        m.box(x, 5.6, 2.25, 0.12, 0.8, 0.12, wood).box(x, 5.6, -2.25, 0.12, 0.8, 0.12, wood)
    m.box(0, 6.35, 2.25, 5.5, 0.12, 0.14, wood).box(0, 6.35, -2.25, 5.5, 0.12, 0.14, wood)
    m.rings(0, 0, [(5.9, 0.62), (6.4, 0.56), (6.9, 0.46), (7.15, 0.2)], ["5a7a62", "4a6a54", "5a7a62"], 10)
    cap(7.7, 7.4, 6.2, 3.4, 0.12)
    return m


# ---------------------------------------------------------------- Vietnam

@builder("plant")
def travellers_palm(h=7.0, leaf="4a9a3c", stalk="b8c878", seed=1):
    """A giant fan of banana-like leaves, all in one plane, on a short trunk."""
    m = Mesh()
    m.cyl(0, -0.2, 0, 0.3, 0.26, h * 0.26, "8a7654", 8)
    for k in range(15):
        a = math.radians(-78 + 11.1 * k)
        base = np.array([0.22 * math.sin(a), h * 0.24, 0.05 * (-1) ** k])
        way, across = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0])
        neck = base + way * h * 0.38
        tip = base + way * h * 0.74 + [0, -0.1 * h * abs(math.sin(a)), 0]
        m.rod(base, neck, 0.075, 0.045, stalk, 5)
        wide, mid = h * 0.062, neck * 0.45 + tip * 0.55
        c = tone(leaf, 0.86 + 0.2 * (k % 3) / 2)
        for s in (-1, 1):
            fold = np.array([0, 0, 0.09])
            m.solid([[neck, mid + across * s * wide - fold, mid + fold], [mid + fold, mid + across * s * wide - fold, tip]], mid - [0, 0, 5], c).solid([[neck, mid + across * s * wide - fold, mid + fold], [mid + fold, mid + across * s * wide - fold, tip]], mid + [0, 0, 5], tone(c, 0.8))
    return m


@builder("structure")
def dragon_bridge(length=120.0, gold="f0b828", deck="c8ccd0", water="2a7a90", seed=1):
    """A steel dragon rising and falling through a road bridge, its open jaws at one end, over a river."""
    m = Mesh()
    m.box(0, -0.4, 0, length, 0.5, 30, water).box(0, 6.0, 0, length, 1.0, 12, deck)
    for k in range(5):
        x = (k - 2) * length / 5.2
        m.prism([(x - 1.6, -5), (x + 1.6, -5), (x + 1.6, 5), (x - 1.6, 5)], -1, 6.1, "a8acb0", inset=1.15)
    n = 44
    line = [np.array([-length * 0.46 + length * 0.9 * t, 7.5 + 9.5 * abs(math.sin(math.pi * 2.5 * t)) * (1 - 0.35 * t) + 2.0, 0]) for t in np.linspace(0, 1, n)]
    for s in (-1, 0, 1):
        m.tube([p + [0, 0.7 * (s == 0), 0.9 * s] for p in line], [0.62 if k > 4 else 0.25 + 0.09 * k for k in range(n)], tone(gold, 1.0 + 0.06 * s), 6)
    for k in range(1, n - 1, 2):
        p = line[k]
        m.rod(p + [0, 0.9, 0], p + [-0.6, 2.4, 0], 0.55, 0.0, tone(gold, 0.82), 4)
        if p[1] > 9:
            for s in (-1, 1):
                m.rod(p + [0, 0, s * 0.8], (p[0], 7, s * 3.4), 0.09, 0.09, "e8e4d8", 4)
    h = line[-1] + [2.0, 2.6, 0]
    m.tube([line[-2], line[-1] + [0.5, 1.4, 0], h], [1.0, 1.4, 1.5], gold, 8)
    m.tube([h, h + [2.2, 0.9, 0], h + [4.6, 0.7, 0], h + [5.6, 1.3, 0]], [1.5, 1.25, 0.8, 0.35], tone(gold, 1.08), 8).tube([h + [0.4, -0.8, 0], h + [2.4, -1.5, 0], h + [4.2, -1.3, 0]], [1.0, 0.7, 0.35], gold, 7)
    m.tube([h + [2.0, -0.6, 0], h + [4.6, -0.5, 0], h + [5.6, 0.0, 0]], [0.4, 0.3, 0.05], "e83a28", 5)
    for s in (-1, 1):
        m.ball(h[0] + 1.8, h[1] + 1.5, s * 1.05, 0.42, "f8f8f0", 7).ball(h[0] + 2.1, h[1] + 1.55, s * 1.28, 0.2, "c02818", 5)
        m.tube([h + [0.2, 1.2, s * 0.8], h + [-1.6, 3.0, s * 1.3], h + [-1.8, 4.6, s * 1.0]], [0.35, 0.22, 0.04], "f8e8b0", 5)
        for j in range(4):
            m.rod(h + [-0.4 - 0.5 * j, -0.4 + 0.6 * j, s * 1.3], h + [-2.4 - 0.5 * j, -0.6 + 1.1 * j, s * 2.2], 0.4, 0.0, tone(gold, 0.8), 4)
        m.tube([h + [4.8, 0.7, s * 0.4], h + [6.8, 1.6, s * 1.4], h + [7.4, 0.2, s * 1.9]], [0.12, 0.08, 0.03], "f8e8b0", 4)
    return m


@builder("building")
def bunker(concrete="9a968a", moss="6a7448", seed=1):
    """An old concrete bunker on a pass: thick broken walls, black gun slits, grass on its roof."""
    m = Mesh()
    m.bevel_box(0, -0.4, 0, 9.0, 3.6, 7.0, concrete, 0.4).bevel_box(0, 3.1, 0, 10.0, 0.9, 8.0, tone(concrete, 0.9), 0.35)
    for x in (-2.6, 2.6):
        m.box(x, 1.6, 3.5, 2.2, 0.55, 0.14, "14140f").box(x, 2.15, 3.55, 2.6, 0.2, 0.3, tone(concrete, 1.1)).box(x, 1.4, 3.55, 2.6, 0.2, 0.3, tone(concrete, 1.1))
    m.box(0, 0, 3.52, 1.1, 2.0, 0.14, "14140f").add(Mesh().bevel_box(0, 0, 0, 4.4, 5.6, 4.4, tone(concrete, 1.06), 0.35).box(0, 3.9, 2.2, 2.8, 0.5, 0.14, "14140f"), (-6.0, -0.2, -1.4))
    for x, z, r in ((-1.5, -1, 2.2), (2.5, 0.6, 1.8), (-6, -1.4, 1.5)):
        m.rock(x, 3.75 if x > -5 else 5.1, z, r, moss, 0.16, seed + int(r * 10), tone(moss, 1.2), bands=2, sides=8)
    for k, (x, y, z) in enumerate(((4.7, 0, 3.8), (5.6, 0, 2.0), (-3.4, 0, 4.4))):
        m.bevel_box(x, y - 0.2, z, 1.2, 0.8, 0.9, tone(concrete, 0.85 + 0.1 * k), 0.15, 0.5 * k)
    return m


@builder("vehicle")
def basket_boat(n=3, spread=5.0, weave="b88a4a", seed=1):
    """Round woven basket boats, a paddler in a cone hat in each."""
    m = Mesh()
    for k in range(n):
        x, z, one = (k - (n - 1) / 2) * spread, 1.2 * (k % 2), Mesh()
        one.rings(0, 0, [(0.0, 0.55), (0.2, 0.9), (0.45, 1.08), (0.72, 1.15)], [tone(weave, 0.8), weave, tone(weave, 1.1)], 14)
        one.tube([(1.15 * math.cos(a), 0.74, 1.15 * math.sin(a)) for a in np.linspace(0, TURN, 15)], 0.07, tone(weave, 0.65), 5).cyl(0, 0.12, 0, 0.95, 0.95, 0.06, tone(weave, 0.6), 12)
        person(one, 0, 0.35, -0.1, ("6a4a8a", "3a7a8a", "c84a5a")[k % 3], "2a2a30", 0.95, None, pose="sit")
        one.rings(0, -0.08, [(1.52, 0.42), (1.8, 0.0)], "e8d49c", 10).rod((0.35, 1.0, 0.3), (1.3, 0.1, 1.2), 0.035, 0.03, "8a6440", 4).box(1.3, 0.0, 1.2, 0.2, 0.36, 0.06, "8a6440")
        m.add(one, (x, 0, z), 0.7 * k)
    return m


@builder("building")
def floating_village(n=5, spread=7.5, seed=1):
    """Houses on rafts of barrels in a bay, painted green and blue, fish pens between them, a skiff tied up."""
    m, rng = Mesh(), rng_of(seed)
    paints = ("4a9a7a", "3a7ab8", "e8c050", "c85a4a", "6ab0a0")
    for k in range(n):
        x, z = (k - (n - 1) / 2) * spread, -3.5 * (k % 2)
        m.box(x, 0.45, z, 6.6, 0.2, 6.6, "9a7a54")
        for a in np.linspace(-2.8, 2.8, 5):
            m.rod((x + a, 0.15, z - 3), (x + a, 0.15, z + 3), 0.32, 0.32, "2a6ab0", 7)
        wall = paints[k % 5]
        m.box(x, 0.65, z - 0.7, 4.8, 2.5, 3.8, wall).box(x, 0.65, z + 1.22, 1.1, 2.0, 0.08, "3a2c24")
        for s in (-1, 1):
            pane(m, x + s * 1.6, 1.4, z + 1.2, 0.9, 0.9, "2c3c50", "f4f4ec")
        tiles(m, x, 3.1, z - 0.4, 5.6, 5.2, 1.2, ("8a4a3a", "6a7a86", "a85a40")[k % 3], courses=2)
        m.box(x - 2.6, 0.65, z + 2.6, 0.08, 1.5, 0.08, "7a5a3c").box(x + 2.6, 0.65, z + 2.6, 0.08, 1.5, 0.08, "7a5a3c").rod((x - 2.6, 2.0, z + 2.6), (x + 2.6, 2.0, z + 2.6), 0.03, 0.03, "3a3a3c", 3)
        for j in range(4):
            m.box(x - 1.7 + 1.1 * j, 1.3, z + 2.6, 0.6, 0.7, 0.04, ("e85a5a", "f4f4f0", "3a7ac0", "f0c040")[int(rng.integers(4))])
    hull = Mesh().tube([(0, 0.5, -2.4), (0, 0.32, -1.2), (0, 0.3, 0.6), (0, 0.6, 2.4)], [0.2, 0.5, 0.52, 0.06], "3a8ab0", 8).box(0, 0.66, -0.2, 0.86, 0.1, 2.8, "8a6440")
    return m.add(hull, (spread, 0, 5.2), 1.2)


@builder("rock")
def karst(n=5, h=45.0, spread=60.0, rock="8a8a7c", green="3f7a34", water=None, seed=1):
    """Limestone towers rounded at the top and dressed in jungle, bare grey cliffs down their sides."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x = 0 if n == 1 else -spread + 2 * spread * k / (n - 1) + rng.uniform(-4, 4)
        z, tall = rng.uniform(-0.3, 0.1) * spread * (n > 1), h * rng.uniform(0.55, 1.0) * (1.15 if k == n // 2 else 1)
        r = tall * rng.uniform(0.3, 0.42)
        shape = [(-1, r * (0.86 if water else 1.2)), (tall * 0.05, r * (0.84 if water else 1.12)), (tall * 0.12, r * 1.0), (tall * 0.4, r * 0.94), (tall * 0.68, r * 0.8), (tall * 0.88, r * 0.5), (tall, 0.0)]
        m.rings(x, z, shape, [tone(rock, 0.7), blend(rock, green, 0.4), rock, blend(rock, green, 0.55), green, tone(green, 1.2)], 10, 0.2, seed + k)
        for j in range(8):  # jungle clinging to ledges
            a, f = rng.uniform(0, TURN), rng.uniform(0.15, 0.85)
            out = r * float(np.interp(f, [0.1, 0.4, 0.7, 0.9], [1.0, 0.95, 0.78, 0.45]))
            m.ball(x + math.cos(a) * out, tall * f, z + math.sin(a) * out, r * rng.uniform(0.14, 0.26), tone(green, rng.uniform(0.85, 1.25)), 6, 0.8, 0.2, seed + 9 * k + j)
    if water:
        m.prism(ring(16, spread * 1.25 if n > 1 else h * 0.7, spread * 0.6 if n > 1 else h * 0.6), -0.4, 0.05, water)
    return m


@builder("rock")
def fighting_cocks(h=11.0, rock="8a8478", green="4a7a3a", water="3a8a86", seed=1):
    """Two leaning rocks in the bay, beak to beak like fighting birds."""
    m = Mesh()
    m.prism(ring(14, h * 1.3, h * 0.8), -0.4, 0.05, water)
    for s in (-1, 1):
        x = s * h * 0.42
        m.tube([(x + s * 0.4, -0.5, 0), (x + s * 0.8, h * 0.16, 0), (x + s * 0.5, h * 0.45, 0), (x - s * 0.2, h * 0.72, 0), (x - s * 0.9, h * (0.9 if s < 0 else 0.84), 0)], [h * 0.15, h * 0.11, h * 0.24, h * 0.2, h * 0.07], rock, 8)
        m.rod((x - s * 0.8, h * 0.8, 0), (x - s * h * 0.3, h * 0.72, 0), h * 0.1, h * 0.02, tone(rock, 1.12), 6)
        for j in range(4):
            m.ball(x + s * (1.4 - 0.6 * j), h * (0.6 + 0.09 * j), 0.5 * (-1) ** j, h * 0.085, tone(green, 0.9 + 0.1 * j), 6, 0.8, 0.2, j)
    return m


@builder("furniture")
def kites(n=6, h=26.0, spread=22.0, colours=("e83a3a", "f0b820", "3a8ad8", "4ab070", "e86ab0", "f07a30"), seed=1):
    """Bright kites with long tails, high on their strings, people holding them on the beach."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, y, z = -spread + 2 * spread * (k + 0.5) / n, h * rng.uniform(0.6, 1.0), rng.uniform(-5, 3)
        c, s = colours[k % len(colours)], rng.uniform(1.2, 1.8)
        top, left, right, low, mid = (x, y + s * 1.2, z), (x - s, y + 0.2, z), (x + s, y + 0.2, z), (x, y - s * 1.6, z), (x, y + 0.2, z + 0.35)
        for i, (p, q) in enumerate(((top, left), (left, low), (low, right), (right, top))):
            m.tris([[p, q, mid], [q, p, mid]], c if i % 2 else tone(c, 1.25))
        tail = [np.array([x + 0.5 * math.sin(j * 1.1), y - s * 1.6 - j * 0.8, z - 0.15 * j]) for j in range(7)]
        m.tube(tail, 0.035, "f4f4f0", 3)
        for j in range(1, 7):
            m.box(*tail[j], 0.6, 0.2, 0.05, colours[(k + j) % len(colours)])
        hand = (x * 0.75, 1.5, 6)
        m.rod((x, y, z), hand, 0.02, 0.02, "f4f4f0", 3)
        person(m, hand[0], 0, 6, colours[(k + 2) % len(colours)], yaw=math.pi, pose="wave")
    return m


@builder("building")
def earth_house(wall="c89a5c", roof="6a5a4a", seed=1):
    """A rammed-earth house of the Hmong: thick ochre walls, one door, a low tiled roof, a dry stone fence,
    corn drying under the eaves."""
    m, rng = Mesh(), rng_of(seed)
    m.bevel_box(0, -0.3, -3, 12, 3.9, 6.4, wall, 0.2)
    for k in range(5):
        m.box(0, 0.5 + 0.65 * k, 0.21, 11.7, 0.05, 0.04, tone(wall, 0.84))
    m.box(0, 0, 0.24, 1.7, 2.5, 0.12, "4a3222").box(0, 2.5, 0.26, 2.2, 0.24, 0.2, "6a4a30").box(0, 0, 0.3, 0.05, 2.5, 0.06, "2a1c14")
    for x in (-3.8, 3.8):
        m.box(x, 1.3, 0.24, 1.0, 0.9, 0.12, "6a4a30").box(x, 1.4, 0.3, 0.76, 0.7, 0.08, "241c18")
    tiles(m, 0, 3.5, -2.8, 13.6, 9.4, 2.4, roof, courses=4)
    for k in range(9):
        x = -5.2 + 1.3 * k
        if abs(x) > 1.2:
            m.tube([(x, 3.35, 0.7), (x, 2.55, 0.75)], [0.12, 0.2], ("f0b828", "e8a020")[k % 2], 6)
    for s in (-1, 1):
        for k in range(8):
            for j in range(2):
                m.rock(s * (2.0 + 0.85 * k), j * 0.48 - 0.1, 3.8 + rng.uniform(-0.12, 0.12), 0.5, tone("7a766e", rng.uniform(0.8, 1.15)), 0.62, int(rng.integers(99)), bands=2, sides=6)
    return m


@builder("furniture")
def hill_market(n=4, seed=1):
    """A mountain market: tarpaulins in stripes, piles of produce and cloth, women in embroidered skirts."""
    m, rng = Mesh(), rng_of(seed)
    tarps, skirts = ("3a6ac0", "e85a3a", "f0c040", "3a9a6a"), ("d83a7a", "3a5ab8", "e87a2a", "7a3a9a")
    for k in range(n):
        x = (k - (n - 1) / 2) * 5.2
        for sx in (-2.2, 2.2):
            for z, h in ((-1.6, 2.9), (1.6, 2.3)):
                m.rod((x + sx, -0.1, z), (x + sx, h, z), 0.05, 0.05, "8a6440", 4)
        for j in range(4):
            a, b = x - 2.4 + 1.2 * j, x - 1.2 + 1.2 * j
            c = tarps[k % 4] if j % 2 else "f4f0e4"
            m.quad((a, 2.95, -1.8), (b, 2.95, -1.8), (b, 2.25, 1.9), (a, 2.25, 1.9), c).quad((a, 2.92, -1.8), (a, 2.22, 1.9), (b, 2.22, 1.9), (b, 2.92, -1.8), tone(c, 0.7))
        m.box(x, 0, 0.3, 4.0, 0.6, 1.4, "7a5a3c")
        for j in range(5):
            colour = ("e8402a", "f0a020", "5a9a3a", "f4e8c0", "8a3a7a")[int(rng.integers(5))]
            m.rock(x - 1.6 + 0.8 * j, 0.55, 0.3, 0.42, colour, 0.7, int(rng.integers(99)), rough=0.16, bands=3, sides=8)
        shade = skirts[k % 4]
        person(m, x + 0.8, 0, -0.9, "1e2440", s=0.92, hat=shade, brim=0.05, robe=shade)
        person(m, x - 1.4, 0, 2.6, skirts[(k + 1) % 4], s=0.92, hat="e84a4a", brim=0.05, robe=skirts[(k + 2) % 4], yaw=math.pi)
    return m


@builder("plant")
def blossom_field(w=22.0, d=9.0, colours=("f0a0c0", "e87aa8", "f8d0e0"), leaf="5a7a3a", n=70, seed=1):
    """A slope of flowers so thick it looks like a carpet: low mounds of leaf under drifts of blossom."""
    m, rng = Mesh(), rng_of(seed)
    m.prism([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], -0.4, 0.12, leaf, inset=0.95)
    for k in range(n):
        x, z = rng.uniform(-0.48, 0.48) * w, rng.uniform(-0.46, 0.46) * d
        r = rng.uniform(0.5, 0.95)
        m.ball(x, 0.2, z, r, tone(leaf, rng.uniform(0.85, 1.1)), 6, 0.55, 0.2, k).ball(x, 0.2 + r * 0.32, z, r * 0.92, colours[int(rng.integers(len(colours)))], 7, 0.42, 0.25, k + 1)
    return m


@builder("building")
def flag_tower(h=30.0, stone="c8bca0", flag="d82028", star="f8d820", seed=1):
    """Lung Cu: an eight-sided stone tower with bronze drums carved at its foot, a huge flag at the top."""
    m = Mesh()
    base = h * 0.6
    m.prism(ring(8, h * 0.17, turn=math.pi / 8), -0.4, h * 0.05, tone(stone, 0.85)).prism(ring(8, h * 0.13, turn=math.pi / 8), h * 0.05, h * 0.09, tone(stone, 0.95))
    m.prism(ring(8, h * 0.085, turn=math.pi / 8), h * 0.09, base, stone, inset=0.82)
    for k in range(4):
        m.prism(ring(8, h * (0.088 - 0.004 * k), turn=math.pi / 8), h * (0.2 + 0.1 * k), h * (0.212 + 0.1 * k), tone(stone, 1.15))
    disc(m, 0, h * 0.145, h * 0.083, h * 0.034, "b8863a", 0.2, 16)
    disc(m, 0, h * 0.145, h * 0.083 + 0.14, h * 0.016, "e8c060", 0.1, 10)
    m.prism(ring(8, h * 0.1, turn=math.pi / 8), base, base + h * 0.02, tone(stone, 1.1))
    for x, z in ring(8, h * 0.093, turn=math.pi / 8):
        m.box(x, base + h * 0.02, z, 0.24, 1.0, 0.24, stone)
    m.cyl(0, base, 0, 0.16, 0.1, h * 0.46, "d8dce0", 8)
    fw, fh, y = h * 0.34, h * 0.21, base + h * 0.235
    n = 8
    wave = lambda t: 0.9 * math.sin(t * 5.2) * t
    for k in range(n):
        a, b = k / n, (k + 1) / n
        p = [(0.15 + fw * a, y - 0.8 * a, wave(a)), (0.15 + fw * b, y - 0.8 * b, wave(b))]
        up = lambda q: (q[0], q[1] + fh, q[2])
        c = tone(flag, 1.0 + 0.12 * math.cos(a * 5.2))
        m.quad(p[0], p[1], up(p[1]), up(p[0]), c).quad(p[1], p[0], up(p[0]), up(p[1]), tone(c, 0.85))
    cx, cy, r = fw * 0.5, y + fh * 0.44, fh * 0.32
    pts = [(cx + r * (1 if k % 2 == 0 else 0.4) * math.sin(k * math.pi / 5), cy + r * (1 if k % 2 == 0 else 0.4) * math.cos(k * math.pi / 5)) for k in range(10)]
    for z, f in ((wave(0.5) + 0.75, 1), (wave(0.5) - 0.75, -1)):
        for k in range(10):
            a, b = pts[k], pts[(k + 1) % 10]
            t = [(cx, cy, z), (*a, z), (*b, z)]
            m.tris([t if (f > 0) == (np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))[2] > 0) else t[::-1]], star)
    return m


@builder("furniture")
def km_stones(n=3, step=5.0, text="KM 0", top="d82a28", body="f4f0e6", seed=1):
    """Kilometre stones: white with a round painted top."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * step
        arc = [(x + 0.42 * math.cos(a), 0.85 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        m.box(x, -0.1, 0, 0.84, 0.95, 0.4, body).plate(arc, 0.2, 0.4, top)
        write(m, text, x, 0.42, 0.21, 0.24, "1c1c20")
    return m


# ---------------------------------------------------------------- China

@builder("rock")
def heaven_gate(h=130.0, w=190.0, rock="8a8a7e", green="4a7440", seed=1):
    """A mountain wall with a tall arched hole right through it near the top, a thread of stairs climbing to it."""
    m, rng = Mesh(), rng_of(seed)
    hole, sill, crown = w * 0.075, h * 0.52, h * 0.8
    skin = lambda f: green if f < 0.22 else blend(rock, green, 0.35) if f > 0.9 else rock

    def face(xs, heights, z):
        """A cliff between the columns `xs`, each rising through its own `heights`."""
        for (x0, c0), (x1, c1) in zip(zip(xs, heights), zip(xs[1:], heights[1:])):
            rows = len(c0) - 1
            for j in range(rows):
                p = lambda x, c, i: np.array([x, c[i], z - 26 * (c[i] / h) + 5 * math.sin(x * 0.13 + i * 1.7)])
                a, b, c, d = p(x0, c0, j), p(x1, c1, j), p(x1, c1, j + 1), p(x0, c0, j + 1)
                m.solid([[a, b, c], [a, c, d]], ((x0 + x1) / 2, 0, z - 200), tone(skin((a[1] + c[1]) / 2 / h), rng.uniform(0.86, 1.1)))
    top = lambda x: h * (0.98 - 0.75 * (abs(x) / (w / 2)) ** 2.2 + 0.05 * math.sin(x * 0.2))
    rise = lambda lo, hi: list(np.linspace(lo, hi, 6))
    for s in (-1, 1):
        xs = sorted([s * hole, s * w * 0.15, s * w * 0.24, s * w * 0.34, s * w * 0.43, s * w * 0.5])
        face(xs, [rise(-2, top(x)) for x in xs], 0)
    xs = [-hole, -hole * 0.4, hole * 0.4, hole]
    face(xs, [list(np.linspace(-2, sill, 5)) for _ in xs], 0)
    arch = [crown - h * 0.1, crown, crown, crown - h * 0.1]
    face(xs, [[a, (a + top(x)) / 2, top(x)] for x, a in zip(xs, arch)], 0)
    depth, zf = 22, lambda y: -26 * y / h
    rim = [(-hole, sill), (-hole, arch[0]), (-hole * 0.4, crown), (hole * 0.4, crown), (hole, arch[3]), (hole, sill)]
    for (x0, y0), (x1, y1) in zip(rim, rim[1:] + rim[:1]):
        a, b = np.array([x0, y0, zf(y0)]), np.array([x1, y1, zf(y1)])
        m.solid([[a, b, b - [0, 0, depth]], [a, b - [0, 0, depth], a - [0, 0, depth]]], (x0 * 3, y0 * 2 - 0.66 * h, 0), tone(rock, 0.6))
    for k in range(15):
        f = k / 15
        m.box(0, sill * f, zf(sill * f) + 5.5 - 3 * f, 7 - 3 * f, sill / 15, 5, "c8c4b8")
    return m


@builder("structure")
def cliff_walkway(length=30.0, h=22.0, rock="8a8a80", glass=True, seed=1):
    """A path bolted to a sheer cliff: brackets, a floor of glass, red ribbons on the rail, walkers."""
    from rocks import cliff
    m = cliff(length, h, (rock, tone(rock, 1.1), tone(rock, 0.88)), 8.0, "4a7440", seed)
    y, z = h * 0.55, 1.2
    m.box(0, y, z + 1.2, length * 0.96, 0.16, 2.4, "9ad4dc" if glass else "a87a4c")
    for k in range(int(length / 2.5)):
        x = -length * 0.47 + 2.5 * k
        m.box(x, y - 0.16, z + 1.0, 0.18, 0.2, 2.9, "c8ccd0").rod((x, y - 0.1, z + 2.2), (x, y - 2.4, z - 0.6), 0.1, 0.1, "c8ccd0", 5).rod((x, y, z + 2.35), (x, y + 1.15, z + 2.35), 0.05, 0.05, "e8ecee", 4)
        for j in range(3):
            m.box(x + 0.6 * j + 0.3, y + 0.75, z + 2.38, 0.07, 0.42, 0.03, "e02828")
    for up in (0.6, 1.15):
        m.rod((-length * 0.48, y + up, z + 2.35), (length * 0.48, y + up, z + 2.35), 0.045, 0.045, "e8ecee", 4)
    for k, x in enumerate((-0.3, -0.05, 0.02, 0.33)):
        person(m, x * length, y + 0.16, z + 1.2, ("e8402a", "3a7ac8", "f0c030", "f4f4f0")[k], yaw=(0, 1.6, -1.6, 0.4)[k])
    return m


@builder("rock")
def pillar_forest(n=9, h=90.0, spread=60.0, rock=("a89a80", "8c8270", "bcae90"), green="3f7034", seed=1):
    """Quartz-sandstone pillars, thin and sheer, banded, pines on their tops, mist round their feet."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = -spread + 2 * spread * (k + 0.5) / n + rng.uniform(-3, 3), -rng.uniform(0, 1) * spread * 0.7
        tall, r = h * rng.uniform(0.5, 1.0), h * rng.uniform(0.055, 0.1)
        levels = 7
        shape = [(tall * j / levels - 1 * (j == 0), r * rng.uniform(0.84, 1.12) * (1.25 if j == 0 else 1)) for j in range(levels)] + [(tall, r * 0.85)]
        m.rings(x, z, shape, [tone(rock[j % 3], rng.uniform(0.9, 1.08)) for j in range(levels)], 7, 0.13, seed + k)
        for j in range(5):
            a, f = rng.uniform(0, TURN), (1.0 if j < 3 else rng.uniform(0.35, 0.8))
            m.ball(x + math.cos(a) * r * (0.45 if j < 3 else 0.95), tall * f + r * 0.2 * (j < 3), z + math.sin(a) * r * (0.45 if j < 3 else 0.95), r * rng.uniform(0.35, 0.6), tone(green, rng.uniform(0.85, 1.2)), 6, 0.75, 0.2, k * 7 + j)
    for k in range(6):
        m.rock((k - 2.5) * spread * 0.36, -2, 4 - 8 * (k % 2), spread * 0.17, tone(green, 0.9 + 0.06 * (k % 3)), 0.4, seed + 50 + k, bands=3, sides=9)
    return m


@builder("structure")
def cliff_lift(h=80.0, rock="a89a80", steel="b8bec4", seed=1):
    """A glass lift running up a sheer sandstone face inside a steel frame, a cabin halfway."""
    m, rng = Mesh(), rng_of(seed)
    m.rings(0, -h * 0.16, [(h * k / 7 - 1, h * 0.17 * rng.uniform(0.9, 1.08)) for k in range(8)], [tone(rock, rng.uniform(0.86, 1.1)) for _ in range(7)], 9, 0.08, seed)
    for k in range(6):
        a = k * 1.05
        m.ball(math.cos(a) * h * 0.09, h + 0.5, -h * 0.16 + math.sin(a) * h * 0.09, h * 0.055, "3f7034", 6, 0.75, 0.2, k)
    z = h * 0.055
    m.bevel_box(0, -0.3, z, 9, 5, 7, "8a8c88").box(0, 0.4, z + 3.5, 5, 3, 0.2, "2c3c48")
    for x in (-3, 0, 3):
        for dz in (-1.5, 1.5):
            m.box(x, 4, z + dz, 0.35, h * 0.88, 0.35, steel)
    for k in range(int(h / 6)):
        y = 6 + 5.6 * k
        if y < h * 0.9:
            m.box(0, y, z + 1.5, 6.4, 0.3, 0.3, steel).rod((-3, y, z + 1.6), (0, y + 5.4, z + 1.6), 0.12, 0.12, steel, 4).rod((3, y, z + 1.6), (0, y + 5.4, z + 1.6), 0.12, 0.12, steel, 4)
    for x, f in ((-1.5, 0.5), (1.5, 0.76)):
        m.bevel_box(x, h * f, z + 1.6, 2.6, 4.2, 2.6, "7ac0d8", 0.2).box(x, h * f + 4.1, z + 1.6, 2.8, 0.4, 2.8, "e8ecee").box(x, h * f - 0.1, z + 1.6, 2.8, 0.4, 2.8, "e8ecee")
    return m.box(0, h * 0.9 + 3, z, 8, 2.4, 6, "8a8c88").box(0, h * 0.9 + 1.4, z - 6, 6, 1.0, 10, "8a8c88")


@builder("plant")
def cliff_pine(h=7.0, leaf="3a6a34", trunk="5a4030", rock="9a9280", seed=1):
    """An old crooked pine growing sideways out of a rock, its needles in flat clouds."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -0.6, 0, h * 0.42, rock, 0.6, seed, tone(rock, 1.12), 0.2, 4, 9)
    pts = [np.array(p) * h for p in ((-0.05, 0.12, 0), (0.05, 0.42, 0.02), (0.26, 0.6, 0), (0.24, 0.8, 0.03), (0.5, 0.98, 0))]
    m.tube(pts, [h * 0.055, h * 0.05, h * 0.042, h * 0.032, h * 0.012], trunk, 7)
    for base, tip in ((1, (-0.3, 0.6, 0.12)), (2, (0.72, 0.66, 0.1)), (2, (0.55, 0.62, -0.22)), (3, (-0.04, 0.9, -0.1)), (4, (0.52, 1.02, 0)), (3, (0.02, 0.98, 0.2))):
        t = np.array(tip) * h
        m.tube([pts[base], (pts[base] + t) / 2 + [0, 0.03 * h, 0], t], [h * 0.022, h * 0.016, h * 0.006], trunk, 5)
        for j in range(3):
            q = t + rng.uniform(-0.09, 0.09, 3) * h * [1, 0.3, 1]
            m.ball(q[0], q[1] + 0.02 * h, q[2], h * rng.uniform(0.1, 0.15), tone(leaf, rng.uniform(0.85, 1.2)), 7, 0.34, 0.16, seed + j)
    return m


@builder("structure")
def first_bridge(span=34.0, h=46.0, rock="a08e74", green="3f7034", seed=1):
    """A natural bridge: a slab of rock between two sheer towers, trees on it, sky beneath."""
    m, rng = Mesh(), rng_of(seed)
    for s in (-1, 1):
        m.rings(s * (span / 2 + 7), 0, [(h * k / 6 - 1, 9.5 * rng.uniform(0.9, 1.1)) for k in range(7)], [tone(rock, rng.uniform(0.85, 1.1)) for _ in range(6)], 9, 0.1, seed + s)
    m.arch(0, h * 0.66, 0, span, h * 0.17, h * 0.13, 8, rock, 9)
    m.box(0, h * 0.95, 0, span + 8, h * 0.05, 8, tone(rock, 1.08)).box(0, h, 3.8, span + 20, 1.1, 0.2, "e8e4d8").box(0, h, -3.8, span + 20, 1.1, 0.2, "e8e4d8")
    for k in range(9):
        x = (k - 4) * span * 0.19
        m.ball(x, h + 1.4, -1.5 + 3 * (k % 2), rng.uniform(1.8, 2.8), tone(green, rng.uniform(0.85, 1.15)), 7, 0.8, 0.2, k)
    return m


@builder("monument")
def stone_lion(n=2, spread=3.6, stone="b4b0a4", ball_="d8b040", seed=1):
    """Guardian lions on plinths: curled manes, open mouths, a paw on a ball."""
    m = Mesh()
    for k in range(n):
        x, one, y = (0 if n == 1 else -spread + 2 * spread * k / (n - 1)), Mesh(), 1.45
        one.bevel_box(0, -0.2, 0, 1.9, 0.5, 2.3, tone(stone, 0.8)).bevel_box(0, 0.3, 0, 1.5, 0.85, 1.9, stone).bevel_box(0, 1.15, 0, 1.75, 0.3, 2.15, tone(stone, 1.08))
        one.tube([(0, y + 0.35, -0.55), (0, y + 0.75, -0.25), (0, y + 1.2, 0.15), (0, y + 1.5, 0.3)], [0.48, 0.5, 0.44, 0.34], stone, 9)
        for s in (-1, 1):
            one.ball(s * 0.38, y + 0.35, -0.45, 0.4, stone, 8).ball(s * 0.36, y + 0.12, 0.0, 0.2, tone(stone, 1.08), 6)
        one.tube([(0.24, y + 1.0, 0.4), (0.27, y + 0.5, 0.55), (0.27, y + 0.08, 0.62)], [0.19, 0.14, 0.17], stone, 7).tube([(-0.24, y + 1.0, 0.4), (-0.3, y + 0.65, 0.65), (-0.3, y + 0.52, 0.78)], [0.19, 0.14, 0.15], stone, 7)
        one.ball(-0.3, y + 0.26, 0.78, 0.28, ball_, 9)
        one.ball(0, y + 1.72, 0.42, 0.42, stone, 9).bevel_box(0, y + 1.5, 0.78, 0.5, 0.3, 0.36, tone(stone, 1.1), 0.08).box(0, y + 1.38, 0.76, 0.42, 0.1, 0.34, "8a3028").bevel_box(0, y + 1.24, 0.72, 0.46, 0.14, 0.32, stone, 0.05)
        for s in (-1, 1):
            one.ball(s * 0.17, y + 1.88, 0.76, 0.09, "f4f0e4", 6).ball(s * 0.17, y + 1.88, 0.84, 0.045, "1a1a1c", 4)
        for j in range(11):
            a = math.pi * (j / 10) - 0.0
            one.ball(0.47 * math.cos(a), y + 1.62 + 0.5 * math.sin(a), 0.26, 0.155, tone(stone, 0.86), 6)
        for j in range(5):
            one.ball(0.42 - 0.21 * j, y + 1.35, 0.05, 0.17, tone(stone, 0.86), 6)
        one.tube([(0, y + 0.4, -0.95), (0, y + 1.0, -1.05), (0, y + 1.35, -0.8)], [0.14, 0.22, 0.05], tone(stone, 0.86), 6)
        m.add(one, (x, 0, 0), 0.25 * (1 if x < 0 else -1))
    return m


@builder("people")
def paddy_plough(n=2, w=16.0, d=10.0, water="7ab0a0", rice="7ab83a", seed=1):
    """A flooded rice field with a water buffalo pulling a plough, a farmer in a cone hat, women planting."""
    m, rng = Mesh(), rng_of(seed)
    m.prism([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], -0.4, 0.3, "7a6440").prism([(-w / 2 + 0.7, -d / 2 + 0.7), (w / 2 - 0.7, -d / 2 + 0.7), (w / 2 - 0.7, d / 2 - 0.7), (-w / 2 + 0.7, d / 2 - 0.7)], 0.2, 0.32, water)
    for j in range(5):
        for k in range(int(w / 0.9)):
            x, z = -w / 2 + 1.1 + 0.88 * k, -d / 2 + 1.2 + 0.65 * j
            if x < w / 2 - 1:
                for a in (-0.3, 0.0, 0.3):
                    m.rod((x, 0.3, z), (x + a * 0.6, 0.3 + rng.uniform(0.35, 0.5), z + a * 0.3), 0.045, 0.0, tone(rice, rng.uniform(0.85, 1.2)), 3)
    ox = quadruped("4a4644", 1.45, 1.35, 0.1, horns="d8d0bc", tail=True)
    m.add(ox, (0.5, 0.1, 2.0), math.pi / 2)
    m.tube([(-1.0, 0.9, 2.0), (-2.2, 0.5, 2.0), (-2.9, 1.0, 2.0)], 0.05, "7a5636", 5)
    person(m, -3.2, 0.15, 2.0, "3a4a6a", "3a3a40", yaw=math.pi / 2).rings(-3.2, 2.0, [(1.86, 0.46), (2.2, 0.0)], "e8d49c", 10)
    for k in range(n):
        person(m, 4.5 + 1.8 * k, 0.15, 0.9 + 0.5 * k, ("c84a6a", "e8e0c8")[k % 2], "2a3a5a").rings(4.5 + 1.8 * k, 0.9 + 0.5 * k, [(1.86, 0.46), (2.2, 0.0)], "e8d49c", 10)
    return m


@builder("vehicle")
def cormorant_raft(poles="b8a058", seed=1):
    """A bamboo raft with turned-up ends, an old fisherman with a pole and a lantern, two black cormorants."""
    m = Mesh()
    for k in range(7):
        z = -0.6 + 0.2 * k
        m.tube([(-3.4, 0.55, z), (-2.7, 0.25, z), (2.7, 0.2, z), (3.5, 0.6, z)], 0.1, tone(poles, 0.88 + 0.06 * (k % 3)), 6)
    for x in (-2.2, -0.6, 1.0, 2.4):
        m.box(x, 0.3, 0, 0.12, 0.08, 1.4, "7a5a34")
    person(m, 0.3, 0.3, 0, "3a4a5a", "2a2c34", hat="d8b870", brim=0.5).rod((0.75, 3.3, 0.5), (0.5, -0.6, 0.6), 0.04, 0.05, "a88a50", 5)
    m.rod((-1.6, 0.3, 0), (-1.6, 1.5, 0), 0.04, 0.04, "7a5a34", 5).rod((-1.6, 1.5, 0), (-2.0, 1.5, 0), 0.03, 0.03, "7a5a34", 4).cyl(-2.0, 1.05, 0, 0.13, 0.13, 0.32, "ffc850", 8).cyl(-2.0, 1.37, 0, 0.17, 0.06, 0.12, "2a2a2c", 8)
    for x, z in ((2.2, -0.2), (-2.7, 0.3)):
        m.tube([(x - 0.3, 0.5, z), (x, 0.72, z), (x + 0.16, 1.05, z), (x + 0.2, 1.3, z)], [0.05, 0.17, 0.1, 0.07], "1e2024", 7).ball(x + 0.24, 1.36, z, 0.09, "1e2024", 6).rod((x + 0.3, 1.36, z), (x + 0.56, 1.34, z), 0.035, 0.01, "e8b040", 5).ball(x + 0.28, 1.27, z, 0.05, "f4f0e4", 5)
        for s in (-1, 1):
            m.tube([(x, 0.85, z + s * 0.12), (x - 0.35, 0.65, z + s * 0.2)], [0.1, 0.03], "2c3036", 5).rod((x, 0.3, z + s * 0.07), (x, 0.6, z + s * 0.07), 0.025, 0.025, "c8a040", 3)
    return m


@builder("rock")
def moon_hill(h=60.0, rock="96917e", green="3f7a34", seed=1):
    """A green hill with a big round hole through its top like a rising moon."""
    m, rng = Mesh(), rng_of(seed)
    n = 22
    cy, r = h * 0.62, h * 0.2
    outer = []
    for k in range(n):
        a = -math.pi / 2 + k * TURN / n
        c, s = math.cos(a), math.sin(a)
        outer.append((h * 0.62 * c * (1 + 0.45 * max(-s, 0)) * rng.uniform(0.94, 1.04), max(cy + (h * 0.4 if s > 0 else h * 0.75) * s * rng.uniform(0.94, 1.04), -1)))
    inner = [(r * 1.1 * math.cos(-math.pi / 2 + k * TURN / n), cy + r * 0.9 * math.sin(-math.pi / 2 + k * TURN / n)) for k in range(n)]
    thick = lambda y: h * (0.34 - 0.24 * y / h)
    for k in range(n):
        q = (k + 1) % n
        for s in (1, -1):
            ring3 = [[(p[0], p[1], s * thick(p[1]) * f) for p in (loop[k], loop[q])] for loop, f in ((inner, 0.62), ([(np.array(i) + np.array(o)) / 2 for i, o in zip(inner, outer)], 1.0), (outer, 0.35))]
            for j, colour in ((0, rock), (1, green)):
                (a, b), (d, c) = ring3[j], ring3[j + 1]
                m.solid([[a, b, c], [a, c, d]], (np.mean([a[0], c[0]]), np.mean([a[1], c[1]]), -s * h), tone(blend(colour, green, 0.35 if a[1] > cy + r else 0.0), rng.uniform(0.86, 1.12)))
        a, b = inner[k], inner[q]
        m.solid([[(*a, -thick(a[1]) * 0.62), (*b, -thick(b[1]) * 0.62), (*b, thick(b[1]) * 0.62)], [(*a, -thick(a[1]) * 0.62), (*b, thick(b[1]) * 0.62), (*a, thick(a[1]) * 0.62)]], (a[0] * 3, cy + (a[1] - cy) * 3, 0), tone(rock, 0.75))
        a, b = outer[k], outer[q]
        m.solid([[(*a, -thick(a[1]) * 0.35), (*b, -thick(b[1]) * 0.35), (*b, thick(b[1]) * 0.35)], [(*a, -thick(a[1]) * 0.35), (*b, thick(b[1]) * 0.35), (*a, thick(a[1]) * 0.35)]], (0, cy * 0.8, 0), tone(green, 1.15))
    return m


# ---------------------------------------------------------------- Jordan

ROSE = "d08a68"


def rock_front(m, w, h, stone, seed):
    """A rose cliff cut back to a smooth face for a tomb front `w` wide and `h` high."""
    cut_cliff(m, w, h, tone(stone, 0.88), seed, -h * 0.2)
    m.box(0, -0.4, -h * 0.12, w, h * 1.04, h * 0.1, tone(stone, 0.9))


def columns(m, xs, y, h, z, r, stone):
    for x in xs:
        m.box(x, y, z, r * 2.6, r * 0.6, r * 2.6, stone).cyl(x, y + r * 0.6, z, r, r * 0.88, h - r * 2.2, stone, 10).prism(ring(8, r * 1.0, x=x, z=z), y + h - r * 1.6, y + h - r * 0.5, tone(stone, 1.12), inset=1.4).box(x, y + h - r * 0.5, z, r * 3, r * 0.5, r * 3, tone(stone, 1.08))


def urn_drum(m, x, y, z, r, h, stone):
    """The round temple of a Petra front: columns, a cone roof, an urn."""
    m.cyl(x, y, z - r * 0.2, r * 0.74, r * 0.74, h * 0.6, tone(stone, 0.8), 12)
    columns(m, [x - r * 0.72, x - r * 0.26, x + r * 0.26, x + r * 0.72], y, h * 0.6, z + r * 0.55, r * 0.13, stone)
    m.cyl(x, y + h * 0.6, z, r * 1.14, r * 1.18, h * 0.08, tone(stone, 1.12), 14).rings(x, z, [(y + h * 0.68, r * 1.1), (y + h * 0.78, r * 0.5), (y + h * 0.83, r * 0.2)], stone, 14)
    m.rings(x, z, [(y + h * 0.83, r * 0.14), (y + h * 0.88, r * 0.3), (y + h * 0.95, r * 0.28), (y + h, r * 0.1)], tone(stone, 1.12), 10)


@builder("building")
def treasury(h=32.0, stone=ROSE, seed=1):
    """Petra's Treasury: six columns and a gable below, a round temple between half gables above, an urn."""
    m = Mesh()
    w = h * 0.72
    rock_front(m, w * 1.15, h, stone, seed)
    z = -h * 0.02
    m.box(0, 0, z - 0.6, w, h * 0.03, h * 0.13, tone(stone, 0.95)).box(0, h * 0.03, z - h * 0.045, w * 0.42, h * 0.4, 0.3, tone(stone, 0.55)).box(0, h * 0.03, z - h * 0.04, w * 0.14, h * 0.27, 0.3, "2a1a16")
    columns(m, [w * k for k in (-0.44, -0.29, -0.12, 0.12, 0.29, 0.44)], h * 0.03, h * 0.4, z, h * 0.024, stone)
    m.box(0, h * 0.43, z - 0.4, w * 1.0, h * 0.045, h * 0.09, tone(stone, 1.1)).plate([(-w * 0.2, h * 0.475), (w * 0.2, h * 0.475), (0, h * 0.545)], z + h * 0.045, h * 0.07, tone(stone, 1.05))
    m.box(0, h * 0.475, z - h * 0.03, w * 0.98, h * 0.075, h * 0.06, tone(stone, 0.95)).box(0, h * 0.55, z - h * 0.02, w, h * 0.02, h * 0.09, tone(stone, 1.12))
    for s in (-1, 1):
        columns(m, [s * w * 0.27, s * w * 0.45], h * 0.57, h * 0.21, z - 0.2, h * 0.02, stone)
        m.box(s * w * 0.36, h * 0.57, z - h * 0.045, w * 0.2, h * 0.21, 0.3, tone(stone, 0.72)).add(figure(h * 0.14, tone(stone, 0.95), 0, "still"), (s * w * 0.36, h * 0.575, z - 0.3))
        m.box(s * w * 0.36, h * 0.78, z - 0.3, w * 0.28, h * 0.035, h * 0.08, tone(stone, 1.1)).plate([(s * w * 0.22, h * 0.815), (s * w * 0.5, h * 0.815), (s * w * 0.22, h * 0.9)], z + h * 0.035, h * 0.075, tone(stone, 1.05))
        m.add(figure(h * 0.2, tone(stone, 0.92), 0, "still"), (s * w * 0.205, h * 0.04, z - h * 0.03))
    urn_drum(m, 0, h * 0.57, z, w * 0.15, h * 0.42, stone)
    return m.add(figure(h * 0.13, tone(stone, 1.0), 0, "still"), (0, h * 0.575, z + w * 0.13))


@builder("building")
def monastery(h=36.0, stone="d8a470", seed=1):
    """Ad Deir: a broad golden front, eight plain pilasters, a high doorway, a round temple with a great urn."""
    m = Mesh()
    w = h * 1.05
    rock_front(m, w * 1.08, h * 0.96, stone, seed)
    z = -h * 0.03
    pil = [w * k for k in (-0.46, -0.33, -0.2, -0.085, 0.085, 0.2, 0.33, 0.46)]
    for tier, (y, t) in enumerate(((0.0, h * 0.46), (h * 0.55, h * 0.24))):
        for k, x in enumerate(pil):
            if tier and k in (3, 4):
                continue
            m.box(x, y, z, w * 0.05, t, h * 0.05, stone).box(x, y + t - h * 0.03, z, w * 0.075, h * 0.03, h * 0.06, tone(stone, 1.12))
        m.box(0, y + t, z - 0.2, w * 1.02, h * 0.05, h * 0.08, tone(stone, 1.08)).box(0, y + t + h * 0.05, z, w * 1.05, h * 0.02, h * 0.1, tone(stone, 1.15))
    m.box(0, 0, z - h * 0.02, w * 0.12, h * 0.31, 0.5, "2a1c16").plate([(-w * 0.09, h * 0.33), (w * 0.09, h * 0.33), (0, h * 0.39)], z + 0.6, 1.0, tone(stone, 1.1)).box(0, h * 0.31, z + 0.2, w * 0.17, h * 0.025, 1.0, tone(stone, 1.12))
    for s in (-1, 1):
        m.box(s * w * 0.265, h * 0.1, z - h * 0.02, w * 0.07, h * 0.22, 0.4, tone(stone, 0.68)).box(s * w * 0.265, h * 0.62, z - h * 0.02, w * 0.07, h * 0.14, 0.4, tone(stone, 0.68))
        m.plate([(s * w * 0.18, h * 0.86), (s * w * 0.5, h * 0.86), (s * w * 0.18, h * 0.95)], z + 0.8, h * 0.07, tone(stone, 1.05))
    urn_drum(m, 0, h * 0.62, z + 0.3, w * 0.12, h * 0.46, stone)
    return m


@builder("building")
def obelisk_tomb(h=20.0, stone=ROSE, seed=1):
    """Four worn obelisks over a cave door, and below them a second front with columns and a low gable."""
    m = Mesh()
    w = h * 0.95
    rock_front(m, w * 1.2, h * 1.02, stone, seed)
    z = 0.2
    for k in range(4):
        x = (k - 1.5) * w * 0.2
        m.prism([(x - w * 0.055, z - 0.9), (x + w * 0.055, z - 0.9), (x + w * 0.055, z + 0.9), (x - w * 0.055, z + 0.9)], h * 0.5, h * (0.93 - 0.05 * (k % 2)), tone(stone, 1.06), inset=0.45)
    m.box(0, h * 0.5, z - 0.6, w * 0.07, h * 0.16, 0.5, "2a1a16").add(figure(h * 0.12, stone, 0, "still"), (0, h * 0.68, z - 0.8))
    m.box(0, h * 0.44, z - 0.4, w * 0.95, h * 0.06, 2.6, tone(stone, 1.1)).box(0, 0, z - 1.0, w * 0.9, h * 0.44, 0.6, tone(stone, 0.86))
    columns(m, [w * k for k in (-0.4, -0.25, -0.1, 0.1, 0.25, 0.4)], 0, h * 0.3, z, h * 0.02, stone)
    m.box(0, h * 0.3, z - 0.2, w * 0.92, h * 0.035, 1.6, tone(stone, 1.1)).plate([(-w * 0.22, h * 0.335), (w * 0.22, h * 0.335), (0, h * 0.43)], z + 0.5, 1.1, tone(stone, 1.06))
    return m.box(0, 0, z - 0.6, w * 0.1, h * 0.22, 0.5, "2a1a16")


@builder("monument")
def djinn_blocks(n=3, stone="d0a078", spread=6.5, seed=1):
    """Huge cubes cut from the rock, banded and worn, steps carved into their crowns."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, w, h = (k - (n - 1) / 2) * spread, 4.4 * rng.uniform(0.85, 1.1), 6.0 * rng.uniform(0.8, 1.15)
        for j in range(5):
            m.bevel_box(x + rng.uniform(-0.08, 0.08), h * j / 5 - 0.2 * (j == 0), -1.0 * (k % 2), w - 0.12 * j, h / 5 + 0.02, w - 0.12 * j, tone(stone, (0.84, 1.0, 0.92, 1.06, 0.96)[j]), 0.16)
        for j in range(3):
            m.box(x, h + 0.3 * j, -1.0 * (k % 2), w * (0.9 - 0.24 * j), 0.3, w * (0.9 - 0.24 * j), tone(stone, 1.02 + 0.05 * j))
        m.box(x, 0, w / 2 - 1.0 * (k % 2), 0.9, 1.6, 0.2, "3a241c")
    return m


@builder("rock")
def seven_pillars(h=70.0, w=120.0, stone=("a85a3c", "b86a48", "98503a", "c07a54"), sand="d8925c", seed=1):
    """A wall of red sandstone standing out of the desert in seven rounded fluted towers."""
    m, rng = Mesh(), rng_of(seed)
    m.rock(0, -h * 0.1, 0, w * 0.56, sand, 0.2, seed, rough=0.06, bands=3, sides=14)
    for k in range(7):
        x = (k - 3) * w * 0.125
        tall, r = h * (0.98, 0.86, 1.0, 0.92, 0.84, 0.94, 0.74)[k], w * rng.uniform(0.075, 0.09)
        shape = [(h * 0.02, r * 1.3), (tall * 0.22, r * 1.16), (tall * 0.45, r * 1.05), (tall * 0.68, r * 1.02), (tall * 0.86, r * 0.86), (tall * 0.96, r * 0.52), (tall, 0.0)]
        m.rings(x, rng.uniform(-3, 3), shape, [tone(stone[j % 4], rng.uniform(0.92, 1.06)) for j in range(6)], 9, 0.1, seed + k)
        m.box(x + w * 0.0625, 0, -4, r * 0.7, tall * 0.62, 6, tone(stone[2], 0.7))
    return m


@builder("building")
def desert_fort(w=26.0, h=8.5, stone="d49a68", flag="1a7a3a", seed=1):
    """A police fort in the sand: square walls with teeth, corner towers, a pointed gate, a flag, camels' water trough."""
    m = Mesh()
    d = w * 0.8
    for x, z, a, b in ((0, d / 2, w, 1.0), (0, -d / 2, w, 1.0), (-w / 2, 0, 1.0, d), (w / 2, 0, 1.0, d)):
        m.box(x, -0.3, z, a, h * 0.72, b, stone)
        battlements(m, x, h * 0.72 - 0.3, z, a, b, tone(stone, 1.08), 0.7)
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            m.box(x, -0.3, z, 4.6, h, 4.6, tone(stone, 0.95)).box(x, h * 0.6, z, 4.8, 0.3, 4.8, tone(stone, 1.15))
            battlements(m, x, h - 0.3, z, 4.6, 4.6, tone(stone, 1.08), 0.7)
            if z > 0:
                for dx in (-0.9, 0.9):
                    m.box(x + dx, h * 0.66, z + 2.32, 0.4, 1.2, 0.1, "3a241a")
    z = d / 2 + 0.5
    m.box(0, 0, z, 5.4, h * 0.86, 1.0, tone(stone, 1.06)).box(0, 0, z + 0.52, 2.6, 3.0, 0.1, "4a2e1e").plate([(-1.3, 3.0), (1.3, 3.0), (0.8, 4.0), (0, 4.6), (-0.8, 4.0)], z + 0.57, 0.1, "4a2e1e")
    battlements(m, 0, h * 0.86, z, 5.4, 1.0, tone(stone, 1.12), 0.6)
    for k in range(4):
        x = (-0.36, -0.22, 0.22, 0.36)[k] * w
        m.box(x, 2.6, d / 2 + 0.52, 0.7, 1.1, 0.1, "3a241a")
    m.cyl(0, h * 0.86, z, 0.08, 0.06, 6.0, "e8e4d8", 6)
    for j, c in enumerate((flag, "f4f4f0", "1c1c1e")):
        m.quad((0.1, h * 0.86 + 3.9 + 0.65 * j, z), (3.2, h * 0.86 + 3.8 + 0.65 * j, z + 0.3), (3.2, h * 0.86 + 4.45 + 0.65 * j, z + 0.3), (0.1, h * 0.86 + 4.55 + 0.65 * j, z), c)
    m.tris([[(0.1, h * 0.86 + 3.9, z + 0.05), (1.4, h * 0.86 + 4.85, z + 0.2), (0.1, h * 0.86 + 5.85, z + 0.05)]], "d02a2a")
    return m


@builder("building")
def mosaic_church(stone="e0c89c", seed=1):
    """A low basilica with a square bell tower; on the ground before it an old map in coloured tiles."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.3, -9, 11, 6.4, 15, stone)
    tiles(m, 0, 6.1, -9, 11.8, 15.8, 2.6, "b8603c")
    m.plate([(-5.5, 6.1), (5.5, 6.1), (0, 8.7)], -1.45, 0.3, tone(stone, 1.06)).box(0, 0, -1.4, 2.6, 3.4, 0.2, "5a3a24").arch(0, 3.4, -1.4, 2.6, 1.3, 0.4, 0.3, tone(stone, 1.15), 8)
    for x in (-3.4, 3.4):
        pane(m, x, 2.0, -1.45, 1.0, 2.4, "34506a", tone(stone, 1.15), arched=True)
    disc(m, 0, 6.6, -1.3, 0.8, "3a5a8a", 0.12)
    m.box(-7.4, -0.3, -6, 4, 14, 4, stone)
    for y in (4.4, 9.2):
        m.box(-7.4, y, -6, 4.4, 0.3, 4.4, tone(stone, 1.15))
    for turn in range(4):
        one = Mesh()
        pane(one, 0, 10.0, 2.0, 1.6, 2.6, "2c3448", tone(stone, 1.15), arched=True)
        m.add(one, (-7.4, 0, -6), turn * math.pi / 2)
    m.roof(-7.4, 13.7, -6, 4.6, 4.6, 2.0, "b8603c", True).box(-7.4, 15.6, -6, 0.14, 1.5, 0.14, "3a3a3c").box(-7.4, 16.4, -6, 0.8, 0.14, 0.14, "3a3a3c")
    paint = ("c85a3a", "e8b850", "3a7a8a", "f0e4c8", "8a4a5a", "6a9a6a")
    m.box(1, -0.1, 3.2, 12, 0.3, 6.4, tone(stone, 0.9))
    for i in range(16):
        for j in range(8):
            x, z = -4.6 + 0.75 * i, 0.55 + 0.75 * j
            river_ = abs(j - 3.6 - 1.4 * math.sin(i * 0.55)) < 0.9
            c = "3a7a8a" if river_ else "f0e4c8" if rng.random() < 0.5 else paint[int(rng.integers(6))]
            m.box(x, 0.2, z, 0.7, 0.06, 0.7, c)
    return m


@builder("rock")
def salt_pillar(h=17.0, stone="b89a78", salt="f4ece0", seed=1):
    """Lot's Wife: a lone leaning column of salt rock above the Dead Sea cliffs, like a cloaked figure."""
    m = Mesh()
    m.rock(0, -2.2, -2, h * 0.7, stone, 0.42, seed, tone(stone, 1.12), 0.2, 4, 11)
    m.tube([(0, h * 0.18, 0), (0.2, h * 0.42, 0.1), (0, h * 0.62, 0.1), (0.35, h * 0.78, 0.1), (0.3, h * 0.86, 0.15)], [h * 0.115, h * 0.1, h * 0.105, h * 0.06, h * 0.045], stone, 9)
    m.rock(0.3, h * 0.84, 0.15, h * 0.07, tone(stone, 1.1), 1.0, seed + 1, bands=4, sides=9)
    for k in range(4):
        m.tube([(-h * 0.08 + h * 0.055 * k, h * 0.6, h * 0.09), (-h * 0.09 + h * 0.06 * k, h * 0.22, h * 0.1)], [0.16, 0.28], tone(stone, 0.86 + 0.1 * (k % 2)), 5)
    for k in range(8):
        m.rock(math.cos(k * 0.8) * h * 0.5, -0.3, 2 + math.sin(k * 0.8) * 3, 0.7, salt, 0.5, k, bands=2, sides=6)
    return m


@builder("animal")
def ibex(n=3, spread=4.0, coat="a88a64", horn="4a3c30", rock="b08a68", seed=1):
    """Wild goats with great curved ridged horns and beards, standing on rocks."""
    m = Mesh()
    for k in range(n):
        x, big, one = (0 if n == 1 else -spread + 2 * spread * k / (n - 1)), 1.0 if k % 2 == 0 else 0.75, Mesh()
        one.add(quadruped(coat, 1.0, 0.95, 0.42, belly="e8dcc4", ears=0.12))
        nose = max(one.parts, key=lambda p: p[0][..., 2].max())[0].reshape(-1, 3)
        top = np.concatenate([p[0].reshape(-1, 3) for p in one.parts])
        front = top[top[:, 2] > top[:, 2].max() - 0.5]
        hx = np.array([0, front[:, 1].max() - 0.06, float(np.median(front[:, 2]))])
        for s in (-1, 1):
            arc = [hx + [s * (0.06 + 0.05 * t), 0.75 * big * math.sin(2.5 * t), -0.8 * big * (1 - math.cos(2.5 * t)) * 0.62] for t in np.linspace(0, 1, 8)]
            one.tube(arc, [0.075 - 0.007 * j for j in range(8)], horn, 5)
            for j in range(1, 7):
                one.ball(*arc[j], 0.078 - 0.006 * j, tone(horn, 1.35), 5)
        one.rod((0, nose[:, 1].min() + 0.02, nose[:, 2].max() - 0.12), (0, nose[:, 1].min() - 0.2, nose[:, 2].max() - 0.16), 0.05, 0.0, tone(coat, 0.55), 5)
        lift = 0.0
        if rock:
            m.rock(x, -0.4, 0, 1.35, rock, 0.55 + 0.12 * (k % 2), seed + k, tone(rock, 1.12), 0.12, 3, 9)
            lift = 1.35 * 2 * (0.55 + 0.12 * (k % 2)) - 0.62
        m.add(one, (x, lift, 0), (0.7, -0.8, 1.9)[k % 3], big)
    return m


@builder("rock")
def salt_mushrooms(n=9, spread=9.0, salt="f8f4ec", water="4ab8c0", seed=1):
    """White salt grown into mushrooms and beads in turquoise shallows."""
    m, rng = Mesh(), rng_of(seed)
    m.prism(ring(16, spread * 1.15, 5.0), -0.3, 0.1, water)
    for k in range(n):
        x, z, r = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-3, 3), rng.uniform(0.6, 1.2)
        m.rings(x, z, [(0, r * 0.55), (r * 0.35, r * 0.4), (r * 0.6, r * 0.95), (r * 0.85, r * 1.0), (r * 1.08, r * 0.55), (r * 1.15, 0.0)], [tone(salt, 0.86), tone(salt, 0.92), salt, salt, salt], 10, 0.12, k)
        for j in range(4):
            a = rng.uniform(0, TURN)
            m.ball(x + math.cos(a) * r * 1.35, 0.12, z + math.sin(a) * r * 1.35, r * rng.uniform(0.18, 0.32), salt, 6, 0.7)
    return m


@builder("people")
def floating_bather(n=2, water="4ab8c0", seed=1):
    """People lying back on the Dead Sea reading the paper, toes and heads out of the water."""
    m = Mesh()
    m.prism(ring(14, 3.0 * n, 3.4), -0.3, 0.12, water)
    for k in range(n):
        one, skin = Mesh(), ("e0b088", "b87a50", "d89a70")[k % 3]
        suit = ("e8402a", "2a6ac0", "f0b820")[k % 3]
        one.tube([(0, 0.18, 0.35), (0, 0.22, 0.0), (0, 0.2, -0.4)], [0.16, 0.25, 0.2], suit, 8).ball(0, 0.42, 0.62, 0.15, skin, 8).ball(0, 0.47, 0.68, 0.15, "3a2a20", 7, 0.9)
        for s in (-1, 1):
            one.tube([(s * 0.1, 0.16, -0.4), (s * 0.13, 0.2, -0.85), (s * 0.12, 0.22, -1.25)], [0.1, 0.075, 0.05], skin, 6).ball(s * 0.12, 0.32, -1.28, 0.07, skin, 5)
            one.tube([(s * 0.23, 0.28, 0.25), (s * 0.36, 0.5, 0.05), (s * 0.27, 0.72, 0.02)], [0.06, 0.05, 0.045], skin, 5)
            one.quad((0, 0.55, -0.04), (s * 0.36, 0.55, 0.06), (s * 0.36, 1.0, 0.06), (0, 1.0, -0.04), "f4f0e4").quad((s * 0.36, 0.55, 0.06), (0, 0.55, -0.04), (0, 1.0, -0.04), (s * 0.36, 1.0, 0.06), "e8e0cc")
            for j in range(3):
                one.box(s * 0.18, 0.64 + 0.11 * j, 0.05, 0.22, 0.03, 0.03, "4a4a4c", s * -0.27)
        m.add(one, ((k - (n - 1) / 2) * 3.4, 0, 0.5 * (-1) ** k), 0.9 - 1.3 * k, 1.15)
    return m


@builder("building")
def terrace_resort(wall="e8d0a4", trim="f8f0dc", seed=1):
    """A low resort stepping down to the water: arched rooms, palms, a pool with a blue edge."""
    from plants import palm
    m = Mesh()
    for k in range(3):
        y, z, w = 3.4 * (2 - k), -13 + 5 * k, 34 - 5 * (k % 2)
        m.box((k % 2) * 2 - 1, -0.3, z, w, y + 3.7, 6, tone(wall, 0.94 + 0.05 * k)).box((k % 2) * 2 - 1, y + 3.3, z, w + 0.6, 0.4, 6.6, trim)
        for j in range(int(w / 3.4)):
            x = (k % 2) * 2 - 1 - w / 2 + 2.0 + 3.4 * j
            m.box(x, y + 0.2, z + 3.0, 2.2, 2.0, 0.14, "3a4a5a").arch(x, y + 2.2, z + 3.0, 2.2, 0.7, 0.25, 0.3, trim, 6).box(x, y + 0.2, z + 3.5, 2.4, 0.7, 0.12, trim)
    m.box(0, -0.2, 6, 30, 0.6, 7, trim).box(0, 0.38, 6, 27, 0.08, 5, "38b8d0")
    for x, h in ((-16.5, 8), (16.5, 9), (-7, 7), (8, 8)):
        m.add(palm(h, kind="date", seed=int(h)), (x, 0, 2.6 if abs(x) < 10 else 5))
    for k, x in enumerate((-11, 0, 11)):
        m.cyl(x, 0.3, 10, 0.05, 0.05, 2.3, trim, 5).rings(x, 10, [(2.2, 1.5), (2.8, 0)], ("f8f0dc", "38a0b8", "f8f0dc")[k], 8)
    return m


# ---------------------------------------------------------------- Türkiye

TUFF = "e4d0a8"


@builder("rock")
def castle_rock(h=48.0, stone=TUFF, seed=1):
    """Uchisar: a great knob of soft rock riddled with windows and doors, houses crowding its foot, a flag on top."""
    m, rng = Mesh(), rng_of(seed)
    r = h * 0.42
    shape = [(-1, r * 1.3), (h * 0.2, r * 1.12), (h * 0.42, r * 0.86), (h * 0.62, r * 0.62), (h * 0.8, r * 0.44), (h * 0.93, r * 0.3), (h, r * 0.12)]
    m.rings(0, 0, shape, [tone(stone, k) for k in (0.88, 0.94, 1.0, 1.04, 1.0, 1.08)], 12, 0.13, seed)
    m.rings(r * 0.75, 2, [(-1, r * 0.75), (h * 0.3, r * 0.5), (h * 0.5, r * 0.3), (h * 0.6, 0)], tone(stone, 0.96), 9, 0.14, seed + 1)
    for k in range(46):
        a, f = rng.uniform(-1.35, 1.35), rng.uniform(0.14, 0.9)
        out = float(np.interp(f * h, [s[0] for s in shape], [s[1] for s in shape])) * 0.98
        s = rng.uniform(0.7, 1.3)
        m.box(math.sin(a) * out, h * f, math.cos(a) * out, s, s * 1.35, 1.2, "4a3828", a)
    for k in range(15):
        a = -1.5 + 0.215 * k
        out = r * (1.32 + 0.16 * (k % 3))
        w = rng.uniform(4, 6)
        m.add(house(w, 5, 4 + rng.uniform(0, 2.5), tone("ecdab4", rng.uniform(0.92, 1.05)), "c8a878", "flat" if k % 3 else "gable", 1, "5a3a24", "34465a", seed=k), (math.sin(a) * out, h * 0.02 * (2 - k % 3), math.cos(a) * out * 0.9), a)
    return m.cyl(0, h, 0, 0.12, 0.1, 6, "e8e8e4", 5).quad((0.1, h + 3.4, 0), (4.2, h + 3.2, 0.4), (4.2, h + 5.8, 0.4), (0.1, h + 6, 0), "d82028")


@builder("building")
def cave_rooms(stone=TUFF, levels=3, seed=1):
    """A hotel cut into cones of tuff: arched doors, terraces on stone arches, stairs, lamps and carpets."""
    m = Mesh()
    for k, (x, h, r) in enumerate(((-9.5, 15, 5.2), (0.5, 19, 6.4), (10.5, 13, 5.0))):
        m.rings(x, -6, [(-1, r * 1.12), (h * 0.4, r * 0.95), (h * 0.7, r * 0.6), (h * 0.9, r * 0.25), (h, 0)], [tone(stone, j) for j in (0.92, 1.0, 1.05, 1.08)], 10, 0.1, seed + k)
        for j in range(3):
            pane(m, x + (-1.6, 1.4, 0)[j], (h * 0.36, h * 0.4, h * 0.58)[j], -6 + r * (0.93, 0.9, 0.72)[j], 1.0, 1.4, "5a3a28", tone(stone, 1.2), arched=True)
    for lv in range(levels):
        y, z, w = 3.2 * (levels - 1 - lv), -3.4 + 3.6 * lv, 24 - 3 * (lv % 2)
        m.box(0, -0.4, z, w, y + 3.5, 3.8, tone(stone, 0.9 + 0.06 * lv)).box(0, y + 3.0, z + 0.2, w + 0.4, 0.3, 4.4, tone(stone, 1.15))
        for j in range(int(w / 4)):
            x = -w / 2 + 2.2 + 4 * j
            m.box(x, y, z + 1.9, 1.6, 1.7, 0.12, "6a4028" if (j + lv) % 2 else "34506a").arch(x, y + 1.7, z + 1.9, 1.6, 0.8, 0.3, 0.24, tone(stone, 1.2), 7)
            disc(m, x, y + 1.7, z + 1.9, 0.8, "6a4028" if (j + lv) % 2 else "34506a", 0.12, 12)
            if (j + lv) % 2:
                m.box(x + 2, y + 3.3, z + 2.2, 1.6, 0.9, 0.12, ("c83a3a", "e8a030", "3a5a9a")[j % 3])
    return m


@builder("furniture")
def pottery_tree(n=26, h=5.0, clay=("b8643c", "c87a4c", "a05030", "3a6aa8"), seed=1):
    """A bare tree hung with clay jars, more of them heaped round its foot: how Cappadocia sells pots."""
    m, rng = Mesh(), rng_of(seed)
    m.tube([(0, -0.2, 0), (0.1, h * 0.3, 0), (0, h * 0.5, 0)], [0.26, 0.2, 0.16], "6a5240", 7)

    def jar(x, y, z, r):
        c = clay[int(rng.integers(len(clay)))]
        m.rings(x, z, [(y, r * 0.4), (y + r * 0.7, r), (y + r * 1.4, r * 0.75), (y + r * 1.8, r * 0.36), (y + r * 2.1, r * 0.5)], [c, tone(c, 1.12), c, tone(c, 0.85)], 8)
    for k in range(9):
        a, out = k * 2.4, h * rng.uniform(0.22, 0.42)
        tip = np.array([math.cos(a) * out, h * rng.uniform(0.62, 0.98), math.sin(a) * out * 0.8])
        m.tube([(0, h * 0.46, 0), tip * [0.5, 0.86, 0.5], tip], [0.11, 0.07, 0.03], "6a5240", 5)
        for f in (0.98, 0.6):
            p = tip * [f, 0.86 + 0.14 * f, f]
            m.rod(p, p - [0, 0.35, 0], 0.012, 0.012, "3a3028", 3)
            jar(p[0], p[1] - 0.35 - 0.44, p[2], 0.21)
    for k in range(n - 18):
        jar(rng.uniform(-2.6, 2.6), 0, rng.uniform(0.6, 2.2), rng.uniform(0.26, 0.42))
    return m


@builder("rock")
def fairy_chimneys(n=5, h=16.0, spread=14.0, stone=TUFF, cap="6a5a50", heads=1, windows=True, seed=1):
    """Slim cones of pale tuff, each under its cap of dark basalt; `heads` 3 gives Pasabag's many-headed ones."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-4, 3), h * rng.uniform(0.6, 1.0)
        many = heads if k % 2 == 0 else 1
        r = tall * (0.17 if many == 1 else 0.23)
        neck = 0.8 if many == 1 else 0.55
        m.rings(x, z, [(-0.6, r * 1.35), (tall * 0.2, r * 1.05), (tall * neck * 0.7, r * 0.8), (tall * neck, r * (0.42 if many == 1 else 0.75))], [tone(stone, 0.88), stone, tone(stone, 1.07)], 10, 0.07, seed + k)
        for j in range(many):
            a = j * TURN / many
            u, v = x + (r * 0.5 * math.cos(a) if many > 1 else 0), z + (r * 0.5 * math.sin(a) if many > 1 else 0)
            q = r * (0.42 if many == 1 else 0.36)
            top = tall * (0.84 if many == 1 else rng.uniform(0.74, 0.86))
            m.rings(u, v, [(tall * neck * 0.92, q * 1.1), (top, q * 0.8)], tone(stone, 1.08), 8, 0.05, j)
            m.rings(u, v, [(top - 0.1, q * 0.9), (top + tall * 0.02, q * 1.65), (top + tall * 0.08, q * 1.4), (top + tall * 0.17, 0.0)], [tone(cap, 0.75), cap, tone(cap, 1.12)], 8, 0.12, seed + j)
        if windows and k % 2 == 0:
            for j in range(3):
                m.box(x + (-0.3, 0.3, 0.0)[j] * r, tall * (0.12, 0.3, 0.42)[j], z + r * (1.12, 0.98, 0.86)[j], 0.7, 1.05, 0.5, "4a3828")
    return m


@builder("building")
def carved_church(stone=TUFF, paint=("a83a2c", "3a5a8a", "e0b050"), seed=1):
    """A Byzantine church cut into a cone: blind arches and a dome's curve in relief, painted saints within."""
    m = Mesh()
    m.rings(0, -5, [(-1, 9.5), (5, 8.6), (10, 6.4), (14, 3.6), (17, 0)], [tone(stone, k) for k in (0.9, 1.0, 1.05, 1.1)], 12, 0.1, seed)
    m.box(0, -0.2, 1.2, 10.4, 8.4, 3.4, stone).box(0, 8.1, 1.3, 11, 0.4, 3.8, tone(stone, 1.15))
    z = 2.92
    for k in range(3):
        x = (k - 1) * 3.2
        m.box(x, 0, z, 2.2, 3.4, 0.14, "4a3428" if k == 1 else tone(stone, 0.72)).arch(x, 3.4, z, 2.2, 1.1, 0.35, 0.3, tone(stone, 1.2), 9)
        disc(m, x, 3.4, z, 1.1, "4a3428" if k == 1 else paint[k % 3], 0.14, 14)
        if k != 1:
            m.plate([(x - 0.55, 0.6), (x + 0.55, 0.6), (x + 0.3, 2.7), (x - 0.3, 2.7)], z + 0.1, 0.08, paint[(k + 1) % 3])
            disc(m, x, 3.05, z + 0.1, 0.5, paint[2], 0.08, 12)
            disc(m, x, 3.05, z + 0.16, 0.27, "e0b088", 0.08, 10)
    for k in range(7):
        x = (k - 3) * 1.4
        m.arch(x, 6.2, z, 1.0, 0.5, 0.2, 0.24, paint[0] if k % 2 else tone(stone, 1.2), 5).box(x, 5.2, z, 0.8, 1.0, 0.1, tone(stone, 0.75))
    return m.plate([(0.14, 9.2), (-0.14, 9.2), (-0.14, 11), (0.14, 11)], 2.2, 0.2, "5a4a3a").box(0, 10.2, 2.1, 1.0, 0.24, 0.2, "5a4a3a")


@builder("vehicle")
def quad_bikes(n=3, spread=4.0, colours=("d82a28", "2a6ac0", "f0b020"), riders=True, seed=1):
    """Quad bikes with fat tyres, their riders in scarves and goggles."""
    m = Mesh()
    for k in range(n):
        one, c = Mesh(), colours[k % len(colours)]
        for s in (-1, 1):
            for z in (-0.62, 0.66):
                one.rod((s * 0.42, 0.32, z), (s * 0.7, 0.32, z), 0.32, 0.32, "1c1c1e", 11).rod((s * 0.68, 0.32, z), (s * 0.73, 0.32, z), 0.15, 0.15, "b8bcc0", 8)
                one.tube([(s * 0.56, 0.62, z - 0.38), (s * 0.56, 0.76, z), (s * 0.56, 0.62, z + 0.38)], [0.12, 0.16, 0.12], c, 6)
        one.bevel_box(0, 0.4, 0, 0.5, 0.35, 1.5, "2a2a2c").tube([(0, 0.78, 0.95), (0, 0.9, 0.4), (0, 0.8, 0.0)], [0.14, 0.2, 0.16], c, 7).bevel_box(0, 0.76, -0.4, 0.36, 0.16, 0.75, "1c1c1e")
        one.rod((0, 0.85, 0.5), (0, 1.15, 0.36), 0.04, 0.04, "2a2a2c", 5).rod((-0.4, 1.15, 0.33), (0.4, 1.15, 0.33), 0.03, 0.03, "2a2a2c", 5).ball(0, 0.78, 1.08, 0.1, "fff0b8", 7)
        for z in (-0.95, 0.98):
            one.box(0, 0.86, z, 0.9, 0.04, 0.4, "3a3a3c")
        if riders:
            person(one, 0, 0.92, -0.3, ("f4f0e4", "3a4a5a", "c85a2a")[k % 3], "3a3428", 0.92, pose="ride")
            one.ball(0, 1.68, -0.29, 0.165, ("f4f4f0", "1c1c1e", "e8402a")[k % 3], 8)
        m.add(one, ((k - (n - 1) / 2) * spread, 0, 1.2 * (k % 2)), 0.5)
    return m


@builder("building")
def bowl_theatre(r=34.0, stone="d8ccb0", hill="8a9058", seed=1):
    """An ancient theatre: half rings of stone seats in a hillside, stairs between them, a broken stage wall."""
    m = Mesh()
    tiers, wedges = 9, 12
    inner = r * 0.3
    angle = lambda k: math.pi * (1.0 - 1.08 * k / wedges) + 0.125
    for t in range(tiers):
        a, b = inner + (r - inner) * t / tiers, inner + (r - inner) * (t + 1) / tiers
        y0, y1 = r * 0.44 * t / tiers, r * 0.44 * (t + 1) / tiers
        for k in range(wedges):
            p, q = angle(k), angle(k + 1)
            at = lambda rad, w, y: (rad * math.cos(w), y, -rad * math.sin(w))
            c = tone(stone, 0.92 + 0.05 * ((t + k) % 3))
            m.solid([[at(a, p, y0), at(a, q, y0), at(a, q, y1)], [at(a, p, y0), at(a, q, y1), at(a, p, y1)]], at(b * 1.4, (p + q) / 2, 0), tone(c, 0.82))
            m.solid([[at(a, p, y1), at(a, q, y1), at(b, q, y1)], [at(a, p, y1), at(b, q, y1), at(b, p, y1)]], (0, -100, 0), c)
            if t == tiers - 1:
                m.solid([[at(b, p, y1), at(b, q, y1), at(b * 1.35, q, -1)], [at(b, p, y1), at(b * 1.35, q, -1), at(b * 1.35, p, -1)]], (0, 0, 0), hill)
        for k in range(0, wedges + 1, 3):
            w = angle(k)
            m.box((a + b) / 2 * math.cos(w), y0, -(a + b) / 2 * math.sin(w), (b - a) * 0.95, (y1 - y0) * 1.12, 0.9, tone(stone, 1.15), w)
    m.prism([(inner * math.cos(angle(k)), -inner * math.sin(angle(k))) for k in range(wedges + 1)] + [(inner * 0.95, 3), (-inner * 0.95, 3)], -0.4, 0.15, tone(stone, 1.06))
    z = 6.0
    m.box(0, -0.3, z, r * 1.1, 2.2, 3.4, tone(stone, 0.95))
    heights = (5.5, 7.5, 7.5, 4.5, 7.0, 7.0, 3.5)
    for k, h in enumerate(heights):
        x = (k - 3) * r * 0.155
        m.cyl(x, 1.9, z + 0.8, 0.5, 0.44, h - 0.8, stone, 9).box(x, 1.9 + h - 0.8, z + 0.8, 1.3, 0.5, 1.3, tone(stone, 1.12))
    for a, b in ((1, 2), (4, 5)):
        m.box(((a + b) / 2 - 3) * r * 0.155, 9.1, z + 0.8, r * 0.19, 1.0, 1.5, tone(stone, 1.06))
    return m


@builder("monument")
def sarcophagi(n=4, spread=4.5, stone="cfc4ac", seed=1):
    """Stone coffins with pitched lids and carved garlands on worn plinths, one split open, grass round them."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, one, c = (k - (n - 1) / 2) * spread, 1.5 * (k % 2) - 0.8, Mesh(), tone(stone, rng.uniform(0.86, 1.08))
        one.bevel_box(0, -0.2, 0, 3.0, 0.7, 1.7, tone(c, 0.82)).bevel_box(0, 0.5, 0, 2.6, 1.2, 1.35, c)
        for j in (-0.75, 0, 0.75):
            one.tube([(j - 0.36, 1.42, 0.72), (j, 1.08, 0.78), (j + 0.36, 1.42, 0.72)], 0.08, tone(c, 1.15), 5).ball(j, 1.42, 0.7, 0.13, tone(c, 0.85), 6)
        lid = Mesh()
        lid.box(0, 0, 0, 2.8, 0.2, 1.55, tone(c, 1.06)).roof(0, 0.2, 0, 2.8, 1.55, 0.65, tone(c, 1.0))
        for sx in (-1.3, 1.3):
            for sz in (-0.68, 0.68):
                lid.prism([(sx - 0.18, sz - 0.12), (sx + 0.18, sz - 0.12), (sx + 0.18, sz + 0.12), (sx - 0.18, sz + 0.12)], 0.15, 0.6, tone(c, 1.12), inset=0.3)
        one.add(lid, (0.5 if k == 1 else 0, 1.7, 0.25 if k == 1 else 0), 0.3 if k == 1 else 0)
        m.add(one, (x, 0, z), rng.uniform(-0.3, 0.3), rng.uniform(0.9, 1.1))
        for j in range(5):
            m.rod((x + rng.uniform(-1.8, 1.8), -0.1, z + rng.uniform(0.9, 1.6)), (x + rng.uniform(-1.8, 1.8), 0.6, z + 1.4), 0.07, 0.0, "9aa050", 3)
    return m


@builder("vehicle")
def paragliders(n=4, y=35.0, spread=40.0, colours=("e83a3a", "f0b820", "3a9ad8", "5ab84a", "e86ab0"), seed=1):
    """Paragliders under curved wings of cells in two colours, a pilot in a harness far below on thin lines."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        one, c, d = Mesh(), colours[k % len(colours)], colours[(k + 2) % len(colours)]
        cells = 12
        at = lambda t: np.array([4.6 * math.sin(t), 2.3 * math.cos(t), 0.0])
        for j in range(cells):
            a, b = -1.2 + 2.4 * j / cells, -1.2 + 2.4 * (j + 1) / cells
            p, q = at(a), at(b)
            wide = lambda t: 1.35 * (1 - 0.42 * abs(t / 1.2) ** 2)
            f0, f1 = p + [0, 0, wide(a) * 0.6], q + [0, 0, wide(b) * 0.6]
            b0, b1 = p - [0, 0.1, wide(a)], q - [0, 0.1, wide(b)]
            up = np.array([0, 0.34, 0.1])
            colour = c if (j // 2) % 2 == 0 else d
            one.solid([[f0, f1, f1 + up], [f0, f1 + up, f0 + up], [f0 + up, f1 + up, b1], [f0 + up, b1, b0]], (0, 0, 0), colour).solid([[f0, f1, b1], [f0, b1, b0]], (0, 9, 0), tone(colour, 0.7))
            if j % 3 == 0:
                one.rod(p, (0.2 * np.sign(p[0]), -4.6, 0), 0.02, 0.02, "3a3a40", 3)
        person(one, 0, -5.8, 0, d, "2a2c34", 1.0, pose="sit")
        one.bevel_box(0, -5.75, -0.22, 0.6, 0.75, 0.4, "24262c").ball(0, -4.72, 0.02, 0.16, c, 7)
        m.add(one, ((k - (n - 1) / 2) * 2 * spread / max(n, 1), y * rng.uniform(0.7, 1.1), rng.uniform(-12, 12)), rng.uniform(-0.8, 0.8))
    return m


@builder("structure")
def strait_bridge(length=230.0, h=52.0, steel="c4ccd4", glow="7a5ae8", water="1a3a5a", seed=1):
    """The great suspension bridge between two continents: tall steel portals, long cables lit violet, water below."""
    m = Mesh()
    deck = h * 0.36
    m.box(0, -0.6, 0, length, 0.6, 60, water).box(0, deck, 0, length, 1.3, 11, tone(steel, 0.8))
    towers = (-length * 0.29, length * 0.29)
    for x in towers:
        for z in (-5.8, 5.8):
            m.prism([(x - 2.0, z - 1.5), (x + 2.0, z - 1.5), (x + 2.0, z + 1.5), (x - 2.0, z + 1.5)], -1, h, steel, inset=0.7)
        for y in (deck - 2.4, h * 0.66, h - 2.6):
            m.box(x, y, 0, 2.2, 2.2, 11, tone(steel, 1.08))
        m.prism(ring(10, 6, 10, x), -1, 1.2, "8a8c8e").ball(x, h + 0.6, 5.8, 0.6, "ff4040", 6).ball(x, h + 0.6, -5.8, 0.6, "ff4040", 6)
    for z in (-5.8, 5.8):
        main = [(towers[0] + (towers[1] - towers[0]) * t, deck + 2.4 + (h - deck - 2.4) * (2 * t - 1) ** 2, z) for t in np.linspace(0, 1, 19)]
        m.tube(main, 0.42, glow, 5)
        for p in main[1:-1]:
            m.rod(p, (p[0], deck + 1.2, z), 0.12, 0.12, blend(glow, "ffffff", 0.3), 4)
        for s, x in ((-1, towers[0]), (1, towers[1])):
            m.tube([(x, h, z), (s * length * 0.4, h * 0.62, z), (s * length * 0.5, deck + 1.2, z)], 0.42, glow, 5)
        for k in range(24):
            m.ball(-length / 2 + length * (k + 0.5) / 24, deck + 1.6, z * 0.97, 0.36, "ffd870", 5)
    return m


# ---------------------------------------------------------------- Kyrgyzstan

@builder("vehicle")
def honey_trailer(paint="3a8a5a", seed=1):
    """A beekeeper's wagon of coloured hives stacked in its side, a table of golden jars before it."""
    m, rng = Mesh(), rng_of(seed)
    for x in (-2.2, 2.2):
        for z in (-1.1, 1.1):
            wheel(m, x, 0.5, z - 0.6, 0.5, 0.26)
    m.box(0, 0.7, -0.6, 7.2, 0.3, 2.4, "4a4a4c").box(0, 1.0, -1.3, 7.0, 2.7, 0.8, paint)
    for k in range(7):
        for j in range(3):
            c = ("e8c040", "3a7ac0", "f4f0e4", "d85a3a", "5aa060")[int(rng.integers(5))]
            x, y = -3.0 + k, 1.05 + 0.86 * j
            m.bevel_box(x, y, -0.4, 0.92, 0.8, 1.1, c, 0.04).box(x, y + 0.12, 0.17, 0.5, 0.09, 0.05, "2a2420").box(x, y + 0.04, 0.24, 0.6, 0.05, 0.2, tone(c, 0.75))
    m.quad((-3.8, 3.75, 0.7), (3.8, 3.75, 0.7), (3.8, 4.1, -1.9), (-3.8, 4.1, -1.9), "c8ccd0").box(0, 3.62, -0.6, 7.4, 0.12, 2.5, "8a8c90")
    m.box(0.4, 0.7, 2.6, 3.4, 0.08, 0.9, "f4f0e4")
    for x in (-1.1, 1.9):
        m.box(x, 0, 2.6, 0.08, 0.72, 0.7, "8a6440")
    for k in range(9):
        x, z = -1.0 + 0.36 * k, 2.45 + 0.3 * (k % 2)
        m.cyl(x, 0.78, z, 0.13, 0.13, 0.3, ("f0a818", "e08a10", "f8c840")[k % 3], 8).cyl(x, 1.08, z, 0.14, 0.14, 0.06, "f4f4f0", 8)
    m.box(-2.6, 0, 2.7, 1.5, 1.7, 0.1, "8a6440").box(-2.6, 0.7, 2.76, 1.3, 0.9, 0.05, "f8e8b0")
    write(m, "HONEY", -2.6, 1.05, 2.8, 0.26, "a05010")
    return person(m, 2.9, 0, 1.9, "e8e4d4", "4a5a3a", hat="f4f0e0", brim=0.35)


@builder("furniture")
def mosaic_stop(kind="hat", seed=1):
    """A Soviet-era bus stop in the steppe covered in mosaic. kind: hat (a giant felt hat) or wave."""
    m, rng = Mesh(), rng_of(seed)
    tile = ("d84a3a", "f0b830", "3a7ab8", "f4f0e4", "3a9a7a")
    m.box(0, -0.2, 0, 7, 0.4, 4, "a8a49a")
    if kind == "hat":
        for k in range(5):
            a = math.pi * 0.2 + math.pi * 0.15 * k + math.pi
            m.box(2.4 * math.cos(a), 0.2, 1.5 * math.sin(a) + 0.2, 1.7, 2.4, 0.24, tile[k % 5], -a - math.pi / 2)
        m.cyl(0, 2.5, 0, 3.3, 3.5, 0.34, "f4f0e4", 16).rings(0, 0, [(2.84, 2.5), (3.7, 2.05), (4.9, 1.3), (5.9, 0.4), (6.1, 0.0)], ["f8f4ea", "f4f0e4", "f8f4ea", "f4f0e4"], 14)
        for k in range(8):
            a = k * math.pi / 4
            m.tube([(2.42 * math.cos(a), 3.0, 2.42 * math.sin(a)), (1.98 * math.cos(a), 3.85, 1.98 * math.sin(a)), (1.24 * math.cos(a), 5.0, 1.24 * math.sin(a))], [0.12, 0.09, 0.04], "2a2a30", 4)
        m.cyl(0, 6.0, 0, 0.12, 0.03, 0.8, "d84a3a", 6)
        for s in (-1, 1):
            m.cyl(s * 2.7, 0.2, 1.1, 0.14, 0.14, 2.4, "f4f0e4", 8)
    else:
        for s in (-1, 1):
            m.box(s * 3.0, 0.2, 0, 0.3, 2.8, 3.0, tile[2])
        m.box(0, 0.2, -1.4, 6, 2.8, 0.3, "f4f0e4")
        for i in range(12):
            for j in range(6):
                m.box(-2.7 + 0.49 * i, 0.35 + 0.44 * j, -1.22, 0.42, 0.38, 0.06, tile[2] if j < 2 + 1.5 * math.sin(i * 0.8) else tile[1] if (i - 8) ** 2 + (j - 4) ** 2 < 3 else tile[int(rng.integers(2)) + 3])
        for k in range(6):
            a, b = -3.6 + 1.2 * k, -2.4 + 1.2 * k
            ya, yb = 3.0 + 0.4 * abs(math.sin(k * 1.57)), 3.0 + 0.4 * abs(math.sin((k + 1) * 1.57))
            m.solid([[(a, ya, -2), (b, yb, -2), (b, yb, 2)], [(a, ya, -2), (b, yb, 2), (a, ya, 2)]], (0, 0, 0), tile[0]).solid([[(a, ya - 0.2, -2), (b, yb - 0.2, -2), (b, yb - 0.2, 2)], [(a, ya - 0.2, -2), (b, yb - 0.2, 2), (a, ya - 0.2, 2)]], (0, 9, 0), "c8c0b0")
            m.solid([[(a, ya, 2), (b, yb, 2), (b, yb - 0.2, 2)], [(a, ya, 2), (b, yb - 0.2, 2), (a, ya - 0.2, 2)]], (0, 3, 0), tile[1])
    return m.box(0, 0.6, -0.5, 3.6, 0.12, 0.6, "8a6440").box(-1.4, 0.2, -0.5, 0.14, 0.4, 0.5, "8a8478").box(1.4, 0.2, -0.5, 0.14, 0.4, 0.5, "8a8478")


@builder("people")
def eagle_hunter(horse="5a3a28", coat="7a3a2a", seed=1):
    """A horseman in a fur hat, a golden eagle with open wings on his raised glove."""
    m = rider(horse, coat, "4a3424", seed=seed, h=1.5)
    y = 2.35
    m.tube([(0.24, y + 0.15, 0.05), (0.62, y + 0.1, 0.25), (0.88, y + 0.35, 0.35)], [0.09, 0.08, 0.1], "8a5a34", 6)
    e = np.array([0.9, y + 0.45, 0.35])
    m.tube([e + [0, 0.0, -0.22], e + [0, 0.12, -0.05], e + [0, 0.34, 0.06], e + [0, 0.5, 0.1]], [0.05, 0.13, 0.12, 0.08], "4a3020", 7).ball(*(e + [0, 0.55, 0.12]), 0.09, "c89a50", 6).rod(e + [0, 0.54, 0.18], e + [0, 0.48, 0.3], 0.04, 0.0, "e8b830", 5)
    for s in (-1, 1):
        a, b, c = e + [s * 0.1, 0.3, 0.02], e + [s * 0.7, 0.72, -0.08], e + [s * 1.25, 0.55, -0.2]
        for f in (1, -1):
            for t, col in (([a, b, a - [0, 0.32, 0.05]], "5a3a26"), ([b, c, a - [0, 0.32, 0.05]], "4a3020"), ([b, c, b - [0, 0.4, 0.05]], "6a4830")):
                m.tris([t[::f]], col)
        for j in range(4):
            tip = c + [s * 0.12, -0.12 * j + 0.05, 0]
            m.rod(c * (1 - 0.1 * j) + b * 0.1 * j, tip, 0.04, 0.0, "2a1c14", 3)
    return m


@builder("monument")
def epic_rider(h=17.0, bronze="5a6a5a", stone="b0a898", seed=1):
    """The hero of the Kyrgyz epic: a rearing bronze horse, the rider in a pointed helmet, flag lance raised."""
    m = Mesh()
    p = h * 0.45
    m.prism([(-3.4, -2.6), (3.4, -2.6), (3.4, 2.6), (-3.4, 2.6)], -0.3, 1.0, tone(stone, 0.85)).prism([(-2.2, -1.6), (2.2, -1.6), (2.2, 1.6), (-2.2, 1.6)], 1.0, p, stone, inset=0.8).box(0, p, 0, 4.4, 0.5, 3.2, tone(stone, 1.12))
    u, o = (h - p) / 7.2, np.array([0, p + 0.5, 0])
    q = lambda x, y, z: o + np.array([x, y, z]) * u  # the horse faces +x
    m.tube([q(-1.5, 1.7, 0), q(-0.7, 2.3, 0), q(0.4, 3.1, 0), q(0.9, 3.5, 0)], [0.62 * u, 0.72 * u, 0.68 * u, 0.5 * u], bronze, 9)
    m.tube([q(0.8, 3.5, 0), q(1.4, 4.3, 0), q(1.6, 4.9, 0)], [0.5 * u, 0.34 * u, 0.27 * u], bronze, 8).tube([q(1.5, 5.0, 0), q(2.1, 4.8, 0), q(2.5, 4.5, 0)], [0.27 * u, 0.22 * u, 0.13 * u], bronze, 7)
    m.tube([q(0.7, 4.0, 0), q(1.1, 4.8, 0), q(1.4, 5.3, 0)], [0.2 * u, 0.22 * u, 0.06 * u], tone(bronze, 0.75), 6).tube([q(-1.9, 2.0, 0), q(-2.7, 1.8, 0), q(-3.0, 0.8, 0)], [0.16 * u, 0.26 * u, 0.06 * u], tone(bronze, 0.75), 6)
    for s in (-1, 1):
        m.tube([q(-1.4, 1.7, 0.35 * s), q(-1.0, 0.95, 0.42 * s), q(-1.6, 0.5, 0.42 * s), q(-1.45, 0.0, 0.42 * s)], [0.42 * u, 0.24 * u, 0.15 * u, 0.17 * u], bronze, 7)
        m.tube([q(0.8, 3.2, 0.35 * s), q(1.7, 3.3 - 0.2 * s, 0.4 * s), q(1.9, 2.6 - 0.2 * s, 0.4 * s), q(1.6, 2.3 - 0.2 * s, 0.4 * s)], [0.3 * u, 0.2 * u, 0.13 * u, 0.14 * u], bronze, 6)
        m.tube([q(-0.1, 3.5, 0.3 * s), q(0.55, 3.0, 0.75 * s), q(0.35, 2.1, 0.8 * s)], [0.26 * u, 0.2 * u, 0.13 * u], tone(bronze, 1.15), 6)
        m.tris([[q(1.5, 5.15, 0.08 * s), q(1.65, 5.15, 0.2 * s), q(1.6, 5.5, 0.14 * s)][::s]], bronze)
    m.tube([q(-0.2, 3.5, 0), q(-0.15, 4.3, 0), q(-0.05, 5.0, 0)], [0.4 * u, 0.42 * u, 0.3 * u], tone(bronze, 1.15), 8).ball(*q(0.0, 5.45, 0), 0.3 * u, tone(bronze, 1.25), 8).cyl(*q(0.0, 5.55, 0), 0.34 * u, 0.0, 0.8 * u, tone(bronze, 0.9), 8)
    m.tube([q(-0.1, 4.85, 0.35), q(0.4, 5.1, 0.7), q(0.7, 5.7, 0.75)], [0.17 * u, 0.13 * u, 0.1 * u], tone(bronze, 1.15), 6).rod(q(0.4, 3.0, 0.75), q(1.1, 7.6, 0.75), 0.07 * u, 0.05 * u, tone(bronze, 0.8), 5)
    m.solid([[q(0.95, 6.6, 0.75), q(1.08, 7.4, 0.75), q(-0.4, 7.2, 0.95)], [q(0.95, 6.6, 0.75), q(-0.4, 7.2, 0.95), q(-0.5, 6.5, 0.9)]], q(0, 7, -5), "a83028").solid([[q(0.95, 6.6, 0.75), q(1.08, 7.4, 0.75), q(-0.4, 7.2, 0.95)], [q(0.95, 6.6, 0.75), q(-0.4, 7.2, 0.95), q(-0.5, 6.5, 0.9)]], q(0, 7, 5), "a83028")
    return m.tube([q(-0.3, 4.9, 0), q(-1.3, 4.2, 0), q(-1.9, 3.1, 0.1)], [0.36 * u, 0.4 * u, 0.12 * u], tone(bronze, 0.88), 7)


@builder("rock")
def ridge_spires(w=60.0, h=26.0, colours=("b8583a", "d08a5a", "a04a34", "e0b080"), seed=1):
    """A canyon wall of red clay split into sharp ribs and spires, banded all along at the same heights."""
    m, rng = Mesh(), rng_of(seed)
    n = 13
    for k in range(n):
        x, tall, r = -w / 2 + w * (k + 0.5) / n, h * rng.uniform(0.5, 1.0), w / n * rng.uniform(0.62, 0.85)
        z = rng.uniform(-4, 1)
        shape, cols = [(-1, r * 1.3)], []
        for j in range(1, 8):
            y = h * j / 7
            if y > tall:
                break
            shape.append((y, r * max(1.2 * (1 - (y / tall) ** 1.4), 0.12)))
            cols.append(tone(colours[(j - 1) % 4], rng.uniform(0.94, 1.05)))
        shape.append((tall + 0.8, 0.0))
        cols.append(tone(colours[len(cols) % 4], 1.05))
        m.rings(x, z, shape, cols, 7, 0.16, seed + k)
    return m.box(0, -1, -4, w, h * 0.3, 5, tone(colours[2], 0.8))


@builder("plant")
def saxaul(n=4, h=3.2, spread=5.0, trunk="8a7a68", leaf="8a9a78", seed=1):
    """Desert shrubs of twisted grey wood under a haze of leafless green twigs."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = 0 if n == 1 else -spread + 2 * spread * k / (n - 1), rng.uniform(-1.5, 1.5), h * rng.uniform(0.7, 1.1)
        for j in range(4):
            a = j * 1.57 + rng.uniform(-0.4, 0.4)
            tip = np.array([x + math.cos(a) * tall * 0.4, tall * rng.uniform(0.6, 0.85), z + math.sin(a) * tall * 0.4])
            mid = np.array([x + math.cos(a + 0.7) * tall * 0.17, tall * 0.35, z + math.sin(a + 0.7) * tall * 0.17])
            m.tube([(x, -0.2, z), mid, tip], [tall * 0.07, tall * 0.045, tall * 0.02], trunk, 5)
            for i in range(8):
                way = np.array([rng.uniform(-0.7, 0.7), rng.uniform(0.2, 1.0), rng.uniform(-0.7, 0.7)])
                base = tip + rng.uniform(-0.1, 0.1, 3) * tall
                m.rod(base, base + way * tall * 0.3, 0.05, 0.0, tone(leaf, rng.uniform(0.85, 1.2)), 3)
    return m


@builder("animal")
def yaks(n=4, spread=6.0, coat=("2a2420", "4a382c", "e8e0d0"), seed=1):
    """Yaks: humped shoulders, wide horns, hair hanging to their knees, bushy tails."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        one, c = Mesh(), coat[k % len(coat)]
        one.tube([(0, 1.15, -1.05), (0, 1.25, -0.6), (0, 1.4, 0.1), (0, 1.55, 0.55), (0, 1.25, 1.0)], [0.36, 0.5, 0.54, 0.52, 0.34], c, 9)
        one.tube([(0, 1.25, 0.95), (0, 1.05, 1.35), (0, 0.8, 1.68)], [0.32, 0.27, 0.16], tone(c, 1.06), 8).ball(0, 0.78, 1.74, 0.13, tone(c, 1.7), 6)
        for s in (-1, 1):
            for j in range(9):  # the skirt of hair
                z = -0.95 + 0.22 * j
                one.tube([(s * 0.42, 1.15, z), (s * 0.52, 0.8, z), (s * 0.44, 0.38 + 0.1 * (j % 2), z + 0.02)], [0.16, 0.15, 0.02], tone(c, 0.86 + 0.1 * (j % 2)), 5)
            for z in (-0.75, 0.7):
                one.rod((s * 0.26, 0, z), (s * 0.26, 0.8, z), 0.09, 0.12, tone(c, 0.8), 6)
            one.tube([(s * 0.2, 1.28, 1.2), (s * 0.52, 1.34, 1.24), (s * 0.68, 1.62, 1.22), (s * 0.58, 1.86, 1.16)], [0.075, 0.065, 0.045, 0.01], "d8d0bc", 5).ball(s * 0.2, 1.08, 1.5, 0.035, "101010", 4)
        one.tube([(0, 1.25, -1.2), (0, 0.95, -1.45), (0, 0.5, -1.42)], [0.08, 0.2, 0.1], tone(c, 0.9), 6)
        m.add(one, ((k - (n - 1) / 2) * 2 * spread / max(n, 1), 0, rng.uniform(-2, 2)), rng.uniform(-1.4, 1.4), rng.uniform(0.85, 1.05))
    return m


@builder("monument")
def petroglyphs(n=3, stone="4e4640", mark="d8c0a0", seed=1):
    """Dark boulders with ibex, hunters and suns pecked pale into their faces."""
    m, rng = Mesh(), rng_of(seed)
    ibex_ = ([(-0.5, 0.35), (0.35, 0.35), (0.35, 0.6), (-0.5, 0.6)], [(-0.48, 0), (-0.4, 0), (-0.4, 0.4), (-0.48, 0.4)], [(-0.3, 0), (-0.22, 0), (-0.22, 0.4), (-0.3, 0.4)], [(0.12, 0), (0.2, 0), (0.2, 0.4), (0.12, 0.4)], [(0.27, 0), (0.35, 0), (0.35, 0.4), (0.27, 0.4)],
             [(0.28, 0.55), (0.42, 0.55), (0.56, 0.86), (0.44, 0.9)], [(0.44, 0.84), (0.72, 0.74), (0.74, 0.84), (0.48, 0.96)], [(0.46, 0.92), (0.4, 1.12), (0.2, 1.26), (0.16, 1.2), (0.32, 1.06), (0.38, 0.9)], [(0.2, 1.26), (-0.06, 1.2), (-0.18, 1.0), (-0.12, 0.98), (0.0, 1.12), (0.18, 1.18)])
    for k in range(n):
        x, w = (k - (n - 1) / 2) * 4.6, rng.uniform(1.5, 1.9)
        h = rng.uniform(2.2, 2.9)
        face = [(x - w, 0), (x + w * 0.95, 0), (x + w * 0.8, h * 0.7), (x + w * 0.2, h), (x - w * 0.7, h * 0.85)]
        m.plate(face, -0.1, 1.8, tone(stone, rng.uniform(0.9, 1.15)))
        m.rock(x, -0.5, -1.6, w * 1.05, stone, 0.8, seed + k, tone(stone, 1.2), bands=3, sides=8)
        for j, (dx, y, s) in enumerate(((-0.5, 0.35, 0.85), (0.45, 1.2, 0.65))):
            for part in ibex_:
                m.plate([(x + dx + p[0] * s, y + p[1] * s) for p in part], 0.83, 0.06, mark)
        disc(m, x - w * 0.42, h * 0.66, 0.84, 0.2, mark, 0.06, 10)
    return m


@builder("monument")
def balbals(n=6, spread=8.0, stone="9a9488", seed=1):
    """Old Turkic grave stones: low slabs with a round carved face, folded arms, a cup in the hand."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, h, c = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-1.5, 1.5), rng.uniform(1.2, 1.9), tone(stone, rng.uniform(0.84, 1.14))
        w, one = h * 0.27, Mesh()
        outline = [(-w, -0.3), (w, -0.3), (w * 1.08, h * 0.55), (w * 0.7, h * 0.66), (w * 0.82, h * 0.8), (w * 0.5, h * 0.98), (-w * 0.5, h * 0.98), (-w * 0.82, h * 0.8), (-w * 0.7, h * 0.66), (-w * 1.05, h * 0.55)]
        one.plate(outline, -0.03, 0.4, c)
        ink, light = tone(c, 0.62), tone(c, 1.18)
        for s in (-1, 1):
            one.box(s * w * 0.33, h * 0.84, 0.19, w * 0.3, h * 0.022, 0.05, ink).tube([(s * w * 0.95, h * 0.5, 0.17), (s * w * 0.7, h * 0.32, 0.2), (0, h * 0.36, 0.22)], w * 0.13, light, 5)
        one.plate([(-w * 0.1, h * 0.74), (w * 0.1, h * 0.74), (w * 0.06, h * 0.88), (-w * 0.06, h * 0.88)], 0.23, 0.08, light).plate([(-w * 0.4, h * 0.72), (0, h * 0.745), (w * 0.4, h * 0.72), (0, h * 0.72)], 0.21, 0.06, ink)
        one.cyl(0, h * 0.37, 0.27, w * 0.13, w * 0.2, h * 0.09, light, 7).box(0, h * 0.2, 0.18, w * 2.0, h * 0.03, 0.06, ink)
        m.add(one, (x, 0, z), rng.uniform(-0.3, 0.3))
    return m


@builder("animal")
def marmots(n=5, spread=4.0, fur="b88a50", seed=1):
    """Fat marmots, some standing up on watch by their burrows, some grazing."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, one = -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-1.4, 1.4), Mesh()
        if k % 2 == 0:
            one.tube([(0, 0.05, -0.05), (0, 0.3, -0.02), (0, 0.58, 0.03), (0, 0.72, 0.05)], [0.2, 0.24, 0.17, 0.13], fur, 8).tube([(0, 0.15, 0.1), (0, 0.4, 0.13)], [0.13, 0.12], tone(fur, 1.3), 7)
            hy, hz = 0.8, 0.08
            for s in (-1, 1):
                one.tube([(s * 0.14, 0.55, 0.08), (s * 0.15, 0.42, 0.22), (s * 0.06, 0.45, 0.28)], 0.04, tone(fur, 0.75), 5).ball(s * 0.12, 0.04, 0.14, 0.08, tone(fur, 0.7), 5)
        else:
            one.tube([(0, 0.2, -0.4), (0, 0.27, -0.1), (0, 0.24, 0.24)], [0.15, 0.24, 0.16], fur, 8)
            hy, hz = 0.26, 0.4
            for s in (-1, 1):
                for u in (-0.28, 0.2):
                    one.rod((s * 0.14, 0, u), (s * 0.14, 0.16, u), 0.05, 0.05, tone(fur, 0.7), 5)
        one.ball(0, hy, hz, 0.14, tone(fur, 1.05), 8).ball(0, hy - 0.04, hz + 0.12, 0.08, tone(fur, 1.3), 6).ball(0, hy - 0.02, hz + 0.19, 0.03, "1a1412", 4).tube([(0, 0.12, -0.2), (0, 0.08, -0.55)], [0.08, 0.05], tone(fur, 0.6), 5)
        for s in (-1, 1):
            one.ball(s * 0.08, hy + 0.05, hz + 0.09, 0.025, "101010", 4).ball(s * 0.1, hy + 0.12, hz - 0.03, 0.035, tone(fur, 0.8), 4)
        m.add(one, (x, 0, z), rng.uniform(-0.8, 0.8), rng.uniform(1.0, 1.3))
    return m.rock(spread * 0.3, -0.3, -0.9, 0.9, "a08a5c", 0.4, seed, bands=2)


@builder("building")
def caravan_fort(w=22.0, d=24.0, h=6.0, stone="8a8074", seed=1):
    """Tash Rabat: a squat stone inn on the Silk Road, sunk in its slope, an arched gate, a dome behind."""
    m, rng = Mesh(), rng_of(seed)
    m.prism([(-w / 2, -d), (w / 2, -d), (w / 2, 0), (-w / 2, 0)], -0.4, h, stone, tone(stone, 0.92), 0.96)
    for k in range(80):
        x, y = rng.uniform(-0.48, 0.48) * w, rng.uniform(0, 0.92) * h
        m.box(x, y, -0.02 - 0.42 * y / h, rng.uniform(0.6, 1.3), 0.34, 0.1, tone(stone, rng.uniform(0.8, 1.2)))
    for s in (-1, 1):
        m.cyl(s * w / 2, -0.3, -0.4, 1.9, 1.6, h * 1.08, tone(stone, 1.05), 11)
        battlements(m, s * w * 0.27, h, -0.6, w * 0.38, 0.8, stone, 0.6)
    m.box(0, -0.3, 0.2, 6.4, h * 1.35, 2.0, tone(stone, 1.06)).box(0, 0, 1.22, 3.0, 2.8, 0.1, "241c18")
    disc(m, 0, 2.8, 1.22, 1.5, "241c18", 0.1, 14)
    m.arch(0, 2.8, 1.25, 3.0, 1.5, 0.5, 0.3, tone(stone, 1.25), 10)
    m.cyl(0, h * 0.95, -d * 0.62, 4.2, 4.0, 1.4, stone, 14).dome(0, h * 0.95 + 1.4, -d * 0.62, 4.1, tone(stone, 1.1), 3.4, 14, 4)
    for x, z in ((-6, -6), (6, -6), (-6, -13), (6, -13), (-6.5, -19), (6.5, -19)):
        m.dome(x, h * 0.96, z, 1.8, tone(stone, 1.0), 1.1, 9, 2)
    return m


@builder("monument")
def kurgan(r=13.0, h=4.5, grass="8a9a4c", stone="8a857a", seed=1):
    """A burial mound of the steppe nomads, ringed with stones."""
    m, rng = Mesh(), rng_of(seed)
    m.rings(0, 0, [(-0.4, r), (h * 0.35, r * 0.8), (h * 0.72, r * 0.52), (h * 0.95, r * 0.24), (h, 0)], [tone(grass, k) for k in (0.9, 1.0, 1.08, 1.15)], 18, 0.04, seed)
    for k in range(22):
        a = k * TURN / 22
        m.rock(math.cos(a) * r * 1.08, -0.3, math.sin(a) * r * 1.08, rng.uniform(0.5, 0.9), tone(stone, rng.uniform(0.85, 1.15)), 0.9, k, bands=2, sides=6)
    return m
