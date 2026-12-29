"""Bridges, arches, gates, walls, fences, stairs and piers."""
import math

import numpy as np

from buildings import battlements, eaves, house, tiles
from kit import Mesh, blend, builder, rng_of, tone


def voussoirs(m, x, y, z, span, rise, thick, depth, stone, legs=0.0, steps=11):
    """A round arch of separate wedge stones, two tones by turns, on legs."""
    r = span / 2
    for i in range(steps):
        a0, a1 = math.pi * i / steps, math.pi * (i + 1) / steps
        pts = [(x + (r + k * thick) * math.cos(a), y + legs + (rise + k * thick) * math.sin(a)) for a, k in ((a0, 0), (a1, 0), (a1, 1), (a0, 1))]
        v = [(px, py, z + s * depth / 2) for s in (-1, 1) for px, py in pts]
        quads = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)]
        m.solid([[v[a], v[b], v[c]] for q in quads for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))], np.mean(v, 0), tone(stone, 1.06 if i % 2 else 0.94))
    for s in (-1, 1) if legs else ():
        m.box(x + s * (r + thick / 2), y, z, thick, legs, depth, stone).box(x + s * (r + thick / 2), y + legs - 0.3, z, thick * 1.25, 0.35, depth * 1.12, tone(stone, 1.12))


def spandrel(m, x, y, z, span, rise, thick, top, depth, stone, steps=8):
    """The wall that fills the corner between an arch and the flat top above it."""
    r = span / 2 + thick * 0.8
    for s in (-1, 1):
        for i in range(steps):
            a0, a1 = math.pi / 2 * i / steps, math.pi / 2 * (i + 1) / steps
            x0, x1 = r * math.cos(a0), r * math.cos(a1)
            y1 = y + (rise + thick * 0.8) * math.sin(a0)
            m.box(x + s * (x0 + x1) / 2, y1, z, abs(x0 - x1) + 0.02, max(top - y1, 0.02), depth, stone)


@builder("structure")
def arches(n=6, span=6.0, h=10.0, thick=1.6, depth=3.0, stone="d8d0bc", tiers=1, deck=None, seed=1):
    """Aqueduct, viaduct or arcade standing beside the road."""
    m = Mesh()
    step, level = span + thick, h / tiers
    for t in range(tiers):
        rise = min(span / 2, level * 0.55)
        legs = level - rise - thick * 0.75
        for k in range(n):
            x = (k - (n - 1) / 2) * step
            voussoirs(m, x, t * level, 0, span, rise, thick * 0.55, depth, stone, 0.0 if legs <= 0 else legs)
            spandrel(m, x, t * level + legs, 0, span, rise, thick * 0.55, (t + 1) * level, depth * 0.9, tone(stone, 0.97))
        for k in range(n + 1):
            x = (k - n / 2) * step
            m.box(x, t * level - (0.6 if t == 0 else 0), 0, thick * 0.95, legs + (0.6 if t == 0 else 0), depth * 1.06, tone(stone, 0.93))
        m.box(0, (t + 1) * level - 0.1, 0, n * step + thick, 0.45, depth * 1.2, tone(stone, 1.1))
    m.box(0, h + 0.3, 0, n * step + thick, 0.35, depth * 1.12, deck or stone)
    for s in (-1, 1):
        m.box(0, h + 0.6, s * depth * 0.52, n * step + thick, 0.7, 0.25, tone(stone, 1.05))
    return m


@builder("structure")
def gate(span=40.0, h=12.0, post=2.0, depth=2.0, colour="c83020", top="30343a", style="torii", banner=None, seed=1):
    """Spans the road. style: torii, beam, arch, paifang, stone, timber."""
    m = Mesh()
    half = span / 2
    if style == "arch":  # a vault: the mouth of a tunnel under the street
        voussoirs(m, 0, 0, 0, span, 3.4, post * 0.7, depth * 1.06, colour, h - 3.4, 17)
        for s in (-1, 1):
            m.box(s * (half + post), 0, 0, post * 1.4, h + post, depth, tone(colour, 0.9))
        spandrel(m, 0, h - 3.4, 0, span, 3.4, post * 0.7, h + post, depth * 0.94, tone(colour, 0.95), 10)
        m.box(0, h + post, 0, span + post * 3.6, 0.6, depth * 1.1, tone(colour, 1.15))
        for k in range(int(span / 6)):
            m.ball(-half + 3 + k * 6, h - 0.6 - abs(k * 6 + 3 - half) ** 2 / span * 0.28, 0, 0.35, "ffd060", 6)
    elif style == "stone":
        for s in (-1, 1):
            m.box(s * (half + post * 1.5), -0.4, 0, post * 3.3, 1.6, depth * 2.3, tone(colour, 0.8)).box(s * (half + post * 1.5), 0, 0, post * 3, h, depth * 2, colour)
            for y in np.arange(1.6, h, 1.5):
                m.box(s * (half + post * 0.12), y, 0, post * 0.5, 0.75, depth * 2.1, tone(colour, 1.12))
            m.box(s * (half + post * 1.5), h * 0.45, depth + 0.05, post * 0.8, h * 0.2, 0.16, "2a2420")
        m.box(0, h, 0, span + post * 6.4, post * 1.8, depth * 2, colour).box(0, h - 0.1, 0, span + post * 6.8, 0.5, depth * 2.3, tone(colour, 1.15))
        battlements(m, 0, h + post * 1.8, 0, span + post * 5.6, depth * 1.7, colour, 1.2)
        m.box(0, h + post * 0.4, depth + 0.1, span * 0.4, post, 0.2, top).box(0, h + post * 0.52, depth + 0.2, span * 0.38, post * 0.76, 0.1, tone(top, 1.25))
    else:
        for s in (-1, 1):
            x = s * (half + post / 2)
            m.cyl(x, -0.4, 0, post * 0.72, post * 0.66, 1.4, "3a3632", 12).rod((x, 0.6, 0), (x - s * post * (0.35 if style == "torii" else 0), h, 0), post / 2, post * 0.42, colour, 12)
        if style == "torii":
            m.box(0, h * 0.76, 0, span + post * 2.6, post * 0.55, post * 0.5, colour).box(0, h * 0.76 + post * 0.55, 0, post * 0.7, h * 0.24 - post * 0.55, post * 0.35, colour)
            n = 12
            sag = lambda u: h + post * 0.1 + 0.05 * span * (abs(u) ** 3) * 0.6
            for k in range(n):
                u0, u1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
                wide = half + post * 2.4
                for lift, tall, deep, c in ((0, post * 0.55, depth * 0.55, colour), (post * 0.55, post * 0.38, depth * 0.8, top)):
                    a, b = np.array([u0 * wide, sag(u0) + lift]), np.array([u1 * wide, sag(u1) + lift])
                    m.plate([a, b, b + [0, tall], a + [0, tall]], 0, deep, c)
        else:
            m.box(0, h * 0.8, 0, span + post * 2.4, post * 0.5, post * 0.5, colour).box(0, h, 0, span + post * 3.4, post * 0.6, depth * 0.55, colour)
        if style == "timber":
            for s in (-1, 1):
                m.rod((s * half, h * 0.62, 0), (s * (half - h * 0.3), h * 0.98, 0), post * 0.25, post * 0.25, colour, 5)
        if style == "paifang":
            for x, w in ((0, span * 0.36), (-span * 0.36, span * 0.26), (span * 0.36, span * 0.26)):
                y = h + post * (2.1 if x == 0 else 1.1)
                m.box(x, h + post * 0.5, 0, w * 0.92, y - h - post * 0.5, depth * 0.4, tone(colour, 0.92))
                for k in range(7):
                    m.box(x + (k - 3) * w * 0.12, y - 0.6, 0, w * 0.06, 0.6, depth * 0.9, ("2a6a8a", "e8c040")[k % 2])
                eaves(m, x, y, 0, w, depth, top, "e8c040")
            m.box(0, h + post * 0.75, depth * 0.24, span * 0.2, post * 0.95, 0.16, "1c3a6a").box(0, h + post * 0.95, depth * 0.36, span * 0.16, post * 0.5, 0.06, "e8c040")
    if banner:
        m.box(0, h * 0.82, post * 0.32, span * 0.34, h * 0.14, 0.2, banner).box(0, h * 0.86, post * 0.45, span * 0.3, h * 0.05, 0.1, blend(banner, "ffffff", 0.7))
    return m


@builder("structure")
def papel(span=40.0, h=10.0, colours=("ff4a90", "30b0c0", "f8c020", "80c040", "f07030"), post="7a6a5a", seed=1):
    """Strings of cut-paper flags across the road, between two poles."""
    m = Mesh()
    for s in (-1, 1):
        m.cyl(s * (span / 2 + 0.5), -0.3, 0, 0.18, 0.13, h + 0.8, post, 7)
    n = 24
    for row in range(2):
        line = [(-span / 2 - 0.5 + (span + 1) * k / n, h - row * 1.5 - math.sin(math.pi * k / n) * 1.3, row * 0.4) for k in range(n + 1)]
        m.tube(line, 0.03, "e8e4d8", 3)
        for k in range(n):
            (x0, y0, z), (x1, y1, _) = line[k], line[k + 1]
            x0, x1 = x0 + 0.12, x1 - 0.12
            c = colours[(k + row * 2) % len(colours)]
            m.quad((x0, y0, z), (x1, y1, z), (x1, y1 - 0.95, z), (x0, y0 - 0.95, z), c)
            m.box((x0 + x1) / 2, (y0 + y1) / 2 - 0.62, z, 0.34, 0.3, 0.05, blend(c, "ffffff", 0.75))
    return m


@builder("structure")
def span_bridge(length=60.0, h=16.0, colour="c03028", deck="707070", style="suspension", piers="8a857a", seed=1):
    """A big bridge seen beside the road. style: suspension, truss, cable, rope, stone, steel_arch."""
    m = Mesh()
    deck_y, wide = h * 0.4, h * 0.2
    if style != "stone":
        m.box(0, deck_y, 0, length, max(h * 0.028, 0.28), wide * 1.1, deck).box(0, deck_y - h * 0.03, 0, length, h * 0.03, wide * 0.8, tone(deck, 0.7))
        for s in (-1, 1):
            m.box(0, deck_y + h * 0.03 + 0.7, s * wide * 0.52, length, 0.1, 0.1, tone(colour, 1.1))
            for x in np.linspace(-length / 2, length / 2, int(length / 3) + 1):
                m.box(x, deck_y + h * 0.025, s * wide * 0.52, 0.08, 0.8, 0.08, colour)
    if style in ("suspension", "rope"):
        at = 0.32 if style == "suspension" else 0.46
        for s in (-1, 1):
            x = s * length * at
            for z in (-wide * 0.5, wide * 0.5):
                m.prism([(x + a * h * 0.035, z + b * h * 0.03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -1.5, h, colour, inset=0.72)
            for f in (0.55, 0.78, 0.96):
                m.box(x, h * f, 0, h * 0.04, h * 0.035, wide, colour)
            m.box(x, -1.5, 0, h * 0.13, deck_y * 0.35 + 1.5, wide * 1.5, piers)
        n = 28
        xs = np.linspace(-length / 2, length / 2, n + 1)
        half = length * at
        sag = np.where(np.abs(xs) <= half, deck_y + h * 0.08 + (h - deck_y - h * 0.08) * (xs / half) ** 2,
                       h - (h - deck_y) * np.clip((np.abs(xs) - half) / max(length / 2 - half, 1e-6), 0, 1))
        for z in (-wide * 0.5, wide * 0.5):
            m.tube([(x, y, z) for x, y in zip(xs, sag)], h * 0.011, colour, 5)
            for x, y in zip(xs, sag):
                if y > deck_y + 0.6:
                    m.rod((x, deck_y, z), (x, y, z), h * 0.0045, h * 0.0045, tone(colour, 0.85), 3)
    elif style in ("steel_arch", "truss"):
        n = 16
        xs = np.linspace(-length / 2, length / 2, n + 1)
        rise = np.sin(np.linspace(0, math.pi, n + 1))
        low = deck_y * 0.12 + (h * 0.9 - deck_y * 0.12) * rise if style == "steel_arch" else np.full(n + 1, deck_y)
        high = low + h * (0.08 + 0.1 * (1 - rise)) if style == "steel_arch" else np.full(n + 1, h)
        for z in (-wide * 0.55, wide * 0.55):
            for line in (low, high):
                m.tube([(x, y, z) for x, y in zip(xs, line)], h * 0.018, colour, 5)
            for k in range(n):
                m.rod((xs[k], low[k], z), (xs[k + 1], high[k + 1], z), h * 0.009, h * 0.009, tone(colour, 0.9), 4).rod((xs[k], low[k], z), (xs[k], high[k], z), h * 0.009, h * 0.009, colour, 4)
                if 0 < k:
                    m.rod((xs[k], deck_y, z), (xs[k], low[k], z), h * 0.007, h * 0.007, colour, 4)
        for k in range(2, n - 1, 2):
            m.box(xs[k], high[k], 0, h * 0.014, h * 0.014, wide * 1.1, colour)
        for s in (-1, 1):
            m.box(s * length / 2, -1.5, 0, h * 0.2, deck_y + 1.5, wide * 1.5, piers).box(s * length / 2, deck_y, 0, h * 0.14, h * 0.3 if style == "steel_arch" else h * 0.05, wide * 1.4, tone(piers, 1.08))
    elif style == "cable":
        for s in (-1, 1):
            x = s * length * 0.25
            m.prism([(x + a * h * 0.03, b * h * 0.03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -1.5, h * 1.3, colour, inset=0.55).box(x, -1.5, 0, h * 0.12, deck_y * 0.4, wide, piers)
            for k in range(1, 11):
                for d in (-1, 1):
                    m.rod((x, h * (1.28 - k * 0.035), 0), (x + d * k * length * 0.0235, deck_y + 0.3, 0), 0.09, 0.09, "e8e8e8", 3)
    else:  # an old stone bridge, higher in the middle
        n = 3 if length < 70 else 5
        w = length / (n + 0.8)
        for k in range(n):
            u = (k - (n - 1) / 2)
            size = w * (0.9 - 0.13 * abs(u))
            rise, legs = size * 0.46, deck_y * 0.25
            voussoirs(m, u * w, -1.0, 0, size, rise + deck_y * 0.12, w * 0.07, wide * 1.04, tone(colour, 1.05), legs)
        f = np.linspace(-1, 1, 21)
        crest = deck_y * (0.62 + 0.42 * np.cos(f * math.pi / 2))
        for k in range(20):
            x, y = (f[k] + f[k + 1]) / 2 * length / 2, (crest[k] + crest[k + 1]) / 2
            foot = 0.0
            for i in range(n):
                u = i - (n - 1) / 2
                size = w * (0.9 - 0.13 * abs(u))
                off = abs(x - u * w) / (size / 2 + w * 0.05)
                if off < 1:
                    foot = max(foot, -1.0 + deck_y * 0.25 + (size * 0.46 + deck_y * 0.12 + w * 0.05) * math.sqrt(1 - off * off))
            m.box(x, foot - (1.5 if foot == 0 else 0), 0, length / 40 + 0.03, max(y - foot + (1.5 if foot == 0 else 0), 0.3), wide, tone(colour, 0.94 + 0.08 * (k % 2)))
            m.box(x, y, 0, length / 40 + 0.05, 0.3, wide * 1.08, deck)
            for s in (-1, 1):
                m.box(x, y + 0.3, s * wide * 0.5, length / 40 + 0.05, 0.8, 0.35, tone(colour, 1.1))
    if style == "suspension":
        for s in (-1, 1):
            m.box(s * length * 0.49, -1.5, 0, h * 0.12, deck_y + 1.5, wide * 1.3, piers)
    return m


@builder("structure")
def wall(length=18.0, h=2.0, thick=0.7, stone="8a867c", crenel=False, cap=None, posts=None, seed=1):
    """A run of stone wall along the road, its courses broken like laid stones."""
    m, rng = Mesh(), rng_of(seed)
    m.box(0, -0.4, 0, length, h + 0.4, thick, tone(stone, 0.78))
    rows = max(int(round(h / 0.55)), 2) if h < 5 else 6
    size = h / rows
    for row in range(rows):
        x = -length / 2 - rng.uniform(0, size)
        while x < length / 2:
            w = size * rng.uniform(1.5, 2.9)
            a, b = max(x, -length / 2), min(x + w, length / 2)
            if b - a > 0.15:
                for s in (-1, 1) if thick > 1.4 else (1,):
                    m.box((a + b) / 2, row * size + 0.02, s * thick / 2, b - a - size * 0.12, size * 0.88, size * rng.uniform(0.18, 0.34), tone(stone, rng.uniform(0.9, 1.14)))
            x += w
    if crenel:
        battlements(m, 0, h, 0, length - 0.4, thick * 0.8, stone, max(h * 0.09, 0.45))
    if cap:
        m.box(0, h, 0, length + 0.05, max(h * 0.12, 0.16), thick * 1.35, cap)
    elif not crenel and h < 3:
        for k in range(int(length / 0.8)):
            m.box(-length / 2 + (k + 0.5) * 0.8, h - 0.04, 0, 0.74, 0.2 * rng.uniform(0.7, 1.2), thick * 1.1, tone(stone, rng.uniform(1.0, 1.2)))
    if posts:
        for x in (-length / 2, length / 2):
            m.box(x, -0.3, 0, thick * 1.6, h * 1.3 + 0.3, thick * 1.6, posts).box(x, h * 1.3, 0, thick * 1.9, 0.2, thick * 1.9, tone(posts, 1.15))
    return m


@builder("structure")
def great_wall(length=30.0, h=7.0, stone="9a9284", tower_stone="8a8274", tower=True, rise=5.0, climb=False, seed=1):
    """A battlemented wall over a hill; `climb`: it goes up a mountainside in one slope instead."""
    m = Mesh()
    n = 12
    for k in range(n):
        x, f = -length / 2 + (k + 0.5) * length / n, k / (n - 1)
        y = rise * f if climb else rise * math.sin(math.pi * f)
        m.box(x, -3, 0, length / n + 0.05, h + y + 3, 4.0, tone(stone, 0.95 + 0.06 * (k % 2)))
        m.box(x, h + y - 0.4, 0, length / n + 0.08, 0.4, 4.5, tone(stone, 1.1))
        for s in (-1, 1):
            m.box(x, h + y, s * 1.8, length / n * 0.5, 1.0, 0.55, tone(stone, 1.06)).box(x, h + y, s * 1.8, length / n + 0.05, 0.4, 0.5, stone)
    if tower:
        x = -length / 2
        m.box(x, -3, 0, 7.6, h + 3.6, 7.6, tone(tower_stone, 0.9)).box(x, h * 0.6, 0, 7.0, h * 0.4 + 5.0, 7.0, tower_stone).box(x, h + 4.8, 0, 7.8, 0.4, 7.8, tone(tower_stone, 1.15))
        for turn in range(4):
            face = Mesh()
            for u in (-2.0, 0, 2.0):
                face.plate([(u - 0.55, h + 1.3), (u + 0.55, h + 1.3), (u + 0.55, h + 2.5), (u, h + 3.1), (u - 0.55, h + 2.5)], 3.52, 0.1, "2a2620")
            m.add(face, (x, 0, 0), turn * math.pi / 2)
        battlements(m, x, h + 5.2, 0, 7.0, 7.0, tower_stone, 0.8)
        m.box(x, h + 5.2, 0, 4.4, 2.2, 4.0, "a83a28")
        tiles(m, x, h + 7.4, 0, 6.0, 5.6, 1.9, "4a4640")
    return m


@builder("structure")
def fence(length=16.0, h=1.1, colour="e8e8e4", rails=2, step=2.0, pickets=False, seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(int(length / step) + 1):
        x, lean = -length / 2 + k * step, rng.uniform(-0.04, 0.04)
        m.rod((x, -0.2, 0), (x + lean, h * 1.06, 0), 0.085, 0.07, tone(colour, rng.uniform(0.88, 1.05)), 5)
        if k * step < length - 0.1:
            for r in range(rails):
                y = h * (0.9 - 0.8 * r / max(rails, 2))
                m.rod((x, y + rng.uniform(-0.03, 0.03), 0.07), (x + step, y + rng.uniform(-0.03, 0.03), 0.07), 0.055, 0.05, tone(colour, rng.uniform(0.92, 1.1)), 4)
    if pickets:
        for k in range(int(length / 0.45)):
            x = -length / 2 + (k + 0.5) * 0.45
            m.box(x, 0.08, 0.11, 0.24, h * 0.88, 0.05, colour).plate([(x - 0.12, 0.08 + h * 0.88), (x + 0.12, 0.08 + h * 0.88), (x, h * 1.04)], 0.11, 0.05, colour)
    return m


@builder("structure")
def boardwalk(length=24.0, w=3.0, h=2.0, wood="9a7448", rail="7a5830", glass=False, seed=1):
    """A deck of planks on braced posts, with a railing; `glass`: a skywalk of clear panels."""
    m, rng = Mesh(), rng_of(seed)
    plank = 1.0 if length < 40 else 2.0
    for k in range(int(length / plank)):
        m.box(-length / 2 + (k + 0.5) * plank, h, 0, plank * 0.93, 0.13, w, blend(wood, "ffffff", 0.35 * (k % 2)) if glass else tone(wood, rng.uniform(0.86, 1.12)))
    for z in (-w / 2, w / 2):
        m.box(0, h - 0.28, z * 0.86, length, 0.28, 0.18, tone(rail, 0.85)).box(0, h + 1.02, z, length, 0.1, 0.12, rail).box(0, h + 0.55, z, length, 0.07, 0.07, rail)
        if glass:
            m.box(0, h + 0.15, z, length, 0.8, 0.05, blend(wood, "ffffff", 0.3))
    for k in range(int(length / 3) + 1):
        x = -length / 2 + min(k * 3, length)
        for z in (-w / 2, w / 2):
            m.box(x, -1, z, 0.2, h + 2.1, 0.2, rail)
        if h > 1.2 and k * 3 < length - 1:
            m.rod((x, 0.1, w / 2), (x + 3, h - 0.3, w / 2), 0.07, 0.07, tone(rail, 0.9), 4)
    return m


@builder("structure")
def steps(w=10.0, n=12, rise=0.5, run=0.8, colour="b03a20", alt=("e8c040", "2a6a9a"), side="e8e4d8", mixed=False, pots=None, seed=1):
    """A broad stairway climbing away from the road; `mixed`: its risers are a patchwork of tiles."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        y, z = k * rise, -k * run
        m.box(0, -0.4, z, w, y + rise + 0.4, run, tone(colour, 0.95 + 0.05 * (k % 2)))
        m.box(0, y + rise, z + 0.04, w + 0.1, 0.07, run + 0.08, tone(colour, 1.18))
        if mixed:
            count = int(w / 0.9)
            for c in range(count):
                m.box(-w / 2 + (c + 0.5) * w / count, y + 0.04, z + run / 2 + 0.02, w / count * 0.88, rise * 0.86, 0.06, alt[int(rng.integers(len(alt)))])
        else:
            m.box(0, y + 0.06, z + run / 2 + 0.02, w * 0.9, rise * 0.8, 0.06, alt[k % len(alt)])
    for s in (-1, 1):
        for k in range(0, n, 3):  # side walls that step up with the stairs
            m.box(s * (w / 2 + 0.6), -0.4, -k * run - run, 1.2, (k + 3) * rise + 1.0, run * 3, tone(side, 0.96 + 0.04 * (k % 2))).box(s * (w / 2 + 0.6), (k + 3) * rise + 0.6, -k * run - run, 1.4, 0.16, run * 3.05, tone(side, 1.1))
            if pots:
                m.cyl(s * (w / 2 + 0.6), (k + 3) * rise + 0.76, -k * run - run, 0.22, 0.32, 0.45, "b8603c", 7).ball(s * (w / 2 + 0.6), (k + 3) * rise + 1.45, -k * run - run, 0.45, pots[(k // 3) % len(pots)], 7, 0.9, 0.2, k + 1)
    return m


@builder("structure")
def terraces(w=40.0, levels=6, h=2.4, d=5.0, green="6a9a34", wall_colour="8a7458", water=None, seed=1):
    """Curved shelves up a hillside: rice, vines or travertine basins."""
    m, rng = Mesh(), rng_of(seed)
    n = 14
    for k in range(levels):
        wide, z0 = w * (1 - 0.08 * k), -k * d
        bow = [d * 1.3 * math.cos(u * math.pi / 2) + 0.6 * math.sin(u * 5 + k * 1.9) for u in np.linspace(-1, 1, n + 1)]
        front = [(u * wide / 2, z0 + b) for u, b in zip(np.linspace(-1, 1, n + 1), bow)]
        y0, y1 = (-1 if k == 0 else k * h - 0.1), (k + 1) * h
        back = z0 - d * 0.7
        face, floor = [], []
        for (x0, za), (x1, zb) in zip(front, front[1:]):
            face += [[(x0, y0, za), (x1, y0, zb), (x1, y1, zb)], [(x0, y0, za), (x1, y1, zb), (x0, y1, za)]]
            floor += [[(x0, y1 - 0.1, za), (x1, y1 - 0.1, zb), (x1, y1 - 0.1, back)], [(x0, y1 - 0.1, za), (x1, y1 - 0.1, back), (x0, y1 - 0.1, back)]]
            m.rod((x0, y1, za), (x1, y1, zb), 0.2, 0.2, tone(wall_colour, 1.15), 4)
        for x, za in (front[0], front[-1]):
            face += [[(x, y0, za), (x, y0, back), (x, y1, back)], [(x, y0, za), (x, y1, back), (x, y1, za)]]
        m.solid(face, (0, (y0 + y1) / 2, back), tone(wall_colour, 0.94 + 0.06 * (k % 2)))
        fill = water if water else green
        m.solid(floor, (0, y0 - 9, z0), tone(fill, 0.92 + 0.08 * (k % 3)))
        if not water:
            for j in range(3):
                pts = [(x, y1 - 0.02, za - 0.9 - j * d * 0.36) for x, za in front[1:-1:2]]
                m.tube(pts, 0.22, tone(green, rng.uniform(1.0, 1.3)), 4)
        else:
            for j in range(4):  # it spills over the lip
                x, za = front[int(rng.integers(1, n))]
                m.rod((x, y1, za + 0.1), (x, y0 + 0.2, za + 0.35), 0.18, 0.3, blend(water, "ffffff", 0.6), 4)
    return m


@builder("structure")
def pier(length=20.0, w=3.0, wood="7a5c3c", hut=None, seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(int(length)):
        m.box(0, 0.7, -k - 0.5, w, 0.16, 0.92, tone(wood, rng.uniform(0.85, 1.15)))
    for k in range(int(length / 3) + 1):
        for x in (-w / 2, w / 2):
            m.cyl(x, -1.8, -k * 3.0, 0.17, 0.15, 3.3 if k % 2 else 2.6, tone(wood, 0.8), 6)
            if k % 2:
                m.cyl(x, 1.44, -k * 3.0, 0.2, 0.2, 0.1, "e8e4d8", 6)
    if hut:
        m.add(house(w * 1.6, w * 1.4, 2.6, hut, "8a4030", "hip"), (0, 0.95, -length))
    return m


@builder("structure")
def mosaic(length=20.0, w=5.0, light="eee8dc", dark="2a2a2e", kind="wave", seed=1):
    """A patterned pavement lying along the road: wave, checker, star or stripe."""
    m = Mesh()
    m.box(0, -0.25, 0, length, 0.29, w, light).box(0, -0.2, w / 2, length, 0.3, 0.2, tone(light, 0.8))
    if kind == "wave":  # black and white waves that lock into each other
        n = int(length / 0.9)
        rows = 4
        for row in range(rows):
            for k in range(n):
                x0, x1 = -length / 2 + k * length / n, -length / 2 + (k + 1) * length / n
                swing = lambda x: math.sin(x * 2 * math.pi / 5.0) * w * 0.085
                z = (row + 0.5) * w / rows - w / 2
                a, b, half = z + swing(x0), z + swing(x1), w / rows * 0.27
                m.solid([[(x0, 0.05, a - half), (x1, 0.05, b - half), (x1, 0.05, b + half)], [(x0, 0.05, a - half), (x1, 0.05, b + half), (x0, 0.05, a + half)]], (0, -5, 0), dark)
        return m
    n = int(length / 1.25)
    for k in range(n):
        x = -length / 2 + (k + 0.5) * length / n
        if kind == "checker":
            for row in range(4):
                if (row + k) % 2:
                    m.box(x, 0.04, -w / 2 + (row + 0.5) * w / 4, length / n, 0.02, w / 4, dark)
        elif kind == "star":
            if k % 3 == 1:
                for a in range(4):
                    m.box(x, 0.04 + a * 0.002, 0, w * 0.55, 0.02, w * 0.1, dark, a * math.pi / 4)
        elif k % 2:
            m.box(x, 0.04, 0, length / n, 0.02, w * 0.9, dark)
    return m
