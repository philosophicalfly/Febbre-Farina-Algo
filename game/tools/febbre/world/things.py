"""Street furniture, signs, tents, vehicles and boats."""
import math

import numpy as np

from animals import person, quadruped
from kit import Mesh, blend, builder, rng_of, tone
from monuments import write
from waters import pool


@builder("furniture")
def stall(n=3, cloth=("d03838", "2a6ab0", "e8b030"), wood="7a5434", goods=("e06020", "60a030", "d8d040"), seller=True, seed=1):
    """Market stalls: striped cloth, crates of goods and someone behind them."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, c = (k - (n - 1) / 2) * 3.5, cloth[k % len(cloth)]
        m.box(x, 0, 0, 2.7, 0.85, 1.3, wood).box(x, 0.85, 0.05, 2.9, 0.08, 1.5, tone(wood, 1.25))
        for i in range(4):  # crates, each with one kind of goods
            cx, g = x - 1.05 + i * 0.7, goods[(i + k) % len(goods)]
            m.box(cx, 0.93, 0.1, 0.62, 0.2, 1.0, tone(wood, 1.1))
            for j in range(5):
                m.ball(cx + rng.uniform(-0.16, 0.16), 1.2, -0.22 + j * 0.16, 0.13, tone(g, rng.uniform(0.85, 1.15)), 5)
        for px in (-1.4, 1.4):
            m.box(x + px, 0, -0.75, 0.09, 2.7, 0.09, wood).box(x + px, 0, 0.95, 0.09, 2.25, 0.09, wood)
        for i in range(6):
            x0, x1 = x - 1.65 + i * 0.55, x - 1.65 + (i + 1) * 0.55
            colr = c if i % 2 == 0 else blend(c, "fff8e8", 0.82)
            m.quad((x0, 2.72, -0.95), (x1, 2.72, -0.95), (x1, 2.24, 1.3), (x0, 2.24, 1.3), colr)
            m.quad((x0, 2.24, 1.3), (x1, 2.24, 1.3), ((x0 + x1) / 2 + 0.2, 2.0, 1.32), ((x0 + x1) / 2 - 0.2, 2.0, 1.32), tone(colr, 0.86))
        if seller:
            person(m, x + rng.uniform(-0.6, 0.6), 0, -0.95, goods[k % len(goods)], hat="e8dcc0" if k % 2 else None)
    return m


@builder("furniture")
def umbrellas(n=4, cloth=("e8604c", "f4f4f0", "3a7ac0"), spread=8.0, chair="d8d0c0", seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = 0.0 if n == 1 else -spread + 2 * spread * k / (n - 1), rng.uniform(-1.5, 1.5)
        a, b = cloth[k % len(cloth)], cloth[(k + 1) % len(cloth)]
        m.cyl(x, 0, z, 0.05, 0.05, 2.7, "e8e4d8", 5)
        for i in range(8):
            t0, t1 = i * math.pi / 4, (i + 1) * math.pi / 4
            p, q, top = (x + 1.6 * math.cos(t0), 2.05, z + 1.6 * math.sin(t0)), (x + 1.6 * math.cos(t1), 2.05, z + 1.6 * math.sin(t1)), (x, 2.75, z)
            m.tris([[p, top, q], [p, q, top]], a if i % 2 else blend(b, "ffffff", 0.3))
        for s in (-1, 1):
            m.box(x + s * 0.95, 0.24, z + 0.15, 0.62, 0.09, 1.3, chair).quad((x + s * 0.95 - 0.31, 0.3, z - 0.45), (x + s * 0.95 + 0.31, 0.3, z - 0.45), (x + s * 0.95 + 0.31, 0.85, z - 0.95), (x + s * 0.95 - 0.31, 0.85, z - 0.95), chair)
    return m


@builder("furniture")
def lamp(h=4.0, post="30343a", glow="ffd060", style="lamp", n=1, step=4.0, seed=1):
    """style: lamp, lantern (paper lanterns on a string), stone (a garden lantern), neon (a deco pylon)."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * step
        if style == "stone":
            s = h / 2.4
            m.prism([(x + 0.5 * s * math.cos(a), 0.5 * s * math.sin(a)) for a in np.arange(6) * 1.047], -0.2, 0.3 * s, post, inset=0.8)
            m.cyl(x, 0.3 * s, 0, 0.2 * s, 0.17 * s, 1.1 * s, tone(post, 1.05), 8).cyl(x, 1.4 * s, 0, 0.24 * s, 0.46 * s, 0.18 * s, post, 6)
            m.box(x, 1.58 * s, 0, 0.5 * s, 0.42 * s, 0.5 * s, tone(post, 0.9))
            for turn in range(4):
                a = turn * math.pi / 2
                m.box(x + math.sin(a) * 0.25 * s, 1.66 * s, math.cos(a) * 0.25 * s, 0.28 * s, 0.26 * s, 0.04, glow, a)
            m.cyl(x, 2.0 * s, 0, 0.62 * s, 0.14 * s, 0.32 * s, tone(post, 1.1), 6).ball(x, 2.4 * s, 0, 0.12 * s, post, 6)
        elif style == "neon":
            m.box(x, 0, 0, 0.7, h, 0.4, post)
            for i in range(5):
                m.box(x, h * (0.3 + 0.14 * i), 0.24, 0.5, h * 0.06, 0.06, glow)
            m.cyl(x, h, 0, 0.3, 0.3, 0.7, glow, 8)
        else:
            m.cyl(x, -0.1, 0, 0.2, 0.14, 0.5, tone(post, 0.85), 8).cyl(x, 0.3, 0, 0.09, 0.065, h - 0.3, post, 7)
            if style == "lantern":
                line = [(x + step * i / 4, h - 0.25 - math.sin(math.pi * i / 4) * 0.5, 0) for i in range(5)]
                m.tube(line, 0.02, "201c1a", 3)
                for px, py, _ in line[1:4]:
                    m.rings(px, 0, [(py - 0.72, 0.14), (py - 0.62, 0.27), (py - 0.36, 0.34), (py - 0.1, 0.27), (py, 0.14)], glow, 8)
                    m.cyl(px, py - 0.02, 0, 0.16, 0.16, 0.07, "201c1a", 8).cyl(px, py - 0.77, 0, 0.16, 0.16, 0.06, "201c1a", 8)
            else:
                m.box(x, h, 0, 0.46, 0.06, 0.46, post).box(x, h + 0.06, 0, 0.36, 0.5, 0.36, glow)
                for sx in (-0.19, 0.19):
                    for sz in (-0.19, 0.19):
                        m.box(x + sx, h + 0.06, sz, 0.05, 0.5, 0.05, post)
                m.cyl(x, h + 0.56, 0, 0.38, 0.05, 0.3, post, 4).ball(x, h + 0.9, 0, 0.06, post, 5)
    return m


@builder("furniture")
def flags(n=5, h=5.0, colours=("d03030", "f4f4f4", "3060c0", "f0c030", "30a050"), step=2.0, style="pole", seed=1):
    """style: pole (flagpoles), prayer (strings of small flags), banner."""
    m, rng = Mesh(), rng_of(seed)
    if style == "prayer":
        for s in (-1, 1):
            m.cyl(s * n * step / 2, -0.2, 0, 0.14, 0.1, h, "8a6a44", 6)
        count = n * 4
        for row in range(3):
            line = [(-n * step / 2 + n * step * k / count, h * (0.95 - row * 0.2) - math.sin(math.pi * k / count) * h * 0.2, row * 0.3) for k in range(count + 1)]
            m.tube(line, 0.02, "e8e4d8", 3)
            for k in range(count):
                x, y, z = line[k]
                m.quad((x + 0.05, y, z), (x + n * step / count - 0.05, line[k + 1][1], z), (x + n * step / count - 0.05, line[k + 1][1] - 0.5, z + 0.08), (x + 0.05, y - 0.5, z + 0.08), colours[(k + row) % len(colours)])
        return m
    for k in range(n):
        x, c, tall = (k - (n - 1) / 2) * step, colours[k % len(colours)], h * rng.uniform(0.92, 1.05)
        m.cyl(x, -0.2, 0, 0.075, 0.045, tall + 0.2, "d8d8d8", 6).ball(x, tall, 0, 0.09, "e8c040", 5)
        if style == "banner":
            m.box(x + 0.42, tall * 0.42, 0, 0.72, tall * 0.54, 0.05, c).box(x + 0.42, tall * 0.96, 0, 0.8, 0.05, 0.05, "8a6a44").box(x + 0.42, tall * 0.5, 0.05, 0.4, tall * 0.3, 0.02, blend(c, "ffffff", 0.75))
        else:  # it waves
            wave = [(x + 0.05 + 0.42 * i, tall - 0.08 - 0.06 * i, 0.16 * math.sin(i * 1.7 + k)) for i in range(5)]
            for a, b in zip(wave, wave[1:]):
                m.quad(a, b, (b[0], b[1] - 0.95, b[2] * 1.3), (a[0], a[1] - 0.95, a[2] * 1.3), c)
    return m


@builder("furniture")
def board(w=4.0, h=2.2, face="f4f0e4", ink="202428", post="5a5a5a", lines=2, y=1.6, text=None, frame=None, seed=1):
    """A roadside sign: a word if `text`, else stripes for lettering."""
    m = Mesh()
    for x in (-w * 0.38, w * 0.38) if w > 1.5 else (0,):
        m.box(x, -0.2, 0, 0.16, y + 0.4, 0.16, post)
    m.box(0, y, 0.04, w, h, 0.14, frame or ink).box(0, y + 0.07, 0.1, w - 0.14, h - 0.14, 0.08, face)
    if text:
        words = text.split("|")
        high = min(h * 0.72 / len(words) / 1.25, (w * 0.86) / max(len(t) for t in words) * 5 / 4)
        for k, word in enumerate(words):
            write(m, word, 0, y + h / 2 + (len(words) / 2 - k - 1) * high * 1.3 + high * 0.15, 0.16, high, ink)
    else:
        for k in range(lines):
            m.box(0, y + h * (k + 1) / (lines + 1) - h * 0.07, 0.16, w * (0.75 - 0.15 * (k % 2)), h * 0.13, 0.04, ink)
    return m


@builder("furniture")
def road_sign(shape="diamond", face="f4c818", ink="141414", mark="kangaroo", size=1.0, y=1.3, seed=1):
    """A real road sign: shape diamond, triangle or disc; mark kangaroo, antelope, arrows, bend, none."""
    m = Mesh()
    m.cyl(0, -0.2, 0, 0.06, 0.06, y + 0.2 + size * 0.4, "9098a0", 6)
    cy = y + size * 0.75
    rim = {"diamond": [(0, -1), (1, 0), (0, 1), (-1, 0)], "triangle": [(-0.95, -0.62), (0.95, -0.62), (0, 0.98)],
           "disc": [(math.cos(a), math.sin(a)) for a in np.arange(14) * 2 * math.pi / 14]}[shape]
    at = lambda pts, k: [(p[0] * size * 0.78 * k, cy + p[1] * size * 0.78 * k) for p in pts]
    edge = "d02828" if shape in ("triangle", "disc") else ink
    m.plate(at(rim, 1.0), 0.07, 0.05, edge).plate(at(rim, 0.86 if shape == "diamond" else 0.74), 0.11, 0.04, face)
    u = lambda *pts: [(p[0] * size, cy + p[1] * size) for p in pts]
    z = 0.15
    if mark == "kangaroo":
        for part in (u((-0.12, -0.1), (0.1, -0.16), (0.18, 0.06), (0.04, 0.2), (-0.06, 0.1)), u((0.05, 0.16), (0.16, 0.08), (0.24, 0.3), (0.14, 0.34)), u((0.14, 0.3), (0.24, 0.26), (0.36, 0.3), (0.2, 0.4)),
                     u((-0.42, -0.26), (-0.36, -0.3), (0.0, -0.12), (-0.08, 0.0)), u((-0.02, -0.12), (0.1, -0.14), (0.04, -0.3), (-0.04, -0.3)), u((-0.04, -0.3), (0.22, -0.3), (0.22, -0.36), (-0.04, -0.36))):
            m.plate(part, z, 0.03, ink)
    elif mark == "antelope":
        for part in (u((-0.26, -0.02), (0.18, 0.0), (0.2, 0.18), (-0.26, 0.14)), u((-0.24, 0.0), (-0.16, 0.0), (-0.24, -0.34), (-0.3, -0.34)), u((0.08, 0.0), (0.18, 0.0), (0.28, -0.32), (0.22, -0.34)),
                     u((0.1, 0.12), (0.2, 0.08), (0.34, 0.32), (0.26, 0.36)), u((0.26, 0.36), (0.3, 0.26), (0.44, 0.26), (0.38, 0.34)), u((0.26, 0.34), (0.3, 0.35), (0.16, 0.56), (0.13, 0.54))):
            m.plate(part, z, 0.03, ink)
    elif mark == "arrows":
        for x, s, c in ((-0.2, 1, ink), (0.2, -1, "d02828")):
            m.plate(u((x - 0.05, -0.3), (x + 0.05, -0.3), (x + 0.05, 0.3), (x - 0.05, 0.3)), z, 0.03, c)
            m.plate(u((x - 0.14, s * 0.22), (x + 0.14, s * 0.22), (x, s * 0.44)), z, 0.03, c)
    elif mark == "bend":
        pts = u((-0.12, -0.4), (-0.12, -0.1), (0.16, 0.08), (0.16, 0.36))
        for a, b in zip(pts, pts[1:]):
            m.rod((*a, z), (*b, z), 0.07 * size, 0.07 * size, ink, 4)
    return m


@builder("furniture")
def turbine(h=40.0, colour="eef0f2", kind="modern", seed=1):
    """kind: modern (three blades), pump (a farm windpump on a lattice tower)."""
    m = Mesh()
    if kind == "pump":
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.rod((sx * h * 0.13, -0.2, sz * h * 0.13), (sx * h * 0.02, h, sz * h * 0.02), h * 0.009, h * 0.007, colour, 4)
        for k in range(5):
            r0, r1, y0, y1 = h * (0.13 - 0.022 * k), h * (0.13 - 0.022 * (k + 1)), h * k / 5, h * (k + 1) / 5
            for s in (-1, 1):
                m.rod((-r0, y0, s * r0), (r1, y1, s * r1), h * 0.005, h * 0.005, colour, 3).rod((s * r0, y0, -r0), (s * r1, y1, r1), h * 0.005, h * 0.005, colour, 3)
                m.rod((-r1, y1, s * r1), (r1, y1, s * r1), h * 0.005, h * 0.005, colour, 3)
        for a in np.arange(16) * math.pi / 8:
            d, e = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0.35])
            c = np.array([0, h, h * 0.05])
            m.quad(c + d * h * 0.05, c + d * h * 0.22, c + d * h * 0.22 + e * h * 0.055, c + d * h * 0.05 + e * h * 0.02, tone(colour, 1.05 if int(a * 3) % 2 else 0.85))
        m.quad((0, h * 0.94, -h * 0.06), (0, h * 1.06, -h * 0.06), (0, h * 1.09, -h * 0.27), (0, h * 0.91, -h * 0.27), "c03028")
        return m
    m.rings(0, 0, [(-1, h * 0.03), (h * 0.5, h * 0.022), (h, h * 0.015)], colour, 12)
    m.bevel_box(0, h - h * 0.018, 0.2, h * 0.04, h * 0.04, h * 0.1, colour).ball(0, h, h * 0.07, h * 0.022, tone(colour, 0.9), 8)
    for k in range(3):
        a = k * 2.094 + 0.5
        d, e = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        c = np.array([0, h, h * 0.075])
        root, wide, tip = c + d * h * 0.02, c + d * h * 0.12, c + d * h * 0.46
        m.quad(root - e * h * 0.008, wide - e * h * 0.008, wide + e * h * 0.03, root + e * h * 0.01, colour).quad(wide - e * h * 0.008, tip, tip + e * h * 0.006, wide + e * h * 0.03, tone(colour, 0.95))
        m.quad(tip - d * h * 0.05, tip, tip + e * h * 0.006, tip - d * h * 0.05 + e * h * 0.01, "d03028")
    return m


@builder("furniture")
def barrels(n=6, wood="8a5a30", band="30302c", spread=3.0, kind="barrel", seed=1):
    """kind: barrel, pot (clay jars), crate, drum (oil drums)."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, s = 0.0 if n == 1 else -spread + 2 * spread * (k + 0.5) / n, rng.uniform(-0.6, 0.6), rng.uniform(0.8, 1.15)
        c = tone(wood, rng.uniform(0.88, 1.12))
        if kind == "pot":
            m.rings(x, z, [(0, 0.2 * s), (0.25 * s, 0.42 * s), (0.6 * s, 0.5 * s), (0.95 * s, 0.32 * s), (1.08 * s, 0.2 * s), (1.2 * s, 0.28 * s)], [c, tone(c, 1.1), c, band, c], 11)
        elif kind == "crate":
            m.box(x, 0, z, 1.0 * s, 0.9 * s, 0.9 * s, c, rng.uniform(-0.4, 0.4)).box(x, 0.4 * s, z, 1.04 * s, 0.1, 0.94 * s, tone(c, 0.7))
        elif kind == "drum":
            m.cyl(x, 0, z, 0.36, 0.36, 1.05, c, 11).cyl(x, 0.35, z, 0.38, 0.38, 0.05, tone(c, 0.8), 11).cyl(x, 0.7, z, 0.38, 0.38, 0.05, tone(c, 0.8), 11)
        else:
            m.rings(x, z, [(0, 0.4 * s), (0.35 * s, 0.52 * s), (0.75 * s, 0.52 * s), (1.1 * s, 0.4 * s)], [c, tone(c, 1.1), c], 11)
            for y in (0.16, 0.9):
                m.cyl(x, y * s, z, 0.49 * s, 0.49 * s, 0.08, band, 11)
    return m


@builder("furniture")
def tent(n=3, colour="e8e0cc", trim="a03828", kind="yurt", spread=10.0, seed=1):
    """kind: yurt, bedouin, dome (a panelled bubble), camp (ridge tents), pyramid."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z = -spread + 2 * spread * k / max(n - 1, 1) if n > 1 else 0.0, rng.uniform(-2, 2) * (n > 1)
        if kind == "yurt":
            m.cyl(x, 0, z, 3.2, 3.2, 1.9, colour, 16)
            m.rings(x, z, [(1.9, 3.42), (2.6, 2.5), (3.25, 1.2), (3.45, 0.65)], [tone(colour, 1.05), colour, tone(colour, 0.94)], 16)
            m.rings(x, z, [(1.55, 3.27), (1.85, 3.27)], trim, 16).rings(x, z, [(0.5, 3.24), (0.62, 3.24)], tone(trim, 0.8), 16).cyl(x, 3.42, z, 0.72, 0.6, 0.2, trim, 10)
            m.box(x, 0, z + 3.18, 1.5, 2.0, 0.14, tone(trim, 0.7)).box(x, 0.05, z + 3.26, 1.1, 1.8, 0.12, trim).box(x, 0.35, z + 3.33, 0.7, 1.2, 0.05, "e8c040")
            for a in range(8):
                t = a * math.pi / 4 + 0.2
                m.rod((x + 3.3 * math.cos(t), 1.8, z + 3.3 * math.sin(t)), (x + 0.7 * math.cos(t), 3.44, z + 0.7 * math.sin(t)), 0.04, 0.04, trim, 3)
        elif kind == "bedouin":
            peaks = [(-3.9, 1.5), (-1.95, 2.5), (0, 2.0), (1.95, 2.5), (3.9, 1.5)]
            for (x0, y0), (x1, y1) in zip(peaks, peaks[1:]):
                for i in range(4):  # striped cloth, back to front
                    z0, z1 = -2.6 + i * 1.3, -2.6 + (i + 1) * 1.3
                    fall = lambda zz: 0.24 * (zz / 2.6) ** 2 + 0.05
                    m.quad((x + x0, y0 - fall(z0) * y0, z + z0), (x + x1, y1 - fall(z0) * y1, z + z0), (x + x1, y1 - fall(z1) * y1, z + z1), (x + x0, y0 - fall(z1) * y0, z + z1), colour if i % 2 else tone(colour, 1.35))
                m.quad((x + x0, 0, z - 2.6), (x + x1, 0, z - 2.6), (x + x1, y1 * 0.72, z - 2.6), (x + x0, y0 * 0.72, z - 2.6), trim)
            for px, py in peaks:
                for pz in (-2.6, 0, 2.6):
                    m.cyl(x + px, 0, z + pz, 0.05, 0.05, py * (0.95 if pz == 0 else 0.72), "5a4030", 5)
                m.rod((x + px, py * 0.7, z + 2.6), (x + px * 1.12, 0, z + 4.2), 0.02, 0.02, "d8d0c0", 3)
            m.box(x, 0, z, 6.6, 0.06, 4.0, trim)
            for i in range(4):
                m.box(x - 2.4 + i * 1.6, 0.06, z - 1.6, 1.3, 0.35, 0.6, ("c84030", "e8b040", "2a6a7a")[i % 3])
        elif kind == "dome":
            m.cyl(x, 0, z, 2.75, 2.75, 0.35, "9a9488", 14)
            m.dome(x, 0.35, z, 2.6, colour if k % 2 else trim, sides=12, bands=4, ribs=tone(colour, 0.88))
            m.dome(x, 0.45, z + 0.95, 1.95, "a8d0e0", h=2.0, sides=10, bands=3)
        elif kind == "pyramid":
            m.prism([(x - 1.5, z - 1.5), (x + 1.5, z - 1.5), (x + 1.5, z + 1.5), (x - 1.5, z + 1.5)], 0, 3.0, colour, inset=0.05)
            m.plate([(x - 0.5, 0), (x + 0.5, 0), (x, 1.5)], z + 1.3, 0.5, trim)
        else:
            c = colour if k % 2 else trim
            tris = lambda s: [[(x - 1.8, 0, z + s * 1.4), (x + 1.8, 0, z + s * 1.4), (x + 1.8, 1.9, z)], [(x - 1.8, 0, z + s * 1.4), (x + 1.8, 1.9, z), (x - 1.8, 1.9, z)]]
            m.solid(tris(1) + tris(-1) + [[(x + e * 1.8, 0, z - 1.4), (x + e * 1.8, 0, z + 1.4), (x + e * 1.8, 1.9, z)] for e in (-1, 1)], (x, 0.6, z), c)
            m.box(x, 1.88, z, 3.8, 0.08, 0.08, tone(c, 0.7)).plate([(x - 0.4, 0.02), (x + 0.4, 0.02), (x, 0.9)], z + 1.08, 0.3, tone(c, 0.6))
    return m


# ---------------------------------------------------------------- vehicles

def wheel(m, x, y, z, r, wide=0.24, rim="a8acb0"):
    m.rod((x - wide / 2, y, z), (x + wide / 2, y, z), r, r, "1a1a1c", 12).rod((x - wide / 2 - 0.02, y, z), (x + wide / 2 + 0.02, y, z), r * 0.55, r * 0.55, rim, 8)


def _wheels(m, w, l, r, spots=(-0.32, 0.32), rim="a8acb0"):
    for x in (-w / 2, w / 2):
        for z in spots:
            wheel(m, x, r, z * l, r, 0.24, rim)


def body(m, profile, w, colour, tuck=0.94):
    """A car's side view [(z, y)], drawn round and made w wide, a little narrower at its top."""
    pts = np.array(profile, float)
    lo, hi = pts[:, 1].min(), pts[:, 1].max()
    half = lambda y: w / 2 * (1 - (1 - tuck) * (y - lo) / max(hi - lo, 1e-6))
    right = [(half(y), y, z) for z, y in pts]
    left = [(-half(y), y, z) for z, y in pts]
    n, mid = len(pts), (0, pts[:, 1].mean(), pts[:, 0].mean())
    tris = [t for i in range(n) for j in [(i + 1) % n] for t in ([left[i], right[i], right[j]], [left[i], right[j], left[j]])]
    for side in (left, right):
        tris += [[side[0], side[k], side[k + 1]] for k in range(1, n - 1)]
    return m.solid(tris, mid, colour)


@builder("vehicle")
def car(colour="c03030", kind="sedan", l=4.2, glass="28384c", load=None, seed=1):
    """kind: sedan, classic, truck, jeep, van, bus, tractor, tuktuk, cart, wreck, scooter, quad. `load`: colour of what it carries."""
    m = Mesh()
    w, dark = l * 0.42, tone(colour, 0.62)
    if kind == "bus":
        L = l * 1.9
        m.box(0, 0.45, 0, w, 0.35, L, dark).bevel_box(0, 0.75, 0, w, 2.35, L, colour, 0.18).box(0, 1.35, 0, w + 0.03, 0.16, L * 0.99, "f4f0e4")
        for k in range(6):
            for x in (-w / 2, w / 2):
                m.box(x, 1.75, -L * 0.4 + k * L * 0.155, 0.06, 0.85, L * 0.13, glass)
        m.box(0, 1.6, L / 2, w * 0.86, 1.05, 0.06, glass).box(0, 2.72, L / 2, w * 0.6, 0.24, 0.08, "f4c030")
        for x in (-w * 0.36, w * 0.36):
            m.box(x, 0.85, L / 2 + 0.02, 0.3, 0.2, 0.06, "fff4c8")
        _wheels(m, w, L, 0.48)
    elif kind == "truck":
        m.box(0, 0.7, -l * 0.1, w * 0.7, 0.22, l * 1.24, "30302e")
        body(m, [(l * 0.24, 0.65), (l * 0.6, 0.65), (l * 0.61, 1.35), (l * 0.52, 2.35), (l * 0.24, 2.4)], w, colour)
        body(m, [(l * 0.36, 1.5), (l * 0.587, 1.5), (l * 0.53, 2.2), (l * 0.36, 2.22)], w * 1.02, glass, 0.97)
        m.box(0, 0.92, -l * 0.27, w * 1.05, 0.14, l * 0.96, "8a6a44")
        for x in (-1, 1):
            m.box(x * w * 0.51, 1.0, -l * 0.27, 0.09, 0.85, l * 0.96, dark)
            for k in range(5):
                m.box(x * w * 0.54, 1.0, -l * 0.7 + k * l * 0.215, 0.06, 0.95, 0.1, tone(colour, 0.8))
        m.box(0, 1.0, -l * 0.75, w, 0.85, 0.09, dark)
        if load:
            for k in range(6):
                m.rock((k % 2 - 0.5) * w * 0.45, 1.05, -l * 0.6 + (k // 2) * l * 0.3, w * 0.27, load, 0.8, k + 1, bands=3, sides=7)
        m.box(0, 0.75, l * 0.62, w * 0.9, 0.22, 0.12, "c8ccd0")
        for x in (-w * 0.34, w * 0.34):
            m.box(x, 1.02, l * 0.61, 0.26, 0.2, 0.05, "fff4c8")
        _wheels(m, w, l, 0.5, (-0.6, -0.34, 0.42))
    elif kind == "cart":
        m.box(0, 0.75, -0.6, 1.4, 0.14, 2.0, tone(colour, 0.8))
        for s in (-1, 1):
            m.box(s * 0.68, 0.85, -0.6, 0.08, 0.5, 2.0, colour)
            centre = np.array([s * 0.86, 0.68, -0.6])
            ring = [centre + [0, math.sin(a) * 0.66, math.cos(a) * 0.66] for a in np.linspace(0, 6.283, 13)]
            m.tube(ring, 0.05, "4a3320", 4)
            for p in ring[:-1:2]:
                m.rod(centre, p, 0.03, 0.03, "6a4a2c", 4)
            m.rod((s * 0.5, 0.9, 0.3), (s * 0.36, 1.0, 2.7), 0.045, 0.04, "4a3320", 4)
        m.box(0, 1.0, 0.1, 1.3, 0.35, 0.5, "a02c24")
        for sx in (-0.62, 0.62):
            for sz in (-1.4, 0.2):
                m.box(sx, 1.2, sz, 0.05, 1.1, 0.05, "4a3320")
        m.box(0, 2.3, -0.6, 1.6, 0.08, 2.0, "e8c040")
        for k in range(8):
            m.box(-0.7 + k * 0.2, 2.14, 0.4, 0.1, 0.18, 0.04, ("c83028", "f4f0e0")[k % 2])
        m.add(quadruped("7a5a3a", 1.35, mane="2a1c14"), (0, 0, 1.95))
        person(m, 0, 1.3, 0.05, "3a5a8a", pose="sit", hat="e8dcc0")
    elif kind == "tractor":
        body(m, [(0.1, 0.75), (1.55, 0.75), (1.6, 1.15), (1.5, 1.5), (0.1, 1.6)], 0.85, colour)
        m.box(0, 0.85, 1.58, 0.6, 0.5, 0.06, "303234").cyl(0.28, 1.5, 0.9, 0.05, 0.05, 0.9, "303234", 6)
        m.box(0, 0.7, -0.6, 0.9, 0.5, 1.3, dark)
        for x in (-0.6, 0.6):
            m.box(x, 1.5, -1.05, 0.07, 1.25, 0.07, dark).box(x, 1.5, 0.05, 0.07, 1.25, 0.07, dark)
            m.tube([(x * 1.55, 1.2, -1.75), (x * 1.55, 1.95, -1.2), (x * 1.55, 1.95, -0.5), (x * 1.55, 1.3, 0.1)], 0.13, colour, 4)
            wheel(m, x * 1.55, 0.95, -0.75, 0.92, 0.42, "e8c040")
            wheel(m, x * 1.1, 0.5, 1.2, 0.5, 0.26, "e8c040")
        m.box(0, 2.75, -0.5, 1.5, 0.12, 1.5, colour)
        person(m, 0, 1.25, -0.6, "3a6a9a", pose="sit", hat="d8c088")
    elif kind == "scooter":
        for z in (-0.6, 0.62):
            wheel(m, 0, 0.27, z, 0.27, 0.13)
        body(m, [(-0.8, 0.45), (0.15, 0.32), (0.3, 0.4), (0.0, 0.72), (-0.75, 0.78)], 0.34, colour)
        m.box(0, 0.78, -0.4, 0.3, 0.12, 0.75, "201c1a").tube([(0, 0.3, 0.62), (0, 0.75, 0.48), (0, 1.08, 0.36)], [0.05, 0.09, 0.05], colour, 5)
        m.box(0, 1.05, 0.34, 0.62, 0.05, 0.05, "303234").ball(0, 0.92, 0.5, 0.1, "fff4c8", 6)
        person(m, 0, 0.86, -0.25, "e8e0d0" if seed % 2 else "2a6a9a", pose="sit", s=0.95)
        m.dome(0, 0.86 + 0.95 * 0.76, -0.25, 0.17, colour, 0.17, 8, 3)
    elif kind == "quad":
        for sx in (-1, 1):
            for sz in (-1, 1):
                wheel(m, sx * 0.5, 0.36, sz * 0.62, 0.36, 0.28)
                m.box(sx * 0.48, 0.74, sz * 0.62, 0.42, 0.07, 0.7, colour)
        body(m, [(-0.85, 0.5), (0.85, 0.5), (0.9, 0.8), (0.4, 0.98), (-0.8, 0.86)], 0.5, colour)
        m.box(0, 0.95, -0.3, 0.36, 0.1, 0.8, "201c1a").rod((0, 0.9, 0.5), (0, 1.2, 0.36), 0.05, 0.04, "303234", 5).box(0, 1.18, 0.34, 0.8, 0.05, 0.05, "303234")
        person(m, 0, 1.02, -0.25, "f0f0f0", pose="ride", s=0.95, hat=None)
        m.dome(0, 1.02 + 0.95 * 0.76, -0.25, 0.17, "202020", 0.17, 8, 3)
    elif kind == "tuktuk":
        body(m, [(-l * 0.5, 0.35), (l * 0.32, 0.35), (l * 0.5, 0.55), (l * 0.44, 0.95), (l * 0.22, 1.0), (-l * 0.5, 1.0)], w, colour)
        body(m, [(l * 0.2, 1.0), (l * 0.42, 1.0), (l * 0.3, 1.75), (l * 0.18, 1.75)], w * 0.94, glass)
        m.bevel_box(0, 1.75, -l * 0.12, w * 1.05, 0.14, l * 0.88, "f4e8c8" if colour != "f4e8c8" else "c03028")
        for x in (-1, 1):
            for z in (-0.46, -0.05):
                m.box(x * w * 0.46, 1.0, l * z, 0.06, 0.76, 0.06, "2a2a2c")
        m.box(0, 0.8, -l * 0.3, w * 0.8, 0.22, l * 0.22, "7a3a24").ball(0, 0.72, l * 0.48, 0.12, "fff4c8", 6)
        wheel(m, 0, 0.27, l * 0.36, 0.27, 0.16)
        _wheels(m, w, l, 0.27, (-0.34,))
        person(m, 0, 0.72, l * 0.02, "f4f4f0", pose="sit", s=0.8)
    else:
        rusty = kind == "wreck"
        high = {"jeep": 0.62, "van": 0.5}.get(kind, 0.36)
        g = "2a1c14" if rusty else glass
        if kind == "van":
            body(m, [(-l * 0.5, high), (l * 0.5, high), (l * 0.5, high + 0.7), (l * 0.36, high + 1.55), (-l * 0.5, high + 1.6)], w, colour, 0.92)
            body(m, [(-l * 0.44, high + 0.85), (l * 0.44, high + 0.85), (l * 0.34, high + 1.4), (-l * 0.44, high + 1.42)], w * 0.99, g, 0.96)
            m.box(0, high + 0.62, 0, w * 0.985, 0.12, l * 0.98, "f4f0e4")
        elif kind == "jeep":
            body(m, [(-l * 0.48, high), (l * 0.5, high), (l * 0.5, high + 0.55), (l * 0.16, high + 0.66), (-l * 0.48, high + 0.66)], w, colour, 0.98)
            body(m, [(-l * 0.46, high + 0.66), (l * 0.15, high + 0.66), (l * 0.06, high + 1.28), (-l * 0.46, high + 1.3)], w * 0.95, g, 0.95)
            m.box(0, high + 1.28, -l * 0.2, w * 0.93, 0.1, l * 0.56, colour)
            for k in range(3):
                m.box(0, high + 1.42, -l * 0.4 + k * l * 0.2, w * 0.86, 0.05, 0.05, "303234").box((k - 1) * w * 0.26, high + 1.44, -l * 0.2, w * 0.24, 0.26, l * 0.3, ("8a7a50", "a04030", "4a6a4a")[k])
            wheel(m, 0, high + 0.55, -l * 0.52, 0.34, 0.2)
        else:  # sedan, classic, wreck
            tail = [(-l * 0.5, high + 0.12), (-l * 0.5, high + 0.6)] if kind != "classic" else [(-l * 0.54, high + 0.16), (-l * 0.56, high + 0.7)]
            body(m, tail + [(-l * 0.22, high + 0.62), (l * 0.12, high + 0.62), (l * 0.44, high + 0.5), (l * 0.5, high + 0.3), (l * 0.48, high)] + [(-l * 0.46, high)], w, colour, 0.93)
            roof_ = 1.08 if not rusty else 1.12
            body(m, [(-l * 0.3, high + 0.6), (l * 0.14, high + 0.6), (l * 0.02, high + roof_), (-l * 0.22, high + roof_)], w * 0.88, g, 0.84)
            m.box(0, high + roof_ - 0.02, -l * 0.1, w * 0.76, 0.07, l * 0.25, tone(colour, 1.05))
            if kind == "classic":
                for x in (-w * 0.44, w * 0.44):
                    m.solid([[(x - 0.06, high + 0.6, -l * 0.3), (x + 0.06, high + 0.6, -l * 0.3), (x, high + 0.95, -l * 0.57)], [(x - 0.06, high + 0.6, -l * 0.3), (x, high + 0.95, -l * 0.57), (x - 0.05, high + 0.5, -l * 0.56)],
                             [(x + 0.06, high + 0.6, -l * 0.3), (x + 0.05, high + 0.5, -l * 0.56), (x, high + 0.95, -l * 0.57)]], (x, high + 0.62, -l * 0.45), colour)
                    m.ball(x, high + 0.55, -l * 0.57, 0.08, "ff4030", 5)
                m.box(0, high + 0.3, 0, w * 0.985, 0.07, l * 0.92, "e8ecf0").box(0, high + 0.02, l * 0.5, w * 0.95, 0.2, 0.14, "e0e4e8")
            if rusty:
                for k in range(5):
                    m.box((k - 2) * w * 0.17, high + 0.52, l * 0.28 + 0.1 * (k % 2), w * 0.12, 0.05, l * 0.2, tone(colour, (0.6, 1.3)[k % 2]))
        if not rusty:
            for x in (-w * 0.35, w * 0.35):
                m.box(x, high + 0.28, l * 0.5, 0.3, 0.16, 0.06, "fff4c8").box(x, high + 0.36, -l * 0.505, 0.28, 0.13, 0.06, "d02020")
            m.box(0, high + 0.02, l * 0.5, w * 0.9, 0.13, 0.1, "b8bcc0")
        _wheels(m, w * 0.96, l, (0.42 if kind == "jeep" else 0.31) * (0.8 if rusty else 1), (-0.31, 0.31), "7a4a2c" if rusty else "a8acb0")
    return m


@builder("vehicle")
def train(cars=4, colour="c03028", trim="f0e8d0", kind="coach", rail="50483c", rust=False, seed=1):
    """kind: coach, diesel, steam, tram, bullet, freight."""
    m = Mesh()
    l = 8.0 if kind == "tram" else 11.0
    total = cars * (l + 0.8)
    m.prism([(-total / 2 - 3, -1.5), (total / 2 + 3, -1.5), (total / 2 + 3, 1.5), (-total / 2 - 3, 1.5)], -0.4, 0.12, "8a8078", inset=0.96)
    for k in range(int(total / 1.6)):
        m.box(-total / 2 + k * 1.6, 0.1, 0, 0.35, 0.1, 2.4, "5a4430")
    for z in (-0.75, 0.75):
        m.box(0, 0.18, z, total + 6, 0.14, 0.1, rail)
    for k in range(cars):
        x = -total / 2 + (k + 0.5) * (l + 0.8)
        lead = k == cars - 1
        if kind == "steam" and lead:
            boiler = tone("4a3020", 1.1) if rust else "232327"
            m.box(x - l * 0.05, 0.75, 0, l * 0.96, 0.35, 2.2, tone(boiler, 0.8))
            m.rod((x - l * 0.2, 2.0, 0), (x + l * 0.42, 2.0, 0), 0.98, 0.98, boiler, 14).rod((x + l * 0.42, 2.0, 0), (x + l * 0.47, 2.0, 0), 0.9, 0.7, tone(boiler, 1.5), 14)
            for f in (-0.1, 0.1, 0.3):
                m.rod((x + l * f, 2.0, 0), (x + l * f + 0.12, 2.0, 0), 1.02, 1.02, "c8a040" if not rust else "7a4424", 14)
            m.cyl(x + l * 0.33, 2.85, 0, 0.24, 0.42, 1.1, boiler, 10).dome(x + l * 0.1, 2.85, 0, 0.42, boiler, 0.6, 9, 3).cyl(x - l * 0.08, 2.9, 0, 0.2, 0.2, 0.5, "c8a040", 7)
            m.box(x - l * 0.33, 1.1, 0, l * 0.24, 2.1, 2.4, colour).box(x - l * 0.33, 3.2, 0, l * 0.3, 0.16, 2.8, tone(boiler, 1.2))
            for z in (-1.22, 1.22):
                m.box(x - l * 0.33, 2.2, z, l * 0.14, 0.7, 0.05, "28384c")
                for f in (-0.3, -0.1, 0.1):
                    m.rod((x + l * f, 0.78, z * 0.8 - 0.09), (x + l * f, 0.78, z * 0.8 + 0.09), 0.62, 0.62, "8a2820" if not rust else "6a3a20", 12)
                m.box(x - l * 0.08, 0.7, z * 0.9, l * 0.46, 0.14, 0.1, "c8ccd0" if not rust else "7a4a2c")
                m.rod((x + l * 0.33, 0.55, z * 0.8 - 0.08), (x + l * 0.33, 0.55, z * 0.8 + 0.08), 0.38, 0.38, "2a2a2c", 10)
            m.plate([(x + l * 0.43, 0.3), (x + l * 0.52, 0.3), (x + l * 0.45, 1.0)], 0, 2.2, tone(colour, 0.8)).ball(x + l * 0.48, 2.95, 0, 0.24, "fff0b0", 7)
            if not rust:
                for i in range(5):
                    m.ball(x + l * 0.33 - i * 1.7, 4.6 + i * 0.75, 0.1 * i, 0.55 + i * 0.32, tone("e8e8e6", 1 - 0.03 * i), 7, 0.9, 0.2, i + 1)
            continue
        if kind == "freight":
            m.box(x, 0.75, 0, l, 0.25, 2.3, "3a3632").box(x, 1.0, 0, l * 0.98, 2.1, 2.4, colour if k % 3 else tone(trim, 0.9))
            for f in np.linspace(-0.45, 0.45, 9):
                m.box(x + f * l, 1.0, 0, 0.12, 2.12, 2.5, tone(colour, 0.8))
        else:
            m.box(x, 0.7, 0, l * 0.98, 0.35, 2.2, "33302e")
            m.bevel_box(x, 1.0, 0, l, 2.3, 2.5, colour, 0.22)
            m.box(x, 1.55, 0, l * 0.985, 0.18, 2.54, trim).box(x, 2.92, 0, l * 0.96, 0.2, 2.2, trim).box(x, 3.22, 0, l * 0.9, 0.18, 1.5, tone(trim, 0.85))
            n = 6 if kind != "tram" else 5
            for z in (-1.26, 1.26):
                for i in range(n):
                    m.box(x + (i - (n - 1) / 2) * l * 0.86 / n, 1.95, z, l * 0.86 / n * 0.74, 0.78, 0.06, "28384c")
            for s in (-1, 1):
                m.box(x + s * l / 2, 1.95, 0, 0.06, 0.8, 1.7, "28384c")
        if kind == "tram":
            m.tube([(x - 0.5, 3.4, 0), (x + 0.4, 4.1, 0), (x - 0.4, 4.8, 0)], 0.045, "303030", 4).box(x - 0.4, 4.78, 0, 0.1, 0.06, 1.3, "303030")
            m.ball(x + l / 2 + 0.05, 1.3, 0, 0.16, "fff4c8", 7).box(x + l / 2, 2.95, 0, 0.12, 0.3, 1.2, "f4e8c0")
        elif kind == "diesel" and lead:
            m.box(x + l * 0.42, 1.0, 0, l * 0.2, 1.5, 2.3, colour).box(x + l * 0.52, 1.1, 0, 0.1, 0.3, 2.2, "f4c030").ball(x + l * 0.53, 1.9, 0, 0.18, "fff4c8", 6)
        for dx in (-0.36, -0.24, 0.24, 0.36):
            for z in (-0.9, 0.9):
                m.rod((x + dx * l, 0.6, z - 0.1), (x + dx * l, 0.6, z + 0.1), 0.4, 0.4, "2a2a2c", 10)
    if kind == "bullet":
        for s in (-1, 1):
            x0 = s * total / 2
            sect = [(0.0, 1.0, 1.0), (1.8, 0.86, 0.94), (3.6, 0.58, 0.78), (5.2, 0.3, 0.45)]
            for (d0, t0, w0), (d1, t1, w1) in zip(sect, sect[1:]):
                a = [(x0 + s * d0, y, z) for y, z in ((0.8, -1.25 * w0), (0.8 + 2.3 * t0, -1.1 * w0), (0.8 + 2.3 * t0, 1.1 * w0), (0.8, 1.25 * w0))]
                b = [(x0 + s * d1, y, z) for y, z in ((0.8, -1.25 * w1), (0.8 + 2.3 * t1, -1.1 * w1), (0.8 + 2.3 * t1, 1.1 * w1), (0.8, 1.25 * w1))]
                m.solid([t for i in range(4) for j in [(i + 1) % 4] for t in ([a[i], a[j], b[j]], [a[i], b[j], b[i]])] + ([[b[0], b[1], b[2]], [b[0], b[2], b[3]]] if d1 > 5 else []), (x0 + s * (d0 + d1) / 2, 1.5, 0), colour)
            m.box(x0 + s * 1.3, 2.6, 0, 0.9, 0.35, 1.7, "28384c")
    return m


def hull_shell(m, l, w, h, colour, inside, bow=0.34, stern=0.8, sheer=0.35, keel=None):
    """An open hull: sides that flare from the waterline and rise to the bow."""
    n = 9
    f = np.linspace(-0.5, 0.5, n)
    half = np.array([w / 2 * (stern if u < -0.45 else 1.0) * (1 - max(0, (u - 0.5 + bow) / bow) ** 1.8) for u in f])
    half[-1] = 0.02
    top = h * (1 + sheer * (2 * f) ** 2 * np.where(f > 0, 1.0, 0.4))
    for s in (-1, 1):
        outer = [(s * half[i], top[i], f[i] * l) for i in range(n)]
        mid = [(s * half[i] * 0.88, h * 0.35, f[i] * l * 0.97) for i in range(n)]
        foot = [(s * half[i] * 0.55, -0.35 * h, f[i] * l * 0.9) for i in range(n)]
        for a, b, c in ((foot, mid, keel or tone(colour, 0.6)), (mid, outer, colour)):
            m.solid([t for i in range(n - 1) for t in ([a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]])], (0, h * 0.4, 0), c)
        inner = [(p[0] * 0.86, p[1] - h * 0.02, p[2] * 0.98) for p in outer]
        floor = [(p[0] * 0.7, h * 0.45, p[2] * 0.94) for p in outer]
        m.tris([t for i in range(n - 1) for a, b, c, d in [(inner[i], inner[i + 1], floor[i + 1], floor[i])] for t in ([a, b, c], [a, c, d], [a, c, b], [a, d, c])], inside)
        m.tube(outer, max(l * 0.006, 0.05), tone(colour, 1.2), 4)
    m.solid([[(-half[0], top[0], -l / 2), (half[0], top[0], -l / 2), (half[0] * 0.55, -0.35 * h, -l * 0.45)], [(-half[0], top[0], -l / 2), (half[0] * 0.55, -0.35 * h, -l * 0.45), (-half[0] * 0.55, -0.35 * h, -l * 0.45)]], (0, h * 0.4, 0), colour)
    deck = [(half[i] * 0.72, f[i] * l * 0.94) for i in range(n)]
    m.tris([t for i in range(n - 1) for (x0, z0), (x1, z1) in [(deck[i], deck[i + 1])] for t in ([(-x0, h * 0.46, z0), (x1, h * 0.46, z1), (x0, h * 0.46, z0)], [(-x0, h * 0.46, z0), (-x1, h * 0.46, z1), (x1, h * 0.46, z1)])], tone(inside, 1.15))
    return top


def sheet(m, corners, colour, n=4, belly=0.0, stripes=None):
    """A sail between four corners (foot front, foot back, head back, head front), bellied to +x, seen from both sides."""
    a, b, c, d = (np.asarray(p, float) for p in corners)
    at = lambda u, v: (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + np.array([belly * math.sin(math.pi * u) * math.sin(math.pi * min(v + 0.15, 1)), 0, 0])
    for j in range(n):
        colr = stripes[j % len(stripes)] if stripes else tone(colour, 0.95 + 0.06 * (j % 2))
        for i in range(3):
            m.quad(at(i / 3, j / n), at((i + 1) / 3, j / n), at((i + 1) / 3, (j + 1) / n), at(i / 3, (j + 1) / n), colr)


@builder("vehicle")
def boat(l=8.0, hull="8a5a34", kind="fishing", sail="f0e8d8", trim="f4f4f4", n=1, spread=10.0, water=None, funnel="c03028", seed=1):
    """kind: fishing, sail, junk, felucca, canoe, gondola, longtail, ship, cruise, yacht, ferry, raft, longship, airboat, dinghy."""
    one = Mesh()
    slim = kind in ("canoe", "gondola", "longtail", "longship")
    w = l * (0.17 if slim else 0.24 if kind in ("ship", "cruise", "ferry") else 0.34)
    h = l * (0.055 if kind in ("canoe", "gondola", "longtail") else 0.075 if kind in ("ship", "cruise", "ferry") else 0.12)
    wood = blend(hull, "d8b080", 0.5)
    if kind == "raft":
        for k in range(8):
            x = (k - 3.5) * l * 0.04
            one.tube([(x, 0.2, -l * 0.5), (x, 0.18, l * 0.3), (x, 0.5, l * 0.5)], l * 0.02, tone(hull, 0.9 + 0.06 * (k % 3)), 6)
        for z in (-0.35, 0, 0.3):
            one.box(0, 0.2 + l * 0.02, z * l, l * 0.34, 0.05, 0.12, tone(hull, 0.7))
        person(one, 0, 0.3, -l * 0.3, "2a4a6a", hat="d8c088", brim=0.4)
        one.rod((0.3, 1.4, -l * 0.28), (0.9, -0.4, -l * 0.4), 0.04, 0.04, "c8b060", 4)
        for s in (-1, 1):
            one.box(s * l * 0.07, 0.3, l * 0.05, l * 0.1, 0.5, l * 0.09, "e8d8a0")
    elif kind == "dinghy":
        for s in (-1, 1):
            one.tube([(s * w * 0.42, 0.35, -l * 0.5), (s * w * 0.42, 0.38, l * 0.15), (s * w * 0.26, 0.5, l * 0.38), (0, 0.62, l * 0.5)], [w * 0.15] * 4, hull, 8)
        one.box(0, 0.2, -l * 0.08, w * 0.72, 0.12, l * 0.8, "5a5e64").box(0, 0.3, -l * 0.52, w * 0.2, 0.8, 0.3, "202428")
        for k in range(4):
            person(one, (k % 2 - 0.5) * w * 0.7, 0.55, -l * 0.25 + (k // 2) * l * 0.28, "d02c20", pose="sit", hat=None)
    elif kind in ("ship", "cruise", "ferry"):
        hull_shell(one, l, w, h, hull, "c8c4b8", 0.3, 0.92, 0.45)
        decks, tall = {"ship": 3, "cruise": 5, "ferry": 2}[kind], l * (0.05 if kind != "cruise" else 0.03)
        one.box(0, h * 0.9, -l * 0.02, w * 0.9, 0.12, l * 0.74, tone(trim, 0.85))
        for k in range(decks):
            y, d, z = h * 0.95 + k * tall, l * (0.66 - 0.06 * k if kind != "ship" else 0.4 - 0.07 * k), -l * (0.05 + 0.012 * k if kind != "ship" else 0.16)
            ww = w * (0.86 - 0.05 * k)
            one.box(0, y, z, ww, tall, d, tone(trim, 1.0 - 0.03 * (k % 2)))
            for x in (-ww / 2, ww / 2):
                cols = max(int(d / (l * 0.035)), 4)
                for i in range(cols):
                    one.box(x, y + tall * 0.35, z - d / 2 + (i + 0.5) * d / cols, 0.08, tall * 0.4, d / cols * 0.6, "28384c")
            one.box(0, y + tall * 0.35, z + d / 2, ww * 0.8, tall * 0.4, 0.08, "28384c").box(0, y + tall, z, ww * 1.06, l * 0.004, d * 1.03, tone(trim, 0.9))
        y = h * 0.95 + decks * tall
        one.cyl(0, y, -l * 0.2, l * 0.026, l * 0.022, l * 0.075, funnel, 10).cyl(0, y + l * 0.055, -l * 0.2, l * 0.0235, l * 0.0225, l * 0.012, "f4f4f0", 10).cyl(0, y + l * 0.075, -l * 0.2, l * 0.023, l * 0.023, l * 0.008, "202020", 10)
        one.rod((0, y, -l * 0.02), (0, y + l * 0.09, -l * 0.03), l * 0.004, l * 0.002, "e8e8e8", 5)
        for s in (-1, 1):
            for k in range(3):
                one.bevel_box(s * w * 0.46, h * 1.25, -l * 0.24 + k * l * 0.09, l * 0.014, l * 0.014, l * 0.05, "f08020")
    else:
        hull_shell(one, l, w, h, hull, wood, 0.42 if not slim else 0.3, 0.85 if not slim else 0.25, 0.7 if kind in ("gondola", "longtail", "longship") else 0.4)
        deck = h * 0.95
        if kind == "sail":
            one.rod((0, h * 0.4, l * 0.06), (0, l * 1.05, l * 0.05), l * 0.012, l * 0.007, "d8d0c0", 6).rod((0, deck + l * 0.1, l * 0.05), (0, deck + l * 0.09, -l * 0.38), l * 0.008, l * 0.006, "d8d0c0", 5)
            sheet(one, [(0, deck + l * 0.12, l * 0.04), (0, deck + l * 0.11, -l * 0.37), (0, l * 1.0, l * 0.035), (0, l * 1.02, l * 0.045)], sail, 5, l * 0.05)
            sheet(one, [(0, deck + l * 0.03, l * 0.46), (0, deck + l * 0.1, l * 0.1), (0, l * 0.86, l * 0.055), (0, l * 0.88, l * 0.065)], tone(sail, 0.94), 4, l * 0.04)
            person(one, w * 0.2, h * 0.6, -l * 0.3, "2a5a9a", pose="sit", s=min(1, l / 6))
        elif kind == "junk":
            for z, size in ((0.08, 1.0), (-0.28, 0.72)):
                mast = l * 0.86 * size
                one.rod((0, h * 0.4, l * z), (0, mast + l * 0.06, l * z), l * 0.011, l * 0.007, "4a3020", 6)
                n_ = 6
                for k in range(n_):  # ribbed fan sail
                    y0, y1 = deck + mast * (0.14 + 0.13 * k), deck + mast * (0.14 + 0.13 * (k + 1))
                    lead, back = l * (0.12 + 0.012 * k) * size, l * (0.26 - 0.03 * k) * size
                    lead1, back1 = l * (0.12 + 0.012 * (k + 1)) * size, l * (0.26 - 0.03 * (k + 1)) * size
                    b = l * 0.025
                    one.quad((0, y0, l * z + lead), (b, y0 - l * 0.02, l * z - back), (b, y1 - l * 0.02, l * z - back1), (0, y1, l * z + lead1), tone(sail, 0.92 + 0.1 * (k % 2)))
                    one.rod((0, y0, l * z + lead), (b, y0 - l * 0.02, l * z - back), l * 0.004, l * 0.004, "4a3020", 4)
            one.box(0, h * 0.9, -l * 0.3, w * 0.8, l * 0.1, l * 0.3, tone(hull, 1.1)).box(0, h * 0.9 + l * 0.1, -l * 0.3, w * 0.92, l * 0.012, l * 0.34, "c8a060")
            for x in (-w * 0.41, w * 0.41):
                for k in range(4):
                    one.box(x, h * 0.9 + l * 0.035, -l * 0.41 + k * l * 0.073, 0.05, l * 0.04, l * 0.045, "ffd890")
        elif kind == "felucca":
            one.rod((0, h * 0.4, l * 0.14), (0, l * 0.52, l * 0.16), l * 0.013, l * 0.009, "6a4a30", 6).rod((0, l * 0.18, l * 0.44), (0, l * 1.12, -l * 0.2), l * 0.009, l * 0.005, "6a4a30", 5)
            sheet(one, [(0, l * 0.2, l * 0.42), (0, l * 0.19, -l * 0.36), (0, l * 1.1, -l * 0.2), (0, l * 1.11, -l * 0.19)], sail, 5, l * 0.06)
            person(one, 0, h * 0.6, -l * 0.36, "e8e4d8", pose="sit", robe=None, s=min(1, l / 7), hat="f4f0e8", brim=0.15)
        elif kind == "longship":
            one.rod((0, h * 0.4, 0), (0, l * 0.62, 0), l * 0.012, l * 0.009, "5a4030", 6).rod((-w * 1.5, l * 0.58, 0), (w * 1.5, l * 0.58, 0), l * 0.007, l * 0.007, "5a4030", 5)
            for k in range(6):
                x0, x1 = -w * 1.4 + k * w * 0.467, -w * 1.4 + (k + 1) * w * 0.467
                one.quad((x0, l * 0.17, l * 0.05), (x1, l * 0.17, l * 0.05), (x1, l * 0.57, 0), (x0, l * 0.57, 0), sail if k % 2 else "c03028")
            for s in (-1, 1):
                one.tube([(0, h, s * l * 0.48), (0, l * 0.17, s * l * 0.56), (0, l * 0.24, s * l * 0.53)], [l * 0.016, l * 0.012, l * 0.014], hull, 6)
                for k in range(7):
                    one.rod((s * w * 0.48, h * 1.02, -l * 0.27 + k * l * 0.09), (s * w * 0.55, h * 1.02, -l * 0.27 + k * l * 0.09), l * 0.034, l * 0.034, ("c03028", "f0c040")[k % 2], 9)
        elif kind == "yacht":
            body(one, [(-l * 0.34, deck), (l * 0.18, deck), (l * 0.04, deck + l * 0.09), (-l * 0.3, deck + l * 0.09)], w * 0.72, trim, 0.9)
            body(one, [(-l * 0.31, deck + l * 0.03), (l * 0.135, deck + l * 0.03), (l * 0.065, deck + l * 0.07), (-l * 0.31, deck + l * 0.07)], w * 0.73, "28384c", 0.95)
            body(one, [(-l * 0.24, deck + l * 0.09), (l * 0.0, deck + l * 0.09), (-l * 0.05, deck + l * 0.15), (-l * 0.22, deck + l * 0.15)], w * 0.56, trim, 0.9)
            one.box(0, deck + l * 0.15, -l * 0.14, w * 0.6, l * 0.008, l * 0.2, tone(trim, 0.9)).rod((0, deck + l * 0.15, -l * 0.18), (0, deck + l * 0.24, -l * 0.2), l * 0.004, l * 0.003, "d8dce0", 4)
            one.box(0, deck * 0.9, -l * 0.42, w * 0.66, l * 0.008, l * 0.14, "b08050")
        elif kind == "gondola":
            one.tube([(0, h, l * 0.46), (0, l * 0.13, l * 0.54), (0, l * 0.17, l * 0.52)], [l * 0.014, l * 0.011, l * 0.02], "d8dce0", 5)
            one.box(0, h * 0.5, -l * 0.02, w * 0.6, h * 0.55, l * 0.1, "a02430")
            person(one, 0, h * 0.8, -l * 0.33, "f4f4f4", hat="e8d060")
            one.rod((0.4, 1.7, -l * 0.3), (1.2, -0.3, -l * 0.42), 0.04, 0.05, "a07848", 4)
        elif kind in ("fishing", "longtail"):
            one.box(0, h * 0.6, -l * 0.2, w * 0.52, l * 0.17, l * 0.17, trim).box(0, h * 0.6 + l * 0.095, -l * 0.114, w * 0.44, l * 0.05, 0.05, "28384c").box(0, h * 0.6 + l * 0.17, -l * 0.19, w * 0.62, l * 0.015, l * 0.22, tone(hull, 1.1))
            one.box(0, h * 0.72, 0, w * 0.965, h * 0.12, l * 0.5, trim)
            if kind == "fishing":
                one.rod((0, h * 0.6, l * 0.06), (0, l * 0.42, l * 0.05), l * 0.01, l * 0.006, "8a6a44", 5).rod((0, l * 0.38, l * 0.05), (0, h * 1.5, l * 0.46), l * 0.003, l * 0.003, "303030", 3)
                for k in range(3):
                    one.ball((k - 1) * w * 0.2, h * 0.75, l * 0.18, l * 0.03, ("f08030", "f4f4f0", "3a9ab0")[k], 6)
            else:
                one.rod((0, h + 0.5, -l * 0.42), (0, 0, -l * 0.74), 0.06, 0.05, "303030", 5).tube([(0, h * 1.3, l * 0.46), (0, l * 0.15, l * 0.56)], [l * 0.02, l * 0.012], hull, 5)
                for k in range(3):
                    one.ball(0, l * (0.1 + 0.018 * k), l * (0.51 + 0.012 * k), l * 0.024, ("f0c030", "e84060", "40b060")[k], 6)
        elif kind == "airboat":
            c = np.array([0, h + l * 0.17, -l * 0.34])
            one.tube([c + [math.cos(a) * l * 0.16, math.sin(a) * l * 0.16, 0] for a in np.linspace(0, 6.283, 13)], l * 0.01, "9098a0", 4)
            for a in range(4):
                one.rod(c, c + [math.cos(a * 1.57 + 0.4) * l * 0.15, math.sin(a * 1.57 + 0.4) * l * 0.15, 0], l * 0.02, l * 0.012, "303438", 4)
            for k in range(2):
                person(one, 0, h + 0.3 + 0.5 * k, l * (0.1 - 0.22 * k), ("e8a030", "3a6a9a")[k], pose="sit")
        elif kind == "canoe":
            for k in range(2):
                person(one, 0, h * 0.55, l * (0.2 - 0.42 * k), ("d03830", "f0c030")[k], pose="sit", hat="d8c088" if k else None)
                one.rod((0.5, 1.1, l * (0.24 - 0.42 * k)), (0.9, 0.0, l * (0.1 - 0.42 * k)), 0.04, 0.03, "a07848", 4)
    if n == 1:
        m = one if water else Mesh().add(one, yaw=math.pi / 2)
    else:
        m, rng = Mesh(), rng_of(seed)
        for k in range(n):
            a, far = k * 2.4, spread * math.sqrt(k / n)
            m.add(one, (math.cos(a) * far, 0, math.sin(a) * far), rng.uniform(-0.6, 0.6) + math.pi / 2)
    if water:
        m.add(pool(l * (1.8 + (n > 1)), l * 1.3, water, water), (0, -0.2, 0))
    return m


@builder("vehicle")
def balloon(n=5, colours=("d83030", "f0b020", "2a70c0", "30a060", "8040a0", "f4f4f4"), y=45.0, spread=70.0, r=7.0, seed=1):
    """Hot-air balloons with gores of two colours, their baskets on ropes and a flame."""
    m, rng = Mesh(), rng_of(seed)
    curve = [(0.0, 0.2), (0.3, 0.42), (0.75, 0.78), (1.2, 0.98), (1.6, 0.95), (1.95, 0.7), (2.2, 0.36), (2.3, 0.0)]
    for k in range(n):
        x, z, base = (0, 0, y) if k == 0 else (rng.uniform(-spread, spread), rng.uniform(-spread, spread) * 0.5, y * rng.uniform(0.55, 1.5))
        a, b, size = colours[k % len(colours)], colours[(k + 2) % len(colours)], r * rng.uniform(0.85, 1.12)
        turn = np.arange(13) * math.pi / 6
        for g in range(12):
            tris = []
            for (y0, r0), (y1, r1) in zip(curve, curve[1:]):
                p = [(x + rr * size * math.cos(t), base + yy * size, z + rr * size * math.sin(t)) for yy, rr, t in ((y0, r0, turn[g]), (y0, r0, turn[g + 1]), (y1, r1, turn[g + 1]), (y1, r1, turn[g]))]
                tris += [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
            m.solid(tris, (x, base + 1.3 * size, z), a if g % 2 else b)
        m.bevel_box(x, base - r * 0.55, z, r * 0.24, r * 0.2, r * 0.24, "8a5c34").ball(x, base - r * 0.06, z, r * 0.05, "ffb040", 6, 1.6)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.rod((x + sx * r * 0.11, base - r * 0.36, z + sz * r * 0.11), (x + sx * size * 0.14, base + 0.02 * size, z + sz * size * 0.14), 0.05, 0.05, "5a4a3a", 3)
    return m


@builder("vehicle")
def cable_car(h=22.0, span=60.0, cabin="d03028", cables="30343a", tower_colour="8a9096", cabins=2, chairs=False, seed=1):
    """Two lattice towers and glazed cabins (or `chairs`) on the rope between them."""
    m = Mesh()
    for s in (-1, 1):
        x = s * span / 2
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.rod((x + sx * h * 0.07, -1, sz * h * 0.07), (x + sx * h * 0.02, h, sz * h * 0.02), 0.16, 0.12, tower_colour, 4)
        for k in range(4):
            r0, r1, y0, y1 = h * (0.07 - 0.0125 * k), h * (0.07 - 0.0125 * (k + 1)), h * k / 4, h * (k + 1) / 4
            for z in (-1, 1):
                m.rod((x - r0, y0, z * r0), (x + r1, y1, z * r1), 0.07, 0.07, tower_colour, 3).rod((x + z * r0, y0, -r0), (x + z * r1, y1, r1), 0.07, 0.07, tower_colour, 3)
        m.box(x, h, 0, 1.2, 0.5, 4.4, tone(tower_colour, 0.85))
        for z in (-1.8, 1.8):
            m.rod((x - 0.5, h + 0.65, z), (x + 0.5, h + 0.65, z), 0.28, 0.28, "303438", 8)
    for z in (-1.8, 1.8):
        line = [(-span / 2 - 14, h - 3.2, z), (-span / 2, h + 0.9, z), (-span / 4, h + 0.25, z), (0, h, z), (span / 4, h + 0.25, z), (span / 2, h + 0.9, z), (span / 2 + 14, h - 3.2, z)]
        m.tube(line, 0.07, cables, 4)
    for k in range(cabins * (3 if chairs else 1)):
        count = cabins * (3 if chairs else 1)
        x, z = -span * 0.32 + span * 0.64 * (k + 0.5) / count, -1.8 if k % 2 else 1.8
        m.tube([(x, h + 0.2, z), (x, h - 1.6, z)], 0.06, cables, 4)
        if chairs:
            m.box(x, h - 2.7, z, 0.6, 0.1, 1.7, cabin).box(x - 0.28, h - 2.6, z, 0.08, 0.8, 1.7, cabin).box(x - 0.2, h - 1.9, z, 0.06, 0.06, 1.7, cables)
            continue
        m.bevel_box(x, h - 4.4, z, 3.2, 2.7, 2.3, cabin, 0.35)
        for sz in (-1, 1):
            m.box(x, h - 3.45, z + sz * 1.14, 2.5, 1.15, 0.06, "bcd8e8").box(x, h - 3.45, z + sz * 1.17, 0.1, 1.15, 0.04, cabin)
        for sx in (-1, 1):
            m.box(x + sx * 1.6, h - 3.45, z, 0.05, 1.1, 1.6, "bcd8e8")
        m.box(x, h - 1.72, z, 1.4, 0.16, 0.7, tone(cabin, 0.7))
    return m
