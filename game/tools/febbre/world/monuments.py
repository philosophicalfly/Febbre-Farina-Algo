"""Statues, stones and signs of a place."""
import math

import numpy as np

from kit import Mesh, blend, builder, rng_of, tone


def head(m, x, y, z, r, stone, hair=None):
    """A face with brow, nose and chin, looking at +z."""
    m.ball(x, y, z, r, stone, 10, 1.22)
    m.box(x, y + r * 0.2, z + r * 0.8, r * 1.1, r * 0.16, r * 0.24, tone(stone, 0.92))
    m.box(x, y - r * 0.28, z + r * 0.86, r * 0.24, r * 0.5, r * 0.3, tone(stone, 1.08))
    m.box(x, y - r * 0.62, z + r * 0.74, r * 0.5, r * 0.12, r * 0.2, tone(stone, 0.75))
    if hair:
        m.rings(x, z - r * 0.16, [(y - r * 0.9, r * 0.9), (y, r * 1.08), (y + r * 0.9, r * 0.86), (y + r * 1.32, 0.0)], hair, 10)


@builder("monument")
def figure(h=10.0, stone="d8d8d0", plinth=3.0, pose="open", base="8a857a", robe=True, seed=1):
    """A standing figure: pose open (arms out), raised (one arm up), still, moai, seated (a colossus on a throne)."""
    m = Mesh()
    if plinth:
        m.box(0, -0.4, 0, h * 0.42, plinth * 0.2 + 0.4, h * 0.42, tone(base, 0.88))
        m.bevel_box(0, plinth * 0.2, 0, h * 0.32, plinth * 0.68, h * 0.32, base)
        m.box(0, plinth * 0.88, 0, h * 0.36, plinth * 0.12, h * 0.36, tone(base, 1.1))
    y = plinth
    if pose == "moai":
        m.rings(0, 0, [(y - 0.2, h * 0.17), (y + h * 0.3, h * 0.19), (y + h * 0.5, h * 0.17), (y + h * 0.56, h * 0.12)], stone, 9, 0.04, seed, 0.72)
        m.rings(0, h * 0.03, [(y + h * 0.54, h * 0.11), (y + h * 0.66, h * 0.135), (y + h * 0.88, h * 0.125), (y + h, h * 0.1)], tone(stone, 1.06), 9, 0.03, seed, 0.85)
        m.box(0, y + h * 0.84, h * 0.13, h * 0.24, h * 0.05, h * 0.07, tone(stone, 0.95))
        m.box(0, y + h * 0.68, h * 0.14, h * 0.06, h * 0.18, h * 0.08, tone(stone, 1.1)).box(0, y + h * 0.61, h * 0.13, h * 0.13, h * 0.025, h * 0.05, tone(stone, 0.7))
        for s in (-1, 1):
            m.box(s * h * 0.065, y + h * 0.78, h * 0.125, h * 0.07, h * 0.05, h * 0.03, tone(stone, 0.5))
            m.box(s * h * 0.14, y + h * 0.66, h * 0.02, h * 0.03, h * 0.2, h * 0.06, stone)
            m.tube([(s * h * 0.17, y + h * 0.48, 0), (s * h * 0.18, y + h * 0.25, h * 0.03), (s * h * 0.06, y + h * 0.15, h * 0.13)], [h * 0.035, h * 0.03, h * 0.02], tone(stone, 0.95), 5)
        return m
    if pose == "seated":
        m.box(0, y, -h * 0.05, h * 0.42, h * 0.36, h * 0.34, tone(stone, 0.85)).box(0, y, -h * 0.2, h * 0.36, h * 0.72, h * 0.06, tone(stone, 0.85))
        for s in (-1, 1):
            m.tube([(s * h * 0.09, y + h * 0.4, -h * 0.04), (s * h * 0.09, y + h * 0.38, h * 0.18), (s * h * 0.09, y + h * 0.03, h * 0.19)], [h * 0.075, h * 0.068, h * 0.055], stone, 7)
            m.box(s * h * 0.09, y, h * 0.24, h * 0.1, h * 0.05, h * 0.18, stone)
            m.tube([(s * h * 0.17, y + h * 0.68, -h * 0.06), (s * h * 0.17, y + h * 0.5, -h * 0.03), (s * h * 0.1, y + h * 0.45, h * 0.14)], [h * 0.05, h * 0.042, h * 0.032], stone, 6)
        m.rings(0, -h * 0.05, [(y + h * 0.36, h * 0.12), (y + h * 0.6, h * 0.15), (y + h * 0.72, h * 0.15), (y + h * 0.76, h * 0.05)], stone, 9, squash=0.62)
        head(m, 0, y + h * 0.84, -h * 0.02, h * 0.062, stone)
        m.prism([(-h * 0.13, -h * 0.1), (h * 0.13, -h * 0.1), (h * 0.12, h * 0.01), (-h * 0.12, h * 0.01)], y + h * 0.7, y + h * 0.9, tone(stone, 0.93), inset=0.6)
        m.rings(0, -h * 0.03, [(y + h * 0.89, h * 0.055), (y + h * 0.96, h * 0.075), (y + h * 1.06, h * 0.03)], tone(stone, 1.05), 9)
        return m
    if robe:
        m.rings(0, 0, [(y, h * 0.125), (y + h * 0.1, h * 0.112), (y + h * 0.42, h * 0.085), (y + h * 0.56, h * 0.09), (y + h * 0.74, h * 0.105), (y + h * 0.8, h * 0.045)], stone, 12, 0.02, seed, 0.72)
        for k in range(7):  # folds
            a = -1.2 + k * 0.4
            m.rod((math.sin(a) * h * 0.122, y, math.cos(a) * h * 0.09), (math.sin(a) * h * 0.082, y + h * 0.5, math.cos(a) * h * 0.062), h * 0.012, h * 0.007, tone(stone, 0.84), 4)
    else:
        for s in (-1, 1):
            m.tube([(s * h * 0.05, y + h * 0.48, 0), (s * h * 0.055, y + h * 0.25, h * 0.01), (s * h * 0.06, y + h * 0.03, 0)], [h * 0.05, h * 0.04, h * 0.03], stone, 6).box(s * h * 0.06, y, h * 0.02, h * 0.06, h * 0.04, h * 0.13, stone)
        m.rings(0, 0, [(y + h * 0.45, h * 0.085), (y + h * 0.6, h * 0.088), (y + h * 0.74, h * 0.11), (y + h * 0.8, h * 0.045)], stone, 10, squash=0.65)
    m.cyl(0, y + h * 0.78, 0, h * 0.032, h * 0.03, h * 0.05, stone, 7)
    head(m, 0, y + h * 0.885, 0, h * 0.056, stone, tone(stone, 0.86))
    for s in (-1, 1):
        a = (s * h * 0.095, y + h * 0.745, 0)
        if pose == "open":
            m.tube([a, (s * h * 0.26, y + h * 0.745, h * 0.012), (s * h * 0.42, y + h * 0.74, h * 0.02)], [h * 0.045, h * 0.038, h * 0.022], stone, 7)
            m.box(s * h * 0.45, y + h * 0.725, h * 0.02, h * 0.07, h * 0.025, h * 0.04, tone(stone, 1.06))
            if robe:  # wide sleeves hang from the arms
                m.solid([[(s * h * 0.1, y + h * 0.75, 0), (s * h * 0.34, y + h * 0.745, 0), (s * h * 0.32, y + h * 0.62, 0)], [(s * h * 0.1, y + h * 0.75, 0), (s * h * 0.32, y + h * 0.62, 0), (s * h * 0.09, y + h * 0.55, 0)]], (0, y + h * 0.7, -h), tone(stone, 0.9))
                m.solid([[(s * h * 0.1, y + h * 0.75, 0), (s * h * 0.34, y + h * 0.745, 0), (s * h * 0.32, y + h * 0.62, 0)], [(s * h * 0.1, y + h * 0.75, 0), (s * h * 0.32, y + h * 0.62, 0), (s * h * 0.09, y + h * 0.55, 0)]], (0, y + h * 0.7, h), tone(stone, 0.9))
        elif pose == "raised" and s > 0:
            m.tube([a, (s * h * 0.2, y + h * 0.88, h * 0.02), (s * h * 0.22, y + h * 1.08, h * 0.03)], [h * 0.042, h * 0.035, h * 0.024], stone, 6).ball(s * h * 0.22, y + h * 1.1, h * 0.03, h * 0.032, stone, 6)
        else:
            m.tube([a, (s * h * 0.145, y + h * 0.57, h * 0.01), (s * h * 0.12, y + h * 0.42, h * 0.06)], [h * 0.042, h * 0.035, h * 0.024], stone, 6)
    return m


@builder("monument")
def horseman(h=9.0, bronze="6a5a3c", stone="8a857a", plinth=4.0, seed=1):
    """A bronze rider on a rearing plinth."""
    from animals import person, quadruped
    m = Mesh()
    m.box(0, -0.4, 0, h * 0.6, 0.9, h * 0.8, tone(stone, 0.8)).bevel_box(0, 0.5, 0, h * 0.42, plinth - 0.5, h * 0.62, stone)
    m.add(quadruped(bronze, h * 0.5, 1.0, 0.55, mane=tone(bronze, 0.8)), (0, plinth, 0))
    person(m, 0, plinth + h * 0.49, 0, bronze, bronze, h * 0.3, bronze, bronze, "ride")
    m.tube([(h * 0.1, plinth + h * 0.72, 0.1), (h * 0.2, plinth + h * 1.12, 0.3)], [0.1, 0.03], bronze, 5)
    return m


@builder("monument")
def obelisk(h=30.0, stone="e8e4d8", tip=None, seed=1):
    m = Mesh()
    square = lambda s: [(-s, -s), (s, -s), (s, s), (-s, s)]
    m.prism(square(h * 0.1), -0.4, h * 0.02, "8a8478").prism(square(h * 0.075), h * 0.02, h * 0.06, "a8a296", inset=0.94)
    m.prism(square(h * 0.05), h * 0.06, h * 0.92, stone, inset=0.68).prism(square(h * 0.034), h * 0.92, h, tip or tone(stone, 1.1), inset=0.02)
    for k in range(9):  # carved signs, cut dark
        y, x = h * (0.12 + 0.085 * k), h * 0.012 * (-1) ** k
        m.box(x, y, h * (0.05 - 0.016 * (0.06 + 0.085 * k) / 0.86) + 0.0, h * 0.022, h * 0.035, 0.06, tone(stone, 0.68))
    return m


@builder("monument")
def stones(n=7, h=4.0, stone="8a867c", spread=8.0, lintel=False, ring=False, seed=1):
    """Standing stones, in a row or a ring, some with lintels."""
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        a = 2 * math.pi * k / n
        x, z = (spread * math.cos(a), spread * math.sin(a)) if ring else (-spread + 2 * spread * k / max(n - 1, 1), rng.uniform(-1, 1))
        tall, w = h * rng.uniform(0.75, 1.1), h * 0.17
        plan = [(x + w * rng.uniform(0.8, 1.15) * math.cos(t), z + w * 0.62 * rng.uniform(0.8, 1.15) * math.sin(t)) for t in np.arange(6) * 1.047]
        m.prism(plan, -0.4, tall, tone(stone, rng.uniform(0.9, 1.1)), tone(stone, 1.18), rng.uniform(0.68, 0.9))
        if lintel and k % 2 == 0:
            m.box(x, tall, z, spread * 2 / n * 1.6, h * 0.16, h * 0.24, tone(stone, 1.05))
    return m


@builder("monument")
def crosses(n=5, h=1.1, colour="f4f4f0", spread=4.0, flowers="d84a5a", seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        x, z, tall = (0.0 if n == 1 else -spread + 2 * spread * k / (n - 1)), rng.uniform(-0.6, 0.6), h * rng.uniform(0.85, 1.15)
        for a in range(5):
            m.rock(x + math.cos(a * 1.26) * 0.3 * h, -0.05, z + math.sin(a * 1.26) * 0.26 * h, 0.2 * h, "77706a", 0.6, seed + a, bands=2, sides=6)
        m.box(x, 0, z, 0.13 * h, tall, 0.1 * h, colour).box(x, tall * 0.62, z, 0.62 * h, 0.13 * h, 0.1 * h, colour)
        for a in range(3):
            m.ball(x + (a - 1) * 0.16 * h, 0.28 * h, z + 0.24 * h, 0.09 * h, flowers if a % 2 else "f0c030", 5)
    return m


GLYPHS = {  # 5 rows of 3, top down: enough for any painted word at speed
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110", "E": "111100110100111", "F": "111100110100100",
    "G": "011100101101011", "H": "101101111101101", "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100", "Q": "010101101110011", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", "0": "010101101101010", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110",
    "4": "101101111001001", "5": "111100110001110", "6": "011100110101010", "7": "111001010010010", "8": "010101010101010", "9": "010101011001110",
    "!": "010010010000010", "-": "000000111000000", ".": "000000000000010",
}


def write(m, text, x, y, z, high, colour, depth=0.05):
    """A word in block letters, centred on x, its foot at y, on a face at z."""
    px = high / 5
    left = x - (len(text) * 4 - 1) * px / 2
    for i, letter in enumerate(text.upper()):
        bits = GLYPHS.get(letter)
        for row in range(5) if bits else ():
            line = bits[row * 3:row * 3 + 3]
            start = 0
            while start < 3:  # neighbours in one bar
                if line[start] == "0":
                    start += 1
                    continue
                end = start
                while end < 3 and line[end] == "1":
                    end += 1
                m.box(left + (i * 4 + (start + end) / 2) * px, y + (4 - row) * px, z, (end - start) * px, px * 1.02, depth, colour)
                start = end


@builder("monument")
def letters(w=24.0, h=6.0, colour="f4f4f4", text="FEBBRE", n=None, post="6a6a6a", seed=1):
    """A hillside word in big block letters."""
    m = Mesh()
    write(m, text, 0, 1.2, 0, h, colour, 0.5)
    for k in range(len(text)):
        x = (k - (len(text) - 1) / 2) * h * 0.8
        for s in (-0.2, 0.2):
            m.rod((x + s * h, 1.4 + h * 0.6, -0.2), (x + s * h, -0.3, -1.6), 0.09, 0.09, post, 4).box(x + s * h, 0, 0, 0.16, 1.3, 0.16, post)
    return m


@builder("monument")
def sculpture(h=8.0, colour="c8b070", kind="hand", accent="8a857a", seed=1):
    """kind: hand, globe, ring, spiral, anchor, sun."""
    m = Mesh()
    if kind == "hand":
        m.rings(0, 0, [(-0.5, h * 0.17), (h * 0.12, h * 0.19), (h * 0.36, h * 0.24), (h * 0.42, h * 0.2)], colour, 10, squash=0.5)
        for k in range(5):
            x = -h * 0.24 + k * h * 0.12
            tall = (0.62, 0.92, 1.0, 0.95, 0.8)[k]
            lean = (-0.16, -0.03, 0, 0.03, 0.07)[k] * h
            m.tube([(x * 0.9, h * 0.32, 0), (x + lean * 0.5, h * (0.32 + (tall - 0.32) * 0.5), h * 0.02), (x + lean, h * tall, h * 0.01)], [h * 0.06, h * 0.052, h * 0.036], colour, 7)
            m.ball(x + lean, h * tall, h * 0.01, h * 0.036, tone(colour, 1.1), 6)
    elif kind == "globe":
        for k in range(3):
            m.cyl(0, h * 0.09 * k - 0.1, 0, h * (0.32 - 0.05 * k), h * (0.31 - 0.05 * k), h * 0.1, tone(accent, 0.9 + 0.1 * k), 12)
        m.ball(0, h * 0.62, 0, h * 0.34, colour, 14)
        for k in range(3):
            y, r = h * (0.44 + 0.18 * k), h * (0.3, 0.35, 0.3)[k]
            m.rings(0, 0, [(y, r), (y + h * 0.03, r)], tone(accent, 1.1), 14)
    elif kind == "ring":
        n = 18
        pts = [(math.cos(a) * h * 0.42, h * 0.52 + math.sin(a) * h * 0.42, 0) for a in np.arange(n + 1) * 2 * math.pi / n]
        m.tube(pts, h * 0.035, colour, 6)
        inner = [(math.cos(a) * h * 0.36, h * 0.52 + math.sin(a) * h * 0.36, 0) for a in np.arange(n + 1) * 2 * math.pi / n]
        m.tube(inner, h * 0.012, tone(colour, 0.8), 4)
        for k in range(0, n, 3):
            m.rod((0, h * 0.52, 0), inner[k], h * 0.01, h * 0.01, tone(colour, 0.8), 4)
        m.box(0, -0.2, 0, h * 0.4, h * 0.12 + 0.2, h * 0.25, accent)
    elif kind == "anchor":
        m.rod((0, h * 0.06, 0), (0, h * 0.86, 0), h * 0.045, h * 0.035, colour, 8).box(0, h * 0.7, 0, h * 0.42, h * 0.06, h * 0.06, colour)
        m.tube([(math.cos(a) * h * 0.08, h * 0.93 + math.sin(a) * h * 0.08, 0) for a in np.linspace(0, 6.283, 10)], h * 0.02, colour, 5)
        arc = [(math.cos(a) * h * 0.34, h * 0.4 + math.sin(a) * h * 0.34, 0) for a in np.linspace(math.pi * 1.06, math.pi * 1.94, 9)]
        m.tube(arc, h * 0.04, colour, 6)
        for s, p in ((-1, arc[0]), (1, arc[-1])):
            m.rod(p, (p[0] + s * h * 0.03, p[1] + h * 0.12, 0), h * 0.08, 0.0, colour, 5)
        m.box(0, -0.2, 0, h * 0.7, h * 0.1, h * 0.3, accent)
    elif kind == "sun":
        m.box(0, -0.2, 0, h * 0.1, h * 0.5, h * 0.1, accent)
        m.rod((0, h * 0.7, -h * 0.03), (0, h * 0.7, h * 0.05), h * 0.2, h * 0.2, colour, 16)
        for a in np.arange(12) * math.pi / 6:
            d = np.array([math.cos(a), math.sin(a), 0])
            m.rod(d * h * 0.21 + [0, h * 0.7, 0], d * h * 0.34 + [0, h * 0.7, 0], h * 0.04, 0, colour, 4)
    else:
        pts = [(math.cos(k * 0.7) * h * 0.11, h * k / 22, math.sin(k * 0.7) * h * 0.11) for k in range(23)]
        m.tube(pts, list(np.linspace(h * 0.03, h * 0.018, 23)), colour, 6)
        m.ball(pts[-1][0], pts[-1][1], pts[-1][2] + h * 0.02, h * 0.035, colour, 6)
    return m
