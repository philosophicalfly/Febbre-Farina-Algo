"""The bridges the road itself crosses: over a gorge with a river in it, or over another stretch of road.

A span is (samples in order, style, colour or None). The styles: stone (tall arches), steel (the road runs
through a truss), cable (hung from towers), wood (a trestle) and concrete (round piers). Everything stands
beyond the metres a car can use, and its feet go down into the land."""
import math

import numpy as np

import exact

DECK = 1.2     # depth of a deck
ROOM = 8.6     # metres from the road's edge to the inside of a parapet: a car never gets that far
STYLES = {"stone": "b0a48e", "steel": "a8382c", "cable": "d8dce0", "wood": "7a5230", "concrete": "b4b2aa"}

# the four sides and two ends of a beam: corners 0 to 3 round its first end, 4 to 7 round the other
SIDES = [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4) for k in range(4)]
BEAM = np.array([half for a, b, c, d in SIDES + [(0, 1, 2, 3), (4, 5, 6, 7)] for half in ((a, b, c), (a, c, d))])


class Bridge:
    def __init__(self, ctx, ids, style, colour):
        kit = ctx["kit"]
        self.ctx, self.style, self.lin, self.soup = ctx, style, kit["lin"], ctx["soup"]
        self.ids = np.array(ids)
        self.pos, self.right, self.fwd = ctx["pos"][self.ids], ctx["right"][self.ids], ctx["fwd"][self.ids]
        self.half = ctx["hw"][self.ids] + ROOM
        self.main = self.lin(colour or STYLES[style])
        self.metres = np.arange(len(ids)) * ctx["length"] / len(ctx["pos"])
        self.long = self.metres[-1]

    def at(self, metre, lat, rise):
        """A point of the bridge: metres along it, across from its middle in half widths, and above the road."""
        across = lambda v: np.array([exact.interp(metre, self.metres, v[:, k]) for k in range(3)])
        half = exact.interp(metre, self.metres, self.half)
        return across(self.pos) + across(self.right) * lat * half + [0, rise, 0]

    def ground(self, metre, lat):
        """Metres from the road down to the land there."""
        p = self.at(metre, lat, 0.0)
        return max(p[1] - self.ctx["ground"](p[0], p[2]), DECK + 0.5) + 1.5

    def add(self, tris, colour, inside, place=None, glow=False):
        """Faces that look away from the point `inside`."""
        tris = np.asarray(tris, float).reshape(-1, 3, 3)
        self.soup.add(tris, colour, place, glow, outward=tris.mean(1) - inside)

    def quad(self, a, b, c, d, colour, inside):
        self.add([[a, b, c], [a, c, d]], colour, inside)

    def beam(self, a, b, wide, high, colour):
        """A bar of wide x high from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / max(exact.norm(b - a), 1e-6)
        side = np.cross(way, [0, 1, 0]) if abs(way[1]) < 0.95 else self.fwd[0]
        side = side / exact.norm(side) * wide / 2
        up = np.cross(side, way)
        up = up / exact.norm(up) * high / 2
        ring = np.array([side + up, side - up, -side - up, -side + up])
        tris = np.concatenate([a + ring, b + ring])[BEAM]
        colours = np.repeat(np.asarray(colour)[None], 12, axis=0)
        colours[2:4] *= 0.8
        middles = np.repeat(tris.reshape(6, 6, 3).mean(1), 2, axis=0)
        self.add(tris, colours, (a + b) / 2, middles)

    def steps(self, about):
        """Metres along the bridge in even steps of about so many."""
        return np.linspace(0, self.long, max(int(round(self.long / about)), 1) + 1)

    def clear_below(self, metre, lat):
        """Whether a foot may stand there: not on another stretch of road."""
        p = self.at(metre, lat, 0.0)
        pos, hw = self.ctx["pos"], self.ctx["hw"]
        below = pos[:, 1] < p[1] - 4.0
        return not (exact.hypot(pos[below, 0] - p[0], pos[below, 2] - p[2]) - hw[below] < 11.0).any()

    # ------------------------------------------------------------ parts

    def deck(self, colour, edge):
        """The slab, its sides standing out in two bands like a cornice."""
        marks = self.steps(6.0)
        for s in (-1, 1):
            for a, b in zip(marks, marks[1:]):
                self.beam(self.at(a, s * 1.09, -0.12), self.at(b, s * 1.09, -0.12), 0.55, 0.42, edge * 1.12)
        for a, b in zip(marks, marks[1:]):
            mid = self.at((a + b) / 2, 0, -DECK / 2)
            self.quad(self.at(a, -1.07, -DECK), self.at(a, 1.07, -DECK), self.at(b, 1.07, -DECK), self.at(b, -1.07, -DECK), colour * 0.55, mid)
            for s in (-1, 1):
                self.quad(self.at(a, s * 1.07, 0.06), self.at(b, s * 1.07, 0.06), self.at(b, s * 1.07, -DECK), self.at(a, s * 1.07, -DECK), edge, mid)

    def wall(self, colour, high=1.05):
        """A parapet of cut stone or concrete under a lighter coping, with balusters between its posts and a
        lamp on every other post."""
        marks = self.steps(9.0)
        for s in (-1, 1):
            for a, b in zip(marks, marks[1:]):
                self.beam(self.at(a, s * 1.03, 0.14), self.at(b, s * 1.03, 0.14), 0.7, 0.28, colour * 0.95)
                self.beam(self.at(a, s * 1.03, high), self.at(b, s * 1.03, high), 0.75, 0.24, colour * 1.18)
                for m in np.linspace(a, b, 7)[1:-1]:
                    self.beam(self.at(m, s * 1.03, 0.2), self.at(m, s * 1.03, high - 0.1), 0.34, 0.42, colour * 1.04)
            for k, m in enumerate(marks):
                self.beam(self.at(m, s * 1.03, -0.5), self.at(m, s * 1.03, high + 0.35), 1.1, 1.1, colour * 1.04)
                self.beam(self.at(m, s * 1.03, high + 0.35), self.at(m, s * 1.03, high + 0.6), 1.4, 1.4, colour * 1.2)
                if k % 2:
                    self.lamp(m, s, high + 0.6)

    def lamp(self, metre, s, foot):
        iron = self.lin("2c2f36")
        self.beam(self.at(metre, s * 1.03, foot), self.at(metre, s * 1.03, foot + 3.6), 0.18, 0.18, iron)
        self.beam(self.at(metre, s * 1.03, foot + 4.5), self.at(metre, s * 1.03, foot + 4.75), 0.8, 0.8, iron)
        a, b = self.at(metre, s * 1.03, foot + 3.6), self.at(metre, s * 1.03, foot + 4.5)
        self.glow(a, b, 0.55, self.lin("ffe2a0"))

    def glow(self, a, b, wide, colour):
        """A lantern: a box that shines by itself."""
        x, z = np.array([wide / 2, 0, 0]), np.array([0, 0, wide / 2])
        ring = np.array([x + z, x - z, -x - z, -x + z])
        faces = np.concatenate([a + ring, b + ring])[BEAM[:8]]
        self.add(faces, colour, (a + b) / 2, a, glow=True)

    def rail(self, colour, post, rows=(0.55, 1.05), thick=0.16):
        marks = self.steps(5.0)
        for s in (-1, 1):
            for m in marks:
                self.beam(self.at(m, s * 1.03, -0.3), self.at(m, s * 1.03, rows[-1] + 0.15), 0.24, 0.24, post)
            for a, b in zip(marks, marks[1:]):
                for h in rows:
                    self.beam(self.at(a, s * 1.03, h), self.at(b, s * 1.03, h), thick, thick, colour)

    def abutments(self, colour):
        """Masonry that closes the banks where the deck leaves them, with wings running back."""
        for m, out in ((0.0, -1), (self.long, 1)):
            deep = max(self.ground(m, s) for s in (-1, 0, 1)) + 5.0
            into = self.fwd[0 if out < 0 else -1] * out
            inside = self.at(m, 0, -deep / 2) + into * 6
            self.quad(self.at(m, -1.12, 0), self.at(m, 1.12, 0), self.at(m, 1.12, -deep), self.at(m, -1.12, -deep), colour * 0.9, inside)
            for s in (-1, 1):
                a, b = self.at(m, s * 1.12, 0.05), self.at(m, s * 1.12, -deep)
                self.quad(a, a + into * 9, b + into * 9, b, colour * 0.8, inside)

    # ------------------------------------------------------------ styles

    def stone(self):
        c = self.main
        self.deck(c, c * 1.1)
        self.wall(c)
        count = max(int(round(self.long / 19.0)), 2)
        bay, pier = self.long / count, 3.4
        reach = bay - pier
        for k in range(count):
            mid = (k + 0.5) * bay
            deep = min(self.ground(mid, 0) - 1.5, reach * 0.95)
            rise = max(min(reach / 2, deep - DECK - 1.6), 1.0)  # of the arch
            t = np.linspace(-1, 1, 9)
            curve = [(mid + u * reach / 2, -DECK - 1.0 - rise * (1 - math.sqrt(max(1 - u * u, 0)))) for u in t]
            for (a, ya), (b, yb) in zip(curve, curve[1:]):
                over = self.at((a + b) / 2, 0, min(ya, yb) - 0.0)
                self.quad(self.at(a, -1.07, ya), self.at(a, 1.07, ya), self.at(b, 1.07, yb), self.at(b, -1.07, yb), c * 0.62, over + [0, 5, 0])
                for s in (-1, 1):
                    tone = c * (0.97 + 0.05 * exact.sin(k * 2.3 + a))
                    self.quad(self.at(a, s * 1.07, -DECK), self.at(b, s * 1.07, -DECK), self.at(b, s * 1.07, yb), self.at(a, s * 1.07, ya), tone, over)
                    # the ring of the arch, a little proud
                    self.beam(self.at(a, s * 1.09, ya + 0.35), self.at(b, s * 1.09, yb + 0.35), 0.4, 0.75, c * 1.2)
        for k in range(count + 1):
            m = min(max(k * bay, pier / 2), self.long - pier / 2)
            if not (self.clear_below(m, -0.8) and self.clear_below(m, 0.8)):
                continue
            foot = max(self.ground(m, s) for s in (-1, 0, 1)) + 1.0
            for s in (-1, 1):
                top = [self.at(m - pier / 2, s * 1.07, -DECK), self.at(m + pier / 2, s * 1.07, -DECK)]
                low = [self.at(m - pier * 0.62, s * 1.16, -foot), self.at(m + pier * 0.62, s * 1.16, -foot)]
                self.quad(top[0], top[1], low[1], low[0], c, self.at(m, 0, -foot / 2))
                for h in np.arange(4.0, foot - 1.0, 5.0):  # courses
                    w = 0.5 + 0.12 * h / foot
                    self.beam(self.at(m - pier * w, s * (1.08 + 0.09 * h / foot), -h), self.at(m + pier * w, s * (1.08 + 0.09 * h / foot), -h), 0.3, 0.35, c * 1.15)
            for e in (-1, 1):
                self.quad(self.at(m + e * pier / 2, -1.07, -DECK), self.at(m + e * pier / 2, 1.07, -DECK),
                          self.at(m + e * pier * 0.62, 1.16, -foot), self.at(m + e * pier * 0.62, -1.16, -foot), c * 0.85, self.at(m, 0, -foot / 2))

    def piers(self, colour, every=26.0, wide=2.4):
        marks = self.steps(every)[1:-1] if self.long > every * 1.4 else [self.long / 2]
        for m in marks:
            feet = [s for s in (-0.72, 0.72) if self.clear_below(m, s)]
            for s in feet:
                deep = self.ground(m, s)
                self.beam(self.at(m, s, -DECK), self.at(m, s, -deep), wide, wide, colour)
                self.beam(self.at(m, s, -deep + 4.2), self.at(m, s, -deep - 1.0), wide * 1.9, wide * 1.9, colour * 0.9)  # its footing
            if len(feet) == 2:
                self.beam(self.at(m, -1.02, -DECK - 0.8), self.at(m, 1.02, -DECK - 0.8), wide * 1.25, 1.6, colour * 1.08)
        for lat in (-0.62, 0.0, 0.62):  # the girders under the slab
            run = self.steps(18.0)
            for a, b in zip(run, run[1:]):
                self.beam(self.at(a, lat, -DECK - 0.35), self.at(b, lat, -DECK - 0.35), 0.9, 1.0, colour * 0.75)

    def concrete(self):
        c = self.main
        self.deck(c, c * 1.05)
        self.wall(c, 0.9)
        self.piers(c)

    def steel(self):
        """A through truss: the road passes between its sides and under its portals."""
        c, dark = self.main, self.lin("3a3d44")
        self.deck(dark, c)
        self.rail(self.lin("c8ccd0"), dark)
        self.piers(self.lin("8a8880"), 40.0, 2.6)
        marks, high = self.steps(9.0), 7.4
        for s in (-1, 1):
            for k, (a, b) in enumerate(zip(marks, marks[1:])):
                self.beam(self.at(a, s * 1.1, -0.5), self.at(b, s * 1.1, -0.5), 0.7, 0.9, c)
                if 0 < k < len(marks) - 2:
                    self.beam(self.at(a, s * 1.1, high), self.at(b, s * 1.1, high), 0.6, 0.7, c)
                    up = k % 2 == 0
                    self.beam(self.at(a, s * 1.1, 0 if up else high), self.at(b, s * 1.1, high if up else 0), 0.32, 0.4, c * 0.92)
            for m in marks[1:-1]:
                self.beam(self.at(m, s * 1.1, 0), self.at(m, s * 1.1, high), 0.45, 0.45, c)
            self.beam(self.at(marks[0], s * 1.1, 0), self.at(marks[1], s * 1.1, high), 0.7, 0.7, c)
            self.beam(self.at(marks[-1], s * 1.1, 0), self.at(marks[-2], s * 1.1, high), 0.7, 0.7, c)
        for m in marks[1:-1]:
            self.beam(self.at(m, -1.1, high), self.at(m, 1.1, high), 0.4, 0.6, c)

    def cable(self):
        c, rope = self.main, self.lin("4a4e56")
        self.deck(self.lin("70747c"), c)
        self.rail(self.lin("c8ccd0"), self.lin("70747c"))
        towers = [0.5] if self.long < 150 else [0.24, 0.76]
        high = min(max(self.long * 0.24, 22.0), 42.0)
        reach = self.long * (0.47 if len(towers) == 1 else 0.24)
        for share in towers:
            m = share * self.long
            for s in (-1, 1):
                foot = self.ground(m, s) + 1.0
                self.beam(self.at(m, s * 1.22, -foot), self.at(m, s * 1.16, high * 0.55), 2.2, 2.2, c)
                self.beam(self.at(m, s * 1.16, high * 0.55), self.at(m, s * 0.8, high), 1.7, 1.7, c)
                for way in (-1, 1):
                    for k in range(1, 8):
                        end = min(max(m + way * reach * k / 7, 0.5), self.long - 0.5)
                        self.beam(self.at(m, s * (1.12 - 0.045 * k), high * (0.52 + 0.066 * k)), self.at(end, s * 1.06, 0.2), 0.13, 0.13, rope)
            for h, w in ((high * 0.55, 1.16), (high * 0.97, 0.82), (-DECK - 0.8, 1.2)):
                self.beam(self.at(m, -w, h), self.at(m, w, h), 1.4, 1.5, c)

    def wood(self):
        c = self.main
        self.deck(c * 0.8, c)
        self.rail(c * 1.15, c * 0.85, (0.5, 1.05), 0.26)
        for m in self.steps(11.0)[1:-1]:
            foot = max(self.ground(m, s) for s in (-1, 1))
            if not (self.clear_below(m, -0.9) and self.clear_below(m, 0.9)):
                continue
            for s in (-1.0, -0.35, 0.35, 1.0):
                self.beam(self.at(m, s, -DECK), self.at(m, s * 1.22, -foot), 0.6, 0.6, c * 0.9)
            tiers = max(int(foot / 9.0), 1)
            for k in range(tiers):
                a, b = -DECK - 0.4 - (foot - DECK - 1.5) * k / tiers, -DECK - 0.4 - (foot - DECK - 1.5) * (k + 1) / tiers
                self.beam(self.at(m, -1.1, a), self.at(m, 1.1, a), 0.4, 0.6, c * 1.05)
                self.beam(self.at(m, -1.05, a), self.at(m, 1.12, b), 0.3, 0.35, c * 0.8)
                self.beam(self.at(m, 1.05, a), self.at(m, -1.12, b), 0.3, 0.35, c * 0.8)

    def build(self):
        self.abutments(self.main * 0.9 if self.style in ("stone", "concrete") else self.lin("8a8070"))
        getattr(self, self.style)()


def build(ctx, spans):
    for ids, style, colour in spans:
        Bridge(ctx, ids, style, colour).build()
