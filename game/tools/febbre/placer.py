"""Puts the models beside the road, for the World Tour and for the generator alike.

A scene is a string of names from the catalogue (assets.py): "oak*2 birch bush timbered town". The job of an
asset says where it goes: trees in groves, houses along the road, fields side by side, boats on the water.
`*2` doubles its share. The word `town` closes the houses up into streets."""
import math

import numpy as np

from glow import bright

import assets
import exact
import fast
import models
from roads import LAST_STRETCH
from scenery import noise

NEAR, FAR = 11.0, 27.0  # metres from the road's edge to which the full model stands, and the far one
HEAVY = 420  # triangles: a fuller model than this only stands right beside the road
RESERVED = 7.2  # metres beyond the road's edge that stay free for the cars
LAST = 400.0  # the end of an open road, repeated after the finish (roads.LAST_STRETCH): no landmarks there
UNDER_COVER = 22.0  # metres that stay free beside a bridge or a tunnel
BESIDE = 64.0  # metres of land to a square of `samples_near`
SEAM = 15.0  # metres kept free where one repeat meets the next
# how many of a job stand along a kilometre of road; all the names of that job in a scene share them
PER_KM = dict(tree=125, under=85, rock=18, house=11, field=9, prop=7, life=3.2, water=5, land=3.5, far=0.6)
TOWN_SETBACKS = (10.5, 30.0)
HILLS = dict(knoll=dict(steep=4.0, sink=0.4), waterfall=dict(front=True))  # makers of land: it lies on the land
DUG = 1.0  # metres the back of a building may be dug into a rising slope
REACH = dict(tree=(8.5, 62), under=(8.2, 26), rock=(9, 60), house=(12, 34), field=(9, 12), prop=(8.6, 15), life=(8.6, 22),
             land=(75, 190), far=(330, 430))


def opening(mesh):
    """Metres from the middle of a gate to its posts, as high up as a car reaches."""
    tris = mesh[0]
    low = tris[tris[..., 1].min(1) < 5.8][..., 0]
    return float(np.where(np.ptp(np.sign(low), axis=1) > 0, 0.1, np.abs(low).min(1)).min())


def footprint(tris):
    """(x0, x1, z0, z1) of what stands on the ground: the walls, not the eaves."""
    v = tris.reshape(-1, 3)
    v = v[v[:, 1] < v[:, 1].min() + 1.0]
    return v[:, 0].min(), v[:, 0].max(), v[:, 2].min(), v[:, 2].max()


def skirted(mesh, depth):
    """The model with its walls carried `depth` metres further down, so that none hangs over a slope."""
    tris, cols = mesh
    low = tris[..., 1] < min(tris[..., 1].min() + 0.5, 0.12)
    more, paint = [tris], [cols]
    for k in range(3):
        a, b, c = k, (k + 1) % 3, (k + 2) % 3
        on = low[:, a] & low[:, b] & ~low[:, c]
        if on.any():
            p, q = tris[on, a], tris[on, b]
            p_, q_ = p - [0, depth, 0], q - [0, depth, 0]
            more += [np.stack([q, p, p_], 1), np.stack([q, p_, q_], 1)]
            paint += [np.stack([cols[on, b], cols[on, a], cols[on, a]], 1), np.stack([cols[on, b], cols[on, a], cols[on, b]], 1)]
    return np.concatenate(more), np.concatenate(paint)


def parse(scene):
    """{job: [(name, share)]} of a scene's words, and whether it is a town."""
    jobs, town = {}, False
    for word in scene.split():
        name, _, times = word.partition("*")
        if name == "town":
            town = True
        else:
            jobs.setdefault(assets.KIT[name].job, []).append((name, float(times or 1)))
    return jobs, town


class Placer:
    """Stands models clear of the drivable space, of the water and of each other."""

    def __init__(self, ctx, hooks, rng, lit):
        self.ctx, self.rng, self.lit = ctx, rng, lit
        self.ground, self.top, self.is_wet, self.level, self.claim = [hooks[k] for k in ("ground", "top", "is_wet", "level", "claim")]
        self.pos, self.right, self.fwd, self.hw = ctx["pos"], ctx["right"], ctx["fwd"], ctx["hw"]
        self.race, n = ctx["race"], len(self.pos)
        self.step = ctx["length"] / n
        metres = np.arange(n) * self.step - ctx["start"]
        self.frac = metres % ctx["length"] if ctx["closed"] else metres
        # metres to where an open road ends: its last stretch is repeated, so nothing may stand across its seams
        self.to_end = np.full(len(self.pos), np.inf) if ctx["closed"] else ctx["length"] - np.arange(len(self.pos)) * self.step
        self.end = self.race if ctx["closed"] else self.race - LAST + 60.0
        self.covered = ctx["tunnel"] | ctx["bridge"]
        self.everywhere = np.arange(n)
        self.stood = {}  # name -> how many
        self.beside = {}  # square of the land -> the road samples near it
        self.road = fast.numbers(self.pos, self.hw) + fast.numbers(self.covered, kind=np.uint8)
        self.road_at = [part.ctypes for part in self.road]
        self.extents = {}  # id of a model's triangles -> them, its lowest and its highest corner

    def sector(self, k):
        """The road samples of sector k, in order."""
        third = self.race / 3
        ids = np.flatnonzero((self.frac >= k * third + 8) & (self.frac < min((k + 1) * third - 8, self.end)))
        return ids[np.argsort(self.frac[ids])]

    def tail(self):
        """The road samples from the last landmark to the end of an open road; none on a circuit."""
        return np.flatnonzero((self.frac >= self.end) & (self.to_end > SEAM))

    def clear(self, x, z, yaw, half_w, half_d, need):
        """No road within `need` metres beyond its edge of a w by d floor turned by yaw."""
        ids = self.everywhere
        if exact.hypot(half_w, half_d) + max(need, UNDER_COVER) + self.hw.max() < BESIDE:
            ids = self.samples_near(x, z)
            if not len(ids):
                return True
        ca, sa = exact.cos(yaw), exact.sin(yaw)
        if fast.LIB:
            return bool(fast.LIB.febbre_clear(*self.road_at, ids.ctypes, len(ids), x, z, ca, sa, half_w, half_d, need, UNDER_COVER))
        dx, dz = self.pos[ids, 0] - x, self.pos[ids, 2] - z
        u, v = dx * ca - dz * sa, dx * sa + dz * ca
        away = exact.hypot(np.maximum(np.abs(u) - half_w, 0), np.maximum(np.abs(v) - half_d, 0)) - self.hw[ids]
        return away.min() >= need and not (away[self.covered[ids]] < UNDER_COVER).any()

    def samples_near(self, x, z):
        """The road samples within BESIDE metres of a place, and some more."""
        square = int(x // BESIDE), int(z // BESIDE)
        if square not in self.beside:
            off = [np.abs(self.pos[:, k] - (at + 0.5) * BESIDE) for k, at in zip((0, 2), square)]
            self.beside[square] = np.flatnonzero(np.maximum(*off) < 1.5 * BESIDE)
        return self.beside[square]

    def extent(self, tris):
        """The lowest and the highest corner of a model."""
        if id(tris) not in self.extents:
            corners = tris.reshape(-1, 3)
            self.extents[id(tris)] = tris, corners.min(0), corners.max(0)
        return self.extents[id(tris)][1:]

    def under(self, x, z, yaw, floor):
        """The land under a floor (x0, x1, z0, z1) turned by yaw: highest along its front, highest and lowest."""
        x0, x1, z0, z1 = floor
        ca, sa = exact.cos(yaw), exact.sin(yaw)
        across, deep = [np.linspace(a, b, max(int((b - a) / 3.0), 1) + 2) for a, b in ((x0, x1), (z0, z1))]
        lie = np.array([[self.top(x + ca * u + sa * v, z - sa * u + ca * v) for u in across] for v in deep])
        return lie[-1].max(), lie.max(), lie.min()

    def lip(self, p, yaw, half_w, half_d, tall):
        """How high a waterfall at p stands: its pool on the land there, but the rest of its front not off the ground."""
        ca, sa = exact.cos(yaw), exact.sin(yaw)
        land = lambda u, v: self.top(p[0] + ca * u + sa * v, p[2] - sa * u + ca * v)
        lowest = min(land(u, v) for u in (-half_w * 0.4, 0, half_w * 0.4) for v in (half_d * 0.6, half_d * 0.95))
        foot = max(land(0, half_d * v) for v in (0.6, 0.72, 0.85, 1.0))
        return min(foot, lowest + 4.0 + 0.32 * tall) - 0.15

    def build(self, mesh, p, yaw, scale, steep, sloping=None):
        """The model as it must be to stand at p, or None where the land is too steep. The doorstep is level with
        the land in front, whichever way that slopes: the walls go down to it behind, or the back is dug in.
        sloping: a model to take instead where the walls show, as the simplest ones have no clean foot."""
        front, high, low = self.under(p[0], p[2], yaw, [v * scale for v in footprint(mesh[0])])
        if high - low > steep:
            return None
        p[1] = max(front, high - DUG) - 0.1
        return skirted(sloping if sloping and p[1] - low > 0.3 else mesh, (p[1] - low + 0.7) / scale)

    def add(self, mesh, at, yaw, scale=1.0):
        tris, cols = mesh
        soup, ca, sa = self.ctx["soup"], exact.cos(yaw), exact.sin(yaw)
        world = np.empty((len(tris), 3, 6))
        if fast.LIB:
            tris, wide, at = fast.numbers(tris, np.broadcast_to(cols, tris.shape), at)
            fast.LIB.febbre_stand(tris.ctypes, wide.ctypes, len(tris), ca, sa, scale, at.ctypes, world.ctypes)
        else:
            world[..., :3] = exact.dot(tris, np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]])) * scale + at
            world[..., 3:] = cols
        own = self.lit and bright(cols[:, 0])
        parts = [(world[own], True), (world[~own], False)] if np.any(own) else [(world, False)]
        for part, glow in parts:
            soup.keep(part, np.broadcast_to(at, (len(part), 3)), glow)

    def move(self, moving, at, yaw, scale, half):
        """What the game moves of a model (models.moving) that stands there."""
        ca, sa = exact.cos(yaw), exact.sin(yaw)
        turn = np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]) * scale
        falls, plumes = moving
        if len(falls):
            self.ctx["notches"].append((at[0], at[2], yaw, half))
            self.ctx["falls"].append(np.concatenate([exact.dot(falls[..., :3], turn) + at, falls[..., 3:]], 2))
        self.ctx["plumes"] += [[*(exact.dot(p[:3], turn) + at), p[3] * scale, p[4] * scale, *p[5:]] for p in plumes]

    def mark(self, mesh, p, half, square):
        """Remembers it for the picture on the card."""
        self.ctx["placed"].append((mesh[1][:, 0].mean(0), square, p[0], p[2], half))

    def facing(self, i, side):
        """The turn that looks at the road from beside sample i."""
        toward = -self.right[i] * side
        return exact.atan2(toward[0], toward[2])

    def stand(self, meshes, i, side, off, turn=0.0, scale=1.0, need=None, wet=False, square=False, sink=0.0, steep=3.5, walls=False, front=False, moving=((), ())):
        """One model `off` metres beyond the road's edge at sample i; False if that ground will not do.
        meshes: its versions (near, far, mini). walls: a building, which stands as `build` says; other things
        stand on the middle of their ground, a backdrop (steep of 99) on the lowest of it, a waterfall (front) on the lowest before it."""
        near = meshes[0]
        lo, hi = [corner * scale for corner in self.extent(near[0])]
        half_w, half_d = max(-lo[0], hi[0]), max(-lo[2], hi[2])
        yaw = self.facing(i, side) + turn
        depth = abs(exact.cos(turn)) * half_d + abs(exact.sin(turn)) * half_w
        p = self.pos[i] + self.right[i] * side * (self.hw[i] + off + depth)
        if self.is_wet(p[0], p[2]) != wet or not self.clear(p[0], p[2], yaw, half_w, half_d, RESERVED if need is None else need):
            return False
        if wet:
            p[1] = self.level(p[0], p[2])
        elif front:
            p[1] = self.lip(p, yaw, half_w, half_d, hi[1])
        else:
            ca, sa = exact.cos(yaw), exact.sin(yaw)
            reach = 1.0 if square else 0.8
            feet = [(p[0] + ca * u + sa * v, p[2] - sa * u + ca * v) for u in (-half_w * reach, half_w * reach) for v in (-half_d * reach, half_d * reach)]
            if square and any(self.is_wet(*f) for f in feet):
                return False
            if not walls:
                heights = [self.top(*f) for f in feet]
                if max(heights) - min(heights) > (min(steep, 1.5) if square else steep):
                    return False
                middle, low = self.top(p[0], p[2]), min(heights)
                p[1] = min(middle, low) - sink if steep > 90 else (middle + min(middle, low)) / 2 - sink
        version = 0 if off < NEAR and (len(near[0]) < HEAVY or off < 9.5) else 1 if off < FAR else 2
        mesh = meshes[min(version, len(meshes) - 1)]
        if walls:
            mesh = self.build(mesh, p, yaw, scale, min(steep, hi[1] * 0.35), meshes[min(1, len(meshes) - 1)])
            if mesh is None:
                return False
        taken = 0.98 if square else 0.85
        if not self.claim(p, yaw, half_w * taken, half_d * taken):
            return False
        self.add(mesh, p, yaw, scale)
        self.move(moving, p, yaw, scale, half_w)
        self.mark(near, p, half_w, square)
        return True

    # ---------------------------------------------------------------- the reusable assets

    def versions(self, name):
        """One of an asset's variants, as (near, far, mini), and what moves of it."""
        asset = models.load("kit/" + name)
        k = int(self.rng.integers(0, assets.VARIANTS.get(assets.KIT[name].job, 1)))
        return (asset[str(k)], asset["%dfar" % k], asset["%dmini" % k]), models.moving(asset, k)

    def put(self, name, i, side, off, **how):
        spec = assets.KIT[name].spec
        hill = HILLS.get(spec[0]) if isinstance(spec, tuple) else None
        if hill:
            how.update(hill, square=False, walls=False)
        if min(abs(self.to_end[i] - LAST_STRETCH), abs(self.to_end[i])) <= SEAM:
            return False
        meshes, moving = self.versions(name)
        if hill:
            meshes = meshes[:2]  # the simplest one has no trunks under its crowns
        done = self.stand(meshes, i, side, off, moving=moving, **how)
        if done:
            self.stood[name] = self.stood.get(name, 0) + 1
        return done

    def dress(self, k, scene):
        """Everything a scene asks for along sector k, the big and the rare things first."""
        jobs, town = parse(scene)
        ids = self.sector(k)
        km = len(ids) * self.step / 1000.0
        rng = self.rng

        def names(job):
            """An endless draw of the job's names by their shares."""
            pool = jobs[job]
            share = np.array([s for _, s in pool])
            while True:
                yield pool[int(rng.choice(len(pool), p=share / share.sum()))][0]

        def count(job):
            return max(int(round(PER_KM[job] * km * min(sum(s for _, s in jobs[job]) / len(jobs[job]), 2.0))), 1)

        for name, _ in jobs.get("over", ()):
            self.over(name, ids)
        for name, _ in jobs.get("show", ()):
            self.show(name, ids)
        for job in ("far", "land"):
            if job in jobs:
                draw = names(job)
                for _ in range(count(job)):
                    self.somewhere(next(draw), ids, job, tries=14, need=16.0, steep=99.0, sink=1.2)
        if k == 2:  # the plain dressing goes on past the finish
            ids = np.concatenate([ids, self.tail()])
            km = len(ids) * self.step / 1000.0
        if "house" in jobs:
            (self.streets if town else self.hamlets)(ids, names("house"), count("house"))
        if "field" in jobs:
            self.fields(ids, names("field"), count("field"))
        for name, _ in jobs.get("edge", ()):
            self.run(name, ids, 0.45 / len(jobs["edge"]))
        if "water" in jobs:
            self.afloat(ids, names("water"), count("water"))
        for job in ("prop", "life"):
            if job in jobs:
                draw = names(job)
                for _ in range(count(job)):
                    self.somewhere(next(draw), ids, job, tries=8, turn=rng.uniform(-0.3, 0.3), square=True)
        for job, group in (("rock", 2), ("tree", 6), ("under", 7)):
            if job in jobs:
                self.groves(ids, names(job), count(job), job, group)

    def somewhere(self, name, ids, job, tries, **how):
        low, high = REACH[job]
        for _ in range(tries):
            i, side = int(self.rng.choice(ids)), int(self.rng.choice((-1, 1)))
            if self.put(name, i, side, self.rng.uniform(low, high), **how):
                return True
        return False

    def over(self, name, ids):
        """A gate across the road, on a straight stretch, wide enough for it."""
        near = self.versions(name)[0][0]
        inside = opening(near)
        for _ in range(40):
            i = int(self.rng.choice(ids[len(ids) // 8:-len(ids) // 8]))
            if self.to_end[i] < LAST_STRETCH + SEAM:
                continue
            around = self.pos[np.arange(i - 14, i + 15) % len(self.pos)]
            bow = np.abs(exact.dot((around - self.pos[i])[:, [0, 2]], self.right[i][[0, 2]])).max()
            if bow < 0.5 and not self.covered[np.arange(i - 30, i + 31) % len(self.pos)].any():
                scale = max(1.0, (self.hw[i] + 8.6) / inside)
                self.add(near, self.pos[i] - [0, 0.3, 0], exact.atan2(-self.fwd[i, 0], -self.fwd[i, 2]), scale)
                self.stood[name] = self.stood.get(name, 0) + 1
                return

    def show(self, name, ids):
        """The one big thing of a scene: where the road, coming out of a corner, points at it."""
        ahead = exact.atan2(self.fwd[:, 0], self.fwd[:, 2])
        turning = (np.roll(ahead, -25) - np.roll(ahead, 25) + math.pi) % (2 * math.pi) - math.pi
        best = ids[np.argsort(-np.abs(turning[ids]) + self.rng.uniform(0, 0.5, len(ids)))]
        for i in best[::7][:60]:
            outer = 1 if turning[i] > 0 else -1  # the outside of the bend, in full view
            for off in (16.0, 30.0, 50.0):
                if self.put(name, int(i), outer, off, square=True, walls=True, steep=9.0):
                    return

    def groves(self, ids, names, total, job, group):
        """In clumps, thick where a slow noise is high, so that clearings stay between them."""
        rng, (low, high) = self.rng, REACH[job]
        left, tries = total, 0
        while left > 0 and tries < total * 2:
            tries += 1
            i, side = int(rng.choice(ids)), int(rng.choice((-1, 1)))
            off = low + exact.power(rng.random(), 1.9) * (high - low)
            x, z = self.pos[i, [0, 2]] + self.right[i, [0, 2]] * side * (self.hw[i] + off)
            if noise(x, z, 0.031, 1.3) < rng.uniform(-1.4, 0.4):
                continue
            kind = next(names)  # a clump is mostly of one kind
            for _ in range(int(rng.integers(max(group // 2, 1), group + 1))):
                j = (i + int(rng.integers(-group * 2, group * 2 + 1))) % len(self.pos)
                name = kind if rng.random() < 0.8 else next(names)
                left -= self.put(name, j, side, max(off + rng.uniform(-1.5, 1.5) * group, low), turn=rng.uniform(0, 6.28),
                                 scale=rng.uniform(0.82, 1.2), need=RESERVED + (0.6 if job == "tree" else 0.0), steep=5.0, sink=0.12)

    def hamlets(self, ids, names, total):
        """Houses in twos and threes with their fronts to the road."""
        rng = self.rng
        for _ in range(max(total // 2, 1)):
            i, side = int(rng.choice(ids)), int(rng.choice((-1, 1)))
            for _ in range(int(rng.integers(2, 4))):
                name = next(names)
                self.put(name, i % len(self.pos), side, rng.uniform(*REACH["house"]), square=True, walls=True, turn=rng.uniform(-0.2, 0.2), steep=4.5)
                i += int(rng.uniform(16, 26) / self.step)

    def streets(self, ids, names, _total):
        """Shoulder to shoulder on both sides, and a second row behind."""
        for setback in TOWN_SETBACKS:
            for side in (-1, 1):
                at = 0.0
                while at < len(ids) * self.step:
                    name = next(names)
                    span = np.ptp(models.load("kit/" + name)["0"][0][..., 0])
                    i = int(ids[min(int((at + span / 2) / self.step), len(ids) - 1)])
                    built = (setback == TOWN_SETBACKS[0] or self.rng.random() < 0.45) and self.put(name, i, side, setback, square=True, walls=True, steep=6.0)
                    at += span * 1.02 + self.rng.choice((0.3, 0.3, 5.0)) if built else 6.0

    def fields(self, ids, names, total):
        """Rows of the same crop side by side and one behind the other."""
        rng = self.rng
        for _ in range(max(total // 4, 1)):
            name, side, i = next(names), int(rng.choice((-1, 1))), int(rng.choice(ids))
            box = models.load("kit/" + name)["0"][0].reshape(-1, 3)
            span, deep = np.ptp(box[:, 0]), np.ptp(box[:, 2])
            for along in range(4):
                for back in range(3):
                    self.put(name, (i + int(along * span * 1.02 / self.step)) % len(self.pos), side, 9.0 + back * (deep + 0.6), steep=3.0, sink=0.1)

    def run(self, name, ids, share):
        """A fence, a wall or a row of lamps along the road, in long unbroken runs."""
        span = np.ptp(models.load("kit/" + name)["0"][0][..., 0])
        gap = span if span > 6.0 else 22.0  # lamps and posts stand apart
        every = max(int(gap / self.step), 1)
        for side in (-1, 1):
            on, left = False, 0
            for i in ids[::every]:
                if left <= 0:
                    on, left = self.rng.random() < share, int(self.rng.integers(4, 11))
                left -= 1
                if on:
                    self.put(name, int(i), side, 8.0, need=RESERVED - 0.2, steep=2.5, sink=0.15)

    def afloat(self, ids, names, total):
        """Boats where the water is, not too near the shore."""
        for _ in range(total):
            name = next(names)
            for _ in range(25):
                if self.put(name, int(self.rng.choice(ids)), int(self.rng.choice((-1, 1))), self.rng.uniform(26, 120), wet=True, turn=self.rng.uniform(-0.6, 0.6)):
                    break


def emptiest(ctx, reach=45.0, window=100.0):
    """The fewest things standing beside any `window` metres of the race, bridges and tunnels apart."""
    pos, step = ctx["pos"], ctx["length"] / len(ctx["pos"])
    things = np.array([(x, z) for _, _, x, z, _ in ctx["placed"]])
    metres = np.arange(len(pos)) * step - ctx["start"]
    ids = np.flatnonzero((metres > 0) & (metres < ctx["race"] - 60.0) & ~(ctx["tunnel"] | ctx["bridge"]))
    if not len(things):
        return 0
    least = 10 ** 6
    for i in ids[::int(window / step)]:
        least = min(least, int((exact.hypot(things[:, 0] - pos[i, 0], things[:, 1] - pos[i, 2]) < reach + window / 2).sum()))
    return least
