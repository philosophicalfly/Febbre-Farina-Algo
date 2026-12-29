"""Outlines of the 3D details: lamps, grilles, plates. Read by italian_specs.py.

A part is (points, material, depth, mirrored): a polygon in the metres of its view (front and
rear: x from the centre line, z up; front_wrap and rear_wrap: distance along the body from the centre
line, z up; top: x, y; side: y, z) standing `depth` proud of the body.
Every helper returns a list of parts.
"""
import math


def box(x0, z0, x1, z1, r=0.0):
    """A rectangle by two corners, corners rounded by `r`."""
    if r <= 0:
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    r = min(r, (x1 - x0) / 2 - 0.001, (z1 - z0) / 2 - 0.001)
    pts = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for k in range(4):
            a = math.radians(a0 + 30 * k)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def oval(cx, cz, rx, rz=None, turn=0.0, n=20):
    rz = rx if rz is None else rz
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        u, v = rx * math.cos(t), rz * math.sin(t)
        out.append((cx + u * c - v * s, cz + u * s + v * c))
    return out


def shrink(pts, by):
    """The same outline moved inwards by about `by` metres."""
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    hx, hz = (max(xs) - min(xs)) / 2, (max(zs) - min(zs)) / 2
    kx, kz = max(0.1, 1 - by / hx), max(0.1, 1 - by / hz)
    return [(cx + (x - cx) * kx, cz + (z - cz) * kz) for x, z in pts]


def soft(pts, rounds=2):
    """The same outline with its corners rounded off."""
    for _ in range(rounds):
        pts = [q for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1])
               for q in ((ax * 0.8 + bx * 0.2, az * 0.8 + bz * 0.2), (ax * 0.2 + bx * 0.8, az * 0.2 + bz * 0.8))]
    return pts


def bend(line, rounds=2):
    """An open line with its corners rounded off."""
    for _ in range(rounds):
        line = [line[0]] + [q for (ax, az), (bx, bz) in zip(line, line[1:])
                            for q in ((ax * 0.75 + bx * 0.25, az * 0.75 + bz * 0.25),
                                      (ax * 0.25 + bx * 0.75, az * 0.25 + bz * 0.75))] + [line[-1]]
    return line


def between(pts, z0, z1):
    """The part of an outline between two heights."""
    for at, keep in ((z0, 1), (z1, -1)):
        out = []
        for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
            if (az - at) * keep >= 0:
                out.append((ax, az))
            if (az - at) * (bz - at) < 0:
                out.append((ax + (bx - ax) * (at - az) / (bz - az), at))
        pts = out
    return pts


def sym(half):
    """A whole centred outline from its right half, listed top centre to bottom centre."""
    return half + [(-x, z) for x, z in reversed(half) if x > 1e-6]


def P(mat, depth, pts, both=False):
    return [(pts, mat, depth, both)]


def M(mat, depth, half):
    return [(sym(half), mat, depth, False)]


def lamp(pts, rim=0.014, lens="HeadLight", edge="Chrome", both=True, d=0.006):
    """A lamp: bright edge, dark gasket, lens. `d` is how far its edge stands off the body."""
    return [(pts, edge, d, both), (shrink(pts, rim * 0.55), "Trim", d + 0.004, both),
            (shrink(pts, rim), lens, d + 0.008, both)]


def rings(x, z, steps, d, both):
    """Discs on top of each other, each `(radius, material)` one step prouder."""
    return [(oval(x, z, r, n=max(16, int(r * 420))), mat, d + 0.004 * k, both) for k, (r, mat) in enumerate(steps)]


def projector(x, z, r, both=True, d=0.018):
    """The bowl and lens inside a clear lamp."""
    return rings(x, z, ((r, "Chrome"), (r * 0.80, "Trim"), (r * 0.68, "HeadLight"), (r * 0.26, "Chrome")), d, both)


def round_lamp(x, z, r, both=True, d=0.008, edge="Chrome"):
    """A round headlamp: edge, gasket, bright glass, the bulb's cap."""
    return rings(x, z, ((r, edge), (r * 0.90, "Trim"), (r * 0.82, "HeadLight"), (r * 0.40, "Chrome"),
                        (r * 0.28, "HeadLight")), d, both)


def tail_round(x, z, r, lens="TailLight", both=True, d=0.010, edge="Chrome"):
    return rings(x, z, ((r, edge), (r * 0.84, lens), (r * 0.52, "Trim"), (r * 0.45, lens), (r * 0.16, "Chrome")), d, both)


def cuts(pts, axis, at):
    """Where the line `coordinate[axis] == at` crosses the outline."""
    out = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        if (a[axis] > at) != (b[axis] > at):
            t = (at - a[axis]) / (b[axis] - a[axis])
            out.append(a[1 - axis] + t * (b[1 - axis] - a[1 - axis]))
    return sorted(out)


def bars(mat, depth, pts, n, thick=0.010, upright=False, both=False, slant=0.0):
    """`n` bars across an opening, clipped to its outline."""
    axis = 0 if upright else 1
    lo, hi = min(p[axis] for p in pts), max(p[axis] for p in pts)
    out = []
    for k in range(n):
        at = lo + (hi - lo) * (k + 0.5) / n
        c = cuts(pts, axis, at)
        for a, b in zip(c[::2], c[1::2]):
            a, b = a + 0.006, b - 0.006
            if b - a < 0.02:
                continue
            h = thick / 2
            if upright:
                q = [(at - h - slant, a), (at + h - slant, a), (at + h + slant, b), (at - h + slant, b)]
            else:
                q = [(a, at - h), (b, at - h), (b, at + h), (a, at + h)]
            out.append((q, mat, depth, both))
    return out


def mesh(pts, nx, nz, mat="Trim", depth=0.030, both=False, thick=0.008):
    """The bars alone, for an opening cut into the body; `depth` is measured from its floor."""
    out = bars(mat, depth, pts, nz, thick, False, both) if nz else []
    return out + (bars(mat, depth + 0.004, pts, nx, thick, True, both) if nx else [])


def badge(z, r=0.040, x=0.0, core="Glass", d=0.012):
    return [(oval(x, z, r), "Chrome", d, False), (oval(x, z, r * 0.74), core, d + 0.004, False),
            (oval(x, z, r * 0.24, r * 0.50), "Chrome", d + 0.008, False)]


def plate(z, x=0.0, depth=0.022, w=0.50, h=0.115):
    """A blank plate in a thin black surround; the game letters it (scripts/fx/car_plates.gd)."""
    return [(box(x - w / 2, z - h / 2, x + w / 2, z + h / 2, 0.012), "Trim", depth - 0.006, False),
            (box(x - w / 2 + 0.008, z - h / 2 + 0.008, x + w / 2 - 0.008, z + h / 2 - 0.008), "Plate", depth, False)]
