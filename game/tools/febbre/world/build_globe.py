"""Paints the World Tour globe, a drawn map wrapped round a ball (widgets/globe.gd):

    python3 tools/febbre/world/build_globe.py ne_50m_admin_0_countries.geojson

Shapes: Natural Earth (public domain). Writes to assets/world, all equirectangular:
  earth.png    a toy planet's skin: round fat continents on a flat sea, a few big things drawn on them
  ids.png      which race country each point lies in (its place in the list from 1, 0: none), for the highlight
  clouds.png   drawn clouds, inked, with their own alpha
  globe.json   per race country its name, trophy point and reach, in degrees"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/world")
W, H = 4096, 2048
FINE = 2  # outlines and drawings are made this much larger, then smoothed down

# code, Natural Earth name, trophy latitude and longitude on the country's own land
COUNTRIES = [
    ("br", "Brazil", -10, -52), ("us", "United States of America", 39, -98), ("mx", "Mexico", 23.5, -102),
    ("ar", "Argentina", -36, -65), ("bo", "Bolivia", -17, -64.5), ("it", "Italy", 42.8, 12.8),
    ("no", "Norway", 65.5, 13.5), ("is", "Iceland", 65, -18.5), ("me", "Montenegro", 42.75, 19.3),
    ("eg", "Egypt", 27, 30), ("ma", "Morocco", 32, -6), ("na", "Namibia", -22, 17), ("jp", "Japan", 36, 138.5),
    ("cn", "China", 35, 103), ("jo", "Jordan", 31, 36.5), ("vn", "Vietnam", 16, 107.5), ("tr", "Turkey", 39, 35),
    ("kg", "Kyrgyzstan", 41.5, 74.8), ("au", "Australia", -25, 134), ("nz", "New Zealand", -43, 171),
    ("aq", "Antarctica", -78, 20),
]
SHORT = {"United States of America": "United States"}

SEA, SHALLOW, FOAM, WAVE = (36, 134, 222), (84, 196, 238), (232, 252, 255), (96, 176, 244)
INK, CLIFF = (28, 40, 66), (176, 112, 66)
COLOURS = dict(grass=(128, 208, 74), ice=(240, 248, 255), tundra=(188, 210, 150), taiga=(72, 168, 104),
               jungle=(52, 174, 76), savanna=(214, 208, 78), desert=(255, 210, 112))
ROUND = 6  # pixels: how much of a coast's detail is melted away
DEPTH = 13  # pixels: how high the land stands above the sea
BIG = 1.15  # every drawing's size
# lon, lat, half width, half height
DESERTS = [(12, 23, 30, 8), (46, 23, 12, 9), (58, 34, 10, 6), (62, 42, 10, 5), (95, 41, 17, 5), (19, -23, 7, 7),
           (132, -25, 15, 8), (-112, 33, 9, 7), (-69, -25, 3, 8)]
JUNGLES = [(-62, -5, 15, 10), (20, 0, 13, 7), (104, 12, 12, 13), (115, 0, 26, 9), (-86, 13, 8, 7), (47, -18, 3, 8)]
SAVANNA = [(18, 11, 32, 5), (28, -13, 14, 10), (-48, -14, 9, 8), (78, 21, 8, 9), (134, -16, 14, 5), (-63, -28, 7, 9)]
# what is drawn where: kind, lon, lat, size in degrees. Few and big, clear of the trophy points.
THINGS = [
    ("peak", -73, -17, 3.6), ("peak", -71, -27, 3.0), ("peak", -71, -43, 3.2), ("peak", -76, -4, 3.0),
    ("peak", -118, 50, 3.8), ("peak", -109, 41, 3.4), ("peak", -150, 63, 3.8), ("peak", 8, 46.5, 2.2),
    ("peak", 84, 30, 4.4), ("peak", 92, 29, 3.4), ("peak", 63, 62, 3.0), ("peak", 134, 64, 3.8), ("peak", 38, 9, 3.0),
    ("peak", 29, -30, 2.4), ("peak", 147, -35, 2.4),
    ("palms", -44, -7, 3.4), ("palms", -66, 4, 3.4), ("palms", -63, -9, 3.4), ("palms", 24, 1, 3.0), ("palms", 17, -6, 2.4),
    ("palms", 115, 1, 2.6), ("palms", 79, 12, 2.4), ("palms", 143, -6, 2.4),
    ("firs", -124, 58, 3.0), ("firs", -90, 53, 3.0), ("firs", -73, 52, 3.0), ("firs", 45, 61, 3.0), ("firs", 80, 61, 3.4),
    ("firs", 110, 57, 3.0), ("firs", 122, 66, 2.8),
    ("trees", -86, 40, 2.6), ("trees", 2, 47, 2.0), ("trees", 25, 52, 2.4), ("trees", 112, 29, 2.6), ("trees", 26, -16, 2.4),
    ("cactus", -106, 32, 3.0), ("cactus", -68, -34, 2.2), ("dunes", 3, 22, 3.6), ("dunes", 18, 18, 3.0),
    ("dunes", 48, 21, 3.2), ("dunes", 128, -23, 3.0), ("dunes", 102, 42, 3.0),
    ("pyramids", 25, 21, 4.2), ("redeemer", -42, -17, 4.2), ("liberty", -77, 38, 4.0), ("pagoda", 114, 34, 4.2),
    ("fuji", 140, 42, 1.8), ("tower", 1, 49.5, 3.6), ("roo", 122, -27, 3.6),
    ("penguin", 2, -73, 4.0), ("penguin", 38, -74, 3.0), ("giraffe", 36, -3, 4.2),
    ("boat", -30, 34, 3.6), ("boat", -130, 12, 3.6), ("boat", 66, -12, 3.6), ("boat", -18, -36, 3.2), ("boat", 156, 26, 3.4),
    ("whale", -44, 22, 4.0), ("whale", -118, -28, 4.6), ("whale", 82, -34, 4.4), ("whale", 170, 6, 4.0),
    ("whale", -8, -52, 3.6)]


def noise(width, height, cells, seed):
    """Soft noise, -1..1, that joins up across the date line."""
    grid = np.random.default_rng(seed).uniform(-1, 1, (cells // 2 + 2, cells)).astype(np.float32)
    x, y = np.arange(width) / width * cells, np.arange(height) / height * (cells // 2)
    i, j = x.astype(int), y.astype(int)
    fx, fy = x - i, (y - j)[:, None]
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    top = grid[j][:, i] * (1 - fx) + grid[j][:, (i + 1) % cells] * fx
    low = grid[j + 1][:, i] * (1 - fx) + grid[j + 1][:, (i + 1) % cells] * fx
    return (top * (1 - fy) + low * fy).astype(np.float32)


def round_off(ring, times=2):
    """An outline with its corners cut, so coasts run in curves."""
    p = np.array(ring, float)
    if len(p) > 4 and np.abs(p[:, 0]).max() < 179.5 and p[:, 1].min() > -89.0:  # not where the map is cut
        for _ in range(times):
            q = np.roll(p, -1, 0)
            p = np.stack([p * 0.75 + q * 0.25, p * 0.25 + q * 0.75], 1).reshape(-1, 2)
    return p


def pixels(ring):
    return [((lon + 180) / 360 * W * FINE, (90 - lat) / 180 * H * FINE) for lon, lat in ring]


def zone(zones, lon, lat):
    """True inside any of the zones."""
    near = np.full(lon.shape, False)
    for x, y, w, h in zones:
        near |= np.hypot((lon - x) / w, (lat - y) / h) < 1.0
    return near


def climate(lon, lat):
    """The colour of the land at every point: flat patches with clean edges."""
    colour = np.empty(lon.shape + (3,), np.float32)
    colour[:] = COLOURS["grass"]

    def paint(name, where):
        colour[where] = COLOURS[name]

    paint("taiga", (lat > 54) & ~((lon > -12) & (lon < 24) & (lat < 62)))
    paint("tundra", lat > 68)
    paint("savanna", zone(SAVANNA, lon, lat))
    paint("jungle", zone(JUNGLES, lon, lat))
    paint("desert", zone(DESERTS, lon, lat))
    greenland = (lat > 60) & (lon > -60) & (lon < -15) & ~zone([(-19, 65, 8, 3)], lon, lat)
    paint("ice", greenland | (lat < -60))
    return colour


def pen(d, x, y, unit, wide):
    """Draws round one foot: x to the right and y up, in units of the thing's size."""
    def at(px, py):
        return (x + px * unit * wide, y - py * unit)

    def shape(fill, *points, line=True):
        d.polygon([at(*p) for p in points], fill=fill, outline=INK if line else None, width=FINE * 2)

    def oval(fill, cx, cy, rx, ry, line=True):
        d.ellipse([at(cx - rx, cy + ry), at(cx + rx, cy - ry)], fill=fill, outline=INK if line else None, width=FINE * 2)

    def box(fill, x0, y0, x1, y1):
        shape(fill, (x0, y0), (x1, y0), (x1, y1), (x0, y1))

    return shape, oval, box, at


def thing(d, kind, shape, oval, box, at):
    """One drawing, about two units wide, standing on (0, 0)."""
    white, stone, wood = (255, 255, 255), (232, 224, 208), (150, 96, 60)
    red, teal, gold = (236, 66, 62), (90, 196, 172), (255, 204, 64)
    if kind not in ("boat", "whale"):
        oval((20, 60, 40, 70), 0.15, 0.02, 1.0, 0.24, line=False)
    if kind == "peak":
        for x, s in ((0.75, 0.7), (-0.7, 0.6), (0.0, 1.0)):
            top = (x, 1.7 * s)
            shape((176, 132, 116), (x - s, 0), top, (x + s, 0))
            shape((134, 96, 98), top, (x + s, 0), (x + 0.15 * s, 0), line=False)
            shape(white, (x - 0.42 * s, 0.99 * s), top, (x + 0.42 * s, 0.99 * s), (x + 0.18 * s, 1.12 * s),
                  (x, 0.88 * s), (x - 0.2 * s, 1.14 * s))
    elif kind == "fuji":
        shape((96, 132, 214), (-1.6, 0), (-0.35, 1.6), (0.35, 1.6), (1.6, 0))
        shape(white, (-0.66, 1.2), (-0.35, 1.6), (0.35, 1.6), (0.66, 1.2), (0.4, 1.3), (0.2, 1.05), (0, 1.3), (-0.3, 1.0))
    elif kind in ("palms", "trees", "firs"):
        for x, y, s in ((-0.75, 0.25, 0.8), (0.75, 0.2, 0.75), (0.0, 0.0, 1.0)):
            if kind == "firs":
                box(wood, x - 0.1 * s, y, x + 0.1 * s, y + 0.3 * s)
                for base, half in ((0.25, 0.65), (0.75, 0.5)):
                    shape((40, 132, 92), (x - half * s, y + base * s), (x, y + (base + 0.95) * s), (x + half * s, y + base * s))
            elif kind == "trees":
                box(wood, x - 0.1 * s, y, x + 0.1 * s, y + 0.5 * s)
                oval((58, 160, 72), x, y + 0.95 * s, 0.6 * s, 0.62 * s)
                oval((150, 222, 96), x - 0.18 * s, y + 1.15 * s, 0.25 * s, 0.22 * s, line=False)
            else:
                shape(wood, (x - 0.17 * s, y), (x + 0.17 * s, y), (x + 0.3 * s, y + 1.3 * s), (x + 0.04 * s, y + 1.3 * s))
                crown = (x + 0.17 * s, y + 1.35 * s)
                for dx, dy in ((-0.95, -0.1), (0.95, -0.1), (-0.6, 0.55), (0.6, 0.55)):
                    shape((66, 196, 88), crown, (crown[0] + dx * 0.35 * s, crown[1] + (dy + 0.45) * s),
                          (crown[0] + dx * s, crown[1] + (dy - 0.42) * s), (crown[0] + dx * 0.5 * s, crown[1] + (dy * 0.3 - 0.12) * s))
                for dx in (-0.14, 0.14):
                    oval(wood, crown[0] + dx * s, crown[1] - 0.08 * s, 0.15 * s, 0.15 * s)
    elif kind == "cactus":
        for x, s in ((-0.55, 0.75), (0.35, 1.0)):
            for x0, y0, x1, y1 in ((-0.55, 0.8, -0.1, 1.05), (-0.62, 0.8, -0.36, 1.5), (0.1, 0.55, 0.55, 0.8),
                                   (0.36, 0.55, 0.62, 1.2), (-0.18, 0, 0.18, 1.75)):
                box((56, 160, 84), x + x0 * s, y0 * s, x + x1 * s, y1 * s)
    elif kind == "dunes":
        for x, y, s in ((-0.5, 0.0, 0.8), (0.5, -0.15, 1.0)):
            shape((246, 184, 86), (x - s, y), (x - 0.4 * s, y + 0.38 * s), (x, y + 0.5 * s), (x + 0.45 * s, y + 0.34 * s),
                  (x + s, y))
    elif kind == "pyramids":
        for x, s in ((0.8, 0.65), (-0.3, 1.0)):
            shape(gold, (x - s, 0), (x, 1.4 * s), (x + 0.35 * s, 0))
            shape((204, 140, 52), (x + 0.35 * s, 0), (x, 1.4 * s), (x + s, 0.2 * s))
    elif kind == "redeemer":
        shape((70, 156, 80), (-1.0, 0), (-0.25, 0.9), (0.25, 0.9), (1.0, 0))
        shape(stone, (-0.2, 0.85), (-0.12, 1.75), (0.12, 1.75), (0.2, 0.85))
        box(stone, -0.8, 1.55, 0.8, 1.75)
        oval(stone, 0.0, 1.95, 0.17, 0.19)
    elif kind == "liberty":
        box(stone, -0.45, 0, 0.45, 0.55)
        shape(teal, (-0.4, 0.55), (-0.18, 1.6), (0.18, 1.6), (0.4, 0.55))
        shape(teal, (0.1, 1.35), (0.55, 2.1), (0.72, 2.0), (0.24, 1.2))
        shape(gold, (0.5, 2.15), (0.68, 2.55), (0.84, 2.05))
        for dx in (-0.3, 0.0, 0.3):
            shape(teal, (dx - 0.1, 1.92), (dx * 1.5, 2.3), (dx + 0.1, 1.92))
        oval(teal, 0.0, 1.8, 0.22, 0.24)
    elif kind == "pagoda":
        for k in range(3):
            half, y = 0.62 - 0.14 * k, 0.62 * k
            box(white, -half * 0.6, y, half * 0.6, y + 0.38)
            shape(red, (-half - 0.25, y + 0.36), (-half * 0.5, y + 0.66), (half * 0.5, y + 0.66), (half + 0.25, y + 0.36))
        box(gold, -0.06, 1.88, 0.06, 2.3)
    elif kind == "tower":
        shape((214, 120, 74), (-0.7, 0), (-0.16, 1.2), (-0.06, 2.4), (0.06, 2.4), (0.16, 1.2), (0.7, 0), (0.32, 0), (0, 0.6),
              (-0.32, 0))
        box((214, 120, 74), -0.34, 0.9, 0.34, 1.08)
    elif kind == "roo":
        brown = (204, 124, 66)
        shape(brown, (-0.3, 0.45), (-1.25, 0.05), (-0.45, 0.85))
        oval(brown, 0.0, 0.75, 0.48, 0.62)
        shape(brown, (0.1, 1.15), (0.45, 1.75), (0.95, 1.55), (0.5, 1.1))
        shape(brown, (0.42, 1.7), (0.38, 2.2), (0.62, 1.72))
        shape(brown, (-0.15, 0.3), (0.75, 0.0), (0.0, 0.0))
    elif kind == "giraffe":
        hide = (255, 190, 66)
        for x in (-0.5, -0.2, 0.15, 0.42):
            box(hide, x, 0, x + 0.14, 0.8)
        oval(hide, -0.05, 0.92, 0.62, 0.36)
        shape(hide, (0.2, 1.0), (0.55, 2.3), (0.82, 2.25), (0.58, 0.95))
        oval(hide, 0.82, 2.35, 0.3, 0.2)
        for x, y in ((-0.3, 0.98), (0.1, 0.85), (0.45, 1.5), (0.6, 1.9)):
            oval((150, 90, 50), x, y, 0.09, 0.09, line=False)
    elif kind == "penguin":
        for x, s in ((-0.6, 0.75), (0.45, 1.0)):
            oval((40, 52, 84), x, 0.75 * s, 0.45 * s, 0.75 * s)
            oval(white, x + 0.06 * s, 0.62 * s, 0.28 * s, 0.52 * s, line=False)
            shape((255, 160, 40), (x, 1.2 * s), (x + 0.42 * s, 1.1 * s), (x, 1.02 * s))
    elif kind == "boat":
        d.line([at(-1.7, -0.12), at(-1.0, -0.12)], fill=FOAM, width=FINE * 4)
        d.line([at(-1.5, -0.38), at(-0.6, -0.38)], fill=FOAM, width=FINE * 4)
        box(wood, -0.04, 0.3, 0.06, 1.9)
        shape(white, (0.14, 0.5), (0.14, 1.85), (0.95, 0.5))
        shape(red, (-0.12, 0.6), (-0.12, 1.55), (-0.75, 0.6))
        shape(red, (-0.95, 0.35), (1.1, 0.35), (0.65, -0.18), (-0.6, -0.18))
    elif kind == "whale":
        deep = (40, 82, 170)
        shape(deep, (-0.6, 0.35), (-1.35, 1.0), (-1.2, 0.5), (-1.6, 0.25), (-1.0, 0.1))
        oval(deep, 0.0, 0.3, 0.95, 0.55)
        oval(white, 0.5, 0.33, 0.13, 0.15)
        oval(INK, 0.54, 0.31, 0.06, 0.08, line=False)
        for dx, dy in ((-0.3, 1.35), (0.15, 1.5), (0.5, 1.3)):
            d.line([at(0.12, 0.85), at(dx, dy)], fill=FOAM, width=FINE * 4)
        d.line([at(-1.1, -0.3), at(1.2, -0.3)], fill=FOAM, width=FINE * 4)


def draw_things(img):
    """The drawings, each upright; widened towards the poles so they look round on the ball."""
    d = ImageDraw.Draw(img, "RGBA")
    px = FINE * W / 360  # pixels a degree
    for kind, lon, lat, size in sorted(THINGS, key=lambda t: -t[2]):  # the southern one stands in front
        wide = 1.0 / max(math.cos(math.radians(lat)), 0.25)
        shape, oval, box, at = pen(d, (lon + 180) * px, (90 - lat) * px, size * px * BIG, wide)
        thing(d, kind, shape, oval, box, at)


def blur(mask, radius):
    """A blurred mask that carries on across the date line."""
    pad = int(radius * 3) + 1
    wrapped = np.pad(mask.astype(np.float32), ((0, 0), (pad, pad)), mode="wrap")
    out = Image.fromarray((wrapped * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(out, np.float32)[:, pad:-pad] / 255.0


def over(picture, mask, tone):
    """`tone` laid on where mask (0..1) says."""
    picture += mask[..., None] * (np.array(tone, np.float32) - picture)


def edge(value, at, soft=0.035):
    """A clean, smooth-edged cut through a blurred mask."""
    return np.clip((value - at) / (2 * soft) + 0.5, 0.0, 1.0)


def mainland(coasts):
    """The land with its coasts melted round: capes, fjords and crumbs of islands go."""
    big = Image.new("L", (W * FINE, H * FINE), 0)
    d = ImageDraw.Draw(big)
    for ring in coasts:
        d.polygon(pixels(ring), fill=255)
    sharp = np.asarray(big.resize((W, H), Image.LANCZOS), np.float32) / 255.0
    return edge(blur(sharp, ROUND), 0.42, 0.06)


def lower(mask, by):
    """A mask moved `by` rows down the map (up when negative), nothing coming round from the other pole."""
    out = np.roll(mask, by, 0)
    out[slice(None, by) if by > 0 else slice(by, None)] = 0.0
    return out


def earth(land, frontiers):
    """The painted map: a flat sea ringed with shallows and foam, and the land standing on it like a toy's."""
    sea = np.empty((H, W, 3), np.float32)
    sea[:] = SEA
    near = blur(land, 26)
    over(sea, edge(near, 0.07, 0.006), SHALLOW)
    over(sea, edge(blur(land, 15), 0.11, 0.012), FOAM)
    over(sea, edge(blur(land, 15), 0.2, 0.012), SHALLOW)

    lon, lat = np.meshgrid((np.arange(W) + 0.5) / W * 360 - 180, 90 - (np.arange(H) + 0.5) / H * 180)
    wander = (noise(W, H, 50, 3) * 3.0, noise(W, H, 50, 5) * 2.5)
    ground = climate((lon + wander[0]).astype(np.float32), (lat + wander[1]).astype(np.float32))
    # a bevel: light along the northern shores, shade along the southern
    over(ground, land * (1.0 - lower(land, DEPTH)) * 0.45, (255, 255, 230))
    over(ground, land * (1.0 - lower(land, -DEPTH)) * 0.18, INK)

    stood = land
    for k in range(1, DEPTH + 1):
        stood = np.maximum(stood, lower(land, k))
    colour = sea.copy()
    over(colour, lower(stood, 9) * (1.0 - stood) * 0.3, INK)  # its shadow on the water
    over(colour, edge(blur(stood, 4), 0.14, 0.05), INK)
    over(colour, stood, CLIFF)
    over(colour, edge(blur(land, 2), 0.25, 0.1) * stood, INK)
    colour += land[..., None] * (ground - colour)

    img = Image.fromarray(np.clip(colour, 0, 255).astype(np.uint8))
    lines = Image.new("L", (W * FINE, H * FINE), 0)
    d = ImageDraw.Draw(lines)
    for ring in frontiers:  # of the race countries only
        line = pixels(ring)
        for a, b in zip(line, line[1:] + line[:1]):
            if abs(a[0] - b[0]) < W and max(a[1], b[1]) < H * FINE - 8:
                d.line((a, b), fill=255, width=FINE * 3)
    faint = np.asarray(lines.resize((W, H), Image.LANCZOS), np.float32) / 255.0 * edge(blur(land, 5), 0.85) * 0.4
    img.paste(Image.new("RGB", img.size, INK), (0, 0), Image.fromarray((faint * 255).astype(np.uint8)))

    # little waves, far from any shore
    rng = np.random.default_rng(31)
    d = ImageDraw.Draw(img)
    for _ in range(420):
        x, y = rng.uniform(40, W - 40), H / 2 - math.asin(rng.uniform(-0.9, 0.9)) * H / math.pi
        if near[int(y), int(x)] > 0.005:
            continue
        wide = 1.0 / max(math.cos(math.radians(90 - y / H * 180)), 0.25)
        for k in (0, 1):
            d.arc((x + (k - 1) * 15 * wide, y - 6, x + k * 15 * wide, y + 8), 200, 340, fill=WAVE, width=4)

    img = img.resize((W * FINE, H * FINE), Image.BICUBIC)
    draw_things(img)
    return img.resize((W, H), Image.LANCZOS)


def clouds():
    """A few fat bunches of round puffs with flat bellies, inked round."""
    w, h = 2048, 1024
    img = Image.new("RGBA", (w * FINE, h * FINE), INK + (0,))
    rng = np.random.default_rng(12)
    px = FINE * w / 360
    for k in range(11):
        lat, lon = rng.uniform(-48, 55), k / 11 * 360 - 180 + rng.uniform(-10, 10)
        wide = 1.0 / math.cos(math.radians(lat))
        size = rng.uniform(2.4, 3.6)
        cloud = Image.new("L", img.size, 0)
        d = ImageDraw.Draw(cloud)
        x, y = (lon + 180) % 360 * px, (90 - lat) * px
        for dx, dy, r in ((0, 0, 1.0), (1.15, 0.25, 0.68), (-1.1, 0.3, 0.62), (1.9, 0.5, 0.4), (-1.8, 0.55, 0.36), (0.45, -0.5, 0.66)):
            cx, cy, rr = x + dx * size * wide * px, y + dy * size * px, r * size * px
            d.ellipse((cx - rr * wide, cy - rr, cx + rr * wide, cy + rr), fill=255)
        d.rectangle((0, y + size * px * 0.8, img.width, img.height), fill=0)
        lift = cloud.transform(cloud.size, Image.AFFINE, (1, 0, 0, 0, 1, size * px * 0.36))
        img.paste(Image.new("RGBA", img.size, INK + (255,)), (0, 0), cloud.filter(ImageFilter.MaxFilter(FINE * 4 + 1)))
        img.paste(Image.new("RGBA", img.size, (182, 214, 250, 255)), (0, 0), cloud)
        img.paste(Image.new("RGBA", img.size, (255, 255, 255, 255)), (0, 0),
                  Image.fromarray(np.minimum(np.asarray(cloud), np.asarray(lift))))
    return img.resize((w, h), Image.LANCZOS)


def main(shapes):
    with open(shapes) as f:
        features = json.load(f)["features"]
    codes = {name: k for k, (_, name, _, _) in enumerate(COUNTRIES)}
    ids = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ids)
    coasts, frontiers, reach = [], [], [0.0] * len(COUNTRIES)
    for feature in features:
        g = feature["geometry"]
        k = codes.get(feature["properties"]["ADMIN"])
        for polygon in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            ring = round_off(polygon[0])
            coasts.append(ring)
            if k is None:
                continue
            frontiers.append(ring)
            d.polygon([(x / FINE, y / FINE) for x, y in pixels(ring)], fill=k + 1)
            _, _, lat, lon = COUNTRIES[k]
            away = np.hypot(((ring[:, 0] - lon + 180) % 360 - 180) * math.cos(math.radians(lat)), ring[:, 1] - lat)
            if away.min() < 16.0:  # its own land, not an island an ocean away
                reach[k] = max(reach[k], float(away.max()))
    land = mainland(coasts)
    # a country reaches as far as the rounded land round it does, and no further into the sea
    grown = np.asarray(ids.filter(ImageFilter.MaxFilter(ROUND * 2 + 1)))
    filled = np.where(np.asarray(ids) > 0, np.asarray(ids), grown)
    Image.fromarray(np.where(land > 0.5, filled, 0).astype(np.uint8)).save(os.path.join(OUT, "ids.png"))
    earth(land, frontiers).save(os.path.join(OUT, "earth.png"), optimize=True)
    clouds().save(os.path.join(OUT, "clouds.png"), optimize=True)
    data = dict(source="Natural Earth, public domain", countries=[
        dict(code=code, name=SHORT.get(name, name), lat=lat, lon=lon, reach=round(reach[k], 1))
        for k, (code, name, lat, lon) in enumerate(COUNTRIES)])
    with open(os.path.join(OUT, "globe.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
