"""The painted horizon: python3 tools/febbre/build_sky.py (from game/), writes assets/textures/sky/.

One strip for each kind of horizon (skies.py) (all the way round, 24 degrees high) with two mountain ranges, the near one in the
upper half (tools/build/sky_bake.gd paints the clouds). A strip holds shapes, not colours: red is where the range is,
green its sunlit side, blue its snow, each blurred a little so that the shader (painted_sky.gdshader)
can cut a clean edge at any resolution. The colours are the track's own."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "textures", "sky")
W, H = 4096, 512
FINE = 2  # drawn at twice the size


class Strip:
    """Three masks painted together, going round without a seam."""

    def __init__(self):
        self.masks = [Image.new("L", (W * FINE, H * FINE)) for _ in range(3)]
        self.pens = [ImageDraw.Draw(m) for m in self.masks]

    def shape(self, points, light, snow=0):
        for turn in (-W, 0, W):
            pts = [((x + turn) * FINE, (H - y) * FINE) for x, y in points]
            for pen, value in zip(self.pens, (255, 255 * light, 255 * snow)):
                pen.polygon(pts, fill=int(value))

    def image(self):
        soft = []
        for m in self.masks:
            wide = Image.new("L", (m.width + 64, m.height))  # blurred across the seam
            wide.paste(m, (32, 0))
            wide.paste(m.crop((m.width - 32, 0, m.width, m.height)), (0, 0))
            wide.paste(m.crop((0, 0, 32, m.height)), (m.width + 32, 0))
            soft.append(wide.filter(ImageFilter.GaussianBlur(3)).crop((32, 0, m.width + 32, m.height)).resize((W, H), Image.LANCZOS))
        return Image.merge("RGB", soft)


def crag(rng, a, b, rough, steps):
    """A broken line from a to b."""
    t = np.linspace(0, 1, steps + 1)
    off = rng.uniform(-rough, rough, (steps + 1, 2)) * [0.5, 1.0]
    off[[0, -1]] = 0
    return [tuple(p) for p in np.outer(1 - t, a) + np.outer(t, b) + off]


def alp(strip, rng, x, h, half, snow):
    """A peak: a lit flank, a shaded one, the ridge that parts them and spurs running down."""
    top = (x, h)
    left, right = (x - half * rng.uniform(0.8, 1.2), -20), (x + half * rng.uniform(0.8, 1.2), -20)
    foot = (x + half * rng.uniform(-0.1, 0.35), -20)
    down_l, down_r = crag(rng, top, left, h * 0.035, 7), crag(rng, top, right, h * 0.035, 7)
    ridge = crag(rng, top, foot, h * 0.05, 6)
    strip.shape(down_l + ridge[::-1], 1)
    strip.shape(down_r + ridge[::-1], 0)
    for line, side, light in ((down_l, 1, 0), (down_r, -1, 1)):  # gullies break up both flanks
        for k in (2, 3, 4, 5) if h > 120 else (3,):
            px, py = line[k]
            reach = half * rng.uniform(0.1, 0.24)
            strip.shape([(px + side * reach * 0.25, py), (px + side * reach, py * rng.uniform(0.35, 0.6)), (px + side * reach * 0.5, py * 0.12),
                         (px + side * reach * 0.2, py * 0.4)], light)
    if snow > 0:
        line = h * (1 - snow)
        cut = lambda pts: [p for p in pts if p[1] > line]
        l_, r_, m_ = cut(down_l), cut(down_r), cut(ridge)
        for flank, light in ((l_, 1), (r_, 0)):
            if len(flank) < 2 or len(m_) < 2:
                continue
            a, b = flank[-1], m_[-1]
            tongues = np.sort(rng.uniform(0.06, 0.94, 7))  # snow lies on in the gullies, long and short
            teeth = [(a[0] + (b[0] - a[0]) * t, line + h * (0.08 if k % 2 else -0.17) * rng.uniform(0.15, 1.1)) for k, t in enumerate(tongues)]
            strip.shape(flank + teeth + m_[::-1], light, 1)


def hill(strip, rng, x, h, half):
    """A long rounded back with a soft shaded side."""
    t = np.linspace(-1, 1, 25)
    bump = rng.uniform(-0.07, 0.07, 25)
    line = [(x + half * u, h * (0.5 + 0.5 * math.cos(u * math.pi)) * (1 + b)) for u, b in zip(t, bump)]
    strip.shape(line + [(x + half, -20), (x - half, -20)], 1)
    crest = [(x + half * (0.1 + 0.5 * u), h * (0.96 - 1.0 * u)) for u in np.linspace(0, 1, 6)]
    strip.shape([p for p in line if p[0] > x + half * 0.1] + [(x + half, -20)] + crag(rng, crest[-1], crest[0], h * 0.05, 5), 0)


def mesa(strip, rng, x, h, half):
    """A table mountain: a flat top, sheer walls, a skirt of scree."""
    wall = h * rng.uniform(0.38, 0.5)
    steps = [(x - half * 1.7, -20), (x - half * 1.08, wall), (x - half, wall * 1.04), (x - half * 0.95, h * 0.97), (x - half * 0.9, h)]
    steps += [(x + half * 0.88, h * rng.uniform(0.96, 1.0)), (x + half * 0.96, wall * 1.05), (x + half * 1.1, wall), (x + half * 1.75, -20)]
    strip.shape(steps, 1)
    edge = x + half * rng.uniform(0.15, 0.5)
    strip.shape([(edge, h * 0.99), (x + half * 0.88, h * 0.97), (x + half * 0.96, wall * 1.05), (x + half * 1.1, wall), (x + half * 1.75, -20), (edge + half * 0.2, -20), (edge + half * 0.1, wall)], 0)
    for _ in range(5):  # clefts in the wall
        u = x + half * rng.uniform(-0.85, 0.1)
        w = half * rng.uniform(0.02, 0.06)
        strip.shape([(u, h * rng.uniform(0.86, 0.97)), (u + w, h * 0.9), (u + w * 1.6, wall * 1.05), (u - w * 0.5, wall)], 0)


def cone(strip, rng, x, h, half):
    """A volcano: long even flanks and a broken crater."""
    lip = half * 0.13
    left = crag(rng, (x - lip, h), (x - half, -20), h * 0.015, 8)
    right = crag(rng, (x + lip, h * 0.95), (x + half * 1.05, -20), h * 0.015, 8)
    crater = [(x - lip * 0.5, h * 0.94), (x, h * 0.97), (x + lip * 0.4, h * 0.92)]
    strip.shape(left[::-1] + crater + right, 1)
    ridge = crag(rng, (x + lip * 0.2, h * 0.94), (x + half * 0.15, -20), h * 0.04, 7)
    strip.shape([(x + lip * 0.2, h * 0.94), (x + lip * 0.4, h * 0.92)] + right + ridge[::-1], 0)
    for _ in range(5):
        u, y = rng.uniform(-0.55, -0.1), rng.uniform(0.35, 0.8)
        px = x + half * u * (1 - y) * 1.4
        strip.shape([(px, h * y), (px - half * 0.05, h * y * 0.4), (px - half * 0.01, h * y * 0.45)], 0)


def scene(seed, near, far):
    """Both ranges of a horizon; each is (shape, how many, lowest, highest, half width to height)."""
    rng = np.random.default_rng(seed)
    halves = []
    for groups in (near, far):
        strip = Strip()
        for shape, count, low, high, wide in groups:
            places = (np.arange(count) + rng.uniform(-0.35, 0.35, count)) * W / count
            heights = rng.uniform(low, high, count)
            for k in np.argsort(-heights):  # the tall ones stand behind
                h = heights[k]
                args = (0.0 if wide[1] is None else wide[1],) if shape is alp else ()
                shape(strip, rng, places[k], h, h * wide[0] * rng.uniform(0.8, 1.25), *args)
        halves.append(strip.image())
    out = Image.new("RGB", (W, H * 2))
    out.paste(halves[0], (0, 0))
    out.paste(halves[1], (0, H))
    return out


def karst(strip, rng, x, h, half):
    """A limestone tower: steep sides, a rounded wooded head."""
    left = crag(rng, (x - half * 0.62, h * 0.86), (x - half, -20), h * 0.03, 7)
    right = crag(rng, (x + half * 0.6, h * 0.84), (x + half * 1.02, -20), h * 0.03, 7)
    head = [(x + half * u, h * v) for u, v in ((-0.42, 0.95), (-0.1, 1.0), (0.24, 0.98), (0.46, 0.92))]
    strip.shape(left[::-1] + head + right, 1)
    edge = crag(rng, (x + half * 0.2, h * 0.98), (x + half * 0.3, -20), h * 0.04, 7)
    strip.shape([(x + half * 0.24, h * 0.98), (x + half * 0.46, h * 0.92)] + right + edge[::-1], 0)
    for _ in range(3):
        u, v = x + half * rng.uniform(-0.6, 0.1), h * rng.uniform(0.4, 0.8)
        strip.shape([(u, v), (u + half * 0.1, v * 0.96), (u + half * 0.06, v * 0.45), (u - half * 0.03, v * 0.5)], 0)


def dune(strip, rng, x, h, half):
    """A long crest of sand with a sharp shaded face."""
    peak = x + half * rng.uniform(-0.2, 0.3)
    t = np.linspace(0, 1, 12)
    left = [(x - half + (peak - x + half) * u, h * u ** 1.5 * (1.4 - 0.4 * u)) for u in t]
    right = [(peak + (x + half - peak) * u, h * (1 - u) ** 1.3) for u in t]
    strip.shape([(x - half, -20)] + left + right + [(x + half, -20)], 1)
    fold = [(peak + half * 0.32 * math.sin(u * 2.6) * u, h * (1 - u)) for u in t]
    strip.shape(right + [(x + half, -20)] + fold[::-1], 0)


def firs(strip, rng, x, h, half):
    """A stand of conifers, each a notched spear."""
    for k in np.argsort(-rng.uniform(0, 1, 9)):
        u, tall = x + half * (k / 4 - 1), h * rng.uniform(0.62, 1.0)
        w = tall * 0.2
        side = lambda s: [p for j in range(4) for p in ((u + s * w * (0.25 + 0.25 * j), tall * (0.8 - 0.22 * j)), (u + s * w * (0.14 + 0.2 * j), tall * (0.8 - 0.22 * j)))]
        strip.shape([(u, tall)] + side(1) + [(u + w, -20), (u - w, -20)] + side(-1)[::-1], 1)
        strip.shape([(u, tall)] + side(1) + [(u + w, -20), (u + w * 0.1, -20)], 0)


def towers(strip, rng, x, h, half):
    """A block of tall buildings with stepped heads and masts; the lit windows are its `snow`."""
    at = x - half
    while at < x + half:
        w, tall = rng.uniform(16, 34), h * rng.uniform(0.35, 1.0)
        strip.shape([(at, -20), (at, tall), (at + w, tall), (at + w, -20)], 1)
        strip.shape([(at + w * 0.6, -20), (at + w * 0.6, tall), (at + w, tall), (at + w, -20)], 0)
        if rng.random() < 0.5:
            strip.shape([(at + w * 0.2, tall), (at + w * 0.2, tall * 1.1), (at + w * 0.75, tall * 1.1), (at + w * 0.75, tall)], 1)
        if rng.random() < 0.3:
            strip.shape([(at + w * 0.45, tall), (at + w * 0.5, tall * 1.35), (at + w * 0.56, tall)], 0)
        for row in np.arange(14, tall - 8, 13):
            for col in np.arange(4, w - 5, 7.5):
                if rng.random() < 0.42:
                    strip.shape([(at + col, row), (at + col, row + 5), (at + col + 3.6, row + 5), (at + col + 3.6, row)], 1, 1)
        at += w + rng.uniform(-2, 7)


def pagoda(strip, rng, x, h, half):
    """A tower of five swept roofs on a wooded hill."""
    hill(strip, rng, x, h * 0.45, h * 1.5)
    foot, tall = h * 0.4, h * 0.6
    for k in range(5):
        y, w = foot + tall * k / 5.6, h * (0.17 - 0.022 * k)
        strip.shape([(x - w * 0.6, y - 4), (x - w * 0.6, y + tall * 0.1), (x + w * 0.6, y + tall * 0.1), (x + w * 0.6, y - 4)], 1)
        strip.shape([(x - w * 1.25, y + tall * 0.13), (x - w, y + tall * 0.09), (x + w, y + tall * 0.09), (x + w * 1.25, y + tall * 0.13), (x + w * 0.5, y + tall * 0.19), (x - w * 0.5, y + tall * 0.19)], 0)
    strip.shape([(x - 3, foot + tall * 0.88), (x, h * 1.12), (x + 3, foot + tall * 0.88)], 0)


def castle(strip, rng, x, h, half):
    """A keep and its towers on a crag."""
    alp(strip, rng, x, h * 0.62, h * 0.95, 0)
    for off, w, tall, roof in ((-0.2, 0.09, 0.8, 0.16), (0.0, 0.13, 0.98, 0.2), (0.19, 0.08, 0.76, 0.15), (0.31, 0.06, 0.62, 0.13)):
        a, b, y = x + h * (off - w / 2), x + h * (off + w / 2), h * tall
        strip.shape([(a, h * 0.32), (a, y), (b, y), (b, h * 0.32)], 1)
        strip.shape([(a + (b - a) * 0.6, h * 0.32), (a + (b - a) * 0.6, y), (b, y), (b, h * 0.32)], 0)
        strip.shape([(a - 3, y), ((a + b) / 2, y + h * roof), (b + 3, y)], 0)


def knoll(strip, rng, x, h, half):
    """A round hill with a few broad trees along its back."""
    hill(strip, rng, x, h, half)
    for u in rng.uniform(-0.5, 0.5, 4):  # (the sky draws the strip twice as wide as high)
        foot, r = h * (0.5 + 0.5 * math.cos(u * math.pi)) - 4, h * rng.uniform(0.09, 0.14) + 5
        at = x + half * u
        crown = [(at + 0.55 * r * math.cos(a), foot + r * (1.5 + math.sin(a))) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
        strip.shape([(at - r * 0.1, foot - 4), (at - r * 0.1, foot + r), (at + r * 0.1, foot + r), (at + r * 0.1, foot - 4)], 0)
        strip.shape(crown, 1)
        strip.shape(crown[-4:] + crown[:2] + [(at + r * 0.1, foot + r * 1.2)], 0)


def spire(strip, rng, x, h, half):
    """A crystal: a leaning blade with a hard lit face."""
    lean = half * rng.uniform(-0.5, 0.5)
    strip.shape([(x - half, -20), (x - half * 0.8 + lean * 0.6, h * 0.7), (x + lean, h), (x + half * 0.7 + lean * 0.6, h * 0.62), (x + half, -20)], 1)
    strip.shape([(x + half * 0.1, -20), (x + half * 0.05 + lean * 0.6, h * 0.62), (x + lean, h), (x + half * 0.7 + lean * 0.6, h * 0.62), (x + half, -20)], 0)


ALPS, LOW_ALPS = (1.05, 0.42), (1.35, None)
SCENES = {
    "hills": (3, [(hill, 15, 60, 130, (3.2, 0))], [(alp, 21, 110, 250, (1.25, 0.26))]),
    "cones": (5, [(alp, 24, 50, 130, LOW_ALPS)], [(cone, 5, 190, 330, (1.7, 0)), (alp, 18, 70, 160, LOW_ALPS)]),
    "mesa": (7, [(mesa, 13, 60, 150, (1.0, 0)), (hill, 14, 24, 50, (4.5, 0))], [(mesa, 11, 130, 220, (1.1, 0)), (hill, 12, 50, 90, (4.0, 0))]),
    "alps": (11, [(alp, 20, 90, 210, (1.2, 0.3))], [(alp, 17, 230, 400, ALPS)]),
    "low": (13, [(hill, 13, 40, 90, (4.0, 0))], [(hill, 12, 80, 150, (3.0, 0)), (alp, 8, 90, 170, LOW_ALPS)]),
    "sea": (17, [(hill, 3, 10, 26, (7.0, 0))], [(hill, 5, 24, 60, (5.0, 0))]),
    "islands": (19, [(hill, 6, 26, 70, (2.6, 0))], [(hill, 8, 60, 130, (2.2, 0)), (cone, 2, 120, 190, (1.6, 0))]),
    "karst": (23, [(karst, 17, 60, 180, (0.5, 0)), (hill, 10, 20, 46, (4.0, 0))], [(karst, 24, 120, 300, (0.42, 0))]),
    "dunes": (29, [(dune, 11, 50, 120, (3.0, 0))], [(dune, 12, 100, 200, (2.4, 0))]),
    "forest": (31, [(firs, 40, 60, 130, (0.9, 0))], [(hill, 14, 90, 180, (2.8, 0)), (firs, 34, 130, 200, (0.7, 0))]),
    "skyline": (37, [(towers, 9, 60, 140, (1.7, 0))], [(towers, 11, 130, 290, (0.8, 0))]),
    "fjord": (41, [(alp, 11, 90, 200, (1.6, 0.2))], [(mesa, 7, 230, 360, (0.9, 0)), (alp, 10, 200, 340, (0.9, 0.3))]),
    "temples": (43, [(hill, 14, 40, 90, (3.6, 0)), (pagoda, 4, 130, 190, (1.0, 0))], [(hill, 13, 110, 210, (2.4, 0))]),
    "castles": (47, [(hill, 14, 50, 100, (3.4, 0)), (castle, 2, 170, 230, (1.0, 0))], [(alp, 19, 120, 260, (1.2, 0.25)), (castle, 2, 260, 320, (1.0, 0))]),
    "sky_islands": (53, [(knoll, 11, 40, 95, (2.8, 0))], [(knoll, 12, 90, 170, (2.2, 0))]),
    "spires": (59, [(spire, 34, 50, 170, (0.24, 0)), (hill, 12, 24, 50, (4.0, 0))], [(spire, 30, 130, 340, (0.2, 0))]),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (seed, near, far) in SCENES.items():
        scene(seed, near, far).save(os.path.join(OUT, name + ".png"), optimize=True)
