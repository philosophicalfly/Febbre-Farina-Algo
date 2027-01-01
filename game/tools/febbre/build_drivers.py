"""The people who drive: a man's and a woman's head, their hair, and a body for each of them in every car, seated at
its own wheel (italian_interior.places). Everything is one smooth skin round simple solids.

  Blender -b -P tools/febbre/build_drivers.py

Writes assets/models/drivers.glb. scripts/vehicle/pilot.gd puts a person together and colours them: u of a vertex says
which colour of its palette (PALETTE), v how far below its root the hair at that place hangs (metres)."""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender"))
import build_italians as cars
import car_kit as kit
import italian_interior as interior

PALETTE = ("skin", "lips", "hair", "white", "iris", "top", "trim", "trousers", "shoes", "lashes")
SIZE = 0.85  # people are this much smaller than life: so are the cabins
CROWN = 0.235  # from the pivot of the head to the top of the hair, before SIZE
GAP = 0.035  # left between hair and roof


# ---------------------------------------------------------------- solids: signed distances at the points `p`

def ball(c, r):
    """An ellipsoid."""
    c, r = np.array(c, "f4"), np.array(r if np.ndim(r) else (r, r, r), "f4")

    def f(p):
        q = (p - c) / r
        k = np.linalg.norm(q, axis=1)
        return k * (k - 1) / np.maximum(np.linalg.norm(q / r, axis=1), 1e-6)
    return f


def limb(a, b, ra, rb):
    """A capsule from `a` to `b`, thick `ra` and `rb` at its ends."""
    a, b = np.array(a, "f4"), np.array(b, "f4")
    ab = b - a

    def f(p):
        t = np.clip((p - a) @ ab / max(ab @ ab, 1e-9), 0, 1)
        return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
    return f


def chain(points, radii):
    return melt(0.004, *[limb(a, b, ra, rb) for a, b, ra, rb in zip(points, points[1:], radii, radii[1:])])


def melt(k, *solids):
    """All of them in one, the seams rounded over about `k`."""
    def f(p):
        d = solids[0](p)
        for s in solids[1:]:
            e = s(p)
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.minimum(d, e) - h * h * k / 4
        return d
    return f


def cut(k, solid, *tools):
    def f(p):
        d = solid(p)
        for s in tools:
            e = -s(p)
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.maximum(d, e) + h * h * k / 4
        return d
    return f


def both(make):
    """The solid `make(side)` on both sides."""
    left, right = make(-1), make(1)
    return lambda p: np.minimum(left(p), right(p))


# ---------------------------------------------------------------- skins

def skin(name, solid, lo, hi, step, colour, tris, fall=None):
    """The surface of `solid` within the box as an object: `colour` a palette name or a function of the points,
    `tris` how many triangles to keep, `fall` gives the hang of the hair."""
    lo, hi = np.array(lo, "f4"), np.array(hi, "f4")
    n = np.ceil((hi - lo) / step).astype(int) + 1
    axes = [lo[i] + step * np.arange(n[i], dtype="f4") for i in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    d = np.concatenate([solid(part) for part in np.array_split(grid, max(1, len(grid) // 200000))]).reshape(n)
    verts, faces = nets(d, lo, step)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts.tolist(), [], faces.tolist())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    count = kit.tri_count(ob)
    if count > tris:
        mod = ob.modifiers.new("fewer", "DECIMATE")
        mod.ratio = tris / count
        bpy.ops.object.modifier_apply(modifier="fewer")
    mesh.shade_smooth()
    at = np.array([v.co for v in mesh.vertices], "f4")
    index = np.full(len(at), PALETTE.index(colour)) if isinstance(colour, str) else colour(at)
    hang = np.zeros(len(at)) if fall is None else fall(at)
    uv = mesh.uv_layers.new(name="UVMap").data
    for loop in mesh.loops:
        v = loop.vertex_index
        uv[loop.index].uv = ((index[v] + 0.5) / 16, 1 - hang[v])
    return ob


def nets(d, lo, step):
    """Surface nets: a vertex in every cell the surface d = 0 passes through, a quad over every edge it crosses."""
    inside = d < 0
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cell = tuple(s - 1 for s in d.shape)

    def at(c, a):
        return a[c[0]:c[0] + cell[0], c[1]:c[1] + cell[1], c[2]:c[2] + cell[2]]

    total, hits = np.zeros(cell + (3,), "f4"), np.zeros(cell, "f4")
    for a in corners:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(1 if i == axis else a[i] for i in range(3))
            da, db = at(a, d), at(b, d)
            crossed = at(a, inside) != at(b, inside)
            t = np.where(crossed, da / np.where(crossed, da - db, 1), 0)
            p = np.broadcast_to(np.array(a, "f4"), total.shape).copy()
            p[..., axis] += t
            total += p * crossed[..., None]
            hits += crossed
    used = hits > 0
    number = np.full(cell, -1)
    number[used] = np.arange(used.sum())
    base = np.stack(np.nonzero(used), -1)
    verts = lo + step * (base + total[used] / hits[used][:, None])
    faces = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        one = np.eye(3, dtype=int)
        i = np.stack(np.nonzero(np.diff(inside, axis=axis)), -1)
        i = i[(i[:, u] > 0) & (i[:, v] > 0) & (i[:, u] < cell[u]) & (i[:, v] < cell[v])]
        quad = np.stack([number[tuple((i - o).T)] for o in (one[u] + one[v], one[v], 0 * one[u], one[u])], -1)
        out = inside[tuple(i.T)]
        faces.append(np.where(out[:, None], quad, quad[:, ::-1]))
    return verts, np.concatenate(faces)


# ---------------------------------------------------------------- heads (life size, looking along +y, pivot at the top of the neck)

EYE = (0.0315, 0.0705, 0.100)


def head(woman):
    """Skin, lips, eyes, brows."""
    name = "woman" if woman else "man"
    jaw = 0.050 if woman else 0.059
    face = melt(0.035, ball((0, -0.012, 0.128), (0.073, 0.092, 0.083)),
                ball((0, 0.022, 0.060), (jaw, 0.066, 0.062)),
                ball((0, 0.066, 0.016), (0.019, 0.017, 0.014) if woman else (0.028, 0.019, 0.017)))
    face = melt(0.035, face, both(lambda s: ball((s * 0.036, 0.050, 0.074), (0.024, 0.022, 0.020))))  # cheekbones
    brow = 0.0745 if woman else 0.0785
    face = melt(0.018, face, both(lambda s: limb((s * 0.012, brow, 0.119), (s * 0.045, brow - 0.016, 0.121), 0.009, 0.007)))
    face = cut(0.016, face, both(lambda s: ball((s * 0.032, 0.0935, 0.100), (0.0200, 0.014, 0.0125))))  # the sockets
    tip = 0.101 if woman else 0.106
    face = melt(0.012, face, limb((0, 0.080, 0.112), (0, tip - 0.006, 0.076), 0.0055, 0.0085 if woman else 0.010),
                both(lambda s: ball((s * 0.0095, 0.088, 0.0705), (0.0075, 0.010, 0.0065))))
    face = melt(0.020, face, ball((0, 0.072, 0.044), (0.034, 0.019, 0.020)))  # what the lips lie on
    face = melt(0.006, face, both(lambda s: cut(0.004, ball((s * 0.0755, -0.010, 0.092), (0.008, 0.019, 0.031)),
                                               ball((s * 0.086, -0.004, 0.094), (0.008, 0.010, 0.019)))))
    lids = both(lambda s: cut(0.001, ball((s * EYE[0], EYE[1], EYE[2]), 0.0172), ball((s * EYE[0], EYE[1] + 0.022, EYE[2] - 0.0062), (0.030, 0.022, 0.0122))))
    face = melt(0.004, face, lids)
    neck = 0.039 if woman else 0.047
    face = melt(0.030, face, limb((0, -0.014, 0.030), (0, -0.030, -0.10), neck, neck * 1.04))

    def on_face(points, radii):
        """A line over the skin through the points (x, z)."""
        out = []
        for x, z in points:
            y = np.linspace(0.12, 0.03, 181, dtype="f4")
            inside = face(np.stack([np.full(181, x, "f4"), y, np.full(181, z, "f4")], -1)) < 0
            out.append((x, y[inside.argmax()], z))
        return chain(out, radii)

    low, high = (-0.095, -0.115, -0.105), (0.095, 0.120, 0.222)
    parts = [skin(name, face, low, high, 0.0032, "skin", 3600)]

    full = 1.3 if woman else 0.85
    lips = melt(0.0015, both(lambda s: on_face([(s * 0.0035, 0.0500), (s * 0.0110, 0.0488), (s * 0.0235, 0.0468)], [0.0034 * full, 0.0030 * full, 0.0012])),
                both(lambda s: on_face([(0, 0.0418), (s * 0.0100, 0.0425), (s * 0.0215, 0.0460)], [0.0042 * full, 0.0036 * full, 0.0012])))
    parts.append(skin("lips", lips, (-0.03, 0.06, 0.03), (0.03, 0.115, 0.062), 0.0014, "lips", 360))

    def gaze(p):
        side = np.sign(p[:, 0])
        off = np.hypot(p[:, 0] - side * EYE[0] * 0.985, p[:, 2] - EYE[2] + 0.0008)
        return np.where(off < 0.0032, PALETTE.index("lashes"), np.where(off < 0.0078, PALETTE.index("iris"), PALETTE.index("white")))

    eyes = both(lambda s: ball((s * EYE[0], EYE[1], EYE[2]), 0.0152))
    parts.append(skin("eyes", eyes, (-0.05, 0.05, 0.08), (0.05, 0.09, 0.12), 0.0014, gaze, 1400))
    for ob in parts[-1:]:  # only what shows
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < EYE[1] + 0.004], context="VERTS")
        bm.to_mesh(ob.data)
    thick = 0.0016 if woman else 0.0011
    edge = [(0.0160, 0.0725, 0.0965), (0.0220, 0.0835, 0.1040), (0.0315, 0.0872, 0.1068), (0.0410, 0.0828, 0.1045), (0.0480, 0.0735, 0.0990)]
    if woman:
        edge[-1] = (0.0500, 0.0735, 0.1010)
    arch = 0.1215 if woman else 0.1190
    fat = (0.0022, 0.0027, 0.0022, 0.0012) if woman else (0.0038, 0.0042, 0.0034, 0.0018)
    lash = both(lambda s: chain([(s * x, y, z) for x, y, z in edge], [thick * 0.7, thick, thick * 1.2, thick, thick * 0.7]))
    brows = both(lambda s: on_face([(s * x, arch + up) for x, up in ((0.0135, 0.0005), (0.0250, 0.0035), (0.0380, 0.0045), (0.0520, -0.0020))], fat))
    box = (-0.06, 0.05, 0.09), (0.06, 0.11, 0.135)
    parts += [skin("lash", lash, *box, 0.0012, "lashes", 420), skin("brows", brows, *box, 0.0016, "hair", 400)]
    return joined(parts, "Head_" + name, SIZE)


# ---------------------------------------------------------------- hair

HANG = 0.085  # hair below this height hangs free
SCALP = ((0, -0.014, 0.130), (0.077, 0.096, 0.086))


def on_scalp(round_, up, out=1.0):
    """A place on the head: `round_` degrees from the front (+ to the left), `up` degrees over the ears."""
    a, b = math.radians(round_), math.radians(up)
    c, r = SCALP
    return (c[0] - r[0] * out * math.sin(a) * math.cos(b), c[1] + r[1] * out * math.cos(a) * math.cos(b), c[2] + r[2] * out * math.sin(b))


def cap(thick, line=0.176, side=0.0):
    """Hair all over the skull, `thick`, thinning out towards the hairline: `line` its height over the forehead, `side`
    how far forward it comes at the temples."""
    c, r = SCALP
    whole = ball(c, tuple(v + thick for v in r))
    face = melt(0.03, ball((0, 0.118, line - 0.066), (0.062, 0.080, 0.066)), ball((0, 0.090 + side, 0.045), (0.16, 0.080, 0.080)))
    return cut(0.008, cut(0.026, whole, face), ball((0, 0.02, -0.03), (0.12, 0.16, 0.075)))


def combed(solid, strands, deep, falling):
    """Grooves between strands, which run back over the head, or `falling` down round it."""
    def f(p):
        turn = np.arctan2(p[:, 0], -p[:, 1] - 0.014) if falling else np.arctan2(p[:, 0], p[:, 2] - 0.085)
        return solid(p) + deep * np.abs(np.sin(turn * strands / 2 + 2.0 * np.sin(p[:, 1 if not falling else 2] * 22)))
    return f


def smooth(points, n=4):
    """A curve through `points` (Catmull-Rom), `n` pieces between two of them."""
    q = [np.array(x, "f4") for x in (points[0], *points, points[-1])]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [q[-1]]


def lock(points, thick):
    """A lock of hair through `points`, full in the middle and pointed at its end."""
    points = smooth(points)
    n = len(points) - 1
    return chain(points, [thick * np.interp(i / n, (0, 0.25, 0.75, 1), (0.6, 1, 0.9, 0.15)) for i in range(n + 1)])


def locks(spread, length, thick, flare=0.0, start=38, wave=0.0):
    """Hair falling from the crown over the ears and the neck. `spread` the angles round the head, `length` below the ears."""
    out = []
    for i, a in enumerate(spread):
        down = HANG - length * (1.0 - 0.10 * (i % 3) / 2)
        pts = [on_scalp(a, start, 1.04), on_scalp(a, 12, 1.10), (*on_scalp(a, 0, 1.07)[:2], HANG)]
        x, y = pts[-1][:2]
        for k in range(1, 5):
            t = k / 4
            side = wave * math.sin(t * 7 + i * 1.7)
            pts.append((x * (1 + flare * t) + side, y * (1 - 0.10 * t) + side * 0.6, HANG + (down - HANG) * t))
        out.append(lock(pts, thick))
    return melt(0.010, *out)


def swept(turns, thick, rise):
    """Locks combed back from the forehead."""
    out = []
    for a in turns:
        x = 0.072 * math.sin(math.radians(a))  # its parting line over the head
        pts = []
        for up, out_ in ((34, 1.0), (55, 1.0 + rise * 0.8), (80, 1.0 + rise), (110, 1.0 + rise * 0.8), (140, 1.0 + rise * 0.4), (172, 1.0)):
            b = math.radians(up)
            wide = math.sqrt(1 - (x / SCALP[1][0]) ** 2)
            pts.append((x * (1 + 0.06 * math.sin(b)) * out_, SCALP[0][1] + SCALP[1][1] * out_ * math.cos(b) * wide, SCALP[0][2] + SCALP[1][2] * out_ * math.sin(b) * wide))
        out.append(lock(pts, thick))
    return melt(0.008, *out)


def curls(size, low, out=1.0, seed=3):
    """Round curls all over."""
    rng = np.random.default_rng(seed)
    balls = []
    n = 150
    for i in range(n):
        up = math.degrees(math.asin(1 - 1.45 * (i + 0.5) / n))
        turn = (i * 137.508) % 360 - 180
        x, y, z = on_scalp(turn, up, out)
        if (y > 0.040 and z < 0.160) or (y > -0.002 and z < 0.118) or z < low:
            continue
        balls.append(ball((x, y, z), size * (0.85 + 0.35 * rng.random())))
    return melt(0.006, *balls)


def ring(lo, hi, step):
    return [s * a for a in np.arange(lo, hi, step) for s in (1, -1)] + [180]


HAIR = {  # the solid, and how low it reaches
    "man_crop": (lambda: combed(melt(0.014, cap(0.0070), swept((-60, -36, -12, 12, 36, 60), 0.011, 0.02)), 46, 0.0016, False), 0.050),
    "man_side": (lambda: combed(melt(0.016, cap(0.0080), swept((-58, -34, -8, 16, 30), 0.019, 0.10)), 34, 0.0028, False), 0.050),
    "man_curls": (lambda: melt(0.007, cap(0.005), curls(0.0150, 0.070, 1.04)), 0.045),
    "man_long": (lambda: combed(melt(0.012, cap(0.0085), swept((-50, -24, 4, 30, 54), 0.016, 0.06), locks(ring(86, 178, 15), 0.120, 0.0165, 0.06, wave=0.005)), 40, 0.0026, True), -0.075),
    "woman_bob": (lambda: combed(melt(0.012, cap(0.0105, 0.172, 0.006), swept((-56, -30, 6, 34, 58), 0.017, 0.07), locks(ring(62, 178, 13), 0.086, 0.0185, 0.05)), 44, 0.0024, True), -0.040),
    "woman_long": (lambda: combed(melt(0.012, cap(0.0095, 0.174, 0.004), swept((-54, -28, 4, 32, 56), 0.016, 0.07), locks(ring(70, 178, 12), 0.235, 0.0175, 0.14, wave=0.009)), 44, 0.0026, True), -0.190),
    "woman_curls": (lambda: melt(0.006, cap(0.008), curls(0.0235, 0.005, 1.20, 5)), 0.0),
    "woman_tail": (lambda: combed(melt(0.012, cap(0.0075), swept((-60, -36, -12, 12, 36, 60), 0.0115, 0.03),
                                       ball((0, -0.114, 0.160), (0.018, 0.018, 0.018)),
                                       *[lock([(0, -0.110, 0.160), (x * 0.5, -0.145, 0.158), (x, -0.160, 0.110), (x * 1.3, -0.150, 0.030), (x * 1.1, -0.142, -0.040), (x * 0.5, -0.136, -0.095)], 0.020) for x in (-0.016, 0.0, 0.016)]), 46, 0.0018, False), -0.115),
}


def hair(name):
    solid, low = HAIR[name]
    top = 0.160 if name == "woman_tail" else HANG  # the tail hangs from its band

    def fall(p):
        free = p[:, 1] < -0.100 if name == "woman_tail" else np.full(len(p), True)
        return np.clip(top - p[:, 2], 0, 0.5) * free * SIZE

    ob = skin("Hair_" + name, solid(), (-0.145, -0.185, low - 0.02), (0.145, 0.125, 0.262), 0.0034, "hair", 4200, fall)
    return joined([ob], ob.name, SIZE)


# ---------------------------------------------------------------- bodies

def meet(a, b, la, lb, hint):
    """The joint between `a` and `b` of a limb with bones `la` and `lb` long, bent towards `hint`."""
    way = b - a
    d = min(way.length, (la + lb) * 0.998)
    way.normalize()
    x = (la * la - lb * lb + d * d) / (2 * d)
    side = (hint - way * hint.dot(way)).normalized()
    return a + way * x + side * math.sqrt(max(la * la - x * x, 0.0))


def pose(at):
    """The joints of somebody sitting at the places `at` (italian_interior.places), x from their own middle."""
    def back(z):
        return at["seat"] - (z - 0.55) * 0.28 + 0.065  # the face of the backrest

    wy, wz = at["wheel"]
    neck = at["roof"] - GAP - CROWN * SIZE
    j = {"head": Vector((0, back(neck + 0.08) + 0.115, neck)), "collar": neck - 0.095}
    j["chest"] = Vector((0, back(j["collar"]) + 0.085, j["collar"]))
    hip = min(at["cushion"] + 0.055, wz - interior.WHEEL_R * math.sin(interior.WHEEL_TILT) - 0.085)
    j["hip"] = Vector((0, back(hip) + 0.095, hip))
    plane = interior.wheel_plane(wy, wz)
    plane.translation.x = 0
    turn = math.radians(12)
    j["rim"] = [plane @ Vector((s * math.cos(turn) * interior.WHEEL_R, math.sin(turn) * interior.WHEEL_R, 0)) for s in (-1, 1)]
    j["towards"] = (plane.to_3x3() @ Vector((0, 0, 1))).normalized()
    j["floor"] = Vector((0, at["pedals"], interior.FLOOR + 0.05))
    return j


def body(woman, at, name):
    """Jacket with a collar over a shirt, trousers, shoes, neck and hands; x = 0 is the middle of the seat."""
    j = pose(at)
    wide = 0.128 if woman else 0.150
    thick = 0.036 if woman else 0.043
    chest, hip = j["chest"], j["hip"]
    mid = hip.lerp(chest, 0.45)
    tall = max((chest - hip).length, 0.20)
    torso = melt(0.07, ball(chest + Vector((0, 0.005, -0.055)), (wide * 0.92, 0.082, max(0.085, tall * 0.36))),
                 ball(mid, (0.100 if woman else 0.120, 0.078, tall * 0.42)), ball(hip + Vector((0, 0, 0.01)), (0.135, 0.095, 0.075)))
    torso = melt(0.05, torso, limb(chest + Vector((-wide + 0.02, -0.005, -0.012)), chest + Vector((wide - 0.02, -0.005, -0.012)), 0.046, 0.046))
    if woman:
        torso = melt(0.03, torso, both(lambda s: ball(chest + Vector((s * 0.055, 0.068, -0.095)), (0.048, 0.042, 0.045))))
    sleeves, hands = [], []
    for s, grip in zip((-1, 1), j["rim"]):
        shoulder = chest + Vector((s * wide, 0, -0.022))
        out = Vector((s, 0, 0))
        wrist = grip + j["towards"] * 0.022 + Vector((s * 0.012, -0.055, -0.016))
        elbow = meet(shoulder, wrist, 0.245, 0.215, Vector((s * 0.55, 0.05, -1)))
        sleeves += [limb(shoulder, elbow, thick + 0.006, thick), limb(elbow, wrist, thick, thick * 0.72)]
        along = (grip - wrist).normalized()
        palm = grip + j["towards"] * 0.020 + out * 0.006
        fist = [limb(wrist, palm, 0.021, 0.026)]
        around = Vector((0, 0.35, 0.93))  # the rim's own direction where it is held
        for k in range(4):
            root = grip + around * (0.024 - 0.016 * k)
            fist.append(chain([root + j["towards"] * 0.022 + out * 0.012, root + out * 0.026, root - j["towards"] * 0.020 + out * 0.010, root - j["towards"] * 0.018 - out * 0.010],
                              [0.0085, 0.0085, 0.008, 0.0065]))
        fist.append(chain([palm, grip + j["towards"] * 0.022 - out * 0.016 + around * 0.016, grip - out * 0.020 + around * 0.034], [0.012, 0.009, 0.007]))
        hands.append(melt(0.008, *fist))
    coat = melt(0.025, torso, *sleeves)
    opening = melt(0.01, limb(chest + Vector((0, 0.100, 0.045)), chest + Vector((0, 0.120, -0.110)), 0.034, 0.010), ball(chest + Vector((0, 0.01, 0.050)), (0.047, 0.050, 0.045)))
    coat = cut(0.006, coat, opening)
    collar = both(lambda s: chain([chest + Vector((s * 0.022, -0.055, 0.042)), chest + Vector((s * 0.056, -0.010, 0.030)), chest + Vector((s * 0.044, 0.058, 0.004)), chest + Vector((s * 0.022, 0.090, -0.045))],
                                  [0.011, 0.012, 0.012, 0.006]))
    shirt = ball(chest + Vector((0, 0.034, -0.060)), (0.055, 0.050, 0.095))
    neck = limb(j["head"] + Vector((0, -0.014, 0.01)), chest + Vector((0, -0.008, 0.0)), 0.036 if woman else 0.043, 0.046 if woman else 0.054)
    legs, shoes = [], []
    for s in (-1, 1):
        foot = j["floor"] + Vector((s * 0.085, -0.03, 0.03))
        root = hip + Vector((s * 0.070, 0.02, 0))
        knee = meet(root, foot, 0.345, 0.345, Vector((s * 0.30, 0.1, 1)))
        knee.z = min(knee.z, at["wheel"][1] - interior.WHEEL_R * 0.93 - 0.060)  # under the wheel
        legs += [limb(root, knee, 0.066, 0.050), limb(knee, foot, 0.050, 0.034)]
        shoes.append(limb(foot + Vector((0, -0.01, -0.02)), foot + Vector((0, 0.115, 0.022)), 0.034, 0.026))
    low = (-0.30, hip.y - 0.16, interior.FLOOR - 0.02)
    high = (0.30, at["pedals"] + 0.17, j["head"].z + 0.06)
    parts = [skin("coat", coat, (low[0], low[1], hip.z - 0.10), (high[0], at["wheel"][0] + 0.05, high[2]), 0.0085, "top", 2400),
             skin("collar", collar, chest + Vector((-0.09, -0.09, -0.08)), chest + Vector((0.09, 0.12, 0.075)), 0.0045, "trim", 420),
             skin("shirt", shirt, chest + Vector((-0.14, -0.10, -0.18)), chest + Vector((0.14, 0.12, 0.06)), 0.008, "trim", 400),
             skin("neck", neck, chest + Vector((-0.08, -0.09, -0.07)), chest + Vector((0.08, 0.14, 0.15)), 0.006, "skin", 260),
             skin("hands", melt(0.002, *hands), (low[0], at["wheel"][0] - 0.16, at["wheel"][1] - 0.13), (high[0], at["wheel"][0] + 0.13, at["wheel"][1] + 0.16), 0.0038, "skin", 1500),
             skin("legs", melt(0.03, *legs), (low[0], low[1], low[2]), (high[0], high[1], hip.z + 0.20), 0.009, "trousers", 800),
             skin("shoes", melt(0.004, *shoes), (low[0], at["pedals"] - 0.16, low[2]), (high[0], high[1], interior.FLOOR + 0.18), 0.007, "shoes", 260)]
    return joined(parts, name, 1.0), j["head"]


def joined(parts, name, scale):
    for ob in parts:
        for v in ob.data.vertices:
            v.co *= scale
    if len(parts) > 1:
        return kit.join_objects(parts[0], parts[1:], name)
    parts[0].name = parts[0].data.name = name
    return parts[0]


def seats():
    """Each car's places, on its finished body."""
    out = {}
    for cid, spec in cars.CARS.items():
        spec = dict(spec, id=cid)
        cars.fit_arches(spec)
        sh = cars.Shape(spec)
        at = interior.places(sh)
        at["seat"], at["pedals"], at["wheel"] = sh.fit(at["seat"]), sh.fit(at["pedals"]), (sh.fit(at["wheel"][0]), at["wheel"][1])
        out[cid] = at
    return out


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [head(False), head(True)] + [hair(name) for name in HAIR]
    for cid, at in seats().items():
        for woman in (False, True):
            ob, pivot = body(woman, at, f"{cid}_{'woman' if woman else 'man'}")
            for v in ob.data.vertices:
                v.co.x += interior.DRIVER
            pivot.x = interior.DRIVER
            at_head = bpy.data.objects.new(ob.name + "_head", None)  # where the head goes
            bpy.context.scene.collection.objects.link(at_head)
            at_head.location = pivot
            obs += [ob, at_head]
    print("[drivers] tris", {ob.name: kit.tri_count(ob) for ob in obs[:12] if ob.type == "MESH"}, flush=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(kit.ROOT, "assets", "models", "drivers.glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_animations=False, export_normals=True, export_materials="NONE")


if __name__ == "__main__":
    main()
