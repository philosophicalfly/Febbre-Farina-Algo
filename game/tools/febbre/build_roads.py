"""Draws the road textures: python3 tools/febbre/build_roads.py (from game/), writes assets/textures/roads/.

A texture is TILE metres of road each way (WIDE of them for a mosaic, whose pattern must not be seen to
repeat) and has no colours of its own (road.gdshaderinc paints it with
those of the surface): red is the tone, 128 as it is, in a few flat steps as if drawn; green is where the
second colour goes (joints, puddles, cracks); blue is a soft noise that frays the road's edges."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "textures", "roads")
SIZE, FINE = 512, 2
N = SIZE * FINE
TILE, WIDE = 8.0, 16.0  # metres
M = N / TILE  # pixels a metre


class Tile:
    """A tone and a mask drawn on together; what runs over one side comes back at the other."""

    def __init__(self, seed, tone=128, metres=TILE):
        self.rng = np.random.default_rng(seed)
        self.n = int(metres * M)
        self.tone, self.mask = Image.new("L", (self.n, self.n), tone), Image.new("L", (self.n, self.n), 0)
        self.pens = ImageDraw.Draw(self.tone), ImageDraw.Draw(self.mask)

    def _wrapped(self, pts):
        pts = np.asarray(pts, float)
        for dx in (-self.n, 0, self.n):
            for dz in (-self.n, 0, self.n):
                q = pts + [dx, dz]
                if q.max(0).min() > -8 and q.min(0).max() < self.n + 8:
                    yield [tuple(p) for p in q]

    def shape(self, pts, tone=None, mask=None):
        """A filled shape, points in metres."""
        for q in self._wrapped(np.asarray(pts) * M):
            for pen, value in zip(self.pens, (tone, mask)):
                if value is not None:
                    pen.polygon(q, fill=int(value))

    def line(self, pts, width, tone=None, mask=None):
        for q in self._wrapped(np.asarray(pts) * M):
            for pen, value in zip(self.pens, (tone, mask)):
                if value is not None:
                    pen.line(q, fill=int(value), width=max(int(width * M), 1), joint="curve")

    def blob(self, x, z, r, squash=1.0, points=9, rough=0.18):
        """The outline of an uneven stone or patch."""
        a = np.arange(points) * 2 * math.pi / points + self.rng.uniform(0, 1)
        k = r * self.rng.uniform(1 - rough, 1 + rough, points)
        turn = self.rng.uniform(0, math.pi)
        u, v = np.cos(a) * k, np.sin(a) * k * squash
        return np.stack([x + u * math.cos(turn) - v * math.sin(turn), z + u * math.sin(turn) + v * math.cos(turn)], 1)

    def stones(self, n, small, big, tones=(150, 138, 120), shadow=70, mask=0):
        for _ in range(n):
            x, z, r = self.rng.uniform(0, TILE), self.rng.uniform(0, TILE), self.rng.uniform(small, big)
            pts = self.blob(x, z, r, self.rng.uniform(0.6, 1.0), 7)
            self.shape(pts + [0.02, 0.35 * r], shadow, mask)
            self.shape(pts, self.rng.choice(tones), 0)
            self.shape((pts - [x, z]) * 0.5 + [x - r * 0.12, z - r * 0.25], self.rng.choice(tones) + 14, 0)

    def mottle(self, steps, scale=3, spread=14):
        """Big soft patches in flat tones."""
        field = soft(self.rng, scale, self.n)
        level = np.floor(field * steps) / max(steps - 1, 1)
        base = np.asarray(self.tone, float) + (level - 0.5) * 2 * spread
        self.tone = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
        self.pens = ImageDraw.Draw(self.tone), self.pens[1]

    def crack(self, length, width, tone=80, mask=None, turn=0.5):
        p, a = self.rng.uniform(0, TILE, 2), self.rng.uniform(0, 6.28)
        pts = [p]
        for _ in range(int(length / 0.3)):
            a += self.rng.uniform(-turn, turn)
            pts.append(pts[-1] + 0.3 * np.array([math.cos(a), math.sin(a)]))
        self.line(pts, width, tone, mask)

    def save(self, name):
        n, fine = self.n, self.n // FINE
        blue = Image.fromarray((soft(self.rng, 5 * n // N, n) * 0.6 * 255 + soft(self.rng, 14 * n // N, n) * 0.4 * 255).astype(np.uint8))
        img = Image.merge("RGB", [self.tone, self.mask, blue])
        # shrink across the seams
        wide = Image.new("RGB", (n + 64, n + 64))
        for dx in (-n, 0, n):
            for dz in (-n, 0, n):
                wide.paste(img, (32 + dx, 32 + dz))
        wide = wide.filter(ImageFilter.GaussianBlur(0.7)).resize(((n + 64) // FINE,) * 2, Image.LANCZOS)
        edge = 32 // FINE
        wide.crop((edge, edge, edge + fine, edge + fine)).save(os.path.join(OUT, name + ".png"))


def soft(rng, waves, n=N):
    """A smooth noise 0..1 with about `waves` bumps across the tile, without a seam."""
    f = np.fft.fftfreq(n) * n
    fx, fz = np.meshgrid(f, f)
    band = np.exp(-((np.hypot(fx, fz) - waves) / (waves * 0.45)) ** 2)
    field = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * band).real
    rank = field.ravel().argsort().argsort().reshape(n, n)
    return rank / rank.max()


def cells(rng, count):
    """For every pixel: the nearest of `count` points, and how far (m) it is from the border between two."""
    grid = int(math.sqrt(count))
    p = np.array([((i + rng.uniform(0.1, 0.9)) / grid * TILE, (j + rng.uniform(0.1, 0.9)) / grid * TILE) for i in range(grid) for j in range(grid)])
    x, z = np.meshgrid((np.arange(N) + 0.5) / M, (np.arange(N) + 0.5) / M)
    best, second, who = np.full((N, N), 99.0), np.full((N, N), 99.0), np.zeros((N, N), int)
    for k, (px, pz) in enumerate(p):
        d = np.hypot((x - px + TILE / 2) % TILE - TILE / 2, (z - pz + TILE / 2) % TILE - TILE / 2)
        closer = d < best
        second = np.where(closer, best, np.minimum(second, d))
        who = np.where(closer, k, who)
        best = np.minimum(best, d)
    return who, (second - best) / 2


def asphalt(wet=False):
    t = Tile(3)
    t.mottle(3, 4, 5)
    for _ in range(2600):
        x, z = t.rng.uniform(0, TILE, 2)
        t.shape(t.blob(x, z, t.rng.uniform(0.012, 0.028), points=5), t.rng.choice([104, 112, 146, 156]))
    if wet:  # puddles along the wheel tracks
        for _ in range(15):
            x, z = t.rng.uniform(0, TILE, 2)
            t.shape(t.blob(x, z, t.rng.uniform(0.25, 0.8), 0.45, 14, 0.12), 128, 210)
            t.line(t.blob(x, z, 0.2, 0.4, 8, 0.05), 0.02, 200, 255)
    else:
        for w, h in ((2.2, 1.1), (1.2, 2.6)):  # mended squares, tarred cracks
            x, z = t.rng.uniform(0, TILE, 2)
            t.shape([(x, z), (x + w, z), (x + w, z + h), (x, z + h)], 114)
            t.line([(x, z), (x + w, z), (x + w, z + h), (x, z + h), (x, z)], 0.035, 92)
        for _ in range(4):
            t.crack(2.2, 0.03, 84, 120)
    return t


def cobbles():
    """Hand-laid setts: rounded stones of every size in courses that bend, swell and close up, with
    patches laid at another time in another stone."""
    t = Tile(5, metres=WIDE)
    n, rng = t.n, t.rng
    drift = (soft(rng, 4, n) - 0.5) * 1.0 + (soft(rng, 9, n) - 0.5) * 0.2  # metres a course strays
    lean = np.arctan(np.gradient(drift, 1 / M, axis=1))  # and which way it runs there
    at = lambda field, x, z: field[int(z * M) % n, int(x * M) % n]
    stones, z = [], 0.0
    while z < WIDE - 0.1:
        deep = rng.uniform(0.17, 0.28)
        start = x = rng.uniform(0, 0.3)
        while x < start + WIDE - 0.12:
            long = deep * rng.uniform(0.85, 1.75)
            mid = x + long / 2
            stones.append((mid % WIDE, (z + deep / 2 + at(drift, mid, z) + rng.uniform(-0.02, 0.02)) % WIDE, long / 2 * rng.uniform(0.95, 1.1),
                           deep / 2 * rng.uniform(0.92, 1.12), at(lean, mid, z) + rng.normal(0, 0.09)))
            x += long
        z += deep
    stones = np.array(stones)

    # every pixel's stone; a distance of 1 is a stone's own rounded outline
    best, second, who = np.full((n, n), 9.0), np.full((n, n), 9.0), np.zeros((n, n), int)
    reach = int(0.5 * M)
    for k, (px, pz, half_long, half_deep, turn) in enumerate(stones):
        cols, rows = np.arange(int(px * M) - reach, int(px * M) + reach), np.arange(int(pz * M) - reach, int(pz * M) + reach)
        window = np.ix_(rows % n, cols % n)
        x, z = (cols + 0.5) / M - px, ((rows + 0.5) / M - pz)[:, None]
        u, v = (x * math.cos(turn) + z * math.sin(turn)) / half_long, (z * math.cos(turn) - x * math.sin(turn)) / half_deep
        d = (np.abs(u) ** 3.2 + np.abs(v) ** 3.2) ** (1 / 3.2)
        near, two = best[window], second[window]
        closer = d < near
        second[window] = np.where(closer, near, np.minimum(two, d))
        who[window] = np.where(closer, k, who[window])
        best[window] = np.minimum(near, d)
    chipped = (soft(rng, 60, n) - 0.5) * 0.09
    inside = np.minimum(1.32 - best, (second - best) * 0.5) + chipped  # how deep in its stone, which fills what room it has

    quarry = soft(rng, 5, n)
    patch = np.array([at(quarry, x, z) for x, z in stones[:, :2]])
    tones = rng.choice([104, 114, 124, 134, 146], len(stones)) + np.where(patch > 0.66, 16, np.where(patch < 0.28, -16, 0))
    up = np.roll(inside, int(0.03 * M), 0) - inside  # the light comes from one side
    tone = tones[who] + np.where(inside > 0.3, 11, 0) + np.where((inside < 0.3) & (up > 0.05), -15, 0)
    joint = inside < 0.045
    t.tone = Image.fromarray(np.where(joint, 92, np.clip(tone, 0, 255)).astype(np.uint8))
    odd = rng.random(len(stones)) < 0.09  # a stone of the joints' own dark colour here and there
    t.mask = Image.fromarray(np.where(joint, 225, np.where(odd[who], 95, 0)).astype(np.uint8))
    return t


def brick():
    """Herringbone, laid by hand: crooked, in many firings, with darker patches."""
    t = Tile(6, 80, WIDE)
    t.pens[1].rectangle((0, 0, t.n, t.n), fill=230)
    s, g = 0.5, 0.03
    count = int(WIDE / s)
    patch = soft(t.rng, 5, t.n)
    for i in range(count):
        for j in range(count):
            k = (i - j) % 4
            if k in (0, 3):
                x, z = i * s, j * s
                w, h = (2 * s, s) if k == 0 else (s, 2 * s)
                corners = np.array([(x + g, z + g), (x + w - g, z + g), (x + w - g, z + h - g), (x + g, z + h - g)])
                corners += t.rng.uniform(-0.018, 0.018, (4, 2))
                old = patch[int(z * M), int(x * M)]
                t.shape(corners, t.rng.choice([98, 112, 122, 132, 146]) + (12 if old > 0.7 else -12 if old < 0.3 else 0),
                        80 if t.rng.random() < 0.07 else 0)
    return t


def slabs():
    """Cut slabs in courses of different depths, every slab of its own length."""
    t = Tile(7, metres=WIDE)
    z = 0.0
    while z < WIDE:
        deep = t.rng.choice([1.2, 1.6, 2.0])
        if WIDE - z - deep < 1.0:
            deep = WIDE - z
        cuts = [t.rng.uniform(0, 2)]
        while WIDE + cuts[0] - cuts[-1] > 3.6:
            cuts.append(cuts[-1] + t.rng.uniform(1.1, 2.6))
        for x, end in zip(cuts, cuts[1:] + [cuts[0] + WIDE]):
            t.shape([(x, z), (end, z), (end, z + deep), (x, z + deep)], t.rng.choice([114, 122, 128, 134, 142]))
            t.line([(x, z), (end, z)], 0.05, 84, 200)
            t.line([(x, z), (x, z + deep)], 0.05, 84, 200)
        z += deep
    for _ in range(16):
        t.crack(1.2, 0.025, 92, 150)
    return t


def marble():
    t = Tile(8)
    for r in range(4):
        for c in range(4):
            x, z = c * 2.0, r * 2.0
            t.shape([(x, z), (x + 2, z), (x + 2, z + 2), (x, z + 2)], 138 if (r + c) % 2 else 116)
    for _ in range(26):
        t.crack(t.rng.uniform(1.0, 2.6), t.rng.uniform(0.015, 0.05), 120, 110, 0.3)
    for k in range(4):
        t.line([(-1, k * 2.0), (9, k * 2.0)], 0.03, 100, 160)
        t.line([(k * 2.0, -1), (k * 2.0, 9)], 0.03, 100, 160)
    return t


def planks():
    t = Tile(9, 70)
    n = 20
    for r in range(n):
        z, h, x = r * TILE / n, TILE / n, t.rng.uniform(0, 4)
        for x0, x1 in ((x, x + 4.6), (x + 4.6, x + 8)):
            tone = t.rng.choice([108, 118, 128, 138, 150])
            t.shape([(x0 + 0.02, z + 0.03), (x1 - 0.02, z + 0.03), (x1 - 0.02, z + h - 0.03), (x0 + 0.02, z + h - 0.03)], tone, 0)
            for _ in range(3):  # grain
                gz, gx = z + t.rng.uniform(0.08, h - 0.08), t.rng.uniform(x0, x1 - 1.4)
                t.line([(gx, gz), (gx + t.rng.uniform(0.5, 1.4), gz + 0.02)], 0.018, tone - 22)
            for nx in (x0 + 0.12, x1 - 0.12):
                t.shape(t.blob(nx, z + h / 2, 0.03, points=6), 60, 180)
        t.line([(-1, z), (9, z)], 0.05, 60, 255)
    return t


def plates():
    t = Tile(10)
    for r in range(4):
        for c in range(4):
            x, z = c * 2.0, r * 2.0
            t.shape([(x, z), (x + 2, z), (x + 2, z + 2), (x, z + 2)], t.rng.choice([116, 126, 134]))
            for i in range(7):
                for j in range(7):
                    a = 0.785 if (i + j) % 2 else -0.785
                    p, d = np.array([x + 0.28 + i * 0.24, z + 0.28 + j * 0.24]), np.array([math.cos(a), math.sin(a)]) * 0.075
                    t.line([p - d, p + d], 0.035, 156)
            t.line([(x, z), (x + 2, z)], 0.05, 80, 220)
            t.line([(x, z), (x, z + 2)], 0.05, 80, 220)
            for bx in (0.12, 1.88):
                for bz in (0.12, 1.88):
                    t.shape(t.blob(x + bx, z + bz, 0.05, points=8, rough=0.02), 90, 160)
    return t


def gravel():
    t = Tile(11)
    t.mottle(3, 4, 9)
    t.stones(1500, 0.02, 0.06)
    t.stones(260, 0.06, 0.13, mask=120)
    return t


def dirt():
    t = Tile(12)
    t.mottle(4, 4, 13)
    for _ in range(26):
        x, z = t.rng.uniform(0, TILE, 2)
        t.shape(t.blob(x, z, t.rng.uniform(0.15, 0.6), 0.4, 11), t.rng.choice([112, 142]), t.rng.choice([0, 90]))
    t.stones(240, 0.02, 0.07)
    for _ in range(9):
        t.crack(1.0, 0.02, 92, 140)
    return t


def mud():
    t = Tile(13)
    t.mottle(4, 5, 16)
    for _ in range(12):  # puddles, a bright rim on one side
        x, z, r = *t.rng.uniform(0, TILE, 2), t.rng.uniform(0.25, 0.75)
        pts = t.blob(x, z, r, 0.55, 14, 0.13)
        t.shape((pts - [x, z]) * 1.16 + [x, z], 98, 0)
        t.shape(pts, 128, 200)
        t.shape((pts - [x, z]) * 0.55 + [x - r * 0.12, z - r * 0.1], 146, 255)
    t.stones(120, 0.02, 0.06)
    return t


def sand():
    t = Tile(14)
    t.mottle(3, 3, 7)
    x = np.linspace(-0.5, 8.5, 60)
    for k in range(26):  # wind ripples
        z = k * TILE / 26
        wave = 0.09 * np.sin(x * 2 * math.pi / TILE * 3 + k * 2 * math.pi / 13) + 0.05 * np.sin(x * 2 * math.pi / TILE * 7 + k * 4 * math.pi / 13)
        a, b = int(t.rng.integers(0, 20)), int(t.rng.integers(34, 60))
        t.line(np.stack([x, z + wave], 1)[a:b], 0.045, 106, 90)
        t.line(np.stack([x, z + wave - 0.05], 1)[a:b], 0.03, 146)
    return t


def snow():
    t = Tile(15)
    t.mottle(3, 4, 6)
    for _ in range(40):
        x, z = t.rng.uniform(0, TILE, 2)
        t.shape(t.blob(x, z, t.rng.uniform(0.1, 0.4), 0.4, 11), 134, t.rng.choice([40, 110]))
    for lane in (2.0, 6.0):  # tyre tread
        for k in range(64):
            z = k * TILE / 64
            for s in (-1, 1):
                t.line([(lane, z), (lane + s * 0.16, z + 0.07)], 0.035, 116, 130)
    return t


def ice():
    t = Tile(16)
    t.mottle(4, 3, 10)
    who, border = cells(t.rng, 9)
    mask = np.where(border < 0.03, 220, np.where(border < 0.08, 90, 0))
    t.mask = Image.fromarray(np.maximum(np.asarray(t.mask), mask).astype(np.uint8))
    t.pens = t.pens[0], ImageDraw.Draw(t.mask)
    for _ in range(22):
        t.crack(t.rng.uniform(0.6, 2.4), 0.022, 150, 200, 0.35)
    for _ in range(18):
        x, z = t.rng.uniform(0, TILE, 2)
        t.shape(t.blob(x, z, t.rng.uniform(0.04, 0.1), points=8), 150, 160)
    return t


def salt():
    """The six-sided plates of a dried lake, each with a raised rim."""
    t = Tile(17)
    who, border = cells(t.rng, 36)
    tones = t.rng.choice([122, 128, 132, 136], who.max() + 1)[who]
    t.tone = Image.fromarray(np.where(border < 0.05, 156, np.where(border < 0.1, 108, tones)).astype(np.uint8))
    t.mask = Image.fromarray(np.where((border > 0.05) & (border < 0.1), 200, 0).astype(np.uint8))
    return t


def grass():
    t = Tile(18, 118)
    t.mottle(3, 4, 10)
    for _ in range(3800):
        x, z = t.rng.uniform(0, TILE, 2)
        t.line([(x, z), (x + t.rng.uniform(-0.05, 0.05), z - t.rng.uniform(0.08, 0.2))], 0.025, t.rng.choice([96, 122, 140, 158]), t.rng.choice([0, 0, 120]))
    return t


def crust():
    """Black crust, cracked, with fire in the cracks."""
    t = Tile(19)
    who, border = cells(t.rng, 25)
    tones = t.rng.choice([110, 124, 134, 150], who.max() + 1)[who]
    wide = 0.02 + 0.05 * soft(t.rng, 3)
    t.tone = Image.fromarray(np.where(border < wide, 128, np.where(border < wide + 0.06, 80, tones)).astype(np.uint8))
    t.mask = Image.fromarray(np.where(border < wide, 255, 0).astype(np.uint8))
    t.pens = ImageDraw.Draw(t.tone), ImageDraw.Draw(t.mask)
    return t


def cloud():
    t = Tile(20)
    t.mottle(5, 3, 9)
    for _ in range(30):
        x, z, r = *t.rng.uniform(0, TILE, 2), t.rng.uniform(0.2, 0.6)
        t.shape(t.blob(x + 0.08, z + 0.1, r, 0.7, 14, 0.1), 118, 110)
        t.shape(t.blob(x, z, r, 0.7, 14, 0.1), 142, 0)
    return t


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    asphalt(wet=True).save("wet")
    for draw in (asphalt, cobbles, brick, slabs, marble, planks, plates, gravel, dirt, mud, sand, snow, ice, salt, grass, crust, cloud):
        draw().save(draw.__name__)
