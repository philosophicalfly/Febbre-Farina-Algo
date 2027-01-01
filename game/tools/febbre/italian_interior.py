"""What is seen through the windows of the Italian cars: seats, dashboard, wheel, lining.
Each car gets its own mix of seat shape and upholstery, always the same one for the same car; the
game then picks a new upholstery colour for every car on the track (scripts/fx/car_look.gd)."""
import math
import os
import random
import sys

import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender"))
import car_kit as kit

UPHOLSTERY = ("#9a6a3c", "#c2b08a", "#7d1f22", "#5d6470", "#2f4668", "#3a3a40")  # keep in step with car_look.gd
# shoulder width, waist width, depth of the side bolsters, headrest apart from the backrest
SEATS = ((0.50, 0.42, 0.050, True), (0.46, 0.46, 0.015, True), (0.52, 0.40, 0.070, False))
DRIVER = -0.36  # left-hand drive
FLOOR = 0.42
LOW = 0.29  # from the roof to the headrests: the driver's head is seen over them from behind
WHEEL_R = 0.175
WHEEL_TILT = math.radians(68)
REACH = (0.46, 0.52)  # from the seat to the steering wheel, for arms that are neither folded nor stretched


def places(sh):
    """Where somebody sits at the wheel: "seat" (y of the front seats), "cushion" (height of its top), "roof" (height
    over the head), "wheel" (y, z of its hub) and "pedals" (y)."""
    spec, roof = sh.spec, kit.Curve(sh.spec["roof"])
    cowl = spec["roof"][-1][0]
    seat_y = min(spec["doors"][1] + 0.20, cowl - 0.58 - REACH[0])
    over = 1.20 if "open" in spec else roof(seat_y)
    return {"seat": seat_y, "cushion": min(0.58, max(0.50, over - 0.79)), "roof": over,
            "wheel": (min(cowl - 0.58, seat_y + REACH[1]), sh.top(cowl - 0.40) + 0.005), "pedals": cowl - 0.12}


def style(cid):
    rng = random.Random(cid)
    return {"colour": rng.choice(UPHOLSTERY), "seat": rng.choice(SEATS), "spokes": rng.choice((2, 3, 4)),
            "striped": rng.random() < 0.5}


def slab(bm, sections, mat):
    """A solid through rounded rectangles, each `(centre, width, depth)`, stacked upwards."""
    rings = [[Vector((c[0] + u, c[1] + v, c[2])) for u, v in kit.rounded_rect(w, d, min(w, d) * 0.35, 1)]
             for c, w, d in sections]
    kit.loft(bm, rings, closed=True, cap_start=True, cap_end=True, mat_fn=lambda a, j: mat, cap_mat=mat)


def backrest(y, z):
    """Where the backrest of a front seat at `y` is at height `z` (its middle)."""
    return y - (z - 0.55) * 0.28


def seat(bm, x, y, top, cushion, look):
    """A front seat: cushion, leaning backrest with bolsters, headrest. `top` is the headrest's height, `cushion` the cushion's."""
    wide, waist, bolster, loose = look["seat"]
    shoulder = top - 0.19

    def at(z, dy=0.0):
        return (x, backrest(y, z) + dy, z)

    slab(bm, [((x, y + 0.24, cushion - 0.12), waist + 0.06, 0.52), ((x, y + 0.24, cushion), waist + 0.04, 0.50)], "Seat")
    slab(bm, [(at(0.50), waist, 0.13), (at(shoulder - 0.20), wide, 0.13), (at(shoulder), wide - 0.10, 0.09)], "Seat")
    for s in (1, -1):
        slab(bm, [((at(z, 0.05)[0] + s * (w / 2 - 0.035), *at(z, 0.05)[1:]), 0.07, 0.05 + 2 * bolster)
                  for z, w in ((0.55, waist), (shoulder - 0.18, wide), (shoulder - 0.06, wide - 0.06))], "Seat")
    if look["striped"]:
        slab(bm, [(at(z, 0.055), 0.20, 0.03) for z in (0.58, shoulder - 0.03)], "Dash")
    head = 0.25 if loose else 0.30
    slab(bm, [(at(shoulder + (0.035 if loose else -0.02)), head, 0.08), (at(top - 0.03), head, 0.09),
              (at(top), head - 0.06, 0.05)], "Seat")
    if loose:
        for s in (1, -1):
            slab(bm, [((at(z)[0] + s * 0.06, *at(z)[1:]), 0.014, 0.014) for z in (shoulder - 0.02, shoulder + 0.05)], "Chrome")


def bench(bm, y, top, half):
    """The rear seat: one backrest across the car and two headrests."""
    slab(bm, [((0, y + 0.20, 0.44), 2 * half, 0.46), ((0, y + 0.20, 0.58), 2 * half, 0.44)], "Seat")
    slab(bm, [((0, y, 0.50), 2 * half, 0.12), ((0, y - 0.10, top - 0.13), 2 * half, 0.12), ((0, y - 0.11, top - 0.10), 2 * half - 0.08, 0.08)], "Seat")
    for s in (1, -1):
        slab(bm, [((s * half * 0.55, y - 0.11, top - 0.11), 0.24, 0.07), ((s * half * 0.55, y - 0.12, top), 0.20, 0.06)], "Seat")


def wheel_plane(y, z):
    """The steering wheel's own axes: x to the right, y up its face and away from the driver, z towards them."""
    return Matrix.Translation((DRIVER, y, z)) @ kit.rot_x(WHEEL_TILT).to_4x4()


def steering_wheel(spokes):
    """The wheel as a part of its own, for the driver to turn: lying flat round its hub, z towards the driver."""
    bm = bmesh.new()
    n, rim = 28, []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        d = Vector((math.cos(a), math.sin(a), 0.0))
        tube = [(math.cos(u), math.sin(u)) for u in (math.pi / 3 * i for i in range(6))]
        rim.append([d * (WHEEL_R + 0.013 * u) + Vector((0, 0, 0.013 * v)) for u, v in tube])
    kit.loft(bm, rim, closed=True, mat_fn=lambda a, j: "Dash")
    for k in range(spokes):
        turn = Matrix.Rotation(math.pi * (1.5 + 2 * k / spokes), 4, "Z")
        kit.add_box(bm, (WHEEL_R, 0.026, 0.008), (0, 0, 0), "Chrome", turn @ Matrix.Translation((WHEEL_R / 2, 0, -0.004)))
    kit.add_cylinder(bm, 0.042, 0.03, 16, "Dash", Matrix())
    return bm


def cabin_ends(spec):
    """Where the cabin ends, rear and front. An open car's goes on behind its windscreen."""
    ys = [y for y, _ in spec["roof"]]
    return spec.get("open", min(ys)), max(ys)


def fittings(sh, half):
    """Seats, dashboard and wheel, placed by the car's doors, roof and belt line."""
    spec, look = sh.spec, style(sh.spec["id"])
    bm = bmesh.new()
    cowl, doors = spec["roof"][-1][0], spec["doors"]
    roof = kit.Curve(spec["roof"])
    belt = sh.top(cowl - 0.40)

    at = places(sh)
    front = at["seat"]
    for x in (DRIVER, -DRIVER):
        seat(bm, x, front, spec["humps"][0][3] - 0.02 if "open" in spec else roof(front - 0.15) - LOW, at["cushion"], look)
    back = doors[2] + 0.12 if len(doors) > 2 else doors[1] - 0.52
    if spec.get("seats") != 2 and back > cabin_ends(spec)[0] + 0.45:
        bench(bm, back, min(roof(back - 0.12) - 0.22, 1.00), 0.58)
    if "bulkhead" in spec:
        y = spec["bulkhead"]
        slab(bm, [((0, y, FLOOR), 1.50, 0.03), ((0, y, sh.top(y)), 1.46, 0.03), ((0, y, roof(y) - 0.045), 1.02, 0.03)], "Dash")

    # the dashboard runs into the base of the windscreen, with a hood over the dials
    wide = 2 * min(half(cowl - 0.35), 0.76) - 0.06
    slab(bm, [((0, cowl - 0.33, FLOOR + 0.1), wide, 0.24), ((0, cowl - 0.32, belt - 0.02), wide, 0.34),
              ((0, cowl - 0.29, belt + 0.025), wide - 0.06, 0.26)], "Dash")
    slab(bm, [((DRIVER, cowl - 0.40, belt - 0.02), 0.36, 0.20), ((DRIVER, cowl - 0.38, belt + 0.065), 0.30, 0.12)], "Dash")
    slab(bm, [((0, cowl - 0.52, FLOOR), 0.20, 0.60), ((0, cowl - 0.50, belt - 0.16), 0.17, 0.44)], "Dash")
    column = cowl - 0.42 - at["wheel"][0]
    kit.add_cylinder(bm, 0.032, column, 10, "Dash", wheel_plane(*at["wheel"]) @ Matrix.Translation((0, 0, -column / 2 - 0.01)))
    y = spec["fglass"] + 0.10
    kit.add_box(bm, (0.20, 0.025, 0.055), (0, y, roof(y) - 0.085), "Dash")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hollow(bm, sh, half):
    """Opens the top of the body under the cabin and drops a dark tub into the hole. What is left of
    the metal under the glass becomes the parcel shelf and the tops of the door cards."""
    spec = sh.spec
    y0, y1 = cabin_ends(spec)
    tub = (y0 if "open" in spec else max(y0 + 0.30, -0.84), y1 - 0.20)
    gone = []

    def under_glass(p):
        w = half(p.y)
        bulge = max(0.0, 1 - (p.x / w) ** 2)
        return abs(p.x) < w - 0.01 and y0 + 0.025 - sh.bow[1] * bulge < p.y < y1 + sh.bow[0] * bulge

    for f in bm.faces:
        f.normal_update()
        c = f.calc_center_median()
        if abs(f.normal.z) < 0.6 or c.z < sh.top(c.y) - 0.06 or not y0 - sh.bow[1] < c.y < y1 + sh.bow[0]:
            continue
        if all(under_glass(v.co) for v in f.verts):
            f.material_index = kit.MI["Dash"]
            if abs(c.x) < 0.66 and tub[0] < c.y < tub[1]:
                gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    # five sides of a box, seen from inside
    lid = sh.top((tub[0] + tub[1]) / 2) - 0.03
    lo, hi = (-0.72, tub[0] - 0.05), (0.72, tub[1] + 0.05)
    corners = [Vector((x, y, z)) for z in (FLOOR, lid) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
    v = [bm.verts.new(c) for c in corners]
    faces = [bm.faces.new([v[0], v[1], v[2], v[3]])]
    faces += [bm.faces.new([v[i], v[(i + 1) % 4], v[(i + 1) % 4 + 4], v[i + 4]]) for i in range(4)]
    middle = Vector((0, (lo[1] + hi[1]) / 2, lid))
    for f in faces:
        f.material_index = kit.MI["Dash"]
        f.normal_update()
        if f.normal.dot(middle - f.calc_center_median()) < 0:
            f.normal_flip()


def score(bm, pts, inside):
    """Cuts an outline (y, z) into the faces of both flanks, without opening them, and gives those within."""
    for (ay, az), (by, bz) in zip(pts, pts[1:] + pts[:1]):
        low, high = (min(ay, by), min(az, bz)), (max(ay, by), max(az, bz))
        near = []
        for f in bm.faces:
            ys, zs = [v.co.y for v in f.verts], [v.co.z for v in f.verts]
            if abs(f.normal.x) > 0.3 and max(ys) >= low[0] and min(ys) <= high[0] and max(zs) >= low[1] and min(zs) <= high[1]:
                near.append(f)
        geom = near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, ay, az), plane_no=(0, az - bz, by - ay))
    return [f for f in bm.faces if abs(f.normal.x) > 0.3 and inside(f.calc_center_median().yz, pts)]


def cut_windows(bm, outlines, inside):
    """Real openings in the cabin's flanks, one per side window outline (y, z)."""
    for pts in outlines:
        bmesh.ops.delete(bm, geom=score(bm, pts, inside), context="FACES")


def line(bm, sh):
    """The dark lining: every painted face of the cabin once more, just inside and facing in. It leaves
    out the foot of the rear pillars, which is too thin to hold it."""
    rear = min(y for y, _ in sh.spec["roof"])

    def thin(c):
        return c.y < rear + 0.03 and c.z < sh.top(c.y) + 0.04

    skin = [f for f in bm.faces if f.material_index != kit.MI["Window"] and not thin(f.calc_center_median())]
    for f in skin:
        f.normal_update()
    bm.normal_update()
    for f in skin:
        g = bm.faces.new([bm.verts.new(v.co - v.normal * 0.012) for v in reversed(f.verts)])
        g.material_index = kit.MI["Dash"]
