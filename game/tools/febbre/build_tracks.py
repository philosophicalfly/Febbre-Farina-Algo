"""Builds a track from its road and its looks: the road, the land and scenery, the race furniture, and the
data the game loads. algo_tracks.py (the generator) and world/build_world.py call it. Lighting is baked into
the colours of the corners."""
import math

import numpy as np

import exact
import fast
import preview
import roads
import scenery
import shade_map
from glow import bright
from surfaces import lanes_of

CELL = 96.0       # scenery / ground block size (m): blocks behind the camera are switched off
BAND = 7.0        # drivable metres beyond the road edge (four car widths): nothing stands there
SECTORS = 3
POLE_OUT = 0.6    # the sector pole stands this far beyond the road edge
POLE_KIND = 7
EASY_BOARD = 5    # white boards with black arrows round an easy bend: to the left, to the right
TURN_SIGN = 8     # the big yellow diamonds before hard bends: left, right, U-turn left, U-turn right
HARD_BOARD = 12   # yellow boards with black arrows round a hard bend: to the left, to the right
U_TURN = math.radians(130)  # a bend that turns this far is a U-turn
SIGN_AHEAD = (90, 80, 70, 100, 110, 60, 120, 50, 40)  # metres before the turn, the best place first
HARD_RADIUS = 60.0  # the one or two hard corners of a lap: brake or drift (arcade_driver.gd)
HARD_UNDER = 80.0   # a bend tighter than this is a hard one
WINDOW = 320.0      # the stretch whose turning a hard corner gathers up
LAST_STRETCH = roads.LAST_STRETCH
TAPER = 45.0      # metres over which the road goes from one sector's width to the next one's


def widths(d, race, halves, closed=True):
    """Half width `d` metres after the start line: each sector has one of the three `halves`, the
    edges running diagonally from one to the other across the sector line."""
    d = np.asarray(d, float)
    third = race / 3
    d = d % race if closed else np.clip(d, 0.0, race - 0.01)
    by = np.array(halves, float)
    hw = by[np.minimum((d // third).astype(int), 2)]
    for k in range(0 if closed else 1, 3):  # the sector line before sector k
        off = d - k * third
        if closed:
            off = (off + race / 2) % race - race / 2
        near = np.abs(off) < TAPER / 2
        hw = np.where(near, by[k - 1] + (by[k] - by[k - 1]) * (off / TAPER + 0.5), hw)
    return hw


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, exact.power((c + 0.055) / 1.055, 2.4))



def resample(xz, extra, step):
    """Closed polyline at (about) `step` metres; `extra` columns ride along."""
    c = np.vstack([xz, xz[:1]])
    e = np.vstack([extra, extra[:1]])
    d = np.concatenate([[0], np.cumsum(exact.norm(np.diff(c, axis=0), axis=1))])
    n = int(d[-1] // step)
    u = np.arange(n) * d[-1] / n
    return (np.stack([exact.interp(u, d, c[:, k]) for k in range(2)], 1),
            np.stack([exact.interp(u, d, e[:, k]) for k in range(e.shape[1])], 1), float(d[-1]))


def radii(xz, step, span=6):
    """Turn radius at every point, over +-span samples."""
    f = np.roll(xz, -span, 0) - xz
    b = xz - np.roll(xz, span, 0)
    turn = np.abs(exact.atan2(b[:, 0] * f[:, 1] - b[:, 1] * f[:, 0], (b * f).sum(1)))
    return span * step / np.maximum(turn, 1e-6)


def near_pairs(xz, reach, apart, closed=True):
    """Pairs i < j of samples nearer to each other than `reach`, and at least `apart` samples from each other along the
    road (round a loop the shorter way). Blocks of samples are compared first, then only the samples of those near."""
    n, size = len(xz), 8
    along = lambda gap: np.minimum(gap, n - gap) if closed else gap
    step = np.sqrt((np.diff(xz, axis=0) ** 2).sum(1).max())
    blocks = np.full((-(-n // size) * size, 2), np.nan)
    blocks[:n] = xz
    blocks = blocks.reshape(-1, size, 2)
    middles = xz[np.minimum(np.arange(size // 2, n + size // 2, size), n - 1)]
    x, z = middles.T
    a, b = np.nonzero((x[:, None] - x) ** 2 + (z[:, None] - z) ** 2 < (reach + size * step) ** 2)
    gap = (b - a) * size
    far = (gap >= 0) & (along(gap) + size > apart)
    a, b = a[far], b[far]
    d = blocks[a][:, :, None] - blocks[b][:, None]
    k, i, j = np.nonzero(d[..., 0] ** 2 + d[..., 1] ** 2 < reach * reach)
    i, j = a[k] * size + i, b[k] * size + j
    gap = j - i
    right = (gap > 0) & (along(gap) >= apart)
    return i[right], j[right]


def tighten(xz):
    """Sharpens the one or two tightest corners of a closed loop (samples evenly spaced) to
    HARD_RADIUS: each keeps its total turning, gathered into a shorter arc in its middle, so the
    rest of the lap runs on in the same directions."""
    n = len(xz)
    d = np.diff(xz, axis=0, append=xz[:1])
    step = float(exact.norm(d, axis=1).mean())
    h = exact.atan2(d[:, 1], d[:, 0])
    dh = (np.diff(h, append=h[:1]) + math.pi) % (2 * math.pi) - math.pi
    # every stretch of WINDOW metres, scored by how much it turns one way
    w = int(WINDOW / step)
    both = np.concatenate([dh, dh[:w]])
    net = np.concatenate([[0.0], np.cumsum(both)])
    gross = np.concatenate([[0.0], np.cumsum(np.abs(both))])
    turns = net[w:w + n] - net[:n]
    score = np.abs(turns) - 2.0 * (gross[w:w + n] - gross[:n] - np.abs(turns))
    far = lambda a, b, m: min((a - b) % n, (b - a) % n) * step >= m
    chosen = []
    score[np.abs(turns) > math.radians(200) + 1e-6] = -np.inf
    while True:
        i = int(score.argmax())
        run = (i + np.arange(w)) % n
        turn = float(dh[run].sum())
        mid = int(run[int(np.searchsorted(np.cumsum(np.abs(dh[run])), np.abs(dh[run]).sum() / 2))])
        least = math.radians(80 if chosen else 50)
        if len(chosen) == 2 or score[i] < least:
            break
        if abs(turn) <= math.radians(200) and all(far(mid, c[0], 500.0) for c in chosen):
            chosen.append((mid, run, turn))
            # no stretch that lies wholly within 500 m of this corner can be the other one
            apart = np.abs((np.arange(n) + w / 2 - mid + n / 2) % n - n / 2)
            score[(apart + w / 2 + 2) * step < 500.0] = -np.inf
        score[i] = -np.inf
    if not chosen:
        return xz
    new = dh.copy()
    for mid, run, turn in chosen:
        new[run] = 0.0
        width = max(int(round(abs(turn) * HARD_RADIUS / step)), 8)
        arc = (mid - width // 2 + np.arange(-2, width + 3)) % n
        shape = np.zeros(width + 5)
        shape[2:width + 2] = 1.0
        shape = exact.smoothed(np.pad(shape, 2), 5)
        new[arc] += turn * shape / shape.sum()
    heading = h[0] + np.concatenate([[0.0], np.cumsum(new[:-1])])
    out = np.concatenate([[[0.0, 0.0]], np.cumsum(np.stack([exact.cos(heading), exact.sin(heading)], 1) * step, axis=0)])
    out = out[:n] - np.outer(np.arange(n) / n, out[n] - out[0])  # close the loop again
    return out - out.mean(0) + xz.mean(0)


def hard_corners(xz, step, closed=True):
    """How many separate bends of the lap are tighter than HARD_UNDER."""
    tight = radii(xz, step) < HARD_UNDER
    if not closed:  # the ends of an open road have no bend to measure
        tight[:8] = tight[-8:] = False
    if not tight.any():
        return 0
    at = np.nonzero(tight)[0] * step
    gaps = np.diff(np.concatenate([at, [at[0] + len(xz) * step]]))
    return max(int((gaps > 100.0).sum()), 1)


class Soup:
    """Triangle soup, filed by CELL block (by the centre of each added piece). Pieces are only collected as they
    come: turning, lighting and filing them is done for all of them together, when `blocks` is asked for."""
    UP = np.array([0.0, 1.0, 0.0])

    def __init__(self, theme):
        # of each piece, for every triangle: x y z r g b at its corners; what decides its block; whether light falls on it
        self.corners, self.places, self.dull = [], [], []
        self.turned, self.outward = [], []  # whether it has a side to face; and that side, only of those that have one
        v = np.array(theme["sun"], float)
        self.sun = v / exact.norm(v)
        self.sun_col = lin(theme["sun_col"])
        self.amb = lin(theme["amb"])

    def add(self, tris, cols, key_pos=None, glow=False, outward=None):
        """`cols`: one colour, one for each triangle, or one for each corner of each triangle. `key_pos`: the place that
        decides the block, one or one for each triangle. `outward`: turn the triangles so that they face this way."""
        tris = np.asarray(tris, float).reshape(-1, 3, 3)
        cols = np.asarray(cols, float)
        corners, places = np.empty((len(tris), 3, 6)), np.empty((len(tris), 3))
        corners[..., :3] = tris
        corners[..., 3:] = cols[:, None] if cols.ndim == 2 else cols
        places[:] = tris.reshape(-1, 3).mean(0) if key_pos is None else key_pos
        self.keep(corners, places, glow, outward)

    def keep(self, corners, places, glow, outward=None):
        """The same with everything written out: x y z r g b at each corner, and a place for each triangle."""
        self.corners.append(corners)
        self.places.append(places)
        self.dull.append(np.full(len(corners), not glow))
        self.turned.append(np.full(len(corners), outward is not None))
        if outward is not None:
            self.outward.append(np.broadcast_to(outward, places.shape))

    def light(self, normals):
        x, y, z = np.moveaxis(normals, -1, 0)
        return self.amb + self.sun_col * daylight(x * self.sun[0] + y * self.sun[1] + z * self.sun[2])[..., None] * 0.95

    def add_smooth(self, tris, cols, normals, key_pos, outward=None):
        """Like add with a colour and a normal at every corner, so surfaces shade without facets."""
        self.add(tris, cols * self.light(normals), key_pos, glow=True, outward=outward)

    def triangles(self):
        """Every triangle collected so far, as x y z."""
        return (self.corners[0] if len(self.corners) == 1 else np.concatenate(self.corners))[..., :3]

    def blocks(self):
        """Every block as rows of x y z r g b, three to a triangle. Only once: it works the light into the triangles."""
        v, places = np.concatenate(self.corners), np.concatenate(self.places)
        self.corners = [v]  # not in memory twice
        if fast.LIB:
            outward = np.concatenate([np.empty((0, 3)), *self.outward])
            fast.LIB.febbre_shade(v.ctypes, len(v), np.concatenate(self.turned).ctypes, outward.ctypes, np.concatenate(self.dull).ctypes,
                                  self.sun.ctypes, self.sun_col.ctypes, self.amb.ctypes)
            return self.filed(v, places)
        if self.outward:
            turned = np.flatnonzero(np.concatenate(self.turned))
            flip = turned[(normals_of(v[turned, :, :3]) * np.concatenate(self.outward)).sum(1) < 0]
            v[flip] = v[flip][:, [0, 2, 1]]
        dull = np.concatenate(self.dull)
        n = normals_of(v[dull, :, :3])
        n /= np.maximum(exact.norm(n, axis=1, keepdims=True), 1e-9)
        v[dull, :, 3:] *= self.light(n)[:, None]
        return self.filed(v, places)

    @staticmethod
    def filed(v, places):
        order, cuts = by_square(places)
        first = order[np.r_[0, cuts]]  # the blocks in the order in which they first came
        parts = np.split(v[order], cuts)
        return [parts[k].reshape(-1, 6) for k in np.argsort(first)]


def as_drawn(v):
    """Triangles as the game reads them, and their lowest and highest corner."""
    if fast.LIB:
        v, = fast.numbers(v)
        out, low, high = np.empty(v.shape, np.float32), np.empty(3), np.empty(3)
        fast.LIB.febbre_pack(v.ctypes, len(v) // 3, out.ctypes, low.ctypes, high.ctypes)
        return out, low, high
    low, high = v[:, :3].min(0), v[:, :3].max(0)
    # Godot front faces wind clockwise: swap two corners of each counter-clockwise triangle
    out = v.reshape(-1, 3, 6)[:, [0, 2, 1]].reshape(-1, 6)
    out[:, 3:6] = np.sqrt(np.clip(out[:, 3:6] / 1.6, 0.0, 1.0))  # undone in coupe.gdshader
    return out.astype(np.float32), low, high


def by_square(places):
    """Sorts places by the CELL square of the land they are in: their order, and where in it each next square begins."""
    x, z = np.floor(places[:, [0, 2]] / CELL).astype(int).T
    key = (x - x.min()) * (np.ptp(z) + 1) + z - z.min()
    order = np.argsort(key, kind="stable")
    return order, np.flatnonzero(np.diff(key[order])) + 1


def normals_of(tris):
    """The normal of every triangle, as long as twice its area."""
    a, b = (tris[:, 1] - tris[:, 0]).T, (tris[:, 2] - tris[:, 0]).T
    return np.stack([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], 1)


def daylight(facing):  # also in native/mesh.c
    """Share of the sun a face takes: full towards it, a little round the corner, so shade keeps its form."""
    return 0.8 * np.maximum(facing, 0.0) + 0.1 * (facing + 1.0)


def oriented(tris, centre):
    """Turns every triangle so its normal points away from `centre` (closed convex pieces)."""
    t = np.asarray(tris, float)
    flip = (normals_of(t) * (t.mean(1) - centre)).sum(1) < 0
    t[flip] = t[flip][:, [0, 2, 1]]
    return t


def cut(v, off):
    """Triangles (n, 3, values) cut by a plane, `off` each corner's height over it: the parts below and above."""
    below, above = v[(off <= 0).all(1)], v[(off > 0).all(1)]
    mixed = (off > 0).any(1) & (off <= 0).any(1)
    v, off = v[mixed], off[mixed]
    # turn each so that the corner alone on its side comes first
    lone = np.where((off > 0).sum(1) == 1, (off > 0).argmax(1), (off <= 0).argmax(1))
    order = (lone[:, None] + np.arange(3)) % 3
    v, off = np.take_along_axis(v, order[..., None], 1), np.take_along_axis(off, order, 1)
    p = v[:, :1] + (v[:, 1:] - v[:, :1]) * (off[:, :1] / (off[:, :1] - off[:, 1:]))[..., None]
    tip = np.stack([v[:, 0], p[:, 0], p[:, 1]], 1)
    rest = np.concatenate([np.stack([p[:, 0], v[:, 1], v[:, 2]], 1), np.stack([p[:, 0], v[:, 2], p[:, 1]], 1)])
    up = off[:, 0] > 0
    twice = np.concatenate([up, up])
    return np.concatenate([below, tip[~up], rest[twice]]), np.concatenate([above, tip[up], rest[~twice]])


def prism(cx, y0, y1, cz, r0, r1, sides, rot=0.0, cap=True):
    a = rot + np.arange(sides) * 2 * math.pi / sides
    lo = np.stack([cx + r0 * exact.cos(a), np.full(sides, y0), cz + r0 * exact.sin(a)], 1)
    hi = np.stack([cx + r1 * exact.cos(a), np.full(sides, y1), cz + r1 * exact.sin(a)], 1)
    t = []
    for i in range(sides):
        j = (i + 1) % sides
        t.append([lo[i], lo[j], hi[j]])
        if r1 > 0:
            t.append([lo[i], hi[j], hi[i]])
            if cap:
                t.append([hi[i], hi[j], [cx, y1, cz]])
    return oriented(t, np.array([cx, (y0 + y1) / 2 - 1e-3, cz]))


def box(c, size, yaw=0.0):
    sx, sy, sz = (s / 2 for s in size)
    ca, sa = exact.cos(yaw), exact.sin(yaw)
    v = []
    for dx, dy, dz in [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (-1, 1, -1), (1, 1, -1),
                       (1, 1, 1), (-1, 1, 1)]:
        x, z = dx * sx, dz * sz
        v.append(np.array([c[0] + ca * x + sa * z, c[1] + dy * sy, c[2] - sa * x + ca * z]))
    quads = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    t = []
    for a, b, cc, d in quads:
        t += [[v[a], v[b], v[cc]], [v[a], v[cc], v[d]]]
    return oriented(t, np.array(c, float))


WHITE, YELLOW = "f4f4f0", "ffcc10"  # the faces of the arrow boards


def is_hard(peak, turned):
    """Whether a bend is a hard one, by its sharpest curvature and the radians it turns: a tight corner or a U-turn."""
    return peak > 1 / HARD_UNDER or turned >= U_TURN


def turn_signs(bends, spot):
    """One big diamond before every hard bend. `bends`: (start, end, 1 left or -1 right, sharpest curvature,
    radians turned); `spot(sd, side, kind)` is the sign there, or None."""
    signs = []
    for start, _, d, peak, turned in bends:
        if is_hard(peak, turned):
            kind = TURN_SIGN + (2 if turned >= U_TURN else 0) + (0 if d > 0 else 1)
            places = (spot(start - ahead, side, kind) for side in (d, -d) for ahead in SIGN_AHEAD)
            signs += [next(filter(None, places))]
    return signs


def turn_sign(d, u_turn):
    """The parts of a big yellow diamond with a black arrow, to the left (d < 0) or the right."""
    size, high = 2.6, 4.4  # half its width, and its middle above the ground

    def flat(points, depth, col):
        """A flat shape facing the driver, its points going round it in units of `size`."""
        pts = [np.array([x * size, high + y * size, depth]) for x, y in points]
        fan = [[pts[0], pts[k], pts[k + 1]] for k in range(1, len(pts) - 1)]
        return oriented(fan, np.array([0, high, depth - 1.0])), col, True

    def diamond(reach):
        turn = np.radians(np.arange(0, 360, 90)[:, None] + np.array([-45, -22, 0, 22, 45])).ravel()
        middle = np.repeat(np.arange(4) * math.pi / 2, 5)
        return [((reach - 0.2) * exact.cos(m) + 0.14 * exact.cos(a), (reach - 0.2) * exact.sin(m) + 0.14 * exact.sin(a))
                for m, a in zip(middle, turn)]

    def bar(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    if u_turn:
        arc = [(exact.cos(a), exact.sin(a)) for a in np.linspace(0, math.pi, 9)]
        arrow = [bar(-0.30, -0.42, -0.13, 0.13), bar(0.075, -0.05, 0.245, 0.13), [(-0.04, -0.05), (0.36, -0.05), (0.16, -0.36)]]
        arrow += [[(0.2725 * x - 0.0275, 0.2725 * y + 0.13) for x, y in (a, b)] + [(0.1025 * x - 0.0275, 0.1025 * y + 0.13) for x, y in (b, a)]
                  for a, b in zip(arc, arc[1:])]
    else:
        arrow = [bar(-0.30, -0.42, -0.10, 0.23), bar(-0.10, 0.03, 0.14, 0.23), [(0.14, -0.10), (0.14, 0.36), (0.44, 0.13)]]
    back = [(-x, y) for x, y in diamond(1.0)]
    parts = [(box((0, high / 2, -0.1), (0.22, high, 0.14)), "505560"),
             (oriented(flat(back, 0.0, "")[0], np.array([0, high, 1.0])), "70747c")]
    parts += [flat(diamond(1.0), 0.02, "ffc20e"), flat(diamond(0.93), 0.06, "101012"), flat(diamond(0.87), 0.10, "ffc20e")]
    return parts + [flat([(d * x, y) for x, y in shape], 0.14, "101012") for shape in arrow]


def build(tid, spec):
    """Builds a track. `spec` (algo_tracks.py, world/build_world.py) brings its light, its road, the three
    sector looks and who dresses them, the bridges and tunnels, and what to do with the result."""
    th, a, road, looks = spec["th"], spec["way"].a, spec["way"].info, spec["looks"]
    rng = exact.Rng(spec["seed"])
    tell = spec["tell"]
    n = len(a)
    bridge = spec["way"].bridge
    tunnel = spec["way"].tunnel
    pos = a[:, :3].astype(float)
    fwd = np.stack([a[:, 3], np.zeros(n), a[:, 4]], 1).astype(float)
    fwd /= exact.norm(fwd, axis=1, keepdims=True)
    right = np.stack([-fwd[:, 2], np.zeros(n), fwd[:, 0]], 1)
    hw = a[:, 5].astype(float)
    bank = a[:, 9].astype(float)
    s = a[:, 8].astype(float)
    closed = road.get("closed", True)
    race = road["length"]                   # start line to finish (a lap, or the whole road)
    length = road.get("total", race)        # metres of road laid (an open one runs on at both ends)
    start = road["start_s"]

    def frac_of(sd):
        """Metres after the start line."""
        return (sd - start) % race if closed else np.clip(sd - start, 0.0, race - 0.01)

    def arc_to(sd):
        return np.abs((s - sd + length / 2) % length - length / 2) if closed else np.abs(s - sd)

    soup = Soup(th)

    def road_point(i, lat, lift=0.0):
        return pos[i] + right[i] * lat + np.array([0, -np.clip(lat, -hw[i], hw[i]) * bank[i] + lift, 0])

    def dist_road(x, z):
        d = exact.hypot(pos[:, 0] - x, pos[:, 2] - z) - hw
        return d.min()

    # --- road and verge ribbon; verges never rise over another stretch of road
    def across_road(lat):
        """The points `lat` metres across every road sample (samples, points)."""
        grid = pos[:, None] + right[:, None] * lat[..., None]
        grid[..., 1] -= np.clip(lat, -hw[:, None], hw[:, None]) * bank[:, None]
        reach = np.abs(lat).max() + hw.max() + 3.0
        meets = near_pairs(pos[:, [0, 2]], reach, 70.0 * n / length - 1, closed)
        for i in np.unique(np.concatenate(meets)):
            gap = arc_to(s[i])
            for p in (grid[i, k] for k in np.flatnonzero(np.abs(lat[i]) > hw[i])):
                near = (gap > 70) & (exact.hypot(pos[:, 0] - p[0], pos[:, 2] - p[2]) < hw + 3)
                near &= np.abs(pos[:, 1] - p[1]) < 4.0  # a road passing over or under is no reason to bend the verge
                if near.any():
                    p[1] = min(p[1], pos[near, 1].min() - 0.05)
        return grid

    paving = spec["paving"]
    tell(0.06, "Laying the road")
    road_col, verge_col, ribbon = roads.lay(dict(
        soup=soup, th=th, pos=pos, fwd=fwd, right=right, hw=hw, s=s, length=length, race=race, closed=closed, looks=looks,
        metres=frac_of(s), bridge=bridge, tunnel=tunnel, paving=paving, across_road=across_road, lin=lin, deep=8.0))

    # --- land and scenery, three looks a lap (scenery.py)
    lo, hi = pos[:, [0, 2]].min(0) - 300, pos[:, [0, 2]].max(0) + 300
    ctx = dict(kit=dict(lin=lin, box=box, prism=prism, by_square=by_square), soup=soup, rng=rng,
               th=th, pos=pos, fwd=fwd, right=right, hw=hw, length=length, start=road["start_s"],
               race=race, closed=closed)
    ctx.update(looks=looks, bridge=bridge, tunnel=tunnel, spans=spec["way"].spans, night=spec["night"], tell=tell, verge=BAND, bank=bank)
    ctx.update(lean=spec.get("lean", False), dress=spec["dress"], falls=[], plumes=[])
    scenery.build(ctx)
    tell(0.72, "Raising bridges and tunnels")
    spec["structures"](ctx)
    # --- race furniture, all outside the drivable band
    def at(sd):
        return int(np.argmin(np.abs((s - sd) % length) if closed else np.abs(s - sd)))

    def post_pair(i, height, col):
        for side in (1, -1):
            p = road_point(i, side * (hw[i] + 9.8))
            soup.add(box((p[0], p[1] + height / 2, p[2]), (0.45, height, 0.45)), col, pos[i])

    def gantry(sd):
        i0 = at(sd % length)
        post_pair(i0, 7.5, lin("4a5060"))
        span = 2 * (hw[i0] + 9.8)
        for k in range(int(span)):
            lat = -span / 2 + k + 0.5
            for row in range(2):
                c = lin("101010") if (k + row) % 2 else lin("f4f4f4")
                p = road_point(i0, lat)
                soup.add(box((p[0], p[1] + 6.4 + row * 0.8, p[2]), (1.0, 0.8, 0.3), exact.atan2(fwd[i0, 0], fwd[i0, 2])),
                         c, pos[i0], glow=True)

    gantry(start)
    if not closed:
        gantry(start + race)
    # --- three sectors a lap (the last one ends on the start line): a breakable pole on the right
    # edge and a yellow line across the lane beside it
    checkpoints = []
    poles = []
    for k in range(SECTORS):
        prog = race * (k + 1) / SECTORS
        i = at((start + prog) % length)
        checkpoints.append(dict(index=k, s=float(prog), pos=pos[i].tolist(),
                                yaw=float(exact.atan2(-fwd[i, 0], -fwd[i, 2])), half_width=float(hw[i])))
        lane = 2 * hw[i] / lanes_of(hw[i])
        foot = road_point(i, hw[i] + POLE_OUT)
        for lat0 in np.arange(hw[i] - lane, hw[i] + POLE_OUT - 0.01, 0.5):
            lat1 = min(lat0 + 0.5, hw[i] + POLE_OUT)
            q = [road_point(i, lat0, 0.05) - fwd[i] * 0.45, road_point(i, lat1, 0.05) - fwd[i] * 0.45,
                 road_point(i, lat1, 0.05) + fwd[i] * 0.45, road_point(i, lat0, 0.05) + fwd[i] * 0.45]
            soup.add([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], lin("ffc400"), pos[i], glow=True, outward=soup.UP)
        # the stump stays in the ground when the pole above it breaks off
        soup.add(box((foot[0], foot[1] + 0.2, foot[2]), (0.42, 0.4, 0.42)), lin("26262a"), pos[i])
        poles.append(dict(s=float((start + prog) % length), lat=float(hw[i] + POLE_OUT), kind=POLE_KIND))
    # --- roadside junk: on the verge, never on the tarmac
    obstacles = list(poles)
    taken = []

    def room(i):
        """Metres a narrow road's furniture stands further off, so that a pack can still pass."""
        return min(max(7.5 - hw[i], 0.0), 2.2)

    def place(sd, side, gap, kind):
        sd = sd % race if closed else sd
        if (sd < 40.0) or (sd > race - 25.0):
            return
        i = at((start + sd) % length)
        if bridge[i] or tunnel[i]:
            return
        lat = side * (hw[i] + gap + room(i))
        p = road_point(i, lat)
        if dist_road(p[0], p[2]) < 1.4:
            return
        obstacles.append(dict(s=float((start + sd) % length), lat=float(lat), kind=kind))
        taken.append(sd)

    def heading(sd):
        i = at((start + sd) % length)
        return exact.atan2(fwd[i, 0], fwd[i, 2])

    step = 4.0
    bends = [((heading(k * step + 12) - heading(k * step - 12) + math.pi) % (2 * math.pi) - math.pi) / 24.0
             for k in range(int(race / step))]
    segs = []
    for k, bv in enumerate(bends):
        if abs(bv) < 1 / 170:
            continue
        d = 1 if bv > 0 else -1
        if segs and segs[-1][2] == d and k * step - segs[-1][1] <= 16:
            segs[-1][1] = k * step
            segs[-1][3] = max(segs[-1][3], abs(bv))
            segs[-1][4] += abs(bv) * step
        else:
            segs.append([k * step, k * step, d, abs(bv), abs(bv) * step])
    for a0, a1, d, peak_bend, turned in segs:
        if a1 - a0 < 8:
            continue
        side = d  # a left bend (d > 0) has its outside on the right (+lat)
        kind = (HARD_BOARD if is_hard(peak_bend, turned) else EASY_BOARD) + (0 if d > 0 else 1)
        marks = [a0 - 45.0] + list(np.arange(a0 - 4.0, a1 + 1.0, 26.0))
        for sd in marks:
            place(sd, side, 2.5, kind)
        if peak_bend > 1 / 150:
            for sd in np.arange(a0 + 6.0, a1 + 22.0, 6.0):
                if all(abs(sd - m) > 3.0 for m in marks):
                    place(sd, side, 2.2, 4)

    def spot(sd, side, kind):
        if not closed and sd < 0.0:
            return None
        i, along = at((start + sd) % length), float((start + sd) % length)
        lat = float(side * (hw[i] + 4.6 + room(i)))
        p = road_point(i, lat)
        if dist_road(p[0], p[2]) < 3.9 or any(abs(o["s"] - along) < 4.0 and abs(o["lat"] - lat) < 3.5 for o in obstacles):
            return None
        return dict(s=along, lat=lat, kind=kind)

    big = turn_signs(segs, spot)
    obstacles += big
    taken += [frac_of(o["s"]) for o in big]
    sd = 60.0
    while sd < race - 30.0:
        side = 1 if rng.random() < 0.5 else -1
        kind = int(rng.integers(0, 4))
        lat0 = rng.uniform(1.7, 4.6)
        count = int(rng.integers(2, 5))
        clear = not (bridge | tunnel)[at((start + sd) % length)] and not (bridge | tunnel)[at((start + sd + 14.0) % length)]
        if clear and all(abs(sd - m) > 30.0 for m in taken):
            for k in range(count):
                i = at((start + sd + k * 3.4) % length)
                obstacles.append(dict(s=float((start + sd + k * 3.4) % length),
                                      lat=float(side * (hw[i] + lat0 + room(i) + rng.uniform(-0.3, 0.3))), kind=kind))
        sd += rng.uniform(38.0, 75.0)

    def junk(parts):
        one = Soup(th)
        for part in parts:
            one.add(part[0], lin(part[1]), np.zeros(3), glow=len(part) > 2)
        v = np.vstack(one.blocks())
        return as_drawn(v)[0]

    cone = [(box((0, 0.06, 0), (0.9, 0.12, 0.9)), "202024"), (prism(0, 0.1, 0.55, 0, 0.36, 0.22, 7), "ff6a00"),
            (prism(0, 0.55, 0.78, 0, 0.22, 0.16, 7), "f4f4f4"), (prism(0, 0.78, 1.15, 0, 0.16, 0.04, 7), "ff6a00")]
    barrel = [(prism(0, 0.0, 0.5, 0, 0.5, 0.56, 9), "c0201c"), (prism(0, 0.5, 0.75, 0, 0.56, 0.56, 9), "e8e8e8"),
              (prism(0, 0.75, 1.25, 0, 0.56, 0.48, 9), "c0201c")]
    tyres = []
    for k in range(4):
        tyres.append((prism(0, k * 0.3, k * 0.3 + 0.26, 0, 0.62, 0.62, 9), "f0c020" if k == 3 else "151518"))
    crate = [(box((0, 0.55, 0), (1.1, 1.1, 1.1), 0.3), "9a6a32"), (box((0, 0.55, 0), (1.16, 0.18, 1.16), 0.3), "5a3a1a"),
             (box((0.1, 1.45, 0), (0.7, 0.7, 0.7), 0.9), "b07c3c")]
    pole = [(box((0, 0.95, 0), (0.28, 1.9, 0.28)), "e8e8ec"), (box((0, 1.65, 0), (0.32, 0.4, 0.32)), "d01818", True),
            (box((0, 0.2, 0), (0.34, 0.4, 0.34)), "26262a")]

    def sign(d, face):
        parts = [(box((x, 0.65, 0), (0.14, 1.3, 0.14)), "505560") for x in (-0.8, 0.8)]
        parts.append((box((0, 1.8, 0), (2.3, 1.25, 0.1)), face, True))
        for c in (-0.5, 0.5):
            for k in range(-2, 3):
                parts.append((box((c + d * (0.3 - abs(k) * 0.17), 1.8 + k * 0.21, 0.08), (0.34, 0.21, 0.05)),
                              "101012"))
        return parts

    marker = [(box((0, 1.55, 0), (0.26, 2.3, 0.26)), "f4f4f6"), (box((0, 1.0, 0), (0.3, 0.35, 0.3)), "d01818"),
              (box((0, 1.9, 0), (0.3, 0.35, 0.3)), "d01818"), (box((0, 2.85, 0), (0.55, 0.55, 0.55)), "ffc400", True)]
    junk_meshes = [junk(m) for m in (cone, barrel, tyres, crate, pole, sign(-1, WHITE), sign(1, WHITE), marker,
                                      turn_sign(-1, False), turn_sign(1, False), turn_sign(-1, True), turn_sign(1, True),
                                      sign(-1, YELLOW), sign(1, YELLOW))]

    # --- write
    blob = bytearray()

    def keep(data):
        off = len(blob)
        blob.extend(data)
        return dict(offset=off, bytes=len(data))

    def put(arr):
        return keep(np.asarray(arr, np.float32).tobytes())

    def mesh(v):
        return dict(n=len(v), **keep(preview.packed(v)))

    # how much sky and sun reach the ground, before the land is cut into blocks
    tell(0.76, "Laying the shadows")
    corners = np.concatenate(soup.corners)
    lights = shade_map.lamps(corners[..., :3], corners[..., 3:], pos, hw, bright) if spec["night"] else np.zeros((0, 6))
    shade = shade_map.bake(corners[..., :3], np.concatenate([road_col, verge_col]), ctx["land"], soup.sun, lights)
    # an open road stops short at a plane, and its last stretch is kept apart: the game repeats it
    pieces = [(v, False) for v in soup.blocks()]
    if not closed:
        whole, pieces = pieces, []
        for v, _ in whole:
            v = v.reshape(-1, 3, 6)
            past = lambda t, by: exact.dot(t[..., :3] - pos[-1], fwd[-1]) + by
            v = cut(v, past(v, 0.0))[0]
            before, last = cut(v, past(v, LAST_STRETCH))
            pieces += [(part.reshape(-1, 6), kept) for part, kept in ((before, False), (last, True)) if len(part)]
    chunks = []
    while pieces:  # let go one by one: together they are the largest thing in memory
        v, last = pieces.pop(0)
        v, mn, mx = as_drawn(v)
        chunks.append(dict(c=((mn + mx) / 2).tolist(), r=float(exact.norm(mx - (mn + mx) / 2)), last=last, **mesh(v)))

    def sheet(v):
        """Running water: the corners of its triangles, then the four numbers of each (kit.Mesh.falls)."""
        v = np.asarray(v, np.float32)[:, [0, 2, 1]].reshape(-1, 7)
        mn, mx = v[:, :3].min(0), v[:, :3].max(0)
        return dict(n=len(v), c=((mn + mx) / 2).tolist(), r=float(exact.norm(mx - mn) / 2), **keep(v[:, :3].tobytes() + v[:, 3:].tobytes()))

    def pose(sd, lift=0.3):
        i = at(sd % length)
        return dict(pos=(pos[i] + [0, lift, 0]).tolist(), yaw=float(exact.atan2(-fwd[i, 0], -fwd[i, 2])),
                    half_width=float(hw[i]))

    swap = lambda t: np.asarray(t, np.float32)[:, [0, 2, 1]]
    meta = dict(id=tid, obstacles=obstacles, junk=[mesh(m) for m in junk_meshes], road=road, closed=closed, checkpoints=checkpoints, spawn=pose(start - 8),
                start=pose(start), finish=pose(start + (0.0 if closed else race)),
                finish_stop=pose(start + (40 if closed else race + 40)), track=put(a),
                road_col=put(swap(road_col)), verge_col=put(swap(verge_col)), chunks=chunks,
                paving=roads.paint(paving, th, lin), roads=[roads.pack(r, blob) for r in ribbon],
                bounds=[float(lo[0]), float(lo[1]), float(hi[0]), float(hi[1])],
                sun=list(th["sun"]), sun_col=th["sun_col"], amb=th["amb"], top=th["top"],
                horizon=th["horizon"], fog=th["fog"], last_stretch=0.0 if closed else LAST_STRETCH,
                falls=[sheet(f) for f in ctx["falls"]], plumes=np.round(ctx["plumes"], 2).tolist())
    spec["finish"](meta, blob, dict(pos=pos, hw=hw, s=s, length=length, start=start, at=at,
                                    checkpoints=checkpoints, obstacles=obstacles, shade=shade))
