"""Houses, towers, churches, temples: framed windows, plinths, layered roofs, real domes."""
import math

import numpy as np

from kit import Mesh, blend, builder, rng_of, tone


def pane(m, x, y, z, w, h, glass, frame, sill=True, arched=False, turn=0):
    """A framed window on a wall facing +z (turn 0), or facing +x, -z, -x (turn 1, 2, 3) with x along that wall."""
    one = Mesh()
    if arched:
        rim = [(-w / 2, 0), (w / 2, 0)] + [(math.cos(a) * w / 2, h - w / 2 + math.sin(a) * w / 2) for a in np.linspace(0, math.pi, 6)]
        one.plate([(p[0] * 1.24, p[1] * 1.07 - 0.02 * h) for p in rim], 0.03, 0.06, frame).plate(rim, 0.07, 0.06, glass)
    else:
        one.box(0, -0.08, 0.03, w + 0.2, h + 0.16, 0.06, frame).box(0, 0, 0.06, w, h, 0.05, glass)
        one.box(0, 0, 0.09, 0.06, h, 0.03, frame)
        if h > 1.3:
            one.box(0, h * 0.55, 0.09, w, 0.06, 0.03, frame)
    if sill:
        one.box(0, -0.2, 0.12, w + 0.36, 0.13, 0.24, tone(frame, 0.92))
    a = turn * math.pi / 2
    return m.add(one, (math.sin(a) * z + math.cos(a) * x, y, math.cos(a) * z - math.sin(a) * x), a)


def facade(m, w, h, d, floors, glass, frame, y0=0.0, cols=None, sides=(0, 1, 3), arched=False, shop=False):
    """Rows of windows on the front and the ends of a w by d block."""
    for turn in sides:
        span, out = (w, d / 2) if turn % 2 == 0 else (d, w / 2)
        n = cols if cols and turn == 0 else max(int(span // 2.5), 1)
        storey = h / floors
        for f in range(1 if shop else 0, floors):
            for c in range(n):
                pane(m, -span / 2 + (c + 0.5) * span / n, y0 + (f + 0.3) * storey, out, min(span / n * 0.46, 1.25), min(storey * 0.48, 1.9), glass, frame,
                       sill=turn == 0, arched=arched, turn=turn)


def tiles(m, x, y, z, w, d, h, colour, hip=False, courses=3):
    """A pitched roof laid in overlapping courses, with a ridge."""
    for k in range(courses):
        f, g = k / courses, (k + 1) / courses
        shrink = lambda q: (w - (min(d, w / 1.25) * q if hip else 0), d * (1 - q))
        (w0, d0), (w1, d1) = shrink(f), shrink(g)
        lo, hi, lift = y + h * f, y + h * g, 0.1
        a = [(x + sx * w0 / 2, lo + lift, z + sz * (d0 / 2 + 0.06)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b = [(x + sx * w1 / 2, hi + lift, z + sz * d1 / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        under = [(p[0], p[1] - lift * 1.6, p[2]) for p in a]
        tris = [t for i in range(4) for j in [(i + 1) % 4] for t in ([a[i], a[j], b[j]], [a[i], b[j], b[i]], [under[i], under[j], a[j]], [under[i], a[j], a[i]])]
        m.solid(tris, (x, (lo + hi) / 2, z), tone(colour, 0.92 + 0.09 * k))
    m.solid([[(x - w / 2, y, z - d / 2), (x + w / 2, y, z - d / 2), (x + w / 2, y, z + d / 2)], [(x - w / 2, y, z - d / 2), (x + w / 2, y, z + d / 2), (x - w / 2, y, z + d / 2)]], (x, y + 1, z), tone(colour, 0.5))
    ridge = w - (min(d, w / 1.25) if hip else 0)
    if ridge > 0.4:
        m.box(x, y + h + 0.02, z, ridge + 0.1, 0.16, 0.26, tone(colour, 0.78))


def eaves(m, x, y, z, w, d, colour, edge=None):
    """A tiled roof with its corners swept up."""
    over = min(1.0 + w * 0.05, 2.2)
    n = 4
    rim, inner = [], []
    for side in range(4):
        for k in range(n):
            u = -1 + 2 * k / n
            p = {0: (u, 1), 1: (1, -u), 2: (-u, -1), 3: (-1, u)}[side]
            lift = abs(u) ** 3 * over * 0.55
            rim.append((x + p[0] * (w / 2 + over * (1 + 0.15 * abs(u) ** 3)), y + lift, z + p[1] * (d / 2 + over * (1 + 0.15 * abs(u) ** 3))))
            inner.append((x + p[0] * w * 0.3, y + min(w, d) * 0.2 + 0.55, z + p[1] * d * 0.3))
    top = (x, y + min(w, d) * 0.34 + 0.6, z)
    count = len(rim)
    faces = [t for i in range(count) for j in [(i + 1) % count] for t in ([rim[i], rim[j], inner[j]], [rim[i], inner[j], inner[i]])]
    m.solid(faces, (x, y - w, z), colour).solid([[inner[i], inner[(i + 1) % count], top] for i in range(count)], (x, y - w, z), tone(colour, 1.12))
    m.solid([[rim[i], rim[(i + 1) % count], (x, y + 0.1, z)] for i in range(count)], (x, y + 9, z), tone(edge or colour, 0.6))
    for i in range(count):
        m.rod(rim[i], rim[(i + 1) % count], 0.1, 0.1, edge or tone(colour, 0.7), 4)


def chimney(m, x, y, z, colour, h=1.5):
    m.box(x, y, z, 0.6, h, 0.6, colour).box(x, y + h, z, 0.76, 0.16, 0.76, tone(colour, 0.8))


def battlements(m, x, y, z, w, d, colour, tooth=0.7):
    """Teeth round the top of a w by d wall."""
    for span, along in ((w, True), (d, False)):
        n = max(int(span / (tooth * 2)), 2)
        for k in range(n + 1):
            u = -span / 2 + span * k / n
            for s in (-1, 1):
                at = (x + u, z + s * d / 2) if along else (x + s * w / 2, z + u)
                m.box(at[0], y, at[1], tooth, tooth * 1.15, tooth, tone(colour, 1.05))


@builder("building")
def house(w=8.0, d=6.0, h=3.2, wall="e8e0d0", roof="a0402c", style="gable", floors=1, door="5a3a24", window="2c3c58",
          trim=None, stilts=0.0, awning=None, seed=1):
    """style: gable, hip, flat, thatch, steep, turf, dome, barrel, pagoda, shed."""
    m, rng = Mesh(), rng_of(seed)
    frame = trim or blend(wall, "ffffff", 0.45)
    y = stilts
    if stilts:
        for x in (-w / 2 + 0.25, 0, w / 2 - 0.25):
            for z in (-d / 2 + 0.25, d / 2 - 0.25):
                m.box(x, -0.4, z, 0.24, stilts + 0.4, 0.24, tone(door, 0.9))
        m.box(0, y - 0.18, 0.5, w + 0.6, 0.2, d + 1.6, tone(door, 1.2))
        for x in (-w / 2, 0, w / 2):
            m.box(x, y, d / 2 + 1.2, 0.1, 0.9, 0.1, door)
        m.box(0, y + 0.85, d / 2 + 1.2, w + 0.3, 0.1, 0.1, door)
    else:
        m.box(0, -0.4, 0, w + 0.24, 0.75, d + 0.24, blend(wall, "5a5450", 0.6))
    m.box(0, y, 0, w, h, d, wall)
    storey, n = h / floors, max(int(w // 2.6), 2)
    at = n // 2 if seed % 2 else 0
    for f in range(floors):
        for c in range(n):
            x = -w / 2 + (c + 0.5) * w / n
            if f == 0 and c == at:
                m.box(x, y, d / 2 + 0.03, 1.36, min(2.35, storey * 0.86), 0.1, frame).box(x, y, d / 2 + 0.08, 1.05, min(2.15, storey * 0.8), 0.1, door)
                m.ball(x + 0.36, y + 1.0, d / 2 + 0.16, 0.05, "e8c860", 4)
                m.box(x, -0.3 if not stilts else y, d / 2 + 0.45, 1.6, 0.42 if not stilts else 0.04, 0.7, "8a847a")
            else:
                shut(m, x, y + (f + 0.32) * storey, d / 2, min(w / n * 0.42, 1.1), min(storey * 0.42, 1.35), window, frame, trim)
        for turn in (1, 3):
            pane(m, 0, y + (f + 0.32) * storey, w / 2, 1.0, min(storey * 0.42, 1.3), window, frame, True, False, turn)
    top = y + h
    if style in ("gable", "steep", "hip"):
        rise = d * {"gable": 0.38, "steep": 0.8, "hip": 0.36}[style]
        if style != "hip":  # the wall goes up into the gable
            m.solid([[(s * w / 2, top, -d / 2), (s * w / 2, top, d / 2), (s * w / 2, top + rise * 0.96, 0)] for s in (-1, 1)], (0, top, 0), wall)
        tiles(m, 0, top - 0.05, 0, w + 0.9, d + 1.0, rise, roof, style == "hip")
        chimney(m, w * 0.28 * (1 if seed % 2 else -1), top + rise * 0.45, -d * 0.12, blend(wall, "8a5040", 0.5), rise * 0.55 + 0.5)
    elif style == "thatch":
        for k, (over, low, tall) in enumerate(((1.7, -0.35, 0.36), (1.2, 0.06, 0.55), (0.5, 0.36, 0.72))):
            m.rings(0, 0, [(top + low, (w + over) / 2), (top + low + 0.35, (w + over) / 2 * 0.99), (top + d * tall, w * (0.42 - 0.12 * k))], tone(roof, 0.86 + 0.13 * k), 9, 0.04, seed + k, (d + over) / (w + over))
        m.box(0, top + d * 0.7, 0, w * 0.36, 0.3, 0.6, tone(roof, 0.7))
    elif style == "turf":
        tiles(m, 0, top - 0.05, 0, w + 0.9, d + 1.0, d * 0.4, roof, courses=2)
        for k in range(int(w * 2.2)):
            f = rng.uniform(0.05, 0.95)
            x, z = rng.uniform(-w / 2, w / 2), (d / 2 + 0.4) * (1 - f) * rng.choice([-1, 1])
            m.rod((x, top + d * 0.4 * f, z), (x + rng.uniform(-0.2, 0.2), top + d * 0.4 * f + 0.6, z), 0.2, 0.0, tone(roof, rng.uniform(0.9, 1.3)), 3)
        m.box(0, top - 0.1, d / 2 + 0.55, w + 0.95, 0.24, 0.14, door)
    elif style == "flat":
        for sx, sz, ww, dd in ((0, 1, w + 0.24, 0.24), (0, -1, w + 0.24, 0.24), (1, 0, 0.24, d), (-1, 0, 0.24, d)):
            m.box(sx * w / 2, top, sz * d / 2, ww, 0.55, dd, tone(wall, 1.05))
        m.box(0, top, 0, w, 0.14, d, roof)
        m.box(w * 0.2, top + 0.1, -d * 0.2, 1.2, 1.0, 1.0, tone(wall, 0.85)) if seed % 2 else m.cyl(-w * 0.2, top + 0.1, -d * 0.2, 0.5, 0.5, 1.1, "4a5058", 8)
    elif style == "dome":
        m.box(0, top, 0, w + 0.24, 0.22, d + 0.24, tone(wall, 1.08))
        m.dome(0, top + 0.2, 0, min(w, d) * 0.4, roof, sides=12, bands=4, drum=0.35)
        m.cyl(0, top + 0.5 + min(w, d) * 0.4, 0, 0.09, 0.0, 0.7, "d8b040", 5)
    elif style == "barrel":
        turn = np.linspace(0, math.pi, 9)
        ends = [[(s * (w / 2 + 0.2), top + d * 0.32 * math.sin(a), (d / 2 + 0.15) * math.cos(a)) for a in turn] for s in (-1, 1)]
        for k in range(8):
            a, b, c, e = ends[0][k], ends[1][k], ends[1][k + 1], ends[0][k + 1]
            m.solid([[a, b, c], [a, c, e]], (0, top - 1, 0), tone(roof, 0.96 + 0.05 * (k % 2)))
        for end in ends:
            m.solid([[end[0], end[k], end[k + 1]] for k in range(1, 8)], (0, top + 0.5, 0), wall)
    elif style == "pagoda":
        eaves(m, 0, top, 0, w, d, roof, tone(roof, 0.65))
    elif style == "shed":
        a = [(-w / 2 - 0.5, top + 1.1, -d / 2 - 0.5), (w / 2 + 0.5, top + 1.1, -d / 2 - 0.5), (w / 2 + 0.5, top + 0.05, d / 2 + 0.8), (-w / 2 - 0.5, top + 0.05, d / 2 + 0.8)]
        low = [(p[0], p[1] - 0.18, p[2]) for p in a]
        m.solid([[a[0], a[1], a[2]], [a[0], a[2], a[3]], [low[3], low[2], a[2]], [low[3], a[2], a[3]], [low[0], low[1], low[2]], [low[0], low[2], low[3]],
                 [low[0], low[3], a[3]], [low[0], a[3], a[0]], [low[1], low[2], a[2]], [low[1], a[2], a[1]], [low[0], low[1], a[1]], [low[0], a[1], a[0]]], (0, top + 0.5, 0), roof)
        m.box(0, top, -d / 2, w, 1.0, 0.1, wall)
        for k in range(int(w / 1.2)):
            x = -w / 2 + (k + 0.5) * 1.2
            m.rod((x, top + 1.14, -d / 2 - 0.5), (x, top + 0.1, d / 2 + 0.8), 0.06, 0.06, tone(roof, 1.15), 4)
    if awning:
        for k in range(int(w / 0.9)):
            x0, x1 = -w / 2 + k * 0.9, -w / 2 + (k + 1) * 0.9
            c = awning if k % 2 == 0 else "f4f0e4"
            m.quad((x0, y + 2.75, d / 2 + 0.05), (x1, y + 2.75, d / 2 + 0.05), (x1, y + 2.25, d / 2 + 1.5), (x0, y + 2.25, d / 2 + 1.5), c)
            m.quad((x0, y + 2.25, d / 2 + 1.5), (x1, y + 2.25, d / 2 + 1.5), (x1, y + 2.02, d / 2 + 1.52), (x0, y + 2.02, d / 2 + 1.52), tone(c, 0.85))
    return m


def shut(m, x, y, z, w, h, glass, frame, shutters):
    """A front window, with shutters in the trim colour if the house has any."""
    pane(m, x, y, z, w, h, glass, frame)
    if shutters:
        for s in (-1, 1):
            m.box(x + s * (w * 0.5 + 0.28), y - 0.04, z + 0.06, 0.34, h + 0.08, 0.08, tone(shutters, 0.88))


@builder("building")
def block(w=14.0, d=10.0, h=18.0, wall="d8d4cc", glass="3c5a78", roof="707478", floors=5, balcony=None, crown=None, ribbon=False, seed=1):
    """A hotel, apartment or office block; windows on three sides, a base, a cornice and things on the roof."""
    m = Mesh()
    m.box(0, 0, 0, w, h, d, wall)
    storey = h / floors
    m.box(0, -0.4, 0, w + 0.3, 0.9, d + 0.3, tone(wall, 0.7))
    if ribbon or h > 45:  # towers: bands of glass
        for f in range(floors):
            m.box(0, (f + 0.25) * storey, 0, w + 0.12, storey * 0.55, d + 0.12, tone(glass, 0.9 + 0.2 * ((f * 7) % 3) / 2))
        for x in np.linspace(-w / 2, w / 2, 5):
            m.box(x, 0, d / 2 + 0.1, 0.35, h, 0.25, wall)
    else:
        facade(m, w, h, d, floors, glass, blend(wall, "ffffff", 0.4))
    if balcony:
        for f in range(1, floors):
            m.box(0, f * storey, d / 2 + 0.6, w * 0.94, 0.18, 1.2, balcony).box(0, f * storey + 0.75, d / 2 + 1.15, w * 0.94, 0.09, 0.09, tone(balcony, 0.8))
            for x in np.linspace(-w * 0.47, w * 0.47, max(int(w / 2.6), 3)):
                m.box(x, f * storey, d / 2 + 1.15, 0.08, 0.8, 0.08, tone(balcony, 0.8))
    m.box(0, h, 0, w + 0.5, 0.35, d + 0.5, tone(wall, 1.08)).box(0, h + 0.35, 0, w, 0.5, d, wall)
    m.box(-w * 0.18, h + 0.8, -d * 0.1, w * 0.3, 1.6, d * 0.36, roof).cyl(w * 0.25, h + 0.8, 0, 0.9, 0.9, 1.7, tone(roof, 1.15), 8)
    if crown:
        m.cyl(0, h + 0.8, 0, w * 0.16, w * 0.12, h * 0.06, crown, 8).cyl(0, h + 0.8 + h * 0.06, 0, w * 0.03, 0.0, h * 0.14, crown, 5)
    return m


@builder("building")
def tower(h=20.0, r=3.0, wall="d8c8a8", roof="a0402c", top="cone", sides=8, window="30384a", band=None, taper=0.85, balcony=None, seed=1):
    """top: cone, dome, onion, flat, battlement, lantern, spire, clock, pyramid. Four sides make it square."""
    m = Mesh()
    square = sides == 4
    sides = 4 if square else max(sides, 10)
    spin = math.pi / 4 if square else 0.0
    wide = math.sqrt(2) if square else 1.0  # so that `r` is half the wall of a square one

    def shaft(y0, y1, r0, r1, colour):
        plan = [(r0 * wide * math.cos(a + spin), r0 * wide * math.sin(a + spin)) for a in np.arange(sides) * 2 * math.pi / sides]
        m.prism(plan, y0, y1, colour, inset=r1 / r0)
    at = lambda y: r * (1 - (1 - taper) * y / h)
    rt = r * taper
    shaft(-0.4, min(0.9, h * 0.1), r * 1.14, r * 1.1, tone(wall, 0.8))
    steps = 5 if band else 3
    for k in range(steps):
        y0, y1 = h * k / steps, h * (k + 1) / steps
        shaft(y0, y1, at(y0), at(y1), band if band and k % 2 else tone(wall, 0.96 + 0.03 * k))
    for y in np.arange(2.2, h - 1.6, max(h / 5, 4.0)):
        for turn in range(4 if square else 1):
            pane(m, 0, y, at(y) * (1 if square else math.cos(math.pi / sides)) + 0.02, min(r * 0.42, 1.1), min(r * 0.8, 1.9), window, tone(wall, 1.15), False, True, turn)
    shaft(h - 0.5, h, rt * 1.12, rt * 1.18, tone(wall, 1.1))
    if balcony:
        y = h * 0.82
        shaft(y - 0.5, y, at(y) * 1.05, at(y) * 1.42, tone(balcony, 0.85))
        shaft(y, y + 0.25, at(y) * 1.46, at(y) * 1.46, balcony)
        for a in np.arange(12) * math.pi / 6:
            m.box(math.cos(a) * at(y) * 1.38, y + 0.2, math.sin(a) * at(y) * 1.38, 0.12, 0.85, 0.12, tone(balcony, 0.8))
        m.rings(0, 0, [(y + 0.95, at(y) * 1.42), (y + 1.08, at(y) * 1.42)], balcony, 12)
    if top == "cone":
        shaft(h, h + rt * 0.35, rt * 1.32, rt * 1.02, tone(roof, 0.85))
        shaft(h + rt * 0.35, h + rt * 2.1, rt * 1.02, 0.02, roof)
        m.ball(0, h + rt * 2.12, 0, rt * 0.09, "d8b040", 5)
    elif top == "spire":
        shaft(h, h + rt * 0.5, rt * 1.2, rt * 0.86, tone(roof, 0.85))
        shaft(h + rt * 0.5, h + rt * 5.2, rt * 0.86, 0.02, roof)
        m.ball(0, h + rt * 5.2, 0, rt * 0.1, "d8b040", 5)
    elif top == "dome":
        m.dome(0, h, 0, rt * 1.1, roof, rt * 1.2, 14, 5, tone(roof, 0.86), rt * 0.25)
        m.cyl(0, h + rt * 1.42, 0, rt * 0.16, rt * 0.12, rt * 0.24, wall, 6).cyl(0, h + rt * 1.6, 0, rt * 0.14, 0.0, rt * 0.6, "d8b040", 5)
    elif top == "onion":
        curve = [(0, 0.8), (0.3, 1.12), (0.65, 1.28), (1.05, 1.16), (1.45, 0.78), (1.8, 0.36), (2.15, 0.12), (2.6, 0.0)]
        m.rings(0, 0, [(h + rt * y, rt * q) for y, q in curve], [roof, tone(roof, 1.1)], 14)
        m.cyl(0, h + rt * 2.5, 0, rt * 0.05, 0.02, rt * 0.8, "d8b040", 5)
    elif top == "pyramid":
        shaft(h, h + rt * 0.25, rt * 1.4, rt * 1.24, tone(roof, 0.82))
        shaft(h + rt * 0.25, h + rt * 2.0, rt * 1.24, 0.02, roof)
    elif top == "lantern":
        m.cyl(0, h, 0, rt * 1.55, rt * 1.55, 0.3, "30343a", 12)
        for a in np.arange(10) * 0.628:
            m.box(math.cos(a) * rt * 1.45, h + 0.3, math.sin(a) * rt * 1.45, 0.1, 0.9, 0.1, "e8e8e4")
        m.rings(0, 0, [(h + 1.15, rt * 1.5), (h + 1.25, rt * 1.5)], "e8e8e4", 12)
        m.cyl(0, h + 0.3, 0, rt * 0.8, rt * 0.8, rt * 1.2, "ffd060", 8)
        for a in np.arange(8) * math.pi / 4:
            m.rod((math.cos(a) * rt * 0.86, h + 0.3, math.sin(a) * rt * 0.86), (math.cos(a) * rt * 0.86, h + 0.3 + rt * 1.2, math.sin(a) * rt * 0.86), 0.07, 0.07, "30343a", 4)
        m.dome(0, h + 0.3 + rt * 1.2, 0, rt * 1.05, roof, rt * 0.8, 10, 3)
        m.cyl(0, h + 0.3 + rt * 2.0, 0, 0.08, 0.02, rt * 0.7, "30343a", 4)
    elif top == "clock":
        s = rt * 2.2
        m.box(0, h, 0, s, s, s, tone(wall, 1.05)).box(0, h + s, 0, s * 1.14, s * 0.1, s * 1.14, tone(wall, 0.85))
        for turn in range(4):
            face = Mesh()
            face.rod((0, h + s / 2, s / 2), (0, h + s / 2, s / 2 + 0.08), s * 0.4, s * 0.4, "3a3024", 16).rod((0, h + s / 2, s / 2), (0, h + s / 2, s / 2 + 0.14), s * 0.35, s * 0.35, "f8f4e4", 16)
            face.box(0, h + s / 2, s / 2 + 0.17, s * 0.04, s * 0.28, 0.04, "202024").box(s * 0.09, h + s / 2 - s * 0.02, s / 2 + 0.17, s * 0.2, s * 0.04, 0.04, "202024")
            m.add(face, yaw=turn * math.pi / 2)
        shaft(h + s * 1.1, h + s * 1.9, rt * 1.2, 0.05, roof)
    else:
        shaft(h, h + 0.5, rt * 1.18, rt * 1.18, tone(wall, 1.06))
        if top == "battlement":
            if square:
                battlements(m, 0, h + 0.5, 0, rt * 2.1, rt * 2.1, wall, max(rt * 0.28, 0.4))
            else:
                for a in np.arange(10) * 0.628:
                    m.box(rt * 1.05 * math.cos(a), h + 0.5, rt * 1.05 * math.sin(a), rt * 0.32, rt * 0.36, rt * 0.32, tone(wall, 1.05), -a)
    return m


def rood(m, x, y, z, h, colour):
    m.box(x, y, z, h * 0.1, h, h * 0.1, colour).box(x, y + h * 0.62, z, h * 0.52, h * 0.1, h * 0.1, colour)


@builder("building")
def church(w=8.0, d=14.0, h=7.0, wall="f0ece0", roof="8a3428", towers=1, tower_h=16.0, top="pyramid", cross="30302c",
           window="34425a", trim=None, seed=1):
    """A nave with buttresses and arched windows, its towers at the front."""
    m = Mesh()
    trim = trim or tone(wall, 0.85)
    front = d / 2 - 1.2
    m.box(0, -0.4, -1.2, w + 0.5, 0.9, d + 0.5, tone(wall, 0.72)).box(0, 0, -1.2, w, h, d, wall)
    nave = Mesh()
    tiles(nave, 0, 0, 0, d + 0.6, w + 0.9, w * 0.5, roof)
    m.add(nave, (0, h, -1.2), math.pi / 2)
    m.plate([(-w / 2, h), (w / 2, h), (0, h + w * 0.5)], front - 0.06, 0.24, wall)
    bays = max(int(d / 3.2), 2)
    for s in (-1, 1):
        for k in range(bays):
            z = -1.2 - d / 2 + (k + 0.5) * d / bays
            pane(m, -s * z, h * 0.28, w / 2, 1.0, h * 0.5, window, trim, False, True, 1 if s > 0 else 3)
            m.box(s * (w / 2 + 0.25), 0, z - d / bays / 2, 0.6, h * 0.8, 0.5, tone(wall, 0.93))
    spots = [] if not towers else [0.0] if towers == 1 else [-w * 0.4, w * 0.4]
    side = w * (0.42 if towers == 1 else 0.32)
    for x in spots:
        t = tower(tower_h, side / 2, wall, roof, top, 4 if top in ("pyramid", "spire", "clock", "battlement") else 8, window, taper=0.96)
        z = front + side * 0.2
        m.add(t, (x, 0, z))
        for turn in range(4):
            belfry = Mesh()
            pane(belfry, 0, tower_h * 0.8, side / 2 * 0.98, side * 0.4, tower_h * 0.13, "1c1a1c", trim, False, True)
            m.add(belfry, (x, 0, z), turn * math.pi / 2)
        peak = tower_h + side / 2 * {"spire": 5.1, "dome": 2.2, "onion": 3.2, "pyramid": 2.0, "cone": 2.1}.get(top, 1.2)
        rood(m, x, peak, z, side * 0.36, cross)
    if not towers:
        rood(m, 0, h + w * 0.5, front, 1.3, cross)
    at = front + (side * 0.7 if towers == 1 else 0.06)
    m.plate([(-1.35, 0), (1.35, 0), (1.35, 2.6), (0.7, 3.5), (-0.7, 3.5), (-1.35, 2.6)], at + 0.05, 0.3, trim)
    m.plate([(-0.95, 0), (0.95, 0), (0.95, 2.4), (0.5, 3.0), (-0.5, 3.0), (-0.95, 2.4)], at + 0.2, 0.16, "4a3020")
    if towers != 1:
        m.rod((0, h * 0.86, front), (0, h * 0.86, front + 0.14), w * 0.13, w * 0.13, trim, 12).rod((0, h * 0.86, front), (0, h * 0.86, front + 0.2), w * 0.1, w * 0.1, window, 12)
    for k in range(3):
        m.box(0, -0.3, at + 0.9 - k * 0.3, 4.2 - k * 0.5, 0.36 + k * 0.14, 0.9, tone(wall, 0.8))
    return m


@builder("building")
def stave_church(h=18.0, wall="4a2c1c", roof="2e1c14", seed=1):
    """Norwegian stave church: steep shingled roofs stacked up to a spire, dragon heads on the gables."""
    m = Mesh()
    y, w = 0.0, h * 0.62
    m.box(0, -0.4, 0, w * 1.1, 0.8, w * 0.96, "8a857a")
    for k in range(3):
        tall = h * (0.16 if k == 0 else 0.1)
        m.box(0, y, 0, w, tall, w * 0.82, tone(wall, 1 + 0.08 * k))
        for x in np.linspace(-w / 2, w / 2, 7 - k):
            m.box(x, y, w * 0.41 + 0.06, 0.18, tall, 0.14, tone(wall, 0.65))
        tiles(m, 0, y + tall, 0, w * 1.24, w * 1.08, h * 0.17, tone(roof, 1 + 0.12 * k), courses=4)
        for s in (-1, 1):
            m.plate([(s * w * 0.62, y + tall), (s * w * 0.63, y + tall + 0.1), (s * w * 0.6, y + tall + h * 0.17)], 0, 0.1, wall)
            peak = y + tall + h * 0.17
            m.tube([(s * w * 0.6, peak, 0), (s * w * 0.67, peak + h * 0.04, 0), (s * w * 0.74, peak + h * 0.035, 0)], [0.16, 0.12, 0.03], "6a4a2a", 5)
        y, w = y + h * 0.235, w * 0.62
    m.box(0, y, 0, w * 0.6, h * 0.06, w * 0.6, wall)
    m.prism([(-w * 0.4, -w * 0.4), (w * 0.4, -w * 0.4), (w * 0.4, w * 0.4), (-w * 0.4, w * 0.4)], y + h * 0.06, h * 1.08, roof, inset=0.03)
    gate = Mesh()
    tiles(gate, 0, 0, 0, 2.8, h * 0.15, h * 0.1, roof)
    m.box(0, 0, h * 0.27, h * 0.12, h * 0.13, 1.6, wall).add(gate, (0, h * 0.13, h * 0.28), math.pi / 2).box(0, 0, h * 0.27 + 0.85, 1.2, 2.1, 0.1, "241610")
    return m


@builder("building")
def pagoda(tiers=5, w=9.0, th=3.2, wall="a8321c", roof="2e3438", spire="d8b040", stone="8a857a", seed=1):
    m = Mesh()
    m.box(0, -0.4, 0, w * 1.15, 1.2, w * 1.15, stone).box(0, 0.8, 0, w * 0.98, 0.25, w * 0.98, tone(stone, 1.15))
    y = 1.05
    for k in range(tiers):
        s = w * (1 - 0.1 * k) * 0.66
        m.box(0, y, 0, s, th, s, "e8dcc4")
        for turn in range(4):
            side = Mesh()
            for x in np.linspace(-s / 2, s / 2, 5):
                side.box(x, 0, s / 2, 0.24, th, 0.24, wall)
            side.box(0, th * 0.82, s / 2 + 0.05, s, th * 0.18, 0.22, wall).box(0, 0, s / 2 + 0.05, s, th * 0.12, 0.2, wall)
            side.box(0, th * 0.12, s / 2 + 0.06, s * 0.23, th * 0.62, 0.1, "4a2c1c")
            side.box(0, th * 0.4, s / 2 + 0.75, s + 1.5, 0.09, 0.09, wall) if k else side.box(0, -0.9, s / 2 + 1.7, 2.4, 0.5, 1.0, stone)
            m.add(side, (0, y, 0), turn * math.pi / 2)
        eaves(m, 0, y + th, 0, s, s, roof, tone(roof, 1.35))
        y += th + 0.85
    m.cyl(0, y + 0.6, 0, 0.2, 0.08, w * 0.55, spire, 6)
    for k in range(6):
        m.cyl(0, y + 1.6 + k * w * 0.055, 0, 0.55 - k * 0.055, 0.55 - k * 0.055, 0.09, spire, 9)
    return m


@builder("building")
def temple(w=20.0, d=10.0, h=8.0, stone="d8b880", cols=6, pediment=True, broken=0.0, walls=True, seed=1):
    """A colonnade on steps: Greek, Roman, Egyptian or Nabataean; `broken` lets its columns down."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(3):
        m.box(0, -0.4 + 0.35 * k, 0, w + 1.8 - k * 0.8, 0.45, d + 1.8 - k * 0.8, tone(stone, 0.86 + 0.05 * k))
    y, r = 0.75, min(w / cols * 0.21, 1.0)
    for c in range(cols):
        x, tall = -w / 2 + (c + 0.5) * w / cols, h * (1 - rng.uniform(0, broken))
        whole = tall > h * 0.97
        m.box(x, y, d / 2 - 1.2, r * 2.7, 0.3, r * 2.7, tone(stone, 0.92))
        drums = 5
        for k in range(drums):
            f0, f1 = k / drums, (k + 1) / drums
            m.cyl(x, y + 0.3 + (tall - 0.3) * f0, d / 2 - 1.2, r * (1 - 0.16 * f0), r * (1 - 0.16 * f1), (tall - 0.3) / drums, tone(stone, 0.97 + 0.06 * (k % 2)), 10)
        if whole or not broken:
            m.cyl(x, y + tall, d / 2 - 1.2, r * 0.9, r * 1.35, 0.35, tone(stone, 1.08), 10).box(x, y + tall + 0.35, d / 2 - 1.2, r * 2.8, 0.25, r * 2.8, tone(stone, 1.08))
        elif rng.random() < 0.6:
            m.rod((x + 1.4, y - 0.3 + r, d / 2 + 0.6), (x + 1.4 + h * 0.2, y - 0.3 + r, d / 2 + 1.4), r * 0.9, r * 0.85, stone, 9)
    if walls and not broken:
        m.box(0, y, -d * 0.2, w * 0.94, h, d * 0.5, tone(stone, 0.9))
        m.box(0, y, d * 0.055, w * 0.12, h * 0.66, 0.2, "2e2018").box(0, y + h * 0.66, d * 0.06, w * 0.16, h * 0.06, 0.4, tone(stone, 1.05))
        for x in (-w * 0.28, w * 0.28):
            m.box(x, y + h * 0.1, d * 0.055, w * 0.07, h * 0.42, 0.16, "3a2a1c")
    if not broken:
        top = y + h + 0.6
        m.box(0, top, 0, w + 0.4, h * 0.09, d, stone).box(0, top + h * 0.09, 0, w + 0.9, h * 0.06, d + 0.6, tone(stone, 1.1))
        for k in range(cols * 2):
            m.box(-w / 2 + (k + 0.5) * w / cols / 2, top + h * 0.01, d / 2 + 0.04, 0.4, h * 0.07, 0.1, tone(stone, 0.8))
        if pediment:
            peak = h * 0.32
            m.plate([(-w / 2 - 0.45, top + h * 0.15), (w / 2 + 0.45, top + h * 0.15), (0, top + h * 0.15 + peak)], 0, d + 0.6, stone)
            m.plate([(-w / 2 + 1.3, top + h * 0.17), (w / 2 - 1.3, top + h * 0.17), (0, top + h * 0.1 + peak)], d / 2 + 0.31, 0.04, tone(stone, 0.78))
    return m


@builder("building")
def pyramid(base=60.0, h=38.0, stone="d8b46c", stepped=0, cap=None, stairs=False, temple_top=None, courses=12, seed=1):
    """Stepped (Mesoamerican), or smooth from afar and laid in worn courses up close (Egyptian)."""
    m, rng = Mesh(), rng_of(seed)
    square = lambda s: [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)]
    if stepped:
        for k in range(stepped):
            s, y = base * (1 - 0.8 * k / stepped), h * k / stepped
            m.prism(square(s), y - (1 if k == 0 else 0), y + h / stepped * 0.82, tone(stone, 0.94 + 0.05 * (k % 2)), inset=0.965)
            m.prism(square(s * 0.99), y + h / stepped * 0.82, y + h / stepped, tone(stone, 1.12), inset=1.0)
        if stairs:
            n = stepped * 4
            for turn in (0,) if stairs == "front" else range(4):
                flight = Mesh()
                for k in range(n):
                    f = k / n
                    flight.box(0, h * f - 0.3, base / 2 * (1 - 0.8 * f) + base * 0.03 - 0.4 * base / n, base * 0.13, h / n + 0.3, base * 0.5 / n + base * 0.02, cap or tone(stone, 1.15 if k % 2 else 1.02))
                for s in (-1, 1):
                    flight.rod((s * base * 0.08, 0.2, base * 0.54), (s * base * 0.08, h, base * 0.12), base * 0.012, base * 0.012, tone(stone, 0.85), 4)
                m.add(flight, yaw=turn * math.pi / 2)
        if temple_top:
            s = base * 0.17
            m.box(0, h, 0, s, h * 0.15, s, temple_top).box(0, h * 1.15, 0, s * 1.1, h * 0.03, s * 1.1, tone(temple_top, 0.85)).box(0, h * 1.18, 0, s * 0.9, h * 0.04, s * 0.9, temple_top)
            for turn in range(4):
                a = turn * math.pi / 2
                m.box(math.sin(a) * s / 2, h, math.cos(a) * s / 2, s * 0.24, h * 0.11, s * 0.24, "2a2018", a)
    else:
        for k in range(courses):
            f, g = k / courses, (k + 1) / courses
            wear = 1 + rng.uniform(-0.012, 0.012)
            smooth = cap and f >= 0.74
            colour = cap if smooth else tone(stone, 0.93 + 0.08 * (k % 2) + 0.06 * f)
            m.prism(square(base * (1 - f) * wear), h * f - (1 if k == 0 else 0), h * g, colour, tone(stone, 1.15), max((1 - g) / (1 - f), 0.001) * (1.03 if smooth else 1.012))
        for k in range(8):
            m.box(rng.uniform(-0.55, 0.55) * base, -0.3, base * 0.52 + rng.uniform(0, 2.5), rng.uniform(1, 2.2), rng.uniform(1, 2), 1.5, tone(stone, rng.uniform(0.85, 1.1)), rng.uniform(0, 1))
    return m
