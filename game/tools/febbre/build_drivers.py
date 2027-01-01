"""The people who drive. A man and a woman, each a skeleton with a body in three outfits, and their heads and hair.
Everything is sculpted as solids (signed distances) and wrapped in one closed skin.

  Blender -b -P tools/febbre/build_drivers.py

Writes assets/models/drivers.glb. scripts/vehicle/pilot.gd puts a person together, colours and moves them.
What the shader (shaders/inc/pilot.gdshaderinc) reads off a vertex:
  UV.x   which colours of its palette (PALETTE) it has: one, and another where the trim is
  UV.y   how far below its root the hair at that place hangs (metres)
  UV2.x  how deep inside the trim it is (metres, negative outside): the edge is drawn sharp at 0
  UV2.y  how hollow the place is, 0 to 1: folds and the gaps between locks are painted darker
For an eye UV2 is the place on the eyeball instead. The normals are those of the sculpture, smoothed, and not of the
triangles: cel shading shows every dent (Motomura, "Guilty Gear Xrd's Art Style", GDC 2015)."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender"))
import build_italians as cars
import car_kit as kit
import italian_interior as interior

PALETTE = ("skin", "lips", "hair", "eye", "top", "trim", "shirt", "trousers", "shoes", "lashes", "gloves")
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
    """`solid` without the `tools`, the edges rounded over about `k`."""
    rest = melt(k, lambda p: -solid(p), *tools)
    return lambda p: -rest(p)


def both(make):
    """The solid `make(side)` on both sides."""
    left, right = make(-1), make(1)
    return lambda p: np.minimum(left(p), right(p))


# ---------------------------------------------------------------- skins

BLOCK = 6  # the solid is first measured once per this many steps each way, then closely where its surface may be


def skin(name, solid, lo, hi, step, colour, tris, trim=None, other=None, fall=None, smooth=0.004, proxy=None, hollow=0.014, place=None):
    """The closed surface of `solid`, which the box must hold, as an object. `tris` how many triangles to keep, `trim`
    the depth inside the trim, coloured `other`, `fall` the hang of the hair, `smooth` what its normals are rounded
    over, `proxy` a simpler solid that lends them half its own, `hollow` how wide a gap counts as one, `place` what UV2
    says instead."""
    lo, hi = np.array(lo, "f4"), np.array(hi, "f4")
    n = (np.ceil((hi - lo) / step / BLOCK).astype(int) + 1) * BLOCK
    rough = np.stack(np.meshgrid(*[lo[i] + step * (np.arange(n[i] // BLOCK) * BLOCK + (BLOCK - 1) / 2) for i in range(3)], indexing="ij"), -1)
    far = measure(solid, rough.reshape(-1, 3).astype("f4")).reshape(rough.shape[:3])
    d = far.repeat(BLOCK, 0).repeat(BLOCK, 1).repeat(BLOCK, 2)
    close = np.stack(np.nonzero(np.abs(d) < BLOCK * step * 1.5), -1)
    d[tuple(close.T)] = measure(solid, lo + step * close.astype("f4"))
    for axis in range(3):
        assert np.take(d, (0, -1), axis).min() > 0, f"{name} is cut open by its box"
    verts, faces = nets(d, lo, step)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts.tolist(), [], faces.tolist())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    mod = ob.modifiers.new("fewer", "DECIMATE")
    mod.ratio = min(1.0, tris / kit.tri_count(ob))
    bpy.ops.object.modifier_apply(modifier="fewer")
    at = np.array([v.co for v in mesh.vertices], "f4")
    normals = slope(solid, at, smooth)
    gap = np.clip(1 - measure(solid, at + slope(solid, at, 0.0015) * hollow) / hollow, 0, 1)
    if proxy is not None:
        normals = unit(normals + 0.7 * slope(proxy, at, smooth))
    mesh.shade_smooth()
    mesh.normals_split_custom_set_from_vertices(normals.tolist())
    code = PALETTE.index(colour) + 16 * PALETTE.index(other or colour)
    zero = np.zeros(len(at))
    paint(mesh, np.stack([zero + (code + 0.5) / 256, fall(at) if fall else zero], -1), place(at) if place else np.stack([trim(at) if trim else zero - 1, gap], -1))
    return ob


def measure(solid, p):
    return np.concatenate([solid(part) for part in np.array_split(p, max(1, len(p) // 200000))])


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def slope(solid, p, over):
    """Which way is out at the points `p`."""
    return unit(np.stack([measure(solid, p + e) - measure(solid, p - e) for e in np.eye(3, dtype="f4") * over], -1))


def paint(mesh, *layers):
    """Writes a pair of numbers per vertex into each UV layer (glTF turns the second one over)."""
    for pairs, name in zip(layers, ("UVMap", "UVMap2")):
        uv = mesh.uv_layers.new(name=name).data
        for loop in mesh.loops:
            u, v = pairs[loop.vertex_index]
            uv[loop.index].uv = (u, 1 - v)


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
    one = np.eye(3, dtype=int)
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        i = np.stack(np.nonzero(np.diff(inside, axis=axis)), -1)
        i = i[(i[:, u] > 0) & (i[:, v] > 0) & (i[:, u] < cell[u]) & (i[:, v] < cell[v])]
        quad = np.stack([number[tuple((i - o).T)] for o in (one[u] + one[v], one[v], 0 * one[u], one[u])], -1)
        out = inside[tuple(i.T)]
        faces.append(np.where(out[:, None], quad, quad[:, ::-1]))
    return verts, np.concatenate(faces)


# ---------------------------------------------------------------- heads (life size, looking along +y, pivot at the top of the neck)

EYE, EYEBALL = (0.0325, 0.0675, 0.0995), 0.0180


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
    face = cut(0.014, face, both(lambda s: ball((s * 0.0325, 0.0935, 0.0995), (0.0225, 0.014, 0.0150))))  # the sockets
    tip = 0.101 if woman else 0.106
    face = melt(0.012, face, limb((0, 0.080, 0.112), (0, tip - 0.006, 0.076), 0.0055, 0.0085 if woman else 0.010),
                both(lambda s: ball((s * 0.0095, 0.088, 0.0705), (0.0075, 0.010, 0.0065))))
    face = melt(0.020, face, ball((0, 0.072, 0.044), (0.034, 0.019, 0.020)))  # what the lips lie on
    face = melt(0.006, face, both(lambda s: cut(0.004, ball((s * 0.0755, -0.010, 0.092), (0.008, 0.019, 0.031)),
                                               ball((s * 0.086, -0.004, 0.094), (0.008, 0.010, 0.019)))))
    lids = both(lambda s: cut(0.001, ball((s * EYE[0], EYE[1], EYE[2]), EYEBALL + 0.0018),
                              ball((s * (EYE[0] + 0.001), EYE[1] + 0.022, EYE[2] - 0.0045), (0.0300, 0.0215, 0.0142 if woman else 0.0125))))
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

    low, high = (-0.105, -0.125, -0.165), (0.105, 0.130, 0.222)
    round_ = melt(0.05, ball((0, -0.004, 0.125), (0.072, 0.090, 0.090)), ball((0, 0.016, 0.050), (jaw, 0.066, 0.062)))
    parts = [skin(name, face, low, high, 0.0028, "skin", 3000, smooth=0.003, proxy=round_)]

    full = 1.3 if woman else 0.85
    lips = melt(0.0015, both(lambda s: on_face([(s * 0.0035, 0.0500), (s * 0.0110, 0.0488), (s * 0.0235, 0.0468)], [0.0034 * full, 0.0030 * full, 0.0012])),
                both(lambda s: on_face([(0, 0.0418), (s * 0.0100, 0.0425), (s * 0.0215, 0.0460)], [0.0042 * full, 0.0036 * full, 0.0012])))
    parts.append(skin("lips", lips, (-0.03, 0.06, 0.03), (0.03, 0.115, 0.062), 0.0014, "lips", 300))

    def on_ball(p):
        side = np.sign(p[:, 0])
        return np.stack([p[:, 0] - side * EYE[0], p[:, 2] - EYE[2]], -1) / EYEBALL / 2 + 0.5

    eyes = both(lambda s: ball((s * EYE[0], EYE[1], EYE[2]), EYEBALL))
    parts.append(skin("eyes", eyes, (-0.07, 0.03, 0.07), (0.07, 0.11, 0.13), 0.002, "eye", 480, place=on_ball))
    thick = 0.0021 if woman else 0.0013
    edge = []  # along the upper lid
    for turn in (-62, -32, 0, 32, 62):
        x = math.sin(math.radians(turn))
        up = (0.0098 if woman else 0.0082) * math.cos(math.radians(turn)) ** 0.8 - 0.0006
        edge.append((EYE[0] + x * (EYEBALL + 0.001), EYE[1] + math.sqrt(max(0.0, (EYEBALL + 0.0018) ** 2 - (x * EYEBALL) ** 2 - up ** 2)), EYE[2] + up))
    if woman:
        edge[-1] = (edge[-1][0] + 0.0035, edge[-1][1] - 0.001, edge[-1][2] + 0.0035)
    arch = 0.1235 if woman else 0.1195
    fat = (0.0022, 0.0027, 0.0022, 0.0012) if woman else (0.0038, 0.0042, 0.0034, 0.0018)
    lash = both(lambda s: chain([(s * x, y, z) for x, y, z in edge], [thick * 0.7, thick, thick * 1.2, thick, thick * 0.7]))
    brows = both(lambda s: on_face([(s * x, arch + up) for x, up in ((0.0135, 0.0005), (0.0250, 0.0035), (0.0380, 0.0045), (0.0520, -0.0020))], fat))
    box = (-0.065, 0.04, 0.085), (0.065, 0.115, 0.138)
    parts += [skin("lash", lash, *box, 0.0012, "lashes", 320), skin("brows", brows, *box, 0.0016, "hair", 300)]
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


def locks(turns, length, thick, flare=0.0, start=84, wave=0.0):
    """Hair falling from the crown over the ears and the neck. `turns` the angles round the head, `length` below the ears."""
    out = []
    for i, a in enumerate(turns):
        down = HANG - length * (1.0 - 0.16 * (i % 3) / 2)
        pts = [on_scalp(a, start, 1.0), on_scalp(a, 58, 1.02), on_scalp(a, 28, 1.05), (*on_scalp(a, 0, 1.08)[:2], HANG)]
        x, y = pts[-1][:2]
        for k in range(1, 5):
            t = k / 4
            side = wave * math.sin(t * 7 + i * 1.7)
            pts.append((x * (1 + flare * t) + side, y * (1 - 0.10 * t) + side * 0.6, HANG + (down - HANG) * t))
        out.append(lock(pts, thick * (1.0 + 0.12 * (i % 2))))
    return melt(0.005, *out)


def tufts(turns, start, end, thick, lift, whirl=14):
    """Short locks lying on the skull from the height `start` down to `end`, whirling round the crown, their tips off it
    by `lift`."""
    out = []
    for i, a in enumerate(turns):
        last = end + 7 * (i % 3 - 1)
        out.append(lock([on_scalp(a + whirl * t, start + (last - start) * t, 1.0 + lift * math.sin(1.9 * t)) for t in (0, 0.33, 0.66, 1)], thick))
    return melt(0.004, *out)


def swept(turns, thick, rise, drift=0.0):
    """Locks combed back from the forehead, and over to one side by `drift`."""
    out = []
    for i, a in enumerate(turns):
        x = 0.070 * math.sin(math.radians(a))  # its parting line over the head
        pts = []
        for up, lift in ((38, 0.1), (56, 0.9), (80, 1.0), (110, 0.7), (136, 0.3)):
            b = math.radians(up)
            at = np.clip(x + drift * (up - 38) / 98, -0.07, 0.07)
            wide = math.sqrt(1 - (at / SCALP[1][0]) ** 2)
            high = 1 + rise * lift * (1 + 0.25 * (i % 2))
            pts.append((at, SCALP[0][1] + SCALP[1][1] * high * math.cos(b) * wide, SCALP[0][2] + SCALP[1][2] * high * math.sin(b) * wide))
        out.append(lock(pts, thick))
    return melt(0.006, *out)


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


TOP = (-66, -50, -34, -18, -2, 14, 30, 46, 62)  # the locks over the forehead


def cropped(thick, nape=-26):
    """The sides and the back of a short cut, in three rows."""
    return melt(0.005, tufts(ring(70, 178, 20), 82, 30, thick, 0.07), tufts(ring(88, 178, 18), 50, 4, thick, 0.06), tufts(ring(112, 178, 15), 20, nape, thick * 0.85, 0.05))


HAIR = {  # the solid, and how low it reaches
    "man_crop": (lambda: combed(melt(0.008, cap(0.0060), cropped(0.0125), swept(TOP, 0.0120, 0.03, 0.02)), 40, 0.0012, False), 0.040),
    "man_side": (lambda: combed(melt(0.008, cap(0.0070), cropped(0.0140), swept(TOP[1:], 0.0170, 0.11, 0.05)), 34, 0.0018, False), 0.040),
    "man_curls": (lambda: melt(0.005, cap(0.005), curls(0.0160, 0.055, 1.05)), 0.040),
    "man_long": (lambda: combed(melt(0.008, cap(0.0080), swept(TOP, 0.0140, 0.07, 0.02), locks(ring(78, 178, 16), 0.120, 0.0165, 0.08, wave=0.006)), 36, 0.0016, True), -0.075),
    "woman_bob": (lambda: combed(melt(0.008, cap(0.0095, 0.172, 0.006), locks(ring(58, 178, 14), 0.092, 0.0185, 0.07)), 40, 0.0016, True), -0.045),
    "woman_long": (lambda: combed(melt(0.008, cap(0.0090, 0.174, 0.004), locks(ring(60, 178, 14), 0.235, 0.0180, 0.16, wave=0.012)), 40, 0.0016, True), -0.190),
    "woman_curls": (lambda: melt(0.005, cap(0.008), curls(0.0240, 0.005, 1.20, 5)), 0.0),
    "woman_tail": (lambda: combed(melt(0.008, cap(0.0070), swept(TOP, 0.0110, 0.03), tufts(ring(78, 176, 16), -4, 50, 0.0105, 0.04, 0),
                                       ball((0, -0.114, 0.160), (0.018, 0.018, 0.018)),
                                       *[lock([(0, -0.110, 0.160), (x * 0.5, -0.145, 0.158), (x, -0.160, 0.110), (x * 1.3, -0.150, 0.030), (x * 1.1, -0.142, -0.040), (x * 0.5, -0.136, -0.095)], 0.020) for x in (-0.016, 0.0, 0.016)]), 46, 0.0014, False), -0.115),
}


def hair(name):
    solid, low = HAIR[name]
    top = 0.160 if name == "woman_tail" else HANG  # the tail hangs from its band

    def fall(p):
        free = p[:, 1] < -0.100 if name == "woman_tail" else np.full(len(p), True)
        return np.clip(top - p[:, 2], 0, 0.5) * free * SIZE

    ob = skin("Hair_" + name, solid(), (-0.175, -0.205, low - 0.05), (0.175, 0.140, 0.285), 0.0030, "hair", 4600, fall=fall,
              proxy=ball(SCALP[0], tuple(v * 1.1 for v in SCALP[1])), hollow=0.010)
    return joined([ob], ob.name, SIZE)



def meet(a, b, la, lb, hint):
    """The joint between `a` and `b` of a limb with bones `la` and `lb` long, bent towards `hint`."""
    way = b - a
    d = min(way.length, (la + lb) * 0.998)
    way.normalize()
    x = (la * la - lb * lb + d * d) / (2 * d)
    side = (hint - way * hint.dot(way)).normalized()
    return a + way * x + side * math.sqrt(max(la * la - x * x, 0.0))


# The pose they are sculpted in, as an average car has it; pilot.gd then seats them in any. The origin is the collar.
NECK = Vector((0, 0.020, 0.074))  # the pivot of the head
SPINE, RECLINE = 0.44, math.radians(24)
HUB = Vector((0, 0.45, -0.115))
GRIP = math.radians(12)  # how high up the wheel they hold it
ARM, FORE, LEG, SHIN = 0.255, 0.225, 0.345, 0.345
WRIST = Vector((0.026, -0.022, 0.066))  # seen from the rim: outwards, along it, towards the driver


def rim(side):
    """The place the hand on that `side` holds: x outwards, y up along the rim, z towards the driver. It is a mirror
    image on the left, so the hand sculpted for the right one fits both."""
    c, s = math.cos(GRIP), math.sin(GRIP)
    own = Matrix(((side * c, -side * s, 0, side * c * interior.WHEEL_R), (s, c, 0, s * interior.WHEEL_R), (0, 0, 1, 0), (0, 0, 0, 1)))
    return Matrix.Translation(HUB) @ kit.rot_x(interior.WHEEL_TILT).to_4x4() @ own


def joints(woman):
    """Where everything bends: {bone: (from, to)}."""
    hip = Vector((0, math.sin(RECLINE), -math.cos(RECLINE))) * SPINE
    out = {"Hips": (hip, hip * 0.72), "Chest": (hip * 0.72, Vector())}
    for s, side in ((1, "R"), (-1, "L")):
        shoulder = Vector((s * (0.128 if woman else 0.150), -0.006, -0.046))
        wrist = rim(s) @ WRIST
        elbow = meet(shoulder, wrist, ARM, FORE, Vector((s * 0.75, -0.05, -1)))
        out["Arm" + side], out["Fore" + side] = (shoulder, elbow), (elbow, wrist)
        out["Hand" + side] = (wrist, rim(s).translation)
        root, foot = hip + Vector((s * 0.070, 0.02, -0.01)), Vector((s * 0.085, 0.86, -0.50))
        knee = meet(root, foot, LEG, SHIN, Vector((s * 0.30, 0.1, 1)))
        out["Leg" + side], out["Shin" + side] = (root, knee), (knee, foot)
    return out


def along(p, a, b):
    """How far along the way from `a` to `b` the points are, 0 to 1 between them."""
    a, b = np.array(a, "f4"), np.array(b, "f4")
    return (p - a) @ (b - a) / ((b - a) @ (b - a))


def creased(solid, a, b, at, deep, folds):
    """Cloth folding round the limb from `a` to `b`, most at the share `at` of its length."""
    def f(p):
        t = along(p, a, b)
        side = (p - np.array(a, "f4")) @ np.array((0.9, 0.3, 0.6), "f4")
        return solid(p) + deep * np.sin(t * folds * math.tau + side * 38) * np.exp(-((t - at) / 0.16) ** 2)
    return f


def tube(a, b, lo, hi, r, k=0.004):
    """A band round the limb from `a` to `b` between two shares of its length."""
    a, b = np.array(a, "f4"), np.array(b, "f4")
    return limb(a + (b - a) * lo, a + (b - a) * hi, r, r) if k is None else cut(k, limb(a + (b - a) * lo, a + (b - a) * hi, r, r),
            lambda p: (along(p, a, b) - hi) * np.linalg.norm(b - a) * -1, lambda p: (along(p, a, b) - lo) * np.linalg.norm(b - a))


def leaning(solid):
    """`solid` sculpted upright, leant back with the spine: z up along it from the collar."""
    turn = np.array(Matrix.Rotation(RECLINE, 3, "X"), "f4")
    return lambda p: solid(p @ turn)


def trunk(woman, loose):
    """Shoulders, chest, back, waist and hips, upright, under cloth that stands off by `loose`."""
    wide, waist = (0.128, 0.094) if woman else (0.150, 0.116)
    parts = [ball((0, 0.000, -0.120), (wide * 0.90, 0.088, 0.140)),
             ball((0, 0.004, -0.290), (waist, 0.078, 0.140)),
             ball((0, 0.006, -0.420), (0.132, 0.094, 0.080))]
    parts += [both(lambda s: limb((s * 0.026, -0.014, 0.018), (s * (wide - 0.012), -0.010, -0.046), 0.034, 0.042)),  # neck to shoulders
              both(lambda s: ball((s * 0.062, -0.052, -0.115), (0.052, 0.036, 0.075)))]  # shoulder blades
    parts.append(both(lambda s: ball((s * 0.050, 0.066, -0.125), (0.046, 0.044, 0.046))) if woman
                 else both(lambda s: ball((s * 0.060, 0.056, -0.095), (0.062, 0.036, 0.050))))
    body = melt(0.05, *parts)
    spine = limb((0, -0.108, -0.070), (0, -0.098, -0.300), 0.012, 0.012)
    body = cut(0.030, body, spine)
    return lambda p: body(p) - loose


def sleeve(j, side, woman, loose, to=1.0):
    """From the shoulder to the share `to` of the forearm (negative: of the upper arm, as -share)."""
    (shoulder, elbow), (_, wrist) = j["Arm" + side], j["Fore" + side]
    thick = (0.036 if woman else 0.043) + loose
    upper = melt(0.02, ball(shoulder, (thick + 0.003,) * 3), limb(shoulder, elbow, thick, thick - 0.004))
    lower = limb(elbow, elbow.lerp(wrist, to), thick - 0.003, thick * (1 - 0.34 * to))
    return upper, lower


def bands(p, *widths):
    """How deep inside one of the bands (middle, half width) a number lies."""
    return np.max([half - np.abs(p - middle) for middle, half in widths], axis=0)


def upright(p):
    return p @ np.array(Matrix.Rotation(RECLINE, 3, "X"), "f4")


def down_sleeve(p, j, side):
    """How far off the line down the outside of an arm the points are, sideways, and how far over its axis."""
    s = 1 if side == "R" else -1
    found = []
    for a, b in (j["Arm" + side], j["Fore" + side]):
        way = (b - a).normalized()
        top = Vector((s * 0.6, 0, 0.8))
        top = (top - way * top.dot(way)).normalized()
        q = p - np.array(a, "f4")
        found.append(np.stack([q @ np.array(way.cross(top), "f4"), q @ np.array(top, "f4")], -1))
    t = np.clip(along(p, *j["Arm" + side]) * 4 - 3.5, 0, 1)[:, None]
    return (found[0] * (1 - t) + found[1] * t).T


def collar(kind, woman):
    """What stands or lies round the neck, upright."""
    r = 0.050 if woman else 0.058

    def f(p):
        q = p - np.array((0, 0.004, 0.0), "f4")
        rad = np.hypot(q[:, 0], q[:, 1] * 0.92)
        front = np.clip(q[:, 1] / np.maximum(rad, 1e-6), -1, 1)  # 1 in front, -1 behind
        if kind == "stand":  # a racing collar, lower in front, open there
            z = q[:, 2] - 0.030 + 0.020 * front
            shell = np.maximum(np.abs(rad - r - 0.10 * z) - 0.0055, np.abs(z) - 0.022)
            gap = 0.012 - np.abs(q[:, 0]) - 0.3 * (q[:, 2] - 0.01)
        else:  # a shirt's, folded down to two points
            z = 0.046 - 0.026 * front - q[:, 2]
            long = 0.034 + 0.040 * np.clip(front, 0, 1) ** 3
            shell = np.maximum(np.abs(rad - r + 0.006 - 0.50 * z) - 0.0050, np.abs(z - long / 2) - long / 2)
            gap = 0.008 + 0.35 * np.clip(z, 0, 1) - np.abs(q[:, 0])
        return np.maximum(shell, np.where(q[:, 1] > 0, gap, -1)) * 0.8 - 0.0015
    return f


def hand(s):
    """Closed round the rim on the side `s`: four fingers round the back of it, the thumb over the front."""
    at = rim(s)

    def p(x, y, z):
        return at @ Vector((x, y, z))

    wrist = p(*WRIST)
    parts = []
    for k, (y, long) in enumerate(((0.027, 0.95), (0.010, 1.0), (-0.007, 0.95), (-0.023, 0.82))):
        knuckle = p(0.033, y, -0.002)
        parts.append(limb(wrist, knuckle, 0.0175, 0.0112))
        parts.append(chain([knuckle, p(0.020, y - 0.001, -0.024 * long), p(-0.008, y - 0.002, -0.0235 * long), p(-0.0215, y - 0.002, -0.006)],
                           [0.0108, 0.0098, 0.0090, 0.0072]))
    palm = melt(0.016, *parts[::2], ball(p(0.022, 0.004, 0.028), (0.019, 0.019, 0.019)))
    thumb = chain([p(0.020, 0.008, 0.036), p(0.004, 0.022, 0.0275), p(-0.006, 0.040, 0.0215), p(-0.008, 0.050, 0.0175)], [0.0135, 0.0112, 0.0098, 0.0080])
    return melt(0.0035, melt(0.006, palm, thumb), *parts[1::2])


def outfit(kind, woman, j):
    """The clothes of the upper body as skins, over the same person."""
    r, trims = ("R", "L"), 0.5 if woman else 0.56
    loose = {"jacket": 0.010, "suit": 0.006, "polo": 0.005}[kind]
    chest = leaning(trunk(woman, loose))
    parts = []
    if kind == "polo":
        cuts = []
        for side in r:
            upper, _ = sleeve(j, side, woman, 0.007)
            a, b = j["Arm" + side]
            cuts.append(cut(0.003, creased(upper, a, b, 0.45, 0.0022, 3), lambda p, a=a, b=b: (trims - along(p, a, b)) * ARM))
        cloth = melt(0.018, chest, *cuts)

        def trim(p):  # the hems of the sleeves and a band round the chest
            hems = [np.minimum((along(p, *j["Arm" + side]) - trims + 0.07) * ARM, chest(p) - arm(p)) for side, arm in zip(r, cuts)]
            return np.max([*hems, np.minimum(bands(upright(p)[:, 2], (-0.160, 0.018)), both_of(cuts)(p) - chest(p))], axis=0)
        bare = []
        for side in r:
            upper, lower = sleeve(j, side, woman, -0.003)
            bare.append(melt(0.016, limb(j["Arm" + side][0].lerp(j["Arm" + side][1], 0.3), j["Arm" + side][1], 0.033 if woman else 0.040, 0.030 if woman else 0.035),
                             limb(j["Fore" + side][0], j["Fore" + side][1], 0.031 if woman else 0.037, 0.017 if woman else 0.021),
                             ball(j["Fore" + side][0].lerp(j["Fore" + side][1], 0.28), (0.034 if woman else 0.041,) * 3)))
        parts.append(skin("arms", both_of(bare), (-0.45, -0.25, -0.45), (0.45, 0.60, 0.15), 0.0055, "skin", 1100))
    else:
        arms = []
        for side in r:
            upper, lower = sleeve(j, side, woman, loose - 0.002)
            a, b = j["Arm" + side][0], j["Arm" + side][1]
            arm = melt(0.016, upper, lower)
            arm = creased(creased(arm, a, b, 0.92, 0.0034, 4), b, j["Fore" + side][1], 0.16, 0.0030, 4)
            arms.append(melt(0.004, arm, tube(b, j["Fore" + side][1], 0.86, 1.0, 0.0285 if woman else 0.033)))
        cloth = melt(0.022, chest, *arms)
        if kind == "jacket":  # gathered over the hips
            hem = leaning(cut(0.004, ball((0, 0.006, -0.395), (0.148, 0.112, 0.080)), lambda p: p[:, 2] + 0.415, lambda p: -p[:, 2] - 0.375))
            cloth = melt(0.006, cloth, hem)

        def trim(p):
            z = upright(p)[:, 2]
            round_ = bands(z, (-0.120, 0.022), (-0.345, 0.017)) if kind == "suit" else -0.372 - z
            out = [np.minimum(round_, both_of(arms)(p) - chest(p) + 0.01)]
            for side, arm in zip(r, arms):
                off, over = down_sleeve(p, j, side)
                stripe = np.minimum(0.0125 - np.abs(off), over - 0.01)
                out.append(np.minimum(np.maximum(stripe, (along(p, *j["Fore" + side]) - 0.84) * FORE), chest(p) - arm(p)))
            return np.max(out, axis=0)
    parts.insert(0, skin("cloth", cloth, (-0.45, -0.25, -0.62), (0.45, 0.62, 0.15), 0.0055, "top", 4600, trim=trim, other="trim", smooth=0.006, hollow=0.020))
    parts.append(skin("collar", leaning(collar("shirt" if kind == "polo" else "stand", woman)), (-0.15, -0.16, -0.13), (0.15, 0.17, 0.15), 0.0036,
                      "trim" if kind == "polo" else "top", 700))
    return parts


def both_of(solids):
    return lambda p: np.min([s(p) for s in solids], axis=0)


def base(woman, j):
    """What every outfit has: neck, undershirt, hands, trousers, shoes."""
    thick = 0.036 if woman else 0.041
    neck = melt(0.03, limb((0, 0.010, 0.105), (0, -0.006, 0.0), thick * 0.96, thick * 1.05), limb((-0.060, -0.010, -0.018), (0.060, -0.010, -0.018), 0.032, 0.032),
                both(lambda s: limb((s * 0.040, -0.004, 0.096), (s * 0.010, 0.040, 0.002), 0.008, 0.009)))
    shirt = ball((0, 0.022, -0.050), (0.068, 0.070, 0.070))
    cuff = [j["Fore" + side][1] for side in ("R", "L")]
    hands = both_of([melt(0.010, hand(s), limb(c.lerp(j["Fore" + side][0], 0.16), c, 0.0175, 0.0175)) for (s, side), c in zip(((1, "R"), (-1, "L")), cuff)])
    hip = j["Hips"][0]
    legs, shoes = [ball(hip + Vector((0, 0.01, -0.005)), (0.128, 0.092, 0.075))], []
    for side in ("R", "L"):
        (root, knee), (_, foot) = j["Leg" + side], j["Shin" + side]
        legs.append(creased(melt(0.03, limb(root, knee, 0.066, 0.050), limb(knee, foot, 0.049, 0.036)), root, knee, 0.95, 0.003, 4))
        shoes.append(melt(0.02, limb(foot + Vector((0, -0.01, -0.03)), foot + Vector((0, 0.05, -0.02)), 0.034, 0.033), limb(foot + Vector((0, 0.05, -0.02)), foot + Vector((0, 0.120, 0.012)), 0.033, 0.026)))
    return [skin("neck", neck, (-0.13, -0.12, -0.10), (0.13, 0.13, 0.20), 0.005, "skin", 420),
            skin("shirt", shirt, (-0.10, -0.08, -0.15), (0.10, 0.12, 0.05), 0.006, "shirt", 260),
            skin("hands", hands, (-0.33, 0.28, -0.26), (0.33, 0.58, 0.08), 0.0030, "skin", 2200, other="gloves", hollow=0.008,
                 trim=lambda p: np.max([(along(p, *j["Fore" + side]) - 0.93) * FORE for side in ("R", "L")], axis=0)),
            skin("legs", melt(0.03, *legs), (-0.32, 0.0, -0.66), (0.32, 1.0, -0.20), 0.009, "trousers", 1000, smooth=0.008, hollow=0.01),
            skin("shoes", both_of(shoes), (-0.20, 0.74, -0.62), (0.20, 1.06, -0.42), 0.006, "shoes", 320)]


# ---------------------------------------------------------------- skeletons

def weigh(ob, j):
    """Ties every vertex to the bones nearest to it, softly at the joints."""
    at = np.array([v.co for v in ob.data.vertices], "f4")
    names = list(j)
    away = []
    for name in names:
        a, b = (np.array(v, "f4") for v in j[name])
        t = np.clip(along(at, a, b), 0, 1)
        d = np.linalg.norm(at - a - t[:, None] * (b - a), axis=1)
        side = {"R": 1, "L": -1}.get(name[-1], 0) if name not in ("Chest", "Hips") else 0
        thick = 0.075 if name in ("Chest", "Hips") else 0.0
        away.append(np.where(at[:, 0] * side < -0.01, 9.0, np.maximum(d - thick, 0)))
    away = np.stack(away, -1)
    w = np.exp(-(away - away.min(1, keepdims=True)) / 0.012)
    w = np.where(w < np.sort(w, 1)[:, -4:-3], 0, w)  # four at most
    w /= w.sum(1, keepdims=True)
    for k, name in enumerate(names):
        group = ob.vertex_groups.new(name=name)
        for i in np.nonzero(w[:, k] > 0.01)[0]:
            group.add([int(i)], float(w[i, k]), "REPLACE")


def person(woman):
    """A skeleton and the skins that hang on it."""
    name, j = "Woman" if woman else "Man", joints(woman)
    rig = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (a, b) in j.items():
        made = rig.data.edit_bones.new(bone)
        made.head, made.tail = a, b
    bpy.ops.object.mode_set(mode="OBJECT")
    out = [rig]
    for kind in ("base", "jacket", "suit", "polo"):
        ob = joined(base(woman, j) if kind == "base" else outfit(kind, woman, j), f"{name}_{kind}", 1.0)
        weigh(ob, j)
        ob.parent = rig
        ob.modifiers.new("Skeleton", "ARMATURE").object = rig
        out.append(ob)
    return out


def joined(parts, name, scale):
    for ob in parts:
        for v in ob.data.vertices:
            v.co *= scale
    if len(parts) > 1:
        return kit.join_objects(parts[0], parts[1:], name)
    parts[0].name = parts[0].data.name = name
    return parts[0]


def mark(name, at):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    return ob


def seats():
    """Where the head, the hips and the feet go in each car, on its finished body."""
    out = []
    for cid in cars.CARS:
        sh = cars.shape_of(cid)
        at = interior.places(sh)
        seat, neck = sh.fit(at["seat"]), at["roof"] - GAP - CROWN * SIZE
        hip = min(at["cushion"] + 0.055, at["wheel"][1] - interior.WHEEL_R * math.sin(interior.WHEEL_TILT) - 0.085)
        x = interior.DRIVER
        out += [mark(cid + "_head", (x, interior.backrest(seat, neck + 0.08) + 0.180, neck)),
                mark(cid + "_hips", (x, interior.backrest(seat, hip) + 0.160, hip)),
                mark(cid + "_feet", (x, sh.fit(at["pedals"]) - 0.03, interior.FLOOR + 0.08))]
    return out


def hub():
    """The steering wheel as the sculpture holds it."""
    ob = mark("Hub", HUB)
    ob.matrix_world = Matrix.Translation(HUB) @ kit.rot_x(interior.WHEEL_TILT).to_4x4()
    return ob


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [head(False), head(True)] + [hair(name) for name in HAIR] + person(False) + person(True) + seats() + [hub(), mark("Neck", NECK)]
    print("[drivers] tris", {ob.name: kit.tri_count(ob) for ob in obs if ob.type == "MESH"}, flush=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(kit.ROOT, "assets", "models", "drivers.glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_animations=False, export_normals=True, export_materials="NONE", export_skins=True)


if __name__ == "__main__":
    main()
