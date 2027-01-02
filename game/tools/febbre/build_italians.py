"""The Italian sports cars, built from the shapes in italian_specs.py on the shared car kit.

    blender --background --factory-startup --python tools/febbre/build_italians.py -- [ids] [--draft] [--render DIR]

Writes assets/models/car/<id>.glb with the node names every car uses (Body, Wheel_*, Caliper_*).

The body is a loft with flat, simple facets. Each end is then pressed against its own profile
(`nose` / `tail`), so it has a real face. Air intakes are cut into that face; lamps, strips and
vents are shallow solids laid on it, and those that turn a corner follow it (`Wrap`). The build
stops if a lamp ends up on top of the bonnet or boot.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
import car_kit as kit  # noqa: E402
from car_kit import MI, Curve, Y_AXLE_F, Y_AXLE_R, WHEELS, add_box, add_cylinder, loft, prism, rot_x  # noqa: E402
import italian_interior
import italian_wheels  # noqa: E402
from italian_shapes import bend  # noqa: E402
from italian_specs import CARS  # noqa: E402

# 1 for the normal models; 2 for the High preset's <id>_hi.glb (set while building that one)
HI = 1
DRAFT = False  # --draft: the normal models only, and misplaced lamps are reported without stopping

ARCH_R = {1: 0.405, -1: 0.405}  # of the front and the rear arch (set by `fit_arches`)
ARCH_LINE = []                  # the rear arch of a car whose arches are not round
ARCH_ZC = 0.31
WELL_X = 0.60

# every car runs the same grey wheel
RIM_GREY = "#666b73"


def materials(spec):
    kit.build_materials([
        ("Paint", spec["paint"], 0.35, 0.0, None, 0.0),
        ("Paint2", spec["paint"], 0.35, 0.0, None, 0.0),
        ("Trim", "#17171b", 0.7, 0.0, None, 0.0),
        ("Chrome", "#c9ccd6", 0.25, 0.8, None, 0.0),
        ("Glass", "#202c40", 0.08, 0.0, None, 0.0),
        ("Window", "#0d1117", 0.05, 0.0, None, 0.0),
        ("Seat", italian_interior.style(spec["id"])["colour"], 0.8, 0.0, None, 0.0),
        ("Dash", "#1b1b20", 0.9, 0.0, None, 0.0),
        ("Rubber", "#1d1b20", 0.9, 0.0, None, 0.0),
        ("Rim", RIM_GREY, 0.35, 0.3, None, 0.0),
        ("HeadLight", "#eef4ff", 0.15, 0.0, "#dfe8f4", 0.8),
        ("TailLight", "#e0131f", 0.3, 0.0, "#d0101c", 1.0),
        ("Accent", "#ff8a14", 0.45, 0.0, None, 0.0),
        ("Plate", "#2e2f34", 0.6, 0.0, None, 0.0),  # the dark grey of the lettered skin laid over it
    ])
    kit.MATERIALS[MI["Window"]].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.65


# where the body behind each wheel arch starts to be squeezed towards that end of the car
BEHIND_ARCH = {}
AXLES = {1: Y_AXLE_F, -1: Y_AXLE_R}


def fit_arches(spec):
    """Sets the wheel arches of the car being built."""
    ARCH_R[1], ARCH_R[-1] = spec.get("arch", (0.405, 0.405))
    ARCH_LINE[:] = spec.get("arch_line", [])
    for end, yw in AXLES.items():
        BEHIND_ARCH[end] = yw + end * (ARCH_R[end] + 0.02)


def arch_z(y):
    for end, yw in AXLES.items():
        d = y - yw
        if abs(d) < ARCH_R[end]:
            if end < 0 and ARCH_LINE:
                return along(ARCH_LINE, d)
            return ARCH_ZC + math.sqrt(ARCH_R[end] ** 2 - d * d)
    return -1.0


def arch_points(end, grow, n):
    """The edge of an arch from front to rear, `grow` metres outside the opening."""
    r = ARCH_R[end] + grow
    for k in range(n + 1):
        a = math.pi * k / n
        z = ARCH_ZC + r * math.sin(a)
        if end < 0 and ARCH_LINE:
            z = along(ARCH_LINE, (ARCH_R[end] - 1e-6) * math.cos(a)) + grow
        yield AXLES[end] + r * math.cos(a), z


def along(profile, z):
    """y of an end profile [(z, y)...] at height z, level beyond its ends."""
    if z <= profile[0][0]:
        return profile[0][1]
    for (z0, y0), (z1, y1) in zip(profile, profile[1:]):
        if z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return profile[-1][1]


class Shape:
    def __init__(self, spec):
        self.spec = spec
        self.width = spec["width"]
        self.sill = spec["sill"]
        self.nose_p, self.tail_p = spec["nose"], spec["tail"]
        self.nose = max(y for _, y in self.nose_p)
        self.tail = min(y for _, y in self.tail_p)
        self.nose_bottom = self.nose_p[0][0]
        self.tail_bottom = self.tail_p[0][0]
        lip_z, lip_y = self.nose_p[-1]
        keys = dict(spec["top"])
        # the belt line runs level past each end; the end profiles then trim it
        deck = spec["top"][0][1]
        keys[self.tail] = keys[self.tail + 0.25] = deck
        keys[lip_y - 0.02] = lip_z
        keys[self.nose] = lip_z
        self.top = Curve(sorted(keys.items()))
        self.wing = Curve(spec.get("wing", [(-3.0, 0.0), (3.0, 0.0)]))
        self.waist = Curve(spec["waist"])
        self.plan = Curve(spec.get("plan", [(-3.0, 1.0), (3.0, 1.0)]))
        self.bow = spec.get("bow", (0.10, 0.06))
        cabin = [y for y, _ in spec["roof"]]
        rear, front = min(cabin) - self.bow[1], max(cabin) + self.bow[0]
        # flat under the glass, or the lower edge of the screens would wave
        self.crown = Curve([(rear - 0.12, 0.014), (rear, 0.0), (front, 0.0), (front + 0.12, 0.014)])
        self.stretch = (spec["wheelbase"] - (Y_AXLE_F - Y_AXLE_R)) / 2
        if "round" in spec:  # the lines of bonnet and nose, each running straight on past the lip
            slope = (lip_z - spec["top"][-1][1]) / (lip_y - spec["top"][-1][0])
            self.bonnet = Curve(spec["top"] + [(lip_y, lip_z), (lip_y + 0.6, lip_z + 0.6 * slope)])
            (z0, y0), (z1, y1) = self.nose_p[-2:]
            lean = max((y1 - y0) / (z1 - z0), -1.0)  # steep enough to pass in front of the wings, which stand higher than the lip
            self.snout = Curve(self.nose_p + [(z1 + 0.3, y1 + 0.3 * lean)])
            self.moulded = {}
            self.crest = Curve(self.spec.get("crest", [(0.0, 0.0), (3.0, 0.0)]))
        # the top edge of each end, centre to shoulder, and the height of its lip
        self.edges = {1: (self.section(self.nose)[:4], lip_z), -1: (self.section(self.tail)[:4], deck)}

    def fit(self, y):
        """Where `y` of the spec ends up on the finished car. Specs are drawn on the kit's axles; each
        end then moves with its axle, wheel arch included, and the doors take up the difference."""
        return y + self.stretch * max(-1.0, min(1.0, y / 0.82))

    def end_of(self, y):
        """The end of the car `y` belongs to: 1 front or -1 rear, its tip, and where its squeeze starts."""
        end = 1 if y > 0 else -1
        return end, self.nose if y > 0 else self.tail, BEHIND_ARCH[end]

    def shoulder(self, y):
        """The rounded edge gets tighter towards the ends, which leaves room for the corner lamps."""
        full = self.spec["shoulder"]
        _, tip, start = self.end_of(y)
        t = min(1.0, max(0.0, (y - start) / (tip - start)) * 2)
        return full + (min(full, self.spec.get("edge", 0.045)) - full) * t

    def level(self, x, z, end):
        """The height to read an end's profile at: its lip follows the body's rounded top edge, which
        is lower towards the sides."""
        ref, lip = self.edges[end]
        top = lip
        for (x0, z0), (x1, z1) in zip(ref, ref[1:]):
            if abs(x) >= x0:
                top = z0 + (z1 - z0) * min(1.0, (abs(x) - x0) / (x1 - x0))
        if z >= top:
            return z + lip - top
        mid = lip - 0.30
        return z if z < mid else mid + (z - mid) * (lip - mid) / (top - mid)

    def face(self, x, z, end):
        """y of an end's face. Its corners never fall back into the wheel arch."""
        profile, sweep = (self.nose_p, "sweep_f") if end > 0 else (self.tail_p, "sweep_r")
        depth, power = self.spec[sweep]
        limit = BEHIND_ARCH[end] + end * 0.05
        # `out` is how far the face stands beyond that limit; the root lets it settle there softly
        out = (along(profile, self.level(x, z, end)) - limit) * end - depth * min(1.15, abs(x) / self.width) ** power
        return limit + end * (out + math.sqrt(out * out + 0.0016)) / 2

    def half(self, y):
        k = 1.0
        for d, reach, end in ((self.nose - y, 0.75, self.spec.get("nose_w", 0.90)),
                              (y - self.tail, 0.60, self.spec.get("tail_w", 0.93))):
            if d < reach:
                u = max(0.0, d / reach)
                k = min(k, end + (1 - end) * math.sqrt(1 - (1 - u) ** 2))
        return self.width * k * self.plan(y)

    def bottom(self, y):
        z = self.nose_bottom if y > Y_AXLE_F else self.tail_bottom if y < Y_AXLE_R else self.sill
        return max(z, arch_z(y))

    def floor(self, y):
        """The underside, level from the bottom of the nose to the bottom of the tail."""
        front, rear = Y_AXLE_F + ARCH_R[1], Y_AXLE_R - ARCH_R[-1]
        t = max(0.0, min(1.0, (front - y) / (front - rear)))
        return self.nose_bottom + (self.tail_bottom - self.nose_bottom) * t

    def pull(self, y, face):
        """Where a station at `y` goes when that end of the car stops at `face`: everything past the
        wheel arch is squeezed evenly, so the stations end up parallel to the end's own shape."""
        _, tip, start = self.end_of(y)
        if (y - start) * (tip - start) <= 0:
            return y
        return start + (y - start) * (face - start) / (tip - start)

    def width_at(self, y):
        """Half the width of the finished body at `y`: the squeeze moves its narrow end forward."""
        end, tip, start = self.end_of(y)
        corner = self.face(self.width, self.top(y) - 0.05, end)
        t = max(0.0, min(1.0, (y - start) / (corner - start)))
        return self.half(start + (tip - start) * t if t else y)

    def press(self, y, x, z):
        return Vector((x, self.pull(y, self.face(x, z, 1 if y > 0 else -1)), z))

    def flank(self, y, z):
        """Half the width of the rounded front at `y` and height `z`, as if the flank ran on upwards."""
        spec = self.spec
        near = max(0.0, 1 - abs(y - Y_AXLE_F) / 0.55)
        tuck = spec.get("tuck", 0.03) * (1 - near) - spec.get("flare", 0.02) * near
        w = self.width * self.plan(y) * (1 - 0.05 * kit.smoothstep(1.2, 2.4, y))
        rise = z - self.waist(y)
        if rise >= 0:
            return w - 0.35 * rise * rise / (rise + 0.08)
        return w - (tuck + spec.get("step", 0.0)) * min(1.0, -rise / 0.40) ** 1.3

    def outside(self, p):
        """How far a point stands outside the rounded front: bonnet, face and flank are three smooth
        surfaces, joined by true arcs."""
        nose_r, wing_r, dome = self.spec["round"]
        x, y, z = abs(p.x), p.y, p.z
        depth, power = self.spec["sweep_f"]
        drop = (0.022 + (dome - 0.022) * kit.smoothstep(0.8, 1.7, y)) * (x / self.width) ** 2
        drop -= self.crest(y) * kit.smoothstep(*self.spec.get("crest_at", (0.35, 0.80)), x / self.width)
        back = depth * min(1.15, x / self.width) ** power

        def face(h):  # its corners stay clear of the wheel arch
            r = ARCH_R[1] + 0.02
            limit = Y_AXLE_F + 0.05 + math.sqrt(max(0.0, r * r - max(0.0, h - ARCH_ZC) ** 2))
            out = self.snout(h + drop) - limit - back
            return limit + (out + math.sqrt(out * out + 0.0016)) / 2

        front = (y - face(z)) / math.hypot(1.0, (face(z + 0.005) - face(z - 0.005)) / 0.01, power * back / max(x, 0.1))
        top = (z + drop - self.bonnet(y)) / math.hypot(1.0, (self.bonnet(y + 0.005) - self.bonnet(y - 0.005)) / 0.01)

        def join(a, b, r):
            return math.hypot(max(0.0, a + r), max(0.0, b + r)) - r + min(0.0, max(a, b) + r)

        return join(join(top, x - self.flank(y, z), wing_r), front, nose_r)

    def mould(self, p):
        """Moves a point of the front onto the rounded shape, away from a point inside the car."""
        share = kit.smoothstep(0.80, 1.05, p.y) if "round" in self.spec else 0.0
        if not share:
            return p
        key = tuple(round(v, 5) for v in p)
        if key not in self.moulded:
            inner = Vector((p.x * 0.4, min(p.y, 1.2), min(p.z, 0.45)))
            low, high = 0.3, 1.8
            for _ in range(18):
                mid = (low + high) / 2
                if self.outside(inner.lerp(p, mid)) > 0:
                    high = mid
                else:
                    low = mid
            self.moulded[key] = p.lerp(inner.lerp(p, low), share)
        return self.moulded[key].copy()

    def station(self, y):
        """The cross section of a station, with its height read where its top centre ends up."""
        lip = self.nose_p[-1][1] if y > 0 else along(self.tail_p, self.spec["top"][0][1])
        return self.section(y, self.pull(y, lip))

    def section(self, y, y_top=None):
        """Right half of the cross section, from the top centre down to the floor's centre."""
        spec = self.spec
        y_top = y if y_top is None else y_top
        zt = self.top(y_top)
        w = self.half(y)
        floor = self.floor(y)
        zlow = min(self.bottom(y), zt - 0.10)
        rise = self.wing(y_top)
        wing = zt - 0.022 + rise
        zs = max(zt - self.shoulder(y_top) + rise, zlow + 0.06)
        near = max(0.0, 1 - min(abs(y - Y_AXLE_F), abs(y - Y_AXLE_R)) / 0.55)
        flare = spec.get("flare", 0.02) * near
        tuck = spec.get("tuck", 0.03) * (1 - near) - flare
        over = arch_z(y)
        if over > 0 and zs < over + 0.05:
            zs = over + 0.05
            wing = max(wing, over + 0.065)
            zlow = min(self.bottom(y), zs - 0.06)
        clad = min(max(spec.get("clad", 0.0), zlow + 0.025), zs - 0.055)
        fold = self.waist(y_top)
        fold = min(max(fold, clad + 0.035), zs - 0.015)
        step = spec.get("step", 0.0)  # how far the flank steps in under the waist fold
        crown = self.crown(y_top)
        return [(0.0, zt + crown), (0.50 * w, zt + crown * 0.6), (0.82 * w, wing), (0.955 * w, zs),
                (w, fold), (w - step, fold - 0.014), (w - step - tuck * 0.35, (fold + clad) / 2),
                (w - step * 0.5 - tuck * 0.8, clad), (w - tuck - 0.012, zlow + 0.012),
                (w - tuck - 0.045, zlow), (WELL_X, zlow), (WELL_X, floor), (0.0, floor)]

    def stations(self):
        ys = {self.nose, self.tail}
        y = self.tail + 0.03
        while y < self.nose - 0.02:
            ys.add(round(y, 3))
            near = min(y - self.tail, self.nose - y) < 0.45
            y += (0.032 if near else 0.075) / HI
        for end, yw in AXLES.items():
            for k in range(24 * HI + 1):
                ys.add(round(yw + ARCH_R[end] * math.cos(math.pi * k / (24 * HI)), 3))
        out = []
        for v in sorted(ys):
            if not out or v - out[-1] > 0.006 / HI:
                out.append(v)
        return list(reversed(out))


# how many pieces each segment of the cross section is cut into, so the ends can curve
CUTS = (2, 3, 3, 3, 1, 5, 2, 1, 1, 1, 1, 1)


def build_shell(sh, openings=True):
    cuts = [c * HI for c in CUTS]
    if "round" in sh.spec:
        cuts[-1] = 4 * HI  # the lower edge of the nose is a curve too
    seg = [j for j, c in enumerate(cuts) for _ in range(c)]

    def fine(prof, crown):
        out = []
        for j, c in enumerate(cuts):
            (x0, z0), (x1, z1) = prof[j], prof[j + 1]
            for k in range(c):
                t = k / c
                bulge = crown / 2 * math.sin(math.pi * t) if j < 3 else 0.0
                out.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t + bulge))
        return out + [prof[-1]]

    def mirrored(right):
        return [Vector((-p.x, p.y, p.z)) for p in reversed(right[1:-1])]

    rings, ends, ys = [], [], sh.stations()
    for y in ys:
        prof = fine(sh.station(y), sh.crown(y))
        right = [sh.press(y, x, z) for (x, z) in prof]
        ends.append(right)
        if rings:  # the inside of the wheel arches stays; their lip goes along with the flank
            lip = seg.index(8)
            shift = sh.mould(right[lip]) - right[lip]
            right = [sh.mould(p) for p in right[:lip + 1]] + [right[lip + 1] + shift] + right[lip + 2:]
        else:
            right = [sh.mould(p) for p in right]
        rings.append(right + mirrored(right))
    clad = "Trim" if sh.spec.get("clad") else "Paint"
    n_half = len(seg)

    def mat_fn(a, j):
        s = seg[j if j < n_half else 2 * n_half - 1 - j]
        if s >= 9:
            return "Trim"
        if s >= 7:
            return "Paint" if sh.spec.get("chin") and ys[a] > Y_AXLE_F else clad
        return "Paint"

    bm = bmesh.new()
    loft(bm, rings, closed=True, mat_fn=mat_fn)
    cap(bm, sh, ends[0] + mirrored(ends[0]), 1, sh.spec.get("cut_front", []) if openings else [])
    cap(bm, sh, ends[-1] + mirrored(ends[-1]), -1, sh.spec.get("cut_rear", []) if openings else [])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def scoop(bm, pts, depth, floor):
    """Presses the outline (y, z) on both flanks inwards by `depth` (front edge, rear edge), so a duct
    can start flush and end deep. Its rear wall is the black mouth."""
    y0, y1 = min(y for y, _ in pts), max(y for y, _ in pts)
    inner = [f for f in italian_interior.score(bm, pts, in_outline) if abs(f.calc_center_median().x) > 0.5]
    rim = [e for e in {e for f in inner for e in f.edges} if sum(f in inner for f in e.link_faces) == 1]
    edges = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in rim]
    inner = [f for f in bmesh.ops.split(bm, geom=inner)["geom"] if isinstance(f, bmesh.types.BMFace)]

    def sunk(p):
        t = (p.y - y0) / (y1 - y0)
        return p - Vector((math.copysign(depth[1] + (depth[0] - depth[1]) * t, p.x), 0.0, 0.0))

    for v in {v for f in inner for v in f.verts}:
        v.co = sunk(v.co)
    for f in inner:
        f.material_index = MI[floor]
    middle = Vector((0.0, (y0 + y1) / 2, (min(z for _, z in pts) + max(z for _, z in pts)) / 2))
    for a, b in edges:
        n = (b - a).cross(Vector((1.0, 0.0, 0.0))).normalized()
        if n.dot(middle - a) < 0:
            n = -n
        face_out(bm, [bm.verts.new(p) for p in (a, b, sunk(b), sunk(a))], "Rubber" if n.y > 0.5 else floor, n)


def in_outline(p, outline):
    c = False
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < ax + (bx - ax) * (p[1] - ay) / (by - ay):
            c = not c
    return c


def off_outline(p, outline):
    """Distance from a point to the nearest edge of an outline."""
    best = 9.0
    for a, b in zip(outline, outline[1:] + outline[:1]):
        d = b - a
        t = max(0.0, min(1.0, (p - a).dot(d) / max(d.length_squared, 1e-9)))
        best = min(best, (p - a - d * t).length)
    return best


def dense(outline, step):
    out = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        k = max(1, int((b - a).length / step))
        out += [a.lerp(b, j / k) for j in range(k)]
    return out


def cap(bm, sh, ring, end, cut_list):
    """Closes an end with a grid that follows that end's face. Each cut (outline, depth, mirrored)
    is an opening with walls and a dark floor `depth` behind the face."""
    flat = []
    for p in ring:
        q = Vector((p.x, p.z))
        if not flat or (q - flat[-1]).length > 2e-4:
            flat.append(q)
    if (flat[0] - flat[-1]).length <= 2e-4:
        flat.pop()
    holes = []
    for pts, depth, both in cut_list:
        for s in ((1, -1) if both else (1,)):
            holes.append((dense([Vector((x * s, z)) for x, z in pts], 0.05 / HI), depth))

    step = 0.075 / HI
    loops = [flat] + [h for h, _ in holes]
    pts, edges = [], []
    for loop in loops:
        n = len(loop)
        edges += [(len(pts) + i, len(pts) + (i + 1) % n) for i in range(n)]
        pts += loop
    top, bot = max(p.y for p in flat), min(p.y for p in flat)
    skirt = 0.0 if end > 0 and sh.spec.get("chin") else sh.spec.get("skirt", 0.0)
    levels = {round(z, 3) for z in [skirt] + [z for z, _ in (sh.nose_p if end > 0 else sh.tail_p)] if bot < z < top}
    z = bot + step / 2
    while z < top:
        if all(abs(z - lz) > 0.02 for lz in levels):
            levels.add(z)
        z += step
    for level in sorted(levels):
        x, row = -sh.width, None  # each row is one unbroken edge, so a fold in the profile stays straight
        while x < sh.width:
            z = level
            for _ in range(4):  # the height that reads as this level of the profile
                z += level - sh.level(x, z, end)
            p = Vector((x + 0.003, z))
            if in_outline(p, flat) and all(off_outline(p, loop) > 0.004 for loop in loops):
                pts.append(p)
                if row is not None:
                    edges.append((row, len(pts) - 1))
                row = len(pts) - 1
            else:
                row = None
            x += step
    res = delaunay_2d_cdt(pts, edges, [], 0, 1e-6)
    verts, sunk = {}, {}

    def corner(i, depth):
        table = sunk if depth else verts
        if (i, depth) not in table:
            p = res[0][i]
            q = sh.mould(Vector((p.x, sh.face(p.x, p.y, end), p.y)))
            table[i, depth] = bm.verts.new((q.x, q.y - end * depth, q.z))
        return table[i, depth]

    owner = {}
    for f in res[2]:
        c = sum((res[0][i] for i in f), Vector((0.0, 0.0))) / len(f)
        if not in_outline(c, flat):
            continue
        depth = next((d for h, d in holes if in_outline(c, h)), 0.0)
        face = bm.faces.new([corner(i, depth) for i in f])
        face.material_index = MI["Rubber" if depth else "Trim" if c.y < skirt else "Paint"]
        for a, b in zip(f, f[1:] + f[:1]):
            owner.setdefault((min(a, b), max(a, b)), []).append(depth)
    for (a, b), depths in owner.items():
        if len(depths) == 2 and depths[0] != depths[1]:
            d0, d1 = depths
            face = bm.faces.new([corner(a, d0), corner(b, d0), corner(b, d1), corner(a, d1)])
            face.material_index = MI["Trim"]


def belt_half(sh, y):
    """Half the width of the cabin where it meets the body."""
    ends = italian_interior.cabin_ends(sh.spec)
    front, rear = sh.spec.get("taper", (0.07, 0.07))
    w = min(sh.spec["cabin"][0], sh.width_at(y) - sh.spec.get("ledge", 0.045))
    # the feet of the pillars draw in, so the corners of the screens stay on the flat of the body
    return w - front * max(0.0, 1 - (max(ends) - y) / 0.30) ** 2 - rear * max(0.0, 1 - (y - min(ends)) / 0.30) ** 2


def side_windows(sh):
    """Outlines (y, z) of the side windows. They stop above the belt line: dipping below it, an edge
    would tear between cabin and body."""
    return [[(y, max(z, sh.top(y) + 0.032)) for y, z in
             (Vector(a).lerp(Vector(b), k / 5) for a, b in zip(win, win[1:] + win[:1]) for k in range(5))]
            for win in sh.spec["side"]]


MELT = 0.20  # height of the cabin over the belt line from which its shape is its own


def build_cabin(sh, body):
    """`body` is the closed body as a BVH tree: the feet of the pillars and screens melt into it."""
    spec = sh.spec

    def on_body(x, y):
        return body.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))[0].z

    pts = spec["roof"]
    roof = Curve(pts)
    y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts)
    rg, fg = spec["rglass"], spec["fglass"]
    peak = max(roof(y0 + (y1 - y0) * k / 40) - sh.top(y0 + (y1 - y0) * k / 40) for k in range(41))
    roof_w = spec["cabin"][1]
    ys = {y0, y1, rg, fg}
    y = y0 + 0.07
    while y < y1 - 0.03:
        ys.add(y)
        y += 0.045 / HI
    ys = sorted(ys, reverse=True)
    ys = [v for i, v in enumerate(ys) if i == 0 or ys[i - 1] - v > 0.01 / HI]
    bow_f, bow_r = sh.bow
    share, sill_y = spec.get("rscreen", (0.90, y0))
    glass_top = spec.get("rtop", rg)
    sails = Curve(spec["sails"]) if "sails" in spec else None
    pane = 5 if sails else 4  # the first strip of the cross section that is glass
    ys = sorted({*ys, sill_y, glass_top}, reverse=True)
    rings = []
    for y in ys:
        base = sh.top(y)
        zr = max(roof(y), base + 0.004)
        h = zr - base
        bw = belt_half(sh, y)
        ex = bw - max(0.0, bw - roof_w) * min(1.0, h / peak)
        # the lowest point sinks into the body under it, or a slit shows along the belt line
        foot = min(base - 0.045, on_body(bw, y) - 0.03)
        # the screens bulge outwards in the top view
        bow = bow_f * max(0.0, (y - fg) / (y1 - fg)) - bow_r * max(0.0, (rg - y) / (rg - y0))
        right = [(bw, foot), (bw, base - 0.01), (bw - (bw - ex) * 0.45, base + h * 0.45), (ex, base + h * 0.88),
                 (ex * (share if y <= rg else 0.90), zr - min(h, 0.012)), (ex * 0.5, zr + min(h * 0.2, 0.012)), (0.0, zr + min(h * 0.3, 0.02))]
        if sails:  # the pillars stay up, and everything between them drops to the glass and the lid
            inner = right[4][0] - 0.012
            low = [min(z, max(sails(y), on_body(x, y) + 0.012)) for x, z in ((inner, zr - 0.012), *right[5:])]
            right[5:] = [(inner, low[0]), (ex * 0.5, low[1]), (0.0, low[2])]
        ring = [Vector((x, y + bow * (1 - (x / bw) ** 2), z)) for x, z in right]
        if "bubbles" in spec:
            dome = spec["bubbles"] * max(0.0, 1 - ((y - (rg + fg) / 2) / (fg - rg)) ** 2)
            right[5], right[6] = (ex * 0.5, right[5][1] + dome), (0.0, right[6][1] - dome)
        # towards its ends the cabin takes the shape of the body under it, so no step is left there
        melt = max(0.0, 1 - h / MELT) ** 2
        for p in ring[1:]:
            p.z += (on_body(p.x, p.y) + 0.012 - base) * melt
        ring += [Vector((-p.x, p.y, p.z)) for p in reversed(ring[:-1])]
        rings.append(ring)
    n = len(rings[0])

    def mat_fn(a, j):
        ym = (ys[a] + ys[a + 1]) / 2
        if pane <= j <= n - 2 - pane and (ym > fg or sill_y < ym < glass_top):  # front and rear glass, between the pillars
            return "Window"
        return "Trim" if spec.get("visor") and ym > fg and 1 <= j <= n - 3 else "Paint"

    bm = bmesh.new()
    loft(bm, rings, closed=False, mat_fn=mat_fn)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges)
    for f in bm.faces:
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.dot(c - Vector((0.0, c.y, 0.55))) < 0.0:
            f.normal_flip()
    seal_glass(bm)
    # both ends run down into the body and are closed, or one sees in over its rounded shoulder
    down = Vector((0, 0, -0.05))
    closed = [(rings[0], Vector((0, 1, 0))), (rings[-1], Vector((0, -1, 0)))]
    if "open" in spec:  # only the windscreen, ending in a bar across its top
        bar = closed.pop()[0][4:-4]
        solid(bm, [[p + Vector((0.0, y, z)) for y, z in ((-0.022, -0.006), (-0.014, 0.006), (0.010, 0.004), (0.010, -0.026), (-0.014, -0.026))]
                   for p in bar], "Paint")
    for ring, out in closed:
        face_out(bm, [bm.verts.new(p) for p in ring], "Paint", out)
        for a, b in zip(ring, ring[1:]):
            face_out(bm, [bm.verts.new(p) for p in (a, b, b + down, a + down)], "Paint", out)
    return bm


def seal_glass(bm):
    """A rubber strip over every edge where the windscreen or rear window meets the paint."""
    glass = MI["Window"]
    strips = []
    for e in bm.edges:
        kinds = [f.material_index == glass for f in e.link_faces]
        if not any(kinds) or (len(kinds) == 2 and all(kinds)):
            continue
        a, b = e.verts[0].co.copy(), e.verts[1].co.copy()
        nrm = Vector((0.0, 0.0, 0.0))
        for f in e.link_faces:
            nrm += f.normal
        nrm.normalize()
        along = (b - a).normalized()
        side = nrm.cross(along).normalized() * 0.0095  # FRAME / 2
        a, b = a - along * 0.006, b + along * 0.006
        strips.append(([a - side, b - side, b + side, a + side], nrm))
    for quad, nrm in strips:
        f = bm.faces.new([bm.verts.new(p + nrm * 0.005) for p in quad])
        f.material_index = MI["Trim"]
        f.normal_update()
        if f.normal.dot(nrm) < 0.0:
            f.normal_flip()


# ---------------------------------------------------------------- parts laid on a face

def fill(points, step=0.022):
    """Triangulates a polygon with inner points, so it can bend over a curved surface."""
    points = list(points)
    pts = dense([Vector(p) for p in points], step)
    edges = [(i, (i + 1) % len(pts)) for i in range(len(pts))]

    us, vs = [p[0] for p in points], [p[1] for p in points]
    u = min(us) + step / 2
    while u < max(us):
        v = min(vs) + step / 2
        while v < max(vs):
            if in_outline((u, v), points):
                pts.append(Vector((u, v)))
            v += step
        u += step
    res = delaunay_2d_cdt(pts, edges, [list(range(len(edges)))], 1, 1e-5)
    return [(p.x, p.y) for p in res[0]], [tuple(f) for f in res[2]]


class Surface:
    """The finished body seen from one view; (a, b) are that view's coordinates."""

    def __init__(self, tree, view, side=1):
        self.tree, self.view, self.side = tree, view, side
        self.out = {"front": Vector((0, 1, 0)), "rear": Vector((0, -1, 0)), "top": Vector((0, 0, 1)),
                    "side": Vector((side, 0, 0))}[view]
        self.missed = self.flat = self.total = 0

    def hit(self, a, b):
        s = self.side
        origin = {"front": lambda: Vector((a * s, 4.0, b)), "rear": lambda: Vector((a * s, -4.0, b)),
                  "top": lambda: Vector((a * s, b, 4.0)), "side": lambda: Vector((3.0 * s, a, b))}[self.view]()
        loc, nrm, _, _ = self.tree.ray_cast(origin, -self.out, 10.0)
        self.total += 1
        if loc is None:
            self.missed += 1
            loc, nrm, _, _ = self.tree.find_nearest(origin - self.out * (3.0 if self.view != "side" else 2.2))
        elif abs(nrm.dot(self.out)) < 0.28:
            self.flat += 1
        return loc

    def normal(self, a, b):
        return self.out


class Wrap:
    """The body seen all round one end: (u, z), where u runs along the body from the centre line,
    so a lamp keeps its shape as it turns the corner."""

    def __init__(self, tree, sh, end, side=1):
        self.tree, self.side, self.view = tree, side, end + "_wrap"
        self.f = 1.0 if end == "front" else -1.0
        self.y_end = sh.nose if self.f > 0 else sh.tail
        self.paths = {}
        self.missed = self.flat = self.total = 0

    def path(self, z):
        if z not in self.paths:
            centre = Vector((0.0, self.y_end - self.f * 0.95, 0.0))
            run, far = [], 0.0
            for k in range(76):
                a = math.radians(1.5 * k)
                d = Vector((math.sin(a) * self.side, math.cos(a) * self.f, 0.0))
                # the outermost of three heights: a lamp is stiff and bridges a groove in the body
                hits = [self.tree.ray_cast(centre + d * 4.0 + Vector((0.0, 0.0, z + dz)), -d, 4.0)[3]
                        for dz in (-0.018, 0.0, 0.018)]
                if hits[1] is None:
                    continue
                loc = centre + d * (4.0 - min(h for h in hits if h is not None)) + Vector((0.0, 0.0, z))
                if run:
                    far += (loc - run[-1][1]).length
                run.append((far, loc))
            self.paths[z] = run
        return self.paths[z]

    def at(self, u, z):
        run = self.path(round(z, 3))
        for (u0, p0), (u1, p1) in zip(run, run[1:]):
            if u <= u1:
                return p0.lerp(p1, (u - u0) / max(u1 - u0, 1e-6))
        self.missed += 1
        return run[-1][1].copy()

    def hit(self, u, z):
        self.total += 1
        if self.normal(u, z).z > 0.88:
            self.flat += 1
        return self.at(u, z)

    def normal(self, u, z):
        along = self.at(u + 0.012, z) - self.at(max(0.0, u - 0.012), z)
        up = self.at(u, z + 0.012) - self.at(u, z - 0.012)
        n = along.cross(up).normalized()
        return n if n.y * self.f + n.x * self.side > 0 else -n


def face_out(bm, verts, mat, out):
    try:
        f = bm.faces.new(verts)
    except ValueError:
        return
    f.material_index = MI[mat]
    f.normal_update()
    if f.normal.dot(out) < 0.0:
        f.normal_flip()


def part(bm, surf, points, depth, mat, step=0.045):
    """A shallow solid: the polygon bent over the body, standing `depth` proud of it (or sunk in an
    opening when that is negative)."""
    verts2, faces = fill(points, step / HI)
    base, out, gone = [], [], set()
    for k, (a, b) in enumerate(verts2):
        before = surf.missed + surf.flat
        base.append(surf.hit(a, b))
        if surf.missed + surf.flat > before:
            gone.add(k)
        out.append(surf.normal(a, b))
    # on a flank, a window corner past the pillar would land on the windscreen: leave it off
    if surf.view == "side":
        faces = [f for f in faces if not gone.intersection(f)]
    top = [bm.verts.new(p + n * depth) for p, n in zip(base, out)]
    for idx in faces:
        face_out(bm, [top[i] for i in idx], mat, out[idx[0]])
    edges = {}
    for idx in faces:
        if mat == "Window":  # a pane: no edge to see through it
            continue
        for i, j in zip(idx, idx[1:] + idx[:1]):
            edges.setdefault((min(i, j), max(i, j)), []).append(next(k for k in idx if k not in (i, j)))
    low = {}
    for (i, j), third in edges.items():
        if len(third) != 1:
            continue
        for k in (i, j):
            if k not in low:
                low[k] = bm.verts.new(base[k] + out[k] * (min(depth, 0.0) - 0.030))
        away = (top[i].co + top[j].co) / 2 - top[third[0]].co
        face_out(bm, [top[i], top[j], low[j], low[i]], mat, away - out[i] * away.dot(out[i]))


def strip(bm, surf, points, width, depth, mat, arches=False, step=0.05, gaps=()):
    """A strip of `width` along a polyline, following the body but not over the outlines in `gaps`."""
    pts = [Vector(p) for p in points]
    line = []
    for a, b in zip(pts, pts[1:]):
        k = max(1, int((b - a).length / (step / HI)))
        line += [a.lerp(b, j / k) for j in range(k)]
    line.append(pts[-1])
    runs = [[]]
    for i, p in enumerate(line):
        if arches and p.y - width / 2 < arch_z(p.x) + 0.025 or any(in_outline(p, gap) for gap in gaps):
            runs.append([])
            continue
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        n = Vector((-t.y, t.x)) * width / 2
        a, b, out = surf.hit(*(p - n)), surf.hit(*(p + n)), surf.normal(*p)
        runs[-1].append((a - out * 0.008, a + out * depth, b + out * depth, b - out * 0.008))
    for run in runs:
        if len(run) > 1:
            solid(bm, run, mat)


def solid(bm, rings, mat):
    tmp = bmesh.new()
    loft(tmp, rings, closed=True, cap_start=True, cap_end=True, mat_fn=lambda a, j: mat, cap_mat=mat)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    me = bpy.data.meshes.new("tmp")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def band(bm, sh, tree, end, z0, z1, mat, depth):
    """A strip right round one end of the car, from one wheel arch to the other."""
    f = 1.0 if end == "front" else -1.0
    y_end = sh.nose if f > 0 else sh.tail
    arch = AXLES[f] + f * math.sqrt(max(0.0, (ARCH_R[f] + 0.02) ** 2 - (z0 - ARCH_ZC) ** 2))
    yc = y_end - f * 0.80
    reach = math.atan2(sh.width, max(0.05, (arch - yc) * f))
    n = 44 * HI
    rings = []
    for k in range(n + 1):
        a = -reach + 2 * reach * k / n
        d = Vector((math.sin(a), f * math.cos(a), 0.0))
        hits = []
        for z in (z0, z1):
            c = Vector((0.0, yc, z))
            loc, nrm, _, _ = tree.ray_cast(c + d * 4.0, -d, 5.0)
            if loc is None:
                break
            out = Vector((nrm.x, nrm.y, 0.0))
            out = out.normalized() if out.length > 0.2 else d
            if out.dot(d) < 0:
                out = -out
            hits.append((loc, out))
        if len(hits) < 2:
            continue
        (a0, o0), (a1, o1) = hits
        soft = min(0.012, (z1 - z0) * 0.3)
        rings.append((a0 - o0 * 0.010, a0 + o0 * depth * 0.6, a0 + o0 * depth + Vector((0, 0, soft)),
                      a1 + o1 * depth - Vector((0, 0, soft)), a1 + o1 * depth * 0.6, a1 - o1 * 0.010))
    solid(bm, rings, mat)


FRAME = 0.019  # width of every black line round the glass
LINE = 0.6     # every other dividing line, as a share of the width the car's spec gives it


def window(bm, surfs, pts, mat, depth):
    for s in surfs:
        part(bm, s, pts, depth, mat, 0.045)


def floor_under(pts, cut_list):
    """How deep the opening is that holds the whole outline; 0 for a part on the body itself."""
    for outline, depth, both in cut_list:
        loop = [Vector(p) for p in outline]
        points = [Vector((abs(x) if both else x, z)) for x, z in pts]
        if all(in_outline(p, loop) or off_outline(p, loop) < 0.008 for p in points):
            return depth
    return 0.0


def build_details(sh, bm, tree):
    """`tree` is the body without its openings, so every part has a surface to follow."""
    spec = sh.spec
    surround = "Chrome" if spec.get("chrome_glass") else "Trim"
    sides = [Surface(tree, "side", s) for s in (1, -1)]
    for pts in () if "open" in spec else side_windows(sh):
        window(bm, sides, pts, "Window", 0.021)
        # one black frame of one width all round, measured along the body
        for s in sides:
            strip(bm, s, pts + pts[:2], FRAME, 0.025, "Trim")
    for mat, width, depth, line in spec.get("lines", []):
        for s in sides:
            strip(bm, s, line, width * LINE, depth, mat, arches=True)
    for pts, mat, depth, _ in spec.get("side_parts", []):
        for s in sides:
            part(bm, s, pts, depth, mat)
    for end, z0, z1, mat, depth in spec.get("bands", []):
        # a narrow black band is a dividing line and is slimmed; a tall one is a bumper
        if mat == "Trim" and z1 - z0 <= 0.08:
            mid, half = (z0 + z1) / 2, (z1 - z0) / 2 * LINE
            z0, z1 = mid - half, mid + half
        band(bm, sh, tree, end, z0, z1, mat, depth)

    problems = []
    for key in ("front", "rear", "front_wrap", "rear_wrap", "top_parts"):
        for i, (pts, mat, depth, both) in enumerate(spec.get(key, [])):
            lamp = mat in ("HeadLight", "TailLight")
            if key == "top_parts" and lamp and not spec.get("bonnet_lamps"):
                problems.append(f"{key}[{i}] {mat} on top of the car")
            depth -= floor_under(pts, spec.get("cut_" + key, []))
            # a mirrored shape is drawn once on each side
            for s in ((1, -1) if both else (1,)):
                if key.endswith("_wrap"):
                    surf, step = Wrap(tree, sh, key.split("_")[0], s), 0.032
                else:
                    surf, step = Surface(tree, key.split("_")[0], s), 0.045
                part(bm, surf, pts, depth, mat, step)
                if key != "top_parts" and surf.missed + surf.flat > (0.0 if lamp else 0.06) * surf.total + 1:
                    mx = sum(p[0] for p in pts) / len(pts) * s
                    mz = sum(p[1] for p in pts) / len(pts)
                    problems.append(f"{key}[{i}] {mat} at ({mx:.2f}, {mz:.2f}) off={surf.missed} on_top={surf.flat}/{surf.total}")
    for view, line, both in spec.get("seams", []):
        if view == "top" and "round" in spec:
            line = bend(line)
        for s in ((1, -1) if both else (1,)):
            strip(bm, Surface(tree, view, s), line, 0.008, 0.005, "Trim", step=0.02)
    if problems:
        report = "[placement] " + spec["id"] + ": " + "; ".join(problems)
        if not DRAFT:
            raise SystemExit(report)
        print(report, flush=True)
    if spec.get("arch_lip"):
        for s in sides:
            for end in AXLES:
                strip(bm, s, list(arch_points(end, 0.022, 24))[1:-1], 0.030, spec["arch_lip"], "Paint")

    # door handles and shut lines
    cowl = spec["roof"][-1]
    # shut lines front to back; four-door cars list three
    doors = spec.get("doors") or (cowl[0] - 0.12, cowl[0] - 1.20)
    ducts = [pts for pts, _, _ in spec.get("cut_side", [])]
    for s in sides:
        for line in spec.get("shuts") or [[(y, sh.top(y) - 0.075), (y - 0.02, sh.sill + 0.12)] for y in doors]:
            strip(bm, s, line, 0.008, 0.005, "Trim", step=0.02, gaps=ducts)
        for y in doors[1:] if spec.get("handles", True) else ():
            z, fold = sh.top(y + 0.18) - 0.15, sh.waist(y + 0.18)
            if abs(z - fold) < 0.045:  # a handle across the fold would sink into it
                z = fold + 0.045
            part(bm, s, [(y + 0.09, z - 0.022), (y + 0.27, z - 0.022), (y + 0.27, z + 0.022), (y + 0.09, z + 0.022)],
                 0.008, "Trim", 0.02)
            part(bm, s, [(y + 0.11, z - 0.010), (y + 0.25, z - 0.010), (y + 0.25, z + 0.012), (y + 0.11, z + 0.012)],
                 0.020, surround if surround == "Chrome" else "Paint", 0.02)
    extras(sh, bm, tree, cowl)


def pod(bm, sx, y, z, mat):
    """A door mirror: rounded shell, bright glass at the back, a stalk."""
    rings = [[Vector((sx + u, y + dy, z + v)) for u, v in kit.rounded_rect(w, h, h * 0.35, 3)]
             for dy, w, h in ((0.055, 0.10, 0.055), (0.030, 0.155, 0.095), (-0.050, 0.165, 0.102))]
    solid(bm, rings, mat)
    glass = kit.rounded_rect(0.142, 0.078, 0.025, 3)
    solid(bm, [[Vector((sx + u, y + dy, z + v)) for u, v in glass] for dy in (-0.047, -0.053)], "Chrome")


def humps(sections):
    """The fairings behind the seats of an open car, one each side: (y, x, half width, top, bottom)."""
    bm = bmesh.new()
    arc = [math.pi * k / (12 * HI) for k in range(12 * HI + 1)]
    for s in (1, -1):
        solid(bm, [[Vector((s * x + math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)) * w, y, low + (top - low) * math.sin(a) ** 0.7))
                    for a in arc] for y, x, w, top, low in sections], "Paint")
    return bm


def rear_wing(bm, up, path, chord, thick, mat, legs=(), lamp=0.0):
    """A wing along `path`, its right half as (x, y, z) of the leading edge from the centre out. A path
    that starts beside the centre line makes two wings."""
    right = [Vector(p) for p in path]
    left = [Vector((-x, y, z)) for x, y, z in reversed(path) if x > 0]
    foil = ((0.0, -0.3), (0.0, 0.3), (-0.35, 0.5), (-1.0, 0.25), (-1.0, -0.05), (-0.35, -0.5))
    for line in (left, right) if path[0][0] > 0 else (left + right,):
        solid(bm, [[p + Vector((0.0, a * chord, b * thick)) for a, b in foil] for p in line], mat)
    for x, y, z in legs:
        for s in (1, -1):
            foot = up.hit(s * x, y).z - 0.02
            add_box(bm, (0.05, chord * 0.55, z - foot), (s * x, y, (z + foot) / 2), mat)
    if lamp:
        x, y, z = path[0]
        add_box(bm, (lamp, 0.02, thick * 0.6), (0.0, y - chord - 0.004, z + thick * 0.1), "TailLight")


def popup(bm, up, s, x0, x1, hinge, front0, front1, top):
    """A raised lamp lid, open at the front: painted lid, black box under it, a square lamp inside.
    `front0` and `front1` are the y of its front edge at `x0` and `x1`, `top` the height there."""
    back = up.hit(s * (x0 + x1) / 2, hinge).z

    def slab(a, b, drop, low, mat, y=0.0):
        """From the hinge to the front edge, between `drop` and `low` under the lid."""
        solid(bm, [[Vector((s * x, hinge, back - drop)), Vector((s * x, f + y, top - drop)),
                    Vector((s * x, f + y, top - low)), Vector((s * x, hinge, back - low))]
                   for x, f in ((a, front0), (b, front1))], mat)

    slab(x0, x1, 0.0, 0.016, "Paint", 0.020)
    slab(x0 + 0.008, x1 - 0.008, 0.012, 0.200, "Rubber", -0.050)
    for inset, y, mat in ((0.0, -0.040, "Chrome"), (0.010, -0.034, "HeadLight")):
        slab(x0 + 0.060 + inset, x1 - 0.020 - inset, 0.022 + inset, 0.130 - inset, mat, y)


def extras(sh, bm, tree, cowl):
    spec = sh.spec
    for s in (1, -1):
        if "mirror_at" in spec:
            foot, head = (Vector((s * x, y, z)) for x, y, z in spec["mirror_at"])
            solid(bm, [[p + Vector((u, v, 0.0)) for u, v in kit.circle(0.014, 8)] for p in (foot, head)], "Trim")
            pod(bm, *head, spec.get("mirror", "Paint"))
            continue
        y = cowl[0] - 0.22
        z = sh.top(y) + 0.090
        x = min(spec["cabin"][0], sh.half(y) - 0.045) + 0.10
        add_box(bm, (0.15, 0.045, 0.030), (s * (x - 0.07), y, z - 0.055), "Trim")
        pod(bm, s * (x + 0.02), y, z, spec.get("mirror", "Paint"))
    up = Surface(tree, "top")
    # wheel well liners
    for end in AXLES:
        for s in (1, -1):
            pts = list(arch_points(end, 0.005, 12))
            prism(bm, pts, 0.01, lambda u, v, w, s=s: Vector((s * (WELL_X + 0.006 + w), u, v)), "Trim")
    for x, r, *height in spec.get("exhaust", []):
        z = height[0] if height else sh.tail_bottom + 0.02
        y = sh.face(x, z, -1)
        print("EXHAUST", x, round(z, 3), round(-sh.fit(y - 0.05), 3))
        for dy, rad, depth, mat in ((0.07, r, 0.22, "Chrome"), (-0.042, r * 0.72, 0.008, "Rubber")):
            m = Matrix.Translation((x, y + dy, z)) @ rot_x(math.pi / 2).to_4x4()
            add_cylinder(bm, rad, depth, 14 * HI, mat, m)
    for key in ("wing_rear", "wing_cowl"):
        if spec.get(key):
            rear_wing(bm, up, **spec[key])
    if spec.get("rails"):
        y0, y1, x = spec["rails"]
        for s in (1, -1):
            run = [(y0 + (y1 - y0) * k / 14, up.hit(s * x, y0 + (y1 - y0) * k / 14).z) for k in range(15)]
            rings = []
            for k, (y, z) in enumerate(run):
                lift = 0.055 if 0 < k < 14 else 0.004
                rings.append([Vector((s * x - 0.022, y, z + lift - 0.018)), Vector((s * x + 0.022, y, z + lift - 0.018)),
                              Vector((s * x + 0.022, y, z + lift + 0.014)), Vector((s * x - 0.022, y, z + lift + 0.014))])
            solid(bm, rings, "Trim")
            for k in (1, 7, 13):
                y, z = run[k]
                add_box(bm, (0.035, 0.07, 0.07), (s * x, y, z + 0.02), "Trim")
    for s in (1, -1):
        if spec.get("fins"):
            solid(bm, [[Vector((s * (x + u), y, z)) for u, y in ((-t / 2, y0), (t / 2, y0), (t / 2, y1), (-t / 2, y1))]
                       for z, x, y0, y1, t in spec["fins"]], "Paint")
        if spec.get("buttresses"):
            solid(bm, [[Vector((s * (x + u), y, z)) for u, z in ((-0.037, low), (0.037, low), (0.037, top), (-0.037, top))]
                       for y, x, top, low in spec["buttresses"]], "Paint")
        if spec.get("popup"):
            popup(bm, up, s, *spec["popup"])


# ---------------------------------------------------------------- assembly

def shape_of(cid):
    spec = dict(CARS[cid], id=cid)
    fit_arches(spec)
    return Shape(spec)


def build(cid):
    sh = shape_of(cid)
    spec = sh.spec
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials(spec)

    def half(y):
        return belt_half(sh, y)

    shell = build_shell(sh)
    for pts, depth, floor in spec.get("cut_side", []):
        scoop(shell, pts, depth, floor)
    italian_interior.hollow(shell, sh, half)
    shell = kit.finalize(shell, "Body", smooth_angle=55.0, recalc=False)
    whole = build_shell(sh, openings=False)  # the closed body, for the cabin and the parts to lie on
    cabin = build_cabin(sh, BVHTree.FromBMesh(whole))
    skin = bpy.data.meshes.new("skin")
    cabin.to_mesh(skin)
    whole.from_mesh(skin)
    others = []
    if spec.get("humps"):
        back = humps(spec["humps"])
        back.to_mesh(skin)
        whole.from_mesh(skin)
        others.append(kit.finalize(back, "Body_Humps", smooth_angle=42.0, recalc=False))
    italian_interior.cut_windows(cabin, side_windows(sh), in_outline)
    italian_interior.line(cabin, sh)
    cab = kit.finalize(cabin, "Body_Cabin", smooth_angle=42.0, recalc=False)
    bm = bmesh.new()
    build_details(sh, bm, BVHTree.FromBMesh(whole))
    whole.free()
    others += [cab, kit.finalize(italian_interior.fittings(sh, half), "Body_Interior", smooth_angle=50.0, recalc=False)]
    others.append(kit.finalize(bm, "Body_Details", smooth_angle=32.0, recalc=False))
    body = kit.join_objects(shell, others, "Body")
    for v in body.data.vertices:
        v.co.y = sh.fit(v.co.y)

    at = italian_interior.places(sh)["wheel"]
    steering = kit.finalize(italian_interior.steering_wheel(italian_interior.style(cid)["spokes"]), "SteeringWheel", smooth_angle=50.0)
    steering.matrix_world = italian_interior.wheel_plane(sh.fit(at[0]), at[1])
    steering.parent = body
    objs = [body, steering]
    spokes = italian_wheels.spokes(spec["wheel"])
    track = dict(zip("FR", spec.get("track", (kit.TRACK_X, kit.TRACK_X))))  # by the first letter of the wheel
    tyre = dict(zip("FR", spec.get("tyre", ())))
    sides = {key: 1 if c.x > 0 else -1 for key, c in WHEELS.items()}
    centres = {key: Vector((sides[key] * track[key[0]], sh.fit(c.y), c.z)) for key, c in WHEELS.items()}
    for key, c in centres.items():
        objs.append(kit.build_wheel("Wheel_" + key, c, sides[key], spokes=spokes))
        if tyre:
            kit.widen(objs[-1], sides[key], tyre[key[0]])
    for key, c in centres.items():
        objs.append(kit.build_caliper("Caliper_" + key, c, sides[key]))
    return sh, objs


# ---------------------------------------------------------------- previews

# name: (camera, target, lens); the two "lamps" views are close-ups of a corner
VIEWS = {
    "front": ((0.0, 9.0, 0.9), (0.0, 0.0, 0.70), 92),
    "rear": ((0.0, -9.0, 0.9), (0.0, 0.0, 0.70), 92),
    "side": ((9.0, 0.0, 0.75), (0.0, 0.0, 0.62), 62),
    "top": ((0.0, 0.01, 10.0), (0.0, 0.0, 0.0), 45),
    "front34": ((5.2, 6.2, 1.5), (0.0, 0.0, 0.55), 62),
    "rear34": ((-5.0, -6.4, 1.6), (0.0, 0.0, 0.55), 62),
    "front34_high": ((-4.4, 5.6, 4.2), (0.0, 0.0, 0.45), 62),
    "rear34_high": ((4.4, -5.6, 4.2), (0.0, 0.0, 0.45), 62),
    "lamps_front": ((2.2, 5.0, 1.15), (0.35, 1.9, 0.55), 80),
    "lamps_rear": ((-2.2, -5.0, 1.3), (-0.35, -1.9, 0.72), 80),
}
# drawn again as bare shiny metal, where every dent shows
CLAY = ("front", "front34", "front34_high", "rear34", "lamps_front", "side")


def render(cid, folder):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = 1200, 750
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.9
    sh = scene.display.shading
    sh.show_object_outline = True
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.62, 0.66, 0.70)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for name, (loc, target, lens) in VIEWS.items():
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sh.light, sh.color_type = "STUDIO", "MATERIAL"
        scene.render.filepath = os.path.join(folder, f"{cid}_{name}.png")
        bpy.ops.render.render(write_still=True)
        if name in CLAY:
            sh.light, sh.color_type = "MATCAP", "SINGLE"
            sh.studio_light = "metal_shiny.exr"
            scene.render.filepath = os.path.join(folder, f"{cid}_{name}_clay.png")
            bpy.ops.render.render(write_still=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    folder = None
    if "--render" in args:
        i = args.index("--render")
        folder = args[i + 1]
        args = args[:i] + args[i + 2:]
    global HI, DRAFT
    DRAFT = "--draft" in args
    args = [a for a in args if a != "--draft"]
    for cid in args or list(CARS):
        for HI, tag in ((1, ""), (2, "_hi"))[:1 if DRAFT else 2]:
            kit.WHEEL_SEGS = 48 * HI
            italian_wheels.HI = HI
            sh, objs = build(cid)
            kit.export(objs, os.path.join(kit.ROOT, "assets", "models", "car", cid + tag + ".glb"))
            tris = sum(kit.tri_count(o) for o in objs)
            print(f"[built] {cid}{tag} tris={tris} length={sh.fit(sh.nose) - sh.fit(sh.tail):.2f} sill={sh.sill:.2f}", flush=True)
            if folder:
                render(cid + tag, folder)


if __name__ == "__main__":
    main()
