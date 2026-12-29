"""Water, steam and light in the sky."""
import math

import numpy as np

from kit import Mesh, blend, builder, rng_of, tone


@builder("water")
def pool(w=20.0, d=14.0, water="1c8aa0", rim="d8c8a0", sides=16, wet=None, seed=1):
    """Still water: a rim, pale shallows and a deep middle with a few light ripples."""
    m, rng = Mesh(), rng_of(seed)
    turn = np.arange(sides) * 2 * math.pi / sides
    wobble = 1 + rng.uniform(-0.12, 0.12, sides)
    ring = lambda k: [(w / 2 * k * q * math.cos(a), d / 2 * k * q * math.sin(a)) for a, q in zip(turn, wobble)]
    shades = [(1.14, 0.0, 0.18, rim), (1.03, 0.18, 0.20, wet or blend(rim, water, 0.35)), (0.96, 0.20, 0.22, blend(water, "d8f4f0", 0.42)),
              (0.78, 0.22, 0.23, blend(water, "c8f0f0", 0.16)), (0.55, 0.23, 0.24, water)]
    for k, y0, y1, colour in shades:
        m.prism(ring(k), y0, y1, colour, inset=0.985)
    for k in range(5):
        x, z = rng.uniform(-0.3, 0.3) * w, rng.uniform(-0.3, 0.3) * d
        m.box(x, 0.24, z, w * rng.uniform(0.08, 0.2), 0.015, 0.14, blend(water, "ffffff", 0.55))
    return m


def falling(m, path, width, strips=8):
    """A sheet of running water on `m` along `path`, its middle line [(x, y, z, foam)] from the spring down, facing
    +z; one width, or one at each point. scripts/world/falls.gd makes it run."""
    path = np.array(path, float)
    widths = np.broadcast_to(np.asarray(width, float), len(path))
    way = np.gradient(path[:, :3], axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    out = np.stack([np.zeros(len(path)), -way[:, 2], way[:, 1]], 1) * -1.0  # away from the rock
    seconds, speed = [0.0], 2.5
    for a, b in zip(path, path[1:]):
        drop, far = a[1] - b[1], np.linalg.norm(b[:3] - a[:3])
        speed = 0.45 * speed if b[3] > 0.8 and a[3] < 0.8 else math.sqrt(speed ** 2 + 8.0 * max(drop, 0.0))  # a ledge slows it
        speed = min(max(speed, 2.5), 22.0)
        seconds.append(seconds[-1] + far / speed)
    across = np.linspace(0, 1, strips + 1)
    grid = np.empty((len(path), strips + 1, 7))
    for i, (point, wide) in enumerate(zip(path, widths)):
        u = (across - 0.5) * wide
        grid[i, :, :3] = point[:3] + u[:, None] * [1, 0, 0] + (1 - (2 * across - 1) ** 2)[:, None] * out[i] * wide * 0.07
        grid[i, :, 3:] = np.stack([u, np.full(len(u), seconds[i]), np.full(len(u), point[3]), across], 1)
    a, b, c, d = grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]
    m.falls.append(np.concatenate([np.stack([a, b, c], 2), np.stack([a, c, d], 2)]).reshape(-1, 3, 7))
    return seconds[-1]


def churned(m, x, y, z, r, seconds, squash=0.6, rings=5, sides=20):
    """The water round the foot of a fall, on `m`: rings of foam that run outwards and thin."""
    turn = np.arange(sides + 1) * 2 * math.pi / sides
    grid = np.empty((rings + 1, sides + 1, 7))
    for i, f in enumerate(np.linspace(0.05, 1, rings + 1)):
        grid[i, :, :3] = np.stack([x + r * f * np.cos(turn), np.full(sides + 1, y), z + r * f * squash * np.sin(turn)], 1)
        # (across: the same at both ends of the ring, so that no seam shows)
        grid[i, :, 3:] = np.stack([r * 0.5 * np.abs((turn / math.pi) % 2 - 1), np.full(sides + 1, seconds + f * r / 2.2),
                                   np.full(sides + 1, 1 - f), np.full(sides + 1, 0.5 * (1 - f) ** 0.5)], 1)
    a, b, c, d = grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]
    m.falls.append(np.concatenate([np.stack([a, c, b], 2), np.stack([a, d, c], 2)]).reshape(-1, 3, 7))


LEDGES = (0.36, 0.7)  # shares of its height where a waterfall strikes the rock


@builder("water")
def waterfall(h=30.0, w=6.0, rock="4a5446", top="4f7a34", seed=1):
    """A massif as deep as it is high, in worn layers with gullies between its buttresses, that runs down into the
    land all round, woods on its back and its ledges. Water comes over a notch in its brow, strikes two ledges
    and ends in a pool."""
    from plants import tree
    m, rng = Mesh(), rng_of(seed)
    half, deep = max(h * 1.0, w * 2.4), max(h * 0.95, w * 1.7)
    bay = w * 0.72  # half the width of the wet rock
    side = np.linspace(0, 1, 15)[1:] ** 1.1 * (half - bay) + bay
    xs = np.concatenate([-side[::-1], [-bay, -bay * 0.5, 0, bay * 0.5, bay], side])
    out, wet = np.abs(xs) / half, np.abs(xs) <= bay
    beside = np.maximum(np.abs(xs) - bay, 0) / (half - bay)
    waves = rng.uniform(0, 6.28, 6)

    def bumps(x, y, size):
        """A smooth uneven surface: buttresses `size` metres apart and smaller ones on them."""
        u, v = x / size, y / size
        return (np.sin(3.1 * u + waves[0] + np.sin(1.3 * v + waves[1])) + 0.6 * np.sin(6.7 * u + waves[2] + 1.7 * np.sin(2.1 * v + waves[3]))
                + 0.35 * np.sin(13.0 * u - 5.0 * v + waves[4])) / 1.95

    crest = h * (1.08 - 1.14 * out ** 2.4) + 0.09 * h * bumps(xs, 0.0, h * 0.8) * (1 - out)
    crest[wet] = h
    rows = np.array([0, 0.07, 0.15, 0.23, 0.31, 0.355, 0.375, 0.45, 0.53, 0.61, 0.68, 0.705, 0.78, 0.86, 0.93, 0.98, 1.0])
    grid = []
    for k, f in enumerate(rows):
        y = crest * f + (0.03 * h * bumps(xs, 9.0, h * 0.5) * ~wet if 0 < f < 1 else 0) - (6 + 0.36 * h) * (k == 0)
        z = 0.2 * h * (1 - f) ** 1.4 + 0.075 * h * sum(f < ledge for ledge in LEDGES) - 0.03 * h * (f == 1.0)
        z = z + h * 0.34 * np.sin(np.pi * np.minimum(beside * 1.12, 1)) ** 1.2 * (1 - 0.45 * f)  # shoulders on both sides of the bay
        rough = 0.085 * h * bumps(xs, y, h * 0.42) * (1 - 0.4 * f) + h * (0.014 * (-1) ** k + rng.uniform(-0.012, 0.012, len(xs)))
        grid.append(np.stack([xs, y, z + rough * ~wet], 1))
    for f, high in ((0.1, 1.03), (0.28, 1.0), (0.48, 0.86), (0.68, 0.58), (0.86, 0.24), (1.0, 0.0)):  # its back
        y = crest * high + (0.05 * h * bumps(xs, f * h, h * 0.5) * (high > 0) - (6 + 0.36 * h) * (high == 0)) * ~(wet & (f < 0.3))
        y[wet & (f < 0.3)] = h - 0.1
        round_ = np.sqrt(np.maximum(1 - out ** 2, 0)) * 0.65 + 0.35
        grid.append(np.stack([xs, y, grid[16][:, 2] - deep * f * round_], 1))
    grid = np.array(grid)
    faces = {}
    for j in range(len(grid) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = grid[j, i], grid[j, i + 1], grid[j + 1, i + 1], grid[j + 1, i]
            for t in ([[a, b, c], [a, c, d]] if (i + j) % 2 else [[a, b, d], [b, c, d]]):
                n = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
                level = n[1] / max(np.linalg.norm(n), 1e-9)
                soaked = max(wet[i], wet[i + 1])
                if level > 0.62 and not soaked:
                    colour = tone(top, (0.86, 0.94, 1.02)[(i * 7 + j * 3) % 3])
                else:  # layers of paler and of darker stone, dark where it is wet
                    colour = tone(rock, (0.98, 1.16, 0.86, 1.06)[j % 4] * (0.66 if soaked else 1.0))
                faces.setdefault(colour, []).append(t)
    for colour, tris in faces.items():
        m.tris(tris, colour)

    middle = len(xs) // 2
    fall = [(0, h + 0.15, grid[18][middle, 2], 0.0), (0, h + 0.15, grid[17][middle, 2] * 0.5, 0.05)]
    clear = 0.3 + 0.012 * h
    for k in range(16, 0, -1):
        struck = rows[k] in (0.705, 0.355)
        fall.append((0, grid[k][middle, 1] + 0.1, grid[k][middle, 2] + clear, 0.95 if struck else 0.15 + 0.35 * (1 - rows[k])))
    foot = grid[0][middle, 2] + clear + 0.3
    fall.append((0, 0.3, foot, 1.0))
    seconds = falling(m, fall, w * np.linspace(0.84, 1.12, len(fall)))
    deep_pool = max(w * 1.5, 6.0)
    m.add(pool(w * 2.7, deep_pool, "3a8ca4", tone(rock, 0.9), seed=seed), (0, 0, foot + deep_pool * 0.36))
    churned(m, 0, 0.36, foot + deep_pool * 0.2, w * 0.95, seconds, min(deep_pool / (w * 2.7), 0.7))
    for k in range(5):
        m.plume((k / 4 - 0.5) * w, 0.2, foot + 0.5, 0.06 * h + 0.8, 0.09 * w + 0.45, "eef6f8", 2)

    for k in range(34):  # woods on its back, along the brow and on the ledges
        j, i = int((15, 17, 18, 19, 6, 11)[k % 6]), int(rng.integers(2, len(xs) - 3))
        if abs(xs[i]) < bay * 1.5 or crest[i] < h * 0.25:
            continue
        x, y, z = grid[j, i] * 0.5 + grid[j + 1, i] * 0.5
        r = h * rng.uniform(0.035, 0.06)
        if k % 3 == 0 and j > 14:
            m.add(tree(r * 3.4, r * 1.3, tone(top, rng.uniform(0.75, 0.95)), seed=seed + k), (x, y - 0.3, z))
        else:
            m.ball(x, y + r * 0.45, z, r, tone(top, rng.uniform(0.62, 0.92)), 6, 0.9, 0.25, seed + k)
    for k in range(12):  # rubble at the foot
        i = int(rng.integers(3, len(xs) - 3))
        if abs(xs[i]) > w * 1.5:
            m.rock(xs[i], -0.6, grid[1][i, 2] + rng.uniform(0.5, 2.5), h * rng.uniform(0.02, 0.05), tone(rock, 1.05), 0.7, seed + k, top=tone(top, 0.95), bands=3, sides=6)
    ends = np.concatenate([t for t, _ in m.parts]).reshape(-1, 3)[:, 2]
    return Mesh().add(m, (0, 0, -(ends.max() + ends.min()) / 2))


@builder("water")
def steam(h=10.0, r=1.2, vent="8a6a50", colour="f0f0ee", n=1, spread=6.0, jet=False, seed=1):
    """Geysers (`jet`), fumaroles and hot springs: the vents, and the plumes that rise from them."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = (0, 0) if k == 0 else (rng.uniform(-spread, spread), rng.uniform(-spread, spread) * 0.5)
        tall = h * (1 if k == 0 else rng.uniform(0.4, 0.8))
        m.rings(x, z, [(-0.1, r * 2.2), (0.3, r * 1.6), (0.7, r * 0.9)], [tone(vent, 0.9), tone(vent, 1.12)], 10, 0.18, seed + k)
        m.cyl(x, 0.66, z, r * 0.62, r * 0.62, 0.08, tone(vent, 0.45), 9)
        m.plume(x, 0.6, z, tall, r, colour)
        if jet:
            m.plume(x, 0.6, z, tall, r * 0.6, colour, 1)
    return m


@builder("water")
def aurora(w=220.0, h=60.0, y=80.0, colour="50f0a0", top="8a6af0", seed=1):
    """Curtains of light: bright at the foot, thinning into violet."""
    m = Mesh()
    for row in range(2):
        n = 26
        f = np.linspace(-0.5, 0.5, n + 1)
        z = np.sin(f * 9 + row * 2 + seed) * 16 - row * 26
        tall = h * (0.55 + 0.45 * np.abs(np.sin(f * 7 + row * 1.3))) * (1 - 0.4 * row)
        for k in range(n):
            for lo, hi, colr in ((0.0, 0.22, colour), (0.22, 0.55, blend(colour, top, 0.45)), (0.55, 1.0, blend(tone(top, 0.6), "101838", 0.35))):
                a, b = (f[k] * w, z[k]), (f[k + 1] * w, z[k + 1])
                m.quad((a[0], y + tall[k] * lo, a[1]), (b[0], y + tall[k + 1] * lo, b[1]), (b[0], y + tall[k + 1] * hi, b[1]), (a[0], y + tall[k] * hi, a[1]), colr)
    return m
