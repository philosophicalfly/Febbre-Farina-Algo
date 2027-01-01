"""Everything beside the road: land, cliffs, water and props. Each lap has three sectors and each
sector its own look (`look`). Called by build_tracks.py.

The land is one height grid that lies just under the road's verge near the road, so there are no
holes; cliffs are continuous strips swept along the road; water fills a dip in the grid."""
import math

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

import exact
import fast


STEP = 5.0        # land grid (m)
SQUARE = 32       # land cells shaped at a time, each way
BLOCK, NEAR_LAND = 4, 70.0  # lean land: cells merged BLOCK x BLOCK beyond NEAR_LAND metres
APRON = 30.0      # coarse grid of the far land, out to the horizon
APRON_REACH = 540.0
FLAT = 18.0       # land is level with the road this far beyond its edge
LEVEL_OUT = 78.0  # and from here on knows nothing of its height
TUCK = (6.0, 10.0)  # beyond the edge the land comes up from under the verge, and is level with it
BLEND = 150.0     # metres over which one sector's land turns into the next

# hills: relief in metres; ground: three colours; cliff: (lowest, highest) wall height on both sides;
# lake: (side, width in metres); water: its colours, deep and shallow; props: {name: count per sector}
LAKE = ("226a94", "4796a4")  # the colours of water by day: deep, and over the shallows
SEA = ("1a94b8", "6cd4cc")
GROUND = {
    "sand": ("e2cf9c", "d8c28c", "ccb67e"), "white": ("f2eee2", "e8e2d2", "f6f2e8"),
    "redsand": ("c8643a", "b85830", "d07448"), "redrock": ("a85434", "984a2c", "b86440"),
    "grass": ("5c8a34", "6c9a3c", "507a2c"), "lush": ("3f7a2c", "4c8a34", "356a24"),
    "jungle": ("2c5a24", "386a2c", "24501e"), "moss": ("6a8438", "7a9440", "566c30"),
    "dry": ("b09a60", "a08a54", "bca870"), "steppe": ("b8a060", "a89458", "8c8048"),
    "earth": ("8a6a44", "7a5c3a", "967650"), "redearth": ("9a5030", "8a4428", "a85c38"),
    "rock": ("8a847a", "7a746a", "969086"), "dark": ("4a4644", "3c3a38", "565250"),
    "black": ("2a2826", "222020", "343230"), "snow": ("e8eef4", "dce4ee", "f4f8fc"),
    "ice": ("cfe4ee", "bcd8e6", "e0eef6"), "salt": ("eeece6", "e4e2da", "f6f4f0"),
    "city": ("77726a", "827d74", "6c675f"), "paved": ("a89c88", "9c907c", "b4a894"),
    "pine": ("3a5a2c", "46662e", "304c24"), "autumn": ("8a7430", "9a6c28", "6c6a2c"),
    "tan": ("c4a878", "b69a6c", "d0b688"), "clay": ("d8ccb8", "cec0aa", "e2d8c6"),
    "ochre": ("b8843c", "a87434", "c49448"), "lava": ("332c2a", "3e3230", "28201e"),
}


def shade(colour, k):
    """A colour (hex) made lighter or darker."""
    return "".join("%02x" % min(max(int(int(colour[i:i + 2], 16) * k), 0), 255) for i in (0, 2, 4))


def look(ground, land="|", hills=8.0, strata=None, water=None, cliff=(8.0, 26.0), high="6f6a62", snow=None, **special):
    """What the land of one sector looks like. land: what it does left and right of the road, "left|right": sea,
    lake, drop, cliff or anything else for open land. special: ice, lava or fields."""
    sides = dict(zip((-1, 1), land.split("|")))
    out = dict(ground=list(GROUND[ground]), hills=hills, high=high, snow=snow, **special)
    out["lakes"] = [(side, 260.0 if kind == "sea" else 110.0) for side, kind in sides.items() if kind in ("sea", "lake")]
    if out["lakes"]:
        out["water"] = water or (SEA if "sea" in sides.values() else LAKE)
    out["drop"] = [side for side, kind in sides.items() if kind == "drop"]
    cliffs = [side for side, kind in sides.items() if kind == "cliff"]
    if cliffs:
        out.update(cliff=cliff, cliff_sides=cliffs, strata=strata or [high, shade(high, 1.15)])
    return out


def sector_weights(d, length):
    """How much of each sector's look applies d metres into the lap."""
    d = np.asarray(d, float)
    third = length / 3
    out = []
    for i in range(3):
        off = (d - (i + 0.5) * third + length / 2) % length - length / 2
        t = np.clip((third / 2 - np.abs(off)) / BLEND + 0.5, 0.0, 1.0)
        out.append(t * t * (3 - 2 * t))
    out = np.stack(out)
    return out / out.sum(0)


def noise(x, z, f, ph):
    """A smooth wave over the land, -1..1, about 1 / f metres long."""
    return exact.sin(x * f + ph + 1.7 * exact.sin(z * f * 0.73)) * exact.cos(z * f * 1.13 - ph + 1.3 * exact.sin(x * f * 0.61))


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ground_colour(look, lin, x, z, i, open_land=True):
    """The bare land of sector i: its three colours in wide soft patches, or a farmer's fields."""
    a, b, c = (lin(col) for col in look["ground"])
    if look.get("fields"):
        u, v = x + 9 * noise(x, z, 0.013, 0.4), z + 7 * noise(x, z, 0.017, 2.0)
        row = np.floor(v / 52)
        patch = (np.abs(exact.sin(np.floor(u / 74 + 0.4 * (row % 3)) * 12.99 + row * 78.23)) * 997).astype(int) % 3
        field = np.stack([a, b, c])[patch] * (1 + 0.05 * exact.sin(v * 0.9))[..., None]
        return np.where(np.asarray(open_land)[..., None], field, c)
    t = smooth((noise(x, z, 0.021, i * 2.1) + 0.5) / 1.0)[..., None]
    u = smooth((noise(x, z, 0.055, i * 3.7 + 1.0) - 0.1) / 0.8)[..., None]
    return (a * (1 - t) + b * t) * (1 - u) + c * u


def grain(x, z):
    """How much lighter or darker the land is from place to place."""
    return 1 + 0.05 * noise(x, z, 0.19, 0.3)


class Gorge:
    """A valley the road crosses on a bridge, with a river at its foot."""

    def __init__(self, ctx, ids, deep, sector, bend, sea):
        self.sector, self.bend = sector, bend
        pos, fwd = ctx["pos"], ctx["fwd"]
        self.mid, self.ahead = pos[ids[len(ids) // 2]], fwd[ids[len(ids) // 2]]
        self.half = exact.hypot(*(pos[ids[-1]] - pos[ids[0]])[[0, 2]]) / 2
        self.level = float(pos[ids, 1].min()) - deep + 1.6 if sea is None else sea
        # the other stretches of road, which it must run out before
        gap = exact.hypot(pos[:, 0] - self.mid[0], pos[:, 2] - self.mid[2])
        self.others = pos[(gap > self.half + 60.0)][::4][:, [0, 2]]

    def water(self, look):
        return look.get("water", LAKE)

    def carve(self, x, z, H, wet, banks, number):
        dx, dz = x - self.mid[0], z - self.mid[2]
        u = dx * self.ahead[0] + dz * self.ahead[2]
        w = dz * self.ahead[0] - dx * self.ahead[2]
        near = (np.abs(u) < self.half * 1.6) & (np.abs(w) < 420.0)
        ids = np.argwhere(near)
        if not len(ids):
            return
        a, b = ids.min(0), ids.max(0) + 1
        box = (slice(a[0], b[0]), slice(a[1], b[1]))
        u, w, px, pz = u[box], w[box], x[box], z[box]
        off = np.abs(u + 16.0 * exact.sin(w / 55.0 + self.bend) * smooth(np.abs(w) / 60.0))  # the river winds away from the bridge
        free = np.full(u.shape, 1e9)
        for q in self.others:
            free = np.minimum(free, exact.hypot(px - q[0], pz - q[1]))
        fade = smooth((410.0 - np.abs(w)) / 150.0) * smooth((free - 45.0) / 60.0)
        side = smooth((self.half * 0.97 - off) / (self.half * 0.6)) * fade
        ragged = 1.0 + 0.1 * noise(px, pz, 0.05, self.bend)
        floor = self.level - 3.4
        H[box] = H[box] + (np.minimum(floor, H[box]) - H[box]) * np.clip(side * ragged, 0, 1)
        river = (H[box] < self.level) & (side > 0.2)
        wet[box] = np.where(river, number, wet[box])
        banks[box] = np.where((side > 0.2) & (H[box] < self.level + 3.0), number, banks[box])


def valleys(ctx, rng, seas):
    """The gorges under the road's bridges (not under one that crosses the road itself); in a sector by the
    sea an inlet of it. seas: {sector: the level of its water}."""
    frac = (np.arange(len(ctx["pos"])) * ctx["length"] / len(ctx["pos"]) - ctx["start"]) % ctx["length"]
    out = []
    for ids, *_ in ctx["spans"]:
        mid = ctx["pos"][ids[len(ids) // 2]]
        below = exact.hypot(ctx["pos"][:, 0] - mid[0], ctx["pos"][:, 2] - mid[2]) < 30.0
        if (np.abs(ctx["pos"][below, 1] - mid[1]) > 5.0).any():
            continue
        sector = min(int(frac[ids[0]] // (ctx["race"] / 3)), 2)
        out.append(Gorge(ctx, ids, rng.uniform(16.0, 34.0), sector, rng.uniform(0, 6.28), seas.get(sector)))
    return out


def beside_road(xs, zs, pos, hw, verge):
    """A square of land against the road samples that matter there. For each of its points: the nearest sample, the metres to
    the edge of the road there, the height of one smooth surface between roads at different heights and below every one of
    them, and the lowest road beside it. The last two only up to LEVEL_OUT: further out they do not count."""
    size = len(zs) * len(xs)
    under, low = np.zeros(size), np.full(size, np.inf)
    if fast.LIB:
        near, e = np.empty(size, np.int64), np.empty(size)
        xs, zs, road = fast.numbers(xs, zs, np.concatenate([pos[:, 0], pos[:, 2], pos[:, 1], hw]))
        room = np.empty(2 * len(pos))
        fast.LIB.febbre_beside_road(xs.ctypes, len(xs), zs.ctypes, len(zs), road.ctypes, len(pos), LEVEL_OUT, verge,
                                    room.ctypes, near.ctypes, e.ctypes, under.ctypes, low.ctypes)
        return near, e, under, low
    d = (((zs[:, None] - pos[:, 2]) ** 2)[:, None] + (xs[:, None] - pos[:, 0]) ** 2).reshape(size, -1)
    near = d.argmin(1)
    e = np.sqrt(d[np.arange(size), near]) - hw[near]
    beside = np.flatnonzero(e < LEVEL_OUT)
    if len(beside):
        off = np.sqrt(d[beside]) - hw
        pull = np.maximum(off, 0.0) + 3.0
        pull *= pull
        pull = 1.0 / (pull * pull)
        under[beside] = exact.dot(pull, pos[:, 1]) / pull.sum(1) - 0.45
        low[beside] = np.where(off < verge + 4.0, pos[:, 1] - 0.5, np.inf).min(1)
    return near, e, under, low


def build(ctx):
    kit = ctx["kit"]
    lin, box = kit["lin"], kit["box"]
    soup, rng, th = ctx["soup"], ctx["rng"], ctx["th"]
    pos, fwd, right, hw = ctx["pos"], ctx["fwd"], ctx["right"], ctx["hw"]
    length, start = ctx["length"], ctx["start"]
    n, bank = len(pos), ctx["bank"]
    looks, night, bridge, tunnel, tell, closed, race = [ctx[k] for k in ("looks", "night", "bridge", "tunnel", "tell", "closed", "race")]
    third = race / 3
    frac = np.arange(n) * (length / n) - start  # metres after the start line
    frac = frac % length if closed else np.clip(frac, 0.0, race - 0.01)

    def weights(d):
        return sector_weights(d if closed else np.clip(d, BLEND / 2, race - BLEND / 2), race)

    def span_window(d, i, margin):
        """1 well inside sector i, falling to 0 `margin` metres from its ends."""
        u = d - i * third
        return smooth(np.minimum(u, third - u) / margin)

    W = weights(frac)
    hills = sum(W[i] * looks[i]["hills"] for i in range(3))
    lakes = []
    for i, look in enumerate(looks):
        for side, width in look["lakes"]:
            inside = (frac > i * third) & (frac < (i + 1) * third)
            lakes.append((i, side, width, float(pos[inside, 1].min()) - 0.9, look))

    if lakes and max(l[3] for l in lakes) - min(l[3] for l in lakes) < 30.0:  # one sea all round
        level = min(l[3] for l in lakes)
        lakes = [(i, side, width, level, look) for i, side, width, _, look in lakes]
    gorges = valleys(ctx, rng, {i: level for i, _, _, level, _ in lakes})

    # ---------------------------------------------------------------- land
    lo = pos[:, [0, 2]].min(0) - 300
    hi = pos[:, [0, 2]].max(0) + 300
    xs, zs = np.arange(lo[0], hi[0], STEP), np.arange(lo[1], hi[1], STEP)
    lean = ctx.get("lean", False)  # a long World Tour road: the land away from it is drawn coarser
    if lean:
        xs, zs = [np.arange((len(v) + BLOCK - 2) // BLOCK * BLOCK + 1) * STEP + v[0] for v in (xs, zs)]
    H = np.zeros((len(zs), len(xs)))
    edge = np.zeros_like(H)
    along = np.zeros_like(H)
    wet = np.full(H.shape, -1)
    banks = np.full(H.shape, -1)  # the land that goes down to each lake
    waves = [(rng.uniform(0, 6.28), rng.uniform(0, 6.28), w) for w in (170.0, 90.0, 47.0)]

    def hill(x, z):
        v = 0.0
        for j, (p, q, w) in enumerate(waves):
            v = v + exact.sin(x / w * 2.1 + p + exact.sin(z / w)) * exact.cos(z / w * 1.8 + q) / (j + 1)
        return v

    # the general lie of the land, from the heights of all the road, on every eighth point
    sparse_x, sparse_z = np.arange(0, len(xs) + 8, 8), np.arange(0, len(zs) + 8, 8)
    lie = np.zeros((len(sparse_z), len(sparse_x)))
    coarse = pos[::3]
    for k, zi in enumerate(sparse_z):
        far = exact.hypot((lo[0] + sparse_x * STEP)[:, None] - coarse[None, :, 0], lo[1] + zi * STEP - coarse[None, :, 2])
        w = 1.0 / (np.maximum(far, 30.0) ** 2) ** 2
        lie[k] = exact.dot(w, coarse[:, 1]) / w.sum(1)

    # square by square, each against the road that is near enough to matter there
    stands = ~bridge
    squares = [(zi, xi) for zi in range(0, len(zs), SQUARE) for xi in range(0, len(xs), SQUARE)]
    for count, (z0, x0) in enumerate(squares):
        if count % 40 == 0:
            tell(0.12 + 0.22 * count / len(squares), "Shaping the land")
        zi, xi = np.arange(z0, min(z0 + SQUARE, len(zs))), np.arange(x0, min(x0 + SQUARE, len(xs)))
        cell = np.ix_(zi, xi)
        x, z = [v.ravel() for v in np.meshgrid(xs[xi], zs[zi])]
        away = exact.hypot(pos[:, 0] - x.mean(), pos[:, 2] - z.mean())
        nearest, half = away[stands].min(), SQUARE * STEP * 0.71
        # far from the road only the nearest sample counts, and close to it all those that pull at the land
        reach = SQUARE * STEP * 1.5 + 100.0 if nearest - half < hw.max() + LEVEL_OUT else 2 * half
        here = np.flatnonzero((away < nearest + reach) & stands)
        near, e, under, low = beside_road(xs[xi], zs[zi], pos[here], hw[here], ctx["verge"])
        near = here[near]
        lat = (x - pos[near, 0]) * right[near, 0] + (z - pos[near, 2]) * right[near, 2]
        u, v = np.meshgrid(xi / 8.0, zi / 8.0)
        i0, j0 = u.astype(int), v.astype(int)
        u, v = u - i0, v - j0
        base = ((lie[j0, i0] * (1 - u) + lie[j0, i0 + 1] * u) * (1 - v) + (lie[j0 + 1, i0] * (1 - u) + lie[j0 + 1, i0 + 1] * u) * v).ravel()
        t = smooth((e - FLAT) / (LEVEL_OUT - FLAT))
        # it meets the verge at the verge's own height, on the high and on the low side of a banked bend
        tilt = -np.clip(lat, -hw[near], hw[near]) * bank[near]
        meet = -0.5 + 0.62 * smooth((e - TUCK[0]) / (TUCK[1] - TUCK[0]))
        rise = np.abs(hill(x, z)) * hills[near] * smooth((e - FLAT - 8) / 70.0)
        h = (under + 0.45 + tilt) * (1 - t) + base * t + meet + rise
        h = np.where(e < TUCK[1], np.minimum(h, pos[near, 1] + tilt + meet), h)
        beside = np.flatnonzero(np.isfinite(low))
        if len(beside):  # another stretch of road close by stays clear of the land that belongs to this one
            apart = np.abs(here[None, :] - near[beside, None])
            apart = np.minimum(apart, n - apart) * (length / n) > 70.0
            others = exact.hypot(x[beside, None] - pos[None, here, 0], z[beside, None] - pos[None, here, 2]) < hw[here] + ctx["verge"] + 4.0
            h[beside] = np.minimum(h[beside], np.where(others & apart, pos[here, 1] - 0.5, np.inf).min(1))
        for i, look in enumerate(looks):
            for side in look.get("drop", ()):  # the land falls away on this side
                fall = smooth((e - FLAT) / 45.0) * span_window(frac[near], i, 80.0) * (lat * side > 0)
                h -= 24.0 * fall
        wet_, banks_ = np.full(len(x), -1), np.full(len(x), -1)
        for li, (i, side, width, level, look) in enumerate(lakes):
            # water only where the road runs low, so it lies in view and never far below
            above = pos[near, 1] - level
            foot = FLAT + 7.0 + np.maximum(above - 3.0, 0.0) * 1.15  # a higher road has a slope down to it
            reach = width * span_window(frac[near], i, 130.0) * smooth((38.0 - above) / 6.0)
            water = (lat * side > 0) & (e > foot) & (e < foot + reach) & (reach > 8)
            # the bed slopes in from both shores, so that the waterline is a smooth curve
            bed = level + 1.0 - 3.5 * smooth(np.minimum(e - foot + 4.0, foot + reach + 4.0 - e) / 16.0)
            h = np.where(water, bed, h)
            wet_ = np.where(water, li, wet_)
            shore = (lat * side > 0) & (e > FLAT) & (e < foot + 15.0 + reach) & (reach > 8) & ~water
            banks_ = np.where(shore | water, li, banks_)
            down = smooth((e - FLAT) / (foot - FLAT))
            h = np.where(shore, np.minimum(h, level + 1.0 + np.maximum(above - 1.5, 0.0) * (1 - down) + np.maximum(FLAT + 6.0 - e, 0) * 0.3), h)
        for grid, values in ((H, h), (edge, e), (along, frac[near]), (wet, wet_), (banks, banks_)):
            grid[cell] = values.reshape(len(zi), len(xi))

    mean_y = pos[:, 1].mean()
    gx_, gz_ = np.meshgrid(xs, zs)
    for cut in gorges:
        cut.carve(gx_, gz_, H, wet, banks, len(lakes))
        lakes.append((cut.sector, 0, cut.half, cut.level, dict(looks[cut.sector], water=cut.water(looks[cut.sector]))))
    height = H - mean_y

    def paint_land(x, z, d_along, edge_, hgt, steep):
        """Colour of every land point: the sector looks blended, rock on slopes, snow up high."""
        w = weights(d_along)
        out = np.zeros(x.shape + (3,))
        for i, look in enumerate(looks):
            col = ground_colour(look, lin, x, z, i, edge_ > 20)
            cap = look.get("snow")
            if cap:
                snow = smooth((hgt - look["hills"] * 0.62) / 5.0) * smooth((edge_ - 26) / 10.0)
                col = col * (1 - snow[..., None]) + lin(cap) * snow[..., None]
            out = out + w[i][..., None] * col
        rock = (smooth((steep - 0.13) / 0.14) * smooth((edge_ - 20) / 8.0))[..., None]
        high = sum(w[i][..., None] * lin(look["high"]) for i, look in enumerate(looks))
        out = out * (1 - rock) + high * rock
        return out * (grain(x, z) + rng.uniform(-0.015, 0.015, x.shape))[..., None]

    def mesh_grid(x, z, y, colours, keep):
        """A height grid as smooth triangles, filed by block; `keep` picks the cells."""
        if fast.LIB:
            cells = int(keep.sum())
            x, y, z, colours = fast.numbers(x, y, z, colours)
            keep, = fast.numbers(keep, kind=np.uint8)
            lit, corners, mid = np.empty(colours.shape), np.empty((2 * cells, 3, 6)), np.empty((2 * cells, 3))
            fast.LIB.febbre_grid(x.ctypes, y.ctypes, z.ctypes, colours.ctypes, keep.ctypes, *y.shape, cells, soup.sun.ctypes,
                                 soup.sun_col.ctypes, soup.amb.ctypes, lit.ctypes, corners.ctypes, mid.ctypes)
            order, _ = kit["by_square"](mid)
            soup.keep(corners[order], mid[order], glow=True)
            return
        dz_, dx_ = np.gradient(y, z[1, 0] - z[0, 0], x[0, 1] - x[0, 0])
        nrm = np.stack([-dx_, np.ones_like(y), -dz_], -1)
        nrm /= exact.norm(nrm, axis=-1, keepdims=True)
        v = np.stack([x, y, z], -1)
        corners = lambda a: (a[:-1, :-1][keep], a[:-1, 1:][keep], a[1:, 1:][keep], a[1:, :-1][keep])
        tris, cols, nrms = [], [], []
        for arr, out in ((v, tris), (colours, cols), (nrm, nrms)):
            p0, p1, p2, p3 = corners(arr)
            out.append(np.concatenate([np.stack([p0, p2, p1], 1), np.stack([p0, p3, p2], 1)]))
        tris, cols, nrms = tris[0], cols[0], nrms[0]
        mid = tris.mean(1)
        order, _ = kit["by_square"](mid)  # the file holds the blocks in the order in which they first come
        soup.add_smooth(tris[order], cols[order], nrms[order], mid[order])

    def steepness(y, step):
        dz_, dx_ = np.gradient(y, step, step)
        return 1 - 1 / np.sqrt(1 + dx_ ** 2 + dz_ ** 2)

    land = paint_land(gx_, gz_, along, edge, height, steepness(H, STEP))
    for li, (i, _, _, level, look) in enumerate(lakes):  # a strip of beach, ice or burnt crust
        beach = lin("5a2416" if look.get("lava") else "b4cad6" if look.get("ice") else "8e7e5c")
        t = (smooth((level + 1.5 + 0.5 * noise(gx_, gz_, 0.09, 1.0) - H) / 1.1) * (banks == li))[..., None]
        land = land * (1 - t) + beach * t
    cells = np.ones((len(zs) - 1, len(xs) - 1), bool)
    if lean:
        blocks = sliding_window_view(edge, (BLOCK + 1, BLOCK + 1))[::BLOCK, ::BLOCK]
        far = (blocks.min((2, 3)) > NEAR_LAND) & (sliding_window_view(wet, (BLOCK + 1, BLOCK + 1))[::BLOCK, ::BLOCK].max((2, 3)) < 0)
        cells = ~np.kron(far, np.ones((BLOCK, BLOCK), bool))
        # the coarse land also runs a block under the fine one, a little sunk, so no seam opens
        ring = np.pad(far, 1)
        ring = ring[:-2, 1:-1] | ring[2:, 1:-1] | ring[1:-1, :-2] | ring[1:-1, 2:] | far
        sunk = np.where(edge > NEAR_LAND, H, H - 1.2)
        step = (slice(None, None, BLOCK), slice(None, None, BLOCK))
        mesh_grid(gx_[step], gz_[step], sunk[step], land[step], ring)
    mesh_grid(gx_, gz_, H, land, cells)

    # the far land: coarse, rising into hills, so the world never ends in view
    ax = np.arange(lo[0] - APRON_REACH, hi[0] + APRON_REACH + APRON, APRON)
    az = np.arange(lo[1] - APRON_REACH, hi[1] + APRON_REACH + APRON, APRON)
    fx_, fz_ = np.meshgrid(ax, az)
    ix = np.clip(np.round((fx_ - xs[0]) / STEP).astype(int), 0, len(xs) - 1)
    iz = np.clip(np.round((fz_ - zs[0]) / STEP).astype(int), 0, len(zs) - 1)
    out_by = exact.hypot(np.maximum(np.maximum(xs[0] - fx_, fx_ - xs[-1]), 0), np.maximum(np.maximum(zs[0] - fz_, fz_ - zs[-1]), 0))
    fy = H[iz, ix] + smooth(out_by / 220.0) * np.abs(hill(fx_ * 0.7, fz_ * 0.7)) * (np.mean([l["hills"] for l in looks]) * 1.6 + 6)
    steep = steepness(fy, APRON)
    inside = (fx_ > xs[0] + 1) & (fx_ < xs[-1] - 1) & (fz_ > zs[0] + 1) & (fz_ < zs[-1] - 1)
    fy = np.where(inside, fy - 4.0, fy)
    covered = inside[:-1, :-1] & inside[1:, 1:] & inside[:-1, 1:] & inside[1:, :-1]
    far_land = paint_land(fx_, fz_, along[iz, ix], np.full(fx_.shape, 99.0), fy - mean_y, steep)
    mesh_grid(fx_, fz_, fy, far_land, ~covered)

    # water over every cell that touches a lake: deep in the middle, paler over the shallows
    touched = np.maximum(np.maximum(wet[:-1, :-1], wet[:-1, 1:]), np.maximum(wet[1:, :-1], wet[1:, 1:]))
    for li, (i, _, _, level, owner) in enumerate(lakes):
        wave = 0.5 + 0.5 * noise(gx_, gz_, 0.075, 1.0)
        shallow = np.where(wet == li, 0.0, 1.0)
        for _ in range(2):  # how near the bank, two cells wide
            grown = np.pad(shallow, 1, mode="edge")
            shallow = (grown[:-2, 1:-1] + grown[2:, 1:-1] + grown[1:-1, :-2] + grown[1:-1, 2:] + shallow) / 5
        shallow = shallow[..., None]
        if owner.get("lava"):
            hot = smooth((wave - 0.25) / 0.6)[..., None]
            surface = lin("d83c08") * (1 - hot) + lin("ff9a18") * hot
            surface = surface * (1 - 0.75 * shallow) + lin("5a1408") * 0.75 * shallow
        else:
            deep, pale = ("6f9db6", "9cc2d2") if owner.get("ice") else ("12283e", "1c3e50") if night else owner.get("water", LAKE)
            dim = 0.3 if owner.get("ice") and night else 1.0
            surface = (lin(deep) * (1 - shallow) + lin(pale) * shallow) * dim * (0.93 + 0.14 * wave[..., None])
        water = (touched == li) & (np.minimum(np.minimum(H[:-1, :-1], H[:-1, 1:]), np.minimum(H[1:, :-1], H[1:, 1:])) < level)
        squares = [(water, 1)]
        if lean:  # open water, clear of the banks, goes in BLOCK x BLOCK squares
            tiles = sliding_window_view(water, (BLOCK, BLOCK))[::BLOCK, ::BLOCK].all((2, 3))
            tiles &= sliding_window_view(shallow[..., 0], (BLOCK + 1, BLOCK + 1))[::BLOCK, ::BLOCK].max((2, 3)) < 0.05
            squares = [(water & ~np.kron(tiles, np.ones((BLOCK, BLOCK), bool)), 1), (tiles, BLOCK)]
        for wanted, k in squares:
            zi, xi = np.nonzero(wanted)
            zi, xi = [np.stack([i * k + o * k for o in turn], 1) for i, turn in ((zi, (0, 1, 0, 0, 1, 1)), (xi, (0, 1, 1, 0, 0, 1)))]
            quads = np.stack([xs[xi], np.full(xi.shape, level), zs[zi]], -1)
            soup.add(quads, surface[zi, xi].reshape(-1, 3, 3), np.repeat(quads[:, 0], 2, axis=0), glow=True)

    heights, soaked = H.tolist(), (np.max([wet[:-1, :-1], wet[:-1, 1:], wet[1:, :-1], wet[1:, 1:]], axis=0) >= 0).tolist()

    def ground(x, z):
        fx = min(max((x - xs[0]) / STEP, 0), len(xs) - 1.001)
        fz = min(max((z - zs[0]) / STEP, 0), len(zs) - 1.001)
        ix, iz = int(fx), int(fz)
        near, far = heights[iz], heights[iz + 1]
        return min(near[ix], near[ix + 1], far[ix], far[ix + 1])

    ctx["ground"] = ground

    def land_top(x, z):
        """The land exactly as it is drawn at x, z; `ground` is the lowest point near by."""
        fx = min(max((x - xs[0]) / STEP, 0), len(xs) - 1.001)
        fz = min(max((z - zs[0]) / STEP, 0), len(zs) - 1.001)
        k = 1 if cells[int(fz), int(fx)] else BLOCK  # far from a lean road the land is coarser
        ix, iz = int(fx) // k * k, int(fz) // k * k
        u, v = (fx - ix) / k, (fz - iz) / k
        a, b, c, d = H[iz, ix], H[iz, ix + k], H[iz + k, ix + k], H[iz + k, ix]
        return a + (b - a) * u + (c - b) * v if u >= v else a + (c - d) * u + (d - a) * v

    def water_level(x, z):
        """The height of the water at x, z, where is_wet says there is some."""
        ix = int(min(max((x - xs[0]) / STEP, 0), len(xs) - 2))
        iz = int(min(max((z - zs[0]) / STEP, 0), len(zs) - 2))
        return lakes[wet[iz:iz + 2, ix:ix + 2].max()][3]

    def is_wet(x, z):
        ix = int(min(max((x - xs[0]) / STEP, 0), len(xs) - 2))
        iz = int(min(max((z - zs[0]) / STEP, 0), len(zs) - 2))
        return soaked[iz][ix]

    # ---------------------------------------------------------------- props
    taken = {}  # the floors already built on, filed by 12 m squares
    ctx["placed"] = []  # (colour, square or round, x, z, half width) for the picture on the card
    ctx["notches"] = []  # (x, z, yaw, half width) of what brings its own mountain: the cliffs before it make way

    def claim(p, yaw, half_w, half_d):
        """Takes a floor for a prop, unless it would share ground with another."""
        ca, sa = exact.cos(yaw), exact.sin(yaw)
        mine = (p[0], p[2], ca, sa, half_w, half_d)
        rx, rz = abs(ca) * half_w + abs(sa) * half_d, abs(sa) * half_w + abs(ca) * half_d
        squares = [(a, b) for a in range(int((p[0] - rx) // 12), int((p[0] + rx) // 12) + 1)
                   for b in range(int((p[2] - rz) // 12), int((p[2] + rz) // 12) + 1)]
        if any(floors_meet(mine, other) for sq in squares for other in taken.get(sq, ())):
            return False
        for sq in squares:
            taken.setdefault(sq, []).append(mine)
        return True

    def floors_meet(a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        turn = abs(a[2] * b[2] + a[3] * b[3]), abs(a[2] * b[3] - a[3] * b[2])  # cosine and sine between them
        for (_, _, ca, sa, w, d), (_, _, _, _, w2, d2) in ((a, b), (b, a)):
            if (abs(dx * ca - dz * sa) >= w + w2 * turn[0] + d2 * turn[1]
                    or abs(dx * sa + dz * ca) >= d + w2 * turn[1] + d2 * turn[0]):
                return False
        return True

    tell(0.46, "Dressing the roadside")
    ctx["dress"](ctx, dict(ground=ground, top=land_top, is_wet=is_wet, level=water_level, claim=claim))

    tell(0.7, "Cutting the cliffs")
    # ---------------------------------------------------------------- cliffs
    stride = 2  # one cliff rib every 4 m of road
    ribs = np.arange(0, n, stride)
    for i, look in enumerate(looks):
        if "cliff" not in look:
            continue
        low, high = look["cliff"]
        strata = [lin(c) for c in look["strata"]]
        for side in look.get("cliff_sides", (1, -1)):
            ph = rng.uniform(0, 6.28, 4)
            rows = []
            used = []
            for r in ribs:
                d = frac[r]
                if not i * third <= d <= (i + 1) * third:
                    continue
                open_ = span_window(d, i, 120.0)
                wave = 0.5 + 0.28 * exact.sin(d / 61 + ph[0]) + 0.22 * exact.sin(d / 23 + ph[1])
                h = (low + (high - low) * wave) * open_
                gap = np.abs((frac - d + length / 2) % length - length / 2)
                if not closed:
                    gap = np.abs(frac - d)
                if ((bridge | tunnel) & (gap < 70)).any():
                    h = 0.0
                for off in (18.0, 30.0, 45.0, 60.0):
                    q = pos[r] + right[r] * side * (hw[r] + off)
                    if ((gap > 90) & (exact.hypot(pos[:, 0] - q[0], pos[:, 2] - q[2]) < hw + 20.0)).any():
                        h = 0.0
                wall = pos[r] + right[r] * side * (hw[r] + 28.0)
                for x, z, yaw, half in ctx["notches"]:
                    across, ahead = ((wall[0] - x) * exact.cos(yaw) - (wall[2] - z) * exact.sin(yaw),
                                     (wall[0] - x) * exact.sin(yaw) + (wall[2] - z) * exact.cos(yaw))
                    if -half < ahead < 220.0:
                        h *= smooth((abs(across) - 0.55 * half - 0.3 * max(ahead - half, 0.0)) / (0.5 * half + 6.0))
                bulge = 3.5 * exact.sin(d / 17 + ph[2]) + 2.0 * exact.sin(d / 9.3 + ph[3])
                prof = [(17 + bulge, -1.5), (19 + bulge, h * 0.34), (23 + bulge * 0.6, h * 0.38),
                        (24 + bulge * 0.5, h * 0.72), (29, h * 0.76), (31 - bulge * 0.4, h), (44, h * 0.96), (58, -4.0)]
                fine = []
                for j in range(len(prof) - 1):
                    (o0, u0), (o1, u1) = prof[j], prof[j + 1]
                    jag = exact.sin(d / 5.1 + j * 2.3 + ph[0]) * min(1.6, h * 0.09)
                    fine += [(o0, u0), ((o0 + o1) / 2 + jag, (u0 + u1) / 2 + jag * 0.35)]
                fine.append(prof[-1])
                row = []
                for k, (off, up) in enumerate(fine):
                    p = pos[r] + right[r] * side * (hw[r] + off)
                    y = pos[r, 1] - 0.6 + up
                    if h < 0.8:
                        y = min(y, ground(p[0], p[2]) - 2.0)
                    if k == len(fine) - 1:
                        y = min(y, ground(p[0], p[2]) - 2.0)
                    row.append(np.array([p[0], y, p[2]]))
                rows.append(row)
                used.append((int(r), h))
                if h > 0.8:  # what smokes inside the rock is out of sight
                    ctx["plumes"][:] = [p for p in ctx["plumes"] if not (
                        abs((p[0] - pos[r, 0]) * fwd[r, 0] + (p[2] - pos[r, 2]) * fwd[r, 2]) < 4.0 and p[1] < pos[r, 1] + h
                        and 15.0 < ((p[0] - pos[r, 0]) * right[r, 0] + (p[2] - pos[r, 2]) * right[r, 2]) * side - hw[r] < 58.0)]
            if len(rows) < 2:
                continue
            V = np.array(rows)
            along_ = np.gradient(V, axis=0)
            across = np.gradient(V, axis=1)
            N = np.cross(along_, across)
            N /= np.maximum(exact.norm(N, axis=-1, keepdims=True), 1e-9)
            # every normal looks at the road or the sky
            toward = np.array([-right[r] * side for r, _ in used])[:, None, :] + np.array([0.0, 0.7, 0.0])
            N = np.where((N * toward).sum(-1, keepdims=True) < 0, -N, N)
            snow = look.get("snow")
            faces, colours, tones, normals, places = [], [], [], [], []
            for a in range(len(rows) - 1):
                r, h = used[a]
                if (used[a + 1][0] - r) % n != stride or max(h, used[a + 1][1]) < 0.8:
                    continue
                for j in range(V.shape[1] - 1):
                    band = j // 2
                    if snow and band in (1, 3, 5):
                        c = lin(snow) * 0.92
                    else:
                        c = strata[band % len(strata)] * (1 + 0.06 * exact.sin(frac[r] / 19 + band * 1.7 + ph[1]))
                    foot, top = 0.8 + 0.035 * j, 0.835 + 0.035 * j
                    for up, along in (((0, 1, 1), (0, 0, 1)), ((0, 1, 0), (0, 1, 1))):
                        ids = [a + k for k in along], [j + k for k in up]
                        faces.append(V[ids])
                        normals.append(N[ids])
                        colours.append(c)
                        tones.append([top if k else foot for k in up])
                    places += [pos[r] + right[r] * side * (hw[r] + 30)] * 2
            if faces:
                faces, normals = np.array(faces), np.array(normals)
                colours = np.array(colours)[:, None] * np.array(tones)[..., None]
                soup.add_smooth(faces, colours, normals, np.array(places), outward=normals.sum(1))

    # street lamps along the city road
    if th.get("lamps"):
        for j, sd in enumerate(np.arange(0, length, 36.0)):
            r = int(sd / length * n) % n
            if tunnel[r]:
                continue
            for side in (1, -1):
                p = pos[r] + right[r] * side * (hw[r] + 8.8)
                soup.add(box((p[0], p[1] + 3.5, p[2]), (0.3, 7, 0.3)), lin("606878"), p)
                head = p - right[r] * side * 1.2
                soup.add(box((head[0], p[1] + 7.0, head[2]), (2.0, 0.35, 0.6), exact.atan2(fwd[r, 0], fwd[r, 2])),
                         lin(th["lamps"][j % 2]), p, glow=True)
    # the land as painted, for the picture on the card
    ctx["land"] = dict(xs=xs, zs=zs, height=H, colour=land, wet=wet >= 0,
                       water=np.array([lin("ff7a10" if look.get("lava") else look.get("water", LAKE)[0])
                                       for *_, look in lakes] + [lin(LAKE[0])])[wet])
