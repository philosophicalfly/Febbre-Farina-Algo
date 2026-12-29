"""Low-poly geometry for the World Tour assets: flat triangles, one colour to a part, which `shaded`
then paints corner by corner like a drawn background. No Blender needed here; make_assets.py hands
the result to Blender, which adds the contact shade; models.py stores it.

A model stands on y = 0, its middle at x = z = 0, and faces +z (the road)."""
import math

import numpy as np

FOOT, CROWN = 0.80, 1.10  # how dark a part is at its foot and how light at its crown
COOL, WARM = np.array([0.94, 0.98, 1.07]), np.array([1.04, 1.01, 0.95])  # tint at the foot and the crown
GRAIN = 0.05  # how far neighbouring faces differ
FAR_PART = 0.07  # parts smaller than this share of the model are left out of its far version

BUILDERS, CATEGORY = {}, {}  # every model maker by name, and the family it belongs to
_fineness = 1.0


def builder(category):
    """Registers a function that makes a Mesh, under its own name."""
    def register(fn):
        BUILDERS[fn.__name__] = fn
        CATEGORY[fn.__name__] = category
        return fn
    return register


def fineness(share):
    """Round things get this share of their usual sides from now on: 1 near the road, less far away."""
    global _fineness
    _fineness = share


def _round(sides):
    return sides if sides <= 4 else max(int(round(sides * _fineness)), 4)


def rng_of(seed):
    return np.random.default_rng(abs(int(seed)))


def tone(colour, k):
    """A hex colour, lighter (k > 1) or darker."""
    return "%02x%02x%02x" % tuple(min(int(int(colour[i:i + 2], 16) * k), 255) for i in (0, 2, 4))


def blend(a, b, t):
    """Between two hex colours."""
    return "%02x%02x%02x" % tuple(int(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))


def lin(h):
    """sRGB hex as linear colour."""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def glows(cols):
    """Which of these linear colours are lamps and lit windows, which keep their light."""
    return (cols[..., 0] > 0.84) & (cols[..., 1] > 0.3) & (cols[..., 2] < 0.3)


class Mesh:
    def __init__(self):
        self.parts = []  # (triangles (n,3,3), colour hex)
        # what the game moves, not part of the model (scripts/world/falls.gd, plumes.gd):
        self.falls = []  # sheets of running water (n,3,7): x y z, metres across, seconds from its spring, foam, 0 to 1 across
        self.plumes = []  # x y z, height, radius, r g b, kind: 0 steam or smoke, 1 a geyser's jet, 2 spray

    def tris(self, tris, colour):
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        if len(t):
            self.parts.append((t, colour))
        return self

    def solid(self, tris, centre, colour):
        """Triangles of a closed convex piece, each turned to face away from `centre`."""
        t = np.array(tris, float).reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        flip = np.einsum("ij,ij->i", n, t.mean(1) - np.asarray(centre, float)) < 0
        t[flip] = t[flip][:, [0, 2, 1]]
        return self.tris(t[np.linalg.norm(n, axis=1) > 1e-9], colour)

    def add(self, other, at=(0, 0, 0), yaw=0.0, scale=1.0):
        """Another mesh, scaled, turned about y and moved."""
        ca, sa = math.cos(yaw), math.sin(yaw)
        turn = np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]])  # local +z goes to (sin, 0, cos)
        for t, c in other.parts:
            self.parts.append(((t * scale) @ turn + np.asarray(at, float), c))
        self.falls += [np.concatenate([(f[..., :3] * scale) @ turn + at, f[..., 3:]], 2) for f in other.falls]
        self.plumes += [[*(np.array(p[:3]) * scale @ turn + at), p[3] * scale, p[4] * scale, *p[5:]] for p in other.plumes]
        return self

    def plume(self, x, y, z, height, radius, colour, kind=0):
        """Steam or smoke that rises from (x, y, z), a jet (1) or the spray of a waterfall (2)."""
        self.plumes.append([x, y, z, height, radius, *(int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)), kind])
        return self

    def shaded(self, seed=1):
        """(triangles (n,3,3), linear colours (n,3,3)): every part cooler and darker at its foot, warmer
        and lighter at its crown, with a little grain from face to face."""
        rng = rng_of(seed)
        cols = []
        for t, c in self.parts:
            flat = np.tile(lin(c), (len(t), 3, 1))
            if not glows(flat[0, 0]):
                y = t[..., 1]
                up = ((y - y.min()) / max(np.ptp(y), 1e-6))[..., None]
                weight = min(np.ptp(y) / 1.5, 1.0)  # thin parts stay even
                paint = (FOOT + (CROWN - FOOT) * up) * (COOL + (WARM - COOL) * up)
                flat = flat * (1 + (paint - 1) * weight) * (1 + rng.uniform(-GRAIN, GRAIN, (len(t), 1, 1)))
            cols.append(np.clip(flat, 0, 1))
        return np.concatenate([t for t, _ in self.parts]), np.concatenate(cols)

    def far(self):
        """The same model without the parts too small to make out from a distance."""
        sizes = np.array([np.ptp(t.reshape(-1, 3), axis=0).max() for t, _ in self.parts])
        foot, height = np.array([t[..., 1].min() for t, _ in self.parts]), self.size()[1]
        limit = min(self.size().max() * FAR_PART, sizes.max() * 0.4)  # a flock is all small parts
        while foot[sizes >= limit].min() > foot.min() + 0.04 * height:  # what the rest stands on stays too
            limit *= 0.7
        out = Mesh()
        out.parts = [part for part, size in zip(self.parts, sizes) if size >= limit]
        return out

    def size(self):
        v = np.concatenate([t for t, _ in self.parts]).reshape(-1, 3)
        return v.max(0) - v.min(0)

    def count(self):
        return sum(len(t) for t, _ in self.parts)

    # ------------------------------------------------------------ primitives

    def bevel_box(self, x, y, z, w, h, d, colour, b=0.0, yaw=0.0):
        """A box with its upright and top edges cut off, `b` wide (a tenth of the smallest side if 0)."""
        b = b or min(w, h, d) * 0.1
        ca, sa = math.cos(yaw), math.sin(yaw)

        def rim(cut, up):
            u, t = w / 2 - cut, d / 2 - cut
            ring = [(-u, -t + b), (-u + b, -t), (u - b, -t), (u, -t + b), (u, t - b), (u - b, t), (-u + b, t), (-u, t - b)]
            return [(x + ca * p + sa * q, y + up, z - sa * p + ca * q) for p, q in ring]
        lo, mid, top = rim(0, 0), rim(0, h - b), rim(b, h)
        tris = []
        for i in range(8):
            j = (i + 1) % 8
            tris += [[lo[i], lo[j], mid[j]], [lo[i], mid[j], mid[i]], [mid[i], mid[j], top[j]], [mid[i], top[j], top[i]]]
        tris += [[top[0], top[k], top[k + 1]] for k in range(1, 7)]
        return self.solid(tris, (x, y + h / 2, z), colour)

    def prism(self, outline, y0, y1, colour, top=None, inset=1.0):
        """A convex floor plan [(x, z)] raised from y0 to y1, its top shrunk about the middle to `inset`."""
        mid = np.mean(outline, 0)
        up = [mid + (np.array(p) - mid) * inset for p in outline]
        lo, hi = [(p[0], y0, p[1]) for p in outline], [(p[0], y1, p[1]) for p in up]
        n, centre = len(outline), (mid[0], (y0 + y1) / 2, mid[1])
        sides = [t for i in range(n) for t in ([lo[i], lo[(i + 1) % n], hi[(i + 1) % n]], [lo[i], hi[(i + 1) % n], hi[i]])]
        self.solid(sides, centre, colour)
        return self.solid([[hi[0], hi[k], hi[k + 1]] for k in range(1, n - 1)], centre, top or colour)

    def dome(self, x, y, z, r, colour, h=None, sides=14, bands=4, ribs=None, drum=0.0):
        """A half ball standing on y, on a drum if asked, its sides in two tones if `ribs` is a colour."""
        h, sides = h or r, _round(sides)
        if drum:
            self.cyl(x, y, z, r, r, drum, ribs or colour, sides)
        curve = [(y + drum + h * math.sin(a), r * math.cos(a)) for a in np.linspace(0, math.pi / 2, bands + 1)]
        turn = np.arange(sides + 1) * 2 * math.pi / sides
        for k in range(sides):
            tris = []
            for (y0, r0), (y1, r1) in zip(curve, curve[1:]):
                a, b, c, d = [(x + rr * math.cos(t), yy, z + rr * math.sin(t))
                              for yy, rr, t in ((y0, r0, turn[k]), (y0, r0, turn[k + 1]), (y1, r1, turn[k + 1]), (y1, r1, turn[k]))]
                tris += [[a, b, c], [a, c, d]]
            self.solid(tris, (x, y + drum, z), ribs if ribs and k % 2 else colour)
        return self

    def tube(self, points, radii, colour, sides=6, flat=1.0):
        """A bent limb through `points`, one smooth skin; one radius, or one at each. `flat` narrows it along x."""
        radii = [radii] * len(points) if np.isscalar(radii) else radii
        pts, sides = np.array(points, float), _round(sides)
        way = np.gradient(pts, axis=0)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        u = np.cross(way[0], [0.31, 0.17, 0.94] if abs(way[0] @ [0.31, 0.17, 0.94]) < 0.9 else [0.0, 1.0, 0.0])
        turn = np.arange(sides) * 2 * math.pi / sides
        rims = []
        for p, w, r in zip(pts, way, radii):  # the ring is carried along, so the skin does not twist
            u = u - w * (u @ w)
            u /= max(np.linalg.norm(u), 1e-9)
            rims.append(p + (np.cos(turn)[:, None] * u + np.sin(turn)[:, None] * np.cross(w, u)) * r * [flat, 1, 1])
        out = Mesh()
        for k in range(len(pts) - 1):
            lo, hi = rims[k], rims[k + 1]
            skin = [t for i in range(sides) for j in [(i + 1) % sides] for t in ([lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]])]
            out.solid(skin, (pts[k] + pts[k + 1]) / 2, colour)
        for end, rim in ((0, rims[0]), (-1, rims[-1])):
            out.solid([[pts[end], rim[i], rim[(i + 1) % sides]] for i in range(sides)], pts[end] + way[end] * (1 if end == 0 else -1), colour)
        return self.tris(np.concatenate([t for t, _ in out.parts]), colour) if out.parts else self

    def plate(self, outline, z, depth, colour):
        """A flat shape in the x-y plane, `depth` thick, facing the road; a fan from its first point."""
        pts = np.array(outline, float)
        for front in (True, False):
            face = np.column_stack([pts, np.full(len(pts), z + (depth / 2 if front else -depth / 2))])
            self.solid([[face[0], face[k], face[k + 1]] for k in range(1, len(pts) - 1)],
                       (pts[:, 0].mean(), pts[:, 1].mean(), z), colour)
        rim = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            a, b, c, d = (x0, y0, z - depth / 2), (x1, y1, z - depth / 2), (x1, y1, z + depth / 2), (x0, y0, z + depth / 2)
            rim += [[a, b, c], [a, c, d]]
        return self.solid(rim, (pts[:, 0].mean(), pts[:, 1].mean(), z), colour)

    def rock(self, x, y, z, r, colour, squash=0.8, seed=1, top=None, rough=0.28, bands=4, sides=9):
        """An uneven stone standing on y, its upper faces in `top` (moss, snow, sunlit stone)."""
        rng, sides = rng_of(seed), _round(sides)
        turn = np.arange(sides) * 2 * math.pi / sides + rng.uniform(0, 1)
        rings = []
        for k in range(bands + 1):
            f = k / bands
            wide = r * (0.92 + 0.16 * math.sin(math.pi * min(f * 1.6, 1.0))) * math.cos(f * f * 1.35)
            k_ = wide * (1 + rng.uniform(-rough, rough * 0.6, sides))
            up = y + 2 * r * squash * f * (1 + rng.uniform(-0.12, 0.12, sides) * (0 < k))
            rings.append(np.stack([x + k_ * np.cos(turn), np.broadcast_to(up, sides), z + k_ * np.sin(turn)], 1))
        low, high = [], []
        for k in range(bands):
            for i in range(sides):
                j = (i + 1) % sides
                a, b, c, d = rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]
                (high if k >= bands - 2 else low).extend([[a, b, c], [a, c, d]] if (i + k) % 2 else [[a, b, d], [b, c, d]])
        cap = rings[-1].mean(0) + [0, r * squash * 0.08, 0]
        high += [[rings[-1][i], rings[-1][(i + 1) % sides], cap] for i in range(sides)]
        centre = (x, y + r * squash * 0.7, z)
        return self.solid(low, centre, colour).solid(high, centre, top or colour)

    def box(self, x, y, z, w, h, d, colour, yaw=0.0):
        """A box standing with its foot at y."""
        ca, sa = math.cos(yaw), math.sin(yaw)
        v = np.array([[x + ca * u * w / 2 + sa * t * d / 2, y + k * h, z - sa * u * w / 2 + ca * t * d / 2]
                      for k in (0, 1) for u, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        quads = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
        tris = [[v[a], v[b], v[c]] for q in quads for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
        return self.solid(tris, v.mean(0), colour)

    def rod(self, a, b, r0, r1, colour, sides=6):
        """A tapering stick from a to b, closed at both ends; r1 = 0 gives a cone."""
        sides = _round(sides)
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        u = np.cross(way, [0.31, 0.17, 0.94])
        u /= np.linalg.norm(u)
        v = np.cross(way, u)
        turn = np.arange(sides) * 2 * math.pi / sides
        rim = np.cos(turn)[:, None] * u + np.sin(turn)[:, None] * v
        lo, hi = a + rim * r0, b + rim * r1
        tris = []
        for i in range(sides):
            j = (i + 1) % sides
            tris += [[lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]], [a, lo[j], lo[i]], [b, hi[i], hi[j]]]
        return self.solid(tris, (a + b) / 2, colour)

    def cyl(self, x, y, z, r0, r1, h, colour, sides=8):
        return self.rod((x, y, z), (x, y + h, z), r0, r1, colour, sides)

    def rings(self, x, z, rings, colours, sides=8, rough=0.0, seed=1, squash=1.0):
        """A round shape from (height, radius) rings, bottom up; `colours`: one, or one for each band.
        `rough` makes the corners uneven; `squash` flattens it along z."""
        sides = _round(sides)
        rng = rng_of(seed)
        turn = np.arange(sides) * 2 * math.pi / sides
        pts = []
        for y, r in rings:
            wide = 1 + rng.uniform(-rough, rough, sides) if r > 0 else np.ones(sides)
            pts.append(np.stack([x + r * wide * np.cos(turn), np.full(sides, y), z + r * wide * np.sin(turn) * squash], 1))
        pick = lambda k: colours if isinstance(colours, str) else colours[k % len(colours)]
        for k in range(len(rings) - 1):
            lo, hi = pts[k], pts[k + 1]
            tris = []
            for i in range(sides):
                j = (i + 1) % sides
                tris += [[lo[i], hi[j], lo[j]], [lo[i], hi[i], hi[j]]]
            t = np.array(tris)
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            out = t.mean(1) - np.array([x, 0, z])
            out[:, 1] = 0
            flip = np.einsum("ij,ij->i", n, out) + 1e-6 * n[:, 1] < 0
            t[flip] = t[flip][:, [0, 2, 1]]
            self.tris(t[np.linalg.norm(n, axis=1) > 1e-9], pick(k))
        for k, up in ((0, -1), (len(rings) - 1, 1)):  # close the ends
            if rings[k][1] > 0:
                c = np.array([x, rings[k][0], z])
                tris = [[c, pts[k][i], pts[k][(i + 1) % sides]] for i in range(sides)]
                self.solid(tris, c - [0, up, 0], pick(max(k - 1, 0)))
        return self

    def ball(self, x, y, z, r, colour, sides=7, squash=1.0, rough=0.0, seed=1):
        """A ball about (x, y, z); `squash` is its height over its width."""
        h = r * squash
        rings = [(y - h, 0.0), (y - 0.6 * h, 0.8 * r), (y, r), (y + 0.6 * h, 0.8 * r), (y + h, 0.0)]
        return self.rings(x, z, rings, colour, sides, rough, seed)

    def quad(self, a, b, c, d, colour):
        """A flat face seen from both sides."""
        return self.tris([[a, b, c], [a, c, d], [a, c, b], [a, d, c]], colour)

    def roof(self, x, y, z, w, d, h, colour, hip=False):
        """A pitched roof, its ridge along x."""
        r = w / 2 - (min(d / 2, w / 2.5) if hip else 0.0)
        a, b, c, e = ((x - w / 2, y, z - d / 2), (x + w / 2, y, z - d / 2), (x + w / 2, y, z + d / 2),
                      (x - w / 2, y, z + d / 2))
        p, q = (x - r, y + h, z), (x + r, y + h, z)
        tris = [[a, p, q], [a, q, b], [c, q, p], [c, p, e], [a, e, p], [b, q, c], [a, b, c], [a, c, e]]
        return self.solid(tris, (x, y + h * 0.3, z), colour)

    def arch(self, x, y, z, span, rise, thick, depth, colour, steps=8, legs=0.0):
        """A round arch in the x-y plane: opening `span` wide whose crown is `legs + rise` up."""
        r = span / 2
        for i in range(steps):
            a0, a1 = math.pi * i / steps, math.pi * (i + 1) / steps
            pts = [(x + (r + k * thick) * math.cos(a), y + legs + (rise + k * thick) * math.sin(a))
                   for a, k in ((a0, 0), (a1, 0), (a1, 1), (a0, 1))]
            v = [(px, py, z + s * depth / 2) for s in (-1, 1) for px, py in pts]
            quads = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)]
            tris = [[v[i0], v[i1], v[i2]] for q in quads for i0, i1, i2 in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
            self.solid(tris, np.mean(v, 0), colour)
        if legs:
            for s in (-1, 1):
                self.box(x + s * (r + thick / 2), y, z, thick, legs, depth, colour)
        return self
