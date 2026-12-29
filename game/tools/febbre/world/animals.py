"""Animals and people."""
import math

import numpy as np

from kit import Mesh, builder, rng_of, tone


def herd(one, n, spread, seed):
    """One of them, or `n` standing about."""
    if n == 1:
        return one
    if n > 5:  # in a crowd the small parts are not missed
        one = one.far()
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):  # round a spiral, so that no two stand inside each other
        a, far = k * 2.4 + rng.uniform(-0.3, 0.3), spread * math.sqrt((k + 0.4) / n)
        m.add(one, (math.cos(a) * far * 1.25, 0, math.sin(a) * far * 0.7), rng.uniform(0, 6.28), rng.uniform(0.85, 1.1))
    return m


HORNS = {  # out, up, back as shares of the height at the back
    "up": [(0.1, 0.06, 0.02), (0.15, 0.17, 0.0)], "back": [(0.06, 0.2, -0.04), (0.11, 0.32, -0.2), (0.16, 0.22, -0.4)],
    "wide": [(0.24, 0.02, -0.08), (0.42, 0.14, -0.16), (0.4, 0.24, -0.2)], "lyre": [(0.03, 0.34, -0.1), (0.05, 0.7, -0.24)],
    "spiral": [(0.13, 0.16, -0.05), (0.06, 0.32, -0.1), (0.2, 0.5, -0.14), (0.13, 0.7, -0.2)],
    "ram": [(0.13, 0.05, -0.12), (0.2, -0.1, -0.12), (0.2, -0.12, 0.03)]}


@builder("animal")
def quadruped(colour="8a6a44", h=1.4, body=1.0, neck=0.45, horns=None, hump=0, belly=None, tail=True, head=None, ears=0.0, n=1,
              spread=3.0, patch=None, wool=False, mane=None, curl="up", seat=None, stripes=None, leg=1.0, snout=1.0, lying=False,
              packs=None, seed=1):
    """One or a herd of four-legged animals. h: height at the back; body: how heavy; neck: how high the head is
    held, in h; leg: thickness; snout: length of the face; horns: their colour, `curl` their shape (HORNS); hump: 0 to 2;
    tail: True, "up" (ringed) or False; patch: blotches; wool: a fleece; mane, seat (saddle cloth), stripes, packs: colours."""
    one, rng = Mesh(), rng_of(seed)
    w, half = h * 0.27 * body ** 0.7, h * 0.52
    y = h * 0.72
    chest, nape = np.array([0, y + h * 0.05, half * 0.86]), np.array([0, h * (0.92 + neck), half + h * (0.16 + neck * 0.42)])
    # one skin from the rump along the back and up the neck
    spine = [(0, y + h * 0.05, -half * 1.02), (0, y + h * 0.04, -half * 0.8), (0, y - h * 0.01, -half * 0.2), (0, y, half * 0.4), chest,
             chest * [1, 0.55, 0.5] + nape * [1, 0.45, 0.5] + [0, h * 0.03, 0], nape]
    size = [w * 0.42, w * 0.88, w * 1.0, w * 1.0, w * 0.82, h * (0.135 + 0.03 * body - 0.03), h * 0.095]
    one.tube(spine, size, colour, 9, 0.86)
    if belly:
        one.tube([(0, y - w * 0.3, -half * 0.7), (0, y - w * 0.36, 0), (0, y - w * 0.28, half * 0.7)], [w * 0.5, w * 0.72, w * 0.55], belly, 8, 0.86)
    if patch:
        for dz, side in ((-0.5, 1), (0.25, -1), (0.6, 1), (-0.45, -1)):
            one.ball(side * w * 0.42, y + w * 0.28, half * dz, w * 0.62, patch, 7, 0.95, 0.15, seed + 3)
    if stripes:
        for k in range(9):  # hoops over the back, and up the neck
            t = k / 8 * (len(spine) - 1.6) + 0.5
            i, f = int(t), t - int(t)
            c, r = np.array(spine[i]) * (1 - f) + np.array(spine[i + 1]) * f, size[i] * (1 - f) + size[i + 1] * f
            one.tube([c + [r * 0.9 * math.cos(a), r * 1.04 * math.sin(a), 0] for a in np.linspace(-0.5, math.pi + 0.5, 7)], h * 0.018, stripes, 4)
        for s in (-1, 1):
            for z in (-half * 0.74, half * 0.7):
                for k in range(3):
                    one.box(s * w * 0.5, h * (0.18 + 0.12 * k), z, h * 0.12, h * 0.035, h * 0.13, stripes)
    if wool:
        for k in range(9):
            side = (-1, 0, 1)[k % 3]
            one.ball(side * w * 0.42, y + w * (0.42 if side == 0 else 0.08), half * (-0.8 + 0.8 * (k // 3)), w * rng.uniform(0.66, 0.78), tone(colour, rng.uniform(0.93, 1.08)), 6, 0.86, 0.12, seed + k)
    for s in (-1, 1):
        for z, bend in ((-half * 0.76, -0.07), (half * 0.72, 0.02)):
            thick = h * 0.07 * leg
            if lying:
                one.tube([(s * w * 0.6, h * 0.42, z), (s * w * 0.95, h * 0.36, z + h * 0.18), (s * w * 0.95, h * 0.34, z - h * 0.05)], [thick * 1.6, thick, thick * 0.8], tone(colour, 0.92), 5)
                continue
            one.tube([(s * w * 0.46, y - w * 0.05, z), (s * w * 0.52, h * 0.38, z + bend * h * 0.4), (s * w * 0.52, h * 0.22, z + bend * h), (s * w * 0.52, h * 0.04, z + bend * h * 0.6)],
                     [thick * 1.9, thick * 1.15, thick * 0.72, thick * 0.66], tone(colour, 0.92), 6)
            one.cyl(s * w * 0.52, 0, z + bend * h * 0.6 + h * 0.015, thick * 0.95, thick * 0.75, h * 0.07, tone(colour, 0.4), 6)
    if mane:
        one.tube([chest + [0, h * 0.16, -h * 0.06], np.array(spine[5]) + [0, h * 0.13, -h * 0.05], nape + [0, h * 0.1, -h * 0.02], nape + [0, h * 0.09, h * 0.1]], [h * 0.03, h * 0.055, h * 0.05, h * 0.02], mane, 5, 0.7)
    face = head or colour
    nose = nape + np.array([0, -h * 0.13, h * 0.27]) * snout
    one.tube([nape + [0, h * 0.02, -h * 0.05], nape + [0, h * 0.015, h * 0.04], nape * 0.45 + nose * 0.55 + [0, h * 0.01, 0], nose], [h * 0.09, h * 0.108, h * 0.078, h * 0.055], face, 7, 0.88)
    one.ball(*nose, h * 0.05, tone(face, 0.55), 5)
    for s in (-1, 1):
        one.ball(s * h * 0.082, nape[1] + h * 0.035, nape[2] + h * 0.07, h * 0.02, "141414", 4)
        ear = nape + [s * h * 0.065, h * 0.07, -h * 0.01]
        one.rod(ear, ear + [s * h * (0.07 + ears * 0.45), h * (0.09 + ears), -h * 0.03], h * (0.036 + ears * 0.22), 0.0, colour, 4)
        if horns:
            pts = [nape + [s * h * 0.045, h * 0.08, h * 0.02]] + [nape + np.array([s * (0.045 + a), 0.08 + b, 0.02 + c]) * h for a, b, c in HORNS[curl]]
            one.tube(pts, list(np.linspace(h * 0.038, h * 0.006, len(pts))), horns, 5)
    for k in range(hump):
        z = 0.0 if hump == 1 else half * (0.42 - 0.84 * k)
        one.rings(0, z, [(y + w * 0.5, h * 0.2), (y + w * 0.75 + h * 0.08, h * 0.15), (y + w * 0.75 + h * 0.18, h * 0.07), (y + w * 0.75 + h * 0.21, 0.0)], tone(colour, 0.94), 8)
    if seat:
        rise = y + w * 0.8 + (h * 0.12 if hump else 0)
        one.tube([(s * w * a, b, 0) for s, a, b in ((-1, 1.02, y - w * 0.7), (-1, 1.0, y + w * 0.35), (-1, 0.4, rise), (1, 0.4, rise), (1, 1.0, y + w * 0.35), (1, 1.02, y - w * 0.7))], h * 0.035, tone(seat, 0.8), 4)
        for z in (-h * 0.13, 0, h * 0.13):
            one.tube([(s * w * a, b, z) for s, a, b in ((-1, 1.0, y - w * 0.4), (-1, 0.95, y + w * 0.4), (0, 0.0, rise + h * 0.02), (1, 0.95, y + w * 0.4), (1, 1.0, y - w * 0.4))], h * 0.07, seat, 4)
    if packs:
        for s in (-1, 1):
            one.bevel_box(s * w * 1.25, y - w * 0.5, 0, h * 0.24, h * 0.32, h * 0.46, packs).box(s * w * 1.25, y - w * 0.5 + h * 0.3, 0, h * 0.27, h * 0.04, h * 0.49, tone(packs, 0.7))
        one.tube([(-w * 1.2, y + w * 0.5, 0), (0, y + w * 1.1, 0), (w * 1.2, y + w * 0.5, 0)], h * 0.03, tone(packs, 0.6), 4)
    back = np.array([0, y + h * 0.1, -half * 1.0])
    if tail == "up":
        for k in range(5):  # held high, ringed
            one.rod(back + [0, h * 0.2 * k, -h * 0.05 * k], back + [0, h * 0.2 * (k + 1), -h * 0.05 * (k + 1)], h * 0.06, h * 0.05, colour if k % 2 else tone(colour, 0.45), 6)
    elif tail:
        one.tube([back, back + [0, -h * 0.1, -h * 0.09], back + [0, -h * 0.42, -h * 0.1]], [h * 0.035, h * 0.03, h * 0.05 if mane else h * 0.016], mane or colour, 5)
    if lying:
        lowered = Mesh()
        lowered.add(one, (0, -h * 0.32, 0))
        one = lowered
    return herd(one, n, spread, seed)


@builder("animal")
def bird(colour="f090a0", h=1.0, kind="wader", n=8, spread=5.0, wing=None, beak="d08020", y=0.0, head=None, mark=None, seed=1):
    """kind: wader (flamingo, crane), swan, penguin, flyer (condor, gull, macaw, pelican), perched.
    `mark` paints a penguin's neck or a flyer's wing tips."""
    one, face, flight = Mesh(), head or colour, wing or colour
    if kind in ("wader", "swan"):
        up = 0.6 if kind == "wader" else 0.16
        one.tube([(0, h * (up + 0.02), -h * 0.34), (0, h * (up + 0.05), -h * 0.1), (0, h * (up + 0.02), h * 0.14)], [h * 0.03, h * 0.17, h * 0.07], colour, 7)
        for s in (-1, 1):
            one.tube([(s * h * 0.13, h * (up + 0.07), h * 0.05), (s * h * 0.11, h * (up + 0.08), -h * 0.32)], [h * 0.07, h * 0.02], flight, 5)
            if kind == "wader":
                one.tube([(s * h * 0.06, h * up, 0), (s * h * 0.06, h * 0.3, -h * 0.03), (s * h * 0.06, 0, 0)], h * 0.018, beak, 4)
        one.tube([(0, h * (up + 0.06), h * 0.12), (0, h * (up + 0.18), h * 0.24), (0, h * (up + 0.33), h * 0.18), (0, h * (up + 0.39), h * 0.24)], [h * 0.06, h * 0.035, h * 0.03, h * 0.045], face, 6)
        one.rod((0, h * (up + 0.39), h * 0.26), (0, h * (up + 0.3), h * 0.39), h * 0.034, 0.004, beak, 4)
    elif kind == "penguin":
        one.rings(0, 0, [(h * 0.03, h * 0.12), (h * 0.18, h * 0.19), (h * 0.42, h * 0.19), (h * 0.66, h * 0.12), (h * 0.74, h * 0.1)], colour, 9)
        one.rings(0, h * 0.05, [(h * 0.05, h * 0.1), (h * 0.2, h * 0.165), (h * 0.42, h * 0.165), (h * 0.64, h * 0.09)], "f4f4f0", 9)
        one.ball(0, h * 0.84, 0, h * 0.115, face, 8, 1.05)
        if mark:
            one.rings(0, h * 0.012, [(h * 0.68, h * 0.112), (h * 0.76, h * 0.112)], mark, 8)
        one.rod((0, h * 0.85, h * 0.09), (0, h * 0.82, h * 0.25), h * 0.035, 0.004, beak, 4)
        for s in (-1, 1):
            one.box(s * h * 0.08, 0, h * 0.07, h * 0.1, h * 0.04, h * 0.17, beak)
            one.tube([(s * h * 0.16, h * 0.62, 0), (s * h * 0.25, h * 0.4, -h * 0.02), (s * h * 0.25, h * 0.24, -h * 0.03)], [h * 0.03, h * 0.05, h * 0.012], colour, 4)
    else:
        one.tube([(0, y + h * 0.2, -h * 0.26), (0, y + h * 0.22, -h * 0.02), (0, y + h * 0.27, h * 0.2)], [h * 0.05, h * 0.13, h * 0.07], colour, 7)
        one.ball(0, y + h * 0.31, h * 0.25, h * 0.085, face, 7)
        one.rod((0, y + h * 0.31, h * 0.31), (0, y + h * 0.27, h * 0.45), h * 0.035, 0.004, beak, 4)
        for s in (-1, 1):
            if kind == "perched":
                one.tube([(s * h * 0.12, y + h * 0.27, h * 0.1), (s * h * 0.12, y + h * 0.18, -h * 0.26)], [h * 0.09, h * 0.02], flight, 5)
                one.rod((s * h * 0.05, y + h * 0.12, 0), (s * h * 0.05, y, h * 0.02), h * 0.018, h * 0.018, beak, 4)
            else:
                root, mid, tip = np.array([s * h * 0.1, y + h * 0.27, 0]), np.array([s * h * 0.55, y + h * 0.46, h * 0.05]), np.array([s * h * 1.15, y + h * 0.38, -h * 0.12])
                one.quad(root + [0, 0, h * 0.13], mid + [0, 0, h * 0.09], mid - [0, 0, h * 0.22], root - [0, 0, h * 0.18], flight)
                one.quad(mid + [0, 0, h * 0.09], tip, tip - [s * h * 0.06, 0, h * 0.08], mid - [0, 0, h * 0.22], mark or tone(flight, 0.8))
        for s in (-1, 0, 1):
            one.quad((s * h * 0.03 - h * 0.03, y + h * 0.2, -h * 0.2), (s * h * 0.03 + h * 0.03, y + h * 0.2, -h * 0.2),
                     (s * h * 0.1 + h * 0.04, y + h * 0.17, -h * 0.5), (s * h * 0.1 - h * 0.04, y + h * 0.17, -h * 0.5), tone(flight, 0.9))
    return herd(one, n, spread, seed)


@builder("animal")
def whale(length=14.0, colour="2e3a48", belly="d8dce0", kind="breach", n=1, spread=12.0, seed=1):
    """kind: breach, tail, dolphin, seal, croc."""
    one = Mesh()
    r = length * 0.13
    if kind == "tail":
        one.tube([(0, -1, -r), (0, length * 0.12, -r * 0.4), (0, length * 0.27, 0)], [r * 0.95, r * 0.6, r * 0.28], colour, 9)
        for s in (-1, 1):
            root, mid, tip = (0, length * 0.25, 0), (s * length * 0.16, length * 0.36, 0), (s * length * 0.32, length * 0.37, r * 0.2)
            low = (s * length * 0.14, length * 0.27, 0)
            one.quad(root, low, tip, mid, colour)
            one.quad((0, length * 0.255, 0.06), (s * length * 0.11, length * 0.28, 0.06), (s * length * 0.2, length * 0.335, 0.08), (s * length * 0.1, length * 0.325, 0.06), belly)
        for k in range(8):  # the splash round it
            one.ball(math.cos(k * 0.8) * r * 1.8, 0.1, math.sin(k * 0.8) * r * 1.3, r * 0.42, "e8f4f8", 6, 0.6, 0.2, k)
    elif kind == "seal":
        one.tube([(0, r * 0.35, -length * 0.46), (0, r * 0.7, -length * 0.26), (0, r * 1.0, length * 0.02), (0, r * 1.35, length * 0.24), (0, r * 2.1, length * 0.33)],
                 [r * 0.25, r * 0.65, r * 1.05, r * 0.85, r * 0.5], colour, 8)
        one.tube([(0, r * 0.45, -length * 0.15), (0, r * 0.6, length * 0.1), (0, r * 1.0, length * 0.27)], [r * 0.5, r * 0.8, r * 0.55], belly if belly != "d8dce0" else tone(colour, 1.25), 7)
        one.ball(0, r * 2.25, length * 0.36, r * 0.55, colour, 8)
        one.rod((0, r * 2.2, length * 0.38), (0, r * 2.05, length * 0.45), r * 0.34, r * 0.2, tone(colour, 0.75), 6)
        for s in (-1, 1):
            one.quad((s * r * 0.8, r * 0.9, length * 0.12), (s * r * 2.0, 0.05, length * 0.14), (s * r * 1.9, 0.05, 0), (s * r * 0.8, r * 0.6, 0), tone(colour, 0.8))
            one.quad((0, r * 0.4, -length * 0.42), (s * r * 0.4, r * 0.35, -length * 0.45), (s * r * 0.9, 0.05, -length * 0.58), (s * r * 0.2, 0.05, -length * 0.56), tone(colour, 0.8))
            one.ball(s * r * 0.3, r * 2.42, length * 0.41, r * 0.1, "101010", 4)
    elif kind == "croc":
        one.tube([(0, r * 0.3, -length * 0.5), (0, r * 0.45, -length * 0.25), (0, r * 0.6, -length * 0.02), (0, r * 0.55, length * 0.18)], [0.03, r * 0.42, r * 0.8, r * 0.5], colour, 8)
        one.box(0, r * 0.25, length * 0.33, r * 0.72, r * 0.32, length * 0.26, tone(colour, 1.08))
        one.box(0, r * 0.55, length * 0.3, r * 0.62, r * 0.24, length * 0.2, colour)
        for k in range(12):
            one.rod((0, r * 0.9 - abs(k - 7) * r * 0.06, -length * 0.42 + k * length * 0.052), (0, r * 1.3 - abs(k - 7) * r * 0.08, -length * 0.43 + k * length * 0.052), r * 0.16, 0.0, tone(colour, 0.75), 4)
        for s in (-1, 1):
            one.ball(s * r * 0.24, r * 0.86, length * 0.24, r * 0.16, "e8d050", 5)
            for z in (-0.12, 0.13):
                one.tube([(s * r * 0.6, r * 0.5, length * z), (s * r * 1.3, r * 0.4, length * z), (s * r * 1.45, 0.02, length * (z + 0.03))], [r * 0.26, r * 0.2, r * 0.14], colour, 5)
    else:
        lift = 0.5 if kind == "breach" else 0.22
        spine = [(0, -0.6, -length * 0.46), (0, length * lift * 0.66, -length * 0.26), (0, length * lift * 1.12, 0), (0, length * lift * 1.28, length * 0.22), (0, length * lift * 1.12, length * 0.46)]
        one.tube(spine, [r * 0.22, r * 0.78, r, r * 0.88, r * 0.2], colour, 10)
        under = [np.array(p) - [0, r * 0.32, 0] for p in spine[1:]]
        one.tube(under, [r * 0.5, r * 0.8, r * 0.72, r * 0.15], belly, 8)
        for s in (-1, 1):
            root = np.array(spine[3]) + [s * r * 0.7, -r * 0.3, -length * 0.08]
            one.quad(root, root + [s * length * 0.17, -r * 0.6, -length * 0.08], root + [s * length * 0.2, -r * 0.9, -length * 0.17], root - [0, 0, length * 0.09], tone(colour, 0.85))
        back = np.array(spine[2]) + [0, r * 0.9, -length * 0.05]
        one.solid([[back + [0, 0, r * 0.8], back + [0, r * 0.75, -r * 0.5], back + [r * 0.1, 0, -r * 0.6]], [back + [0, 0, r * 0.8], back + [-r * 0.1, 0, -r * 0.6], back + [0, r * 0.75, -r * 0.5]]], back, colour)
        for k in range(9):
            one.ball(math.cos(k * 0.7) * r * 2.0, 0.0, -length * 0.34 + math.sin(k * 0.7) * r * 1.6, r * 0.45, "e8f4f8", 6, 0.7, 0.2, k)
    return herd(one, n, spread, seed)


SKINS = ("c89068", "8a5a3c", "e0b090", "a87048")


def person(m, x, y, z, shirt="d03030", trousers="30343c", s=1.0, hat=None, skin="c89068", pose="stand", yaw=0.0, brim=0.3, robe=None):
    """One person, 1.75 m times s, added to `m`. pose: stand, wave, sit, ride; robe: colour of a long gown."""
    one = Mesh()
    hip = 0.86 if pose in ("stand", "wave") else 0.0
    if robe:
        one.rings(0, 0, [(0.02, 0.3), (hip + 0.1, 0.21), (hip + 0.55, 0.22)], robe, 7)
    for side in (-1, 1):
        if robe:
            pass
        elif pose == "sit":
            one.tube([(side * 0.11, 0.08, 0), (side * 0.12, 0.1, 0.42), (side * 0.12, -0.34, 0.46)], [0.1, 0.085, 0.07], trousers, 5)
        elif pose == "ride":
            one.tube([(side * 0.1, 0.06, 0), (side * 0.32, -0.12, 0.18), (side * 0.34, -0.52, 0.06)], [0.11, 0.09, 0.07], trousers, 5)
        else:
            one.tube([(side * 0.1, hip, 0), (side * 0.11, 0.44, 0.02), (side * 0.12, 0.05, 0)], [0.1, 0.08, 0.07], trousers, 5)
            one.box(side * 0.12, 0, 0.05, 0.12, 0.08, 0.27, "201c1a")
        hand = (side * 0.3, hip + 1.05, 0.05) if pose == "wave" and side > 0 else (side * 0.3, hip + 0.02, 0.1) if pose in ("stand", "wave") else (side * 0.2, hip + 0.22, 0.36)
        one.tube([(side * 0.2, hip + 0.54, 0), (side * 0.31, hip + (0.72 if hand[1] > hip + 0.6 else 0.28), 0.02), hand], [0.065, 0.055, 0.045], shirt, 5)
        one.ball(*hand, 0.055, skin, 5)
    one.rings(0, 0, [(hip - 0.02, 0.17), (hip + 0.3, 0.19), (hip + 0.54, 0.21), (hip + 0.62, 0.08)], robe or shirt, 8, squash=0.66)
    one.cyl(0, hip + 0.58, 0, 0.06, 0.06, 0.1, skin, 5)
    one.ball(0, hip + 0.78, 0.01, 0.125, skin, 8, 1.15)
    if hat:
        one.cyl(0, hip + 0.83, 0, brim, brim * 0.9, 0.03, hat, 9)
        one.cyl(0, hip + 0.85, 0, 0.13, 0.1, 0.13, hat, 8)
    else:
        one.rings(0, -0.012, [(hip + 0.77, 0.128), (hip + 0.88, 0.122), (hip + 0.95, 0.0)], "2a1c14", 8)
    return m.add(one, (x, y, z), yaw, s)


@builder("people")
def people(n=5, spread=3.0, shirts=("d03030", "3060c0", "f0c030", "f4f4f4", "308050"), h=1.75, hat=None, pose="stand", robe=False, brim=0.3, seed=1):
    m, rng = Mesh(), rng_of(seed)
    for k in range(n):
        shirt = shirts[k % len(shirts)]
        at = (0, 0) if n == 1 else (-spread + 2 * spread * (k + 0.5) / n + rng.uniform(-0.3, 0.3), rng.uniform(-spread, spread) * 0.4)
        person(m, at[0], 0, at[1], shirt, ("30343c", "2a3a5a", "5a4a3a")[k % 3], h / 1.75 * rng.uniform(0.93, 1.05), hat, SKINS[int(rng.integers(4))],
               "wave" if pose == "stand" and n > 2 and k % 3 == 1 else pose, rng.uniform(-0.6, 0.6), brim, shirt if robe else None)
    return m


@builder("people")
def rider(horse="6a4028", shirt="c83028", hat="f4f0e8", mane="2a1c14", seat="a83028", h=1.45, n=1, spread=4.0, seed=1):
    """Someone on horseback."""
    one = quadruped(horse, h, 1.0, 0.45, mane=mane, seat=seat)
    person(one, 0, h * 0.98, -0.05, shirt, "3a3028", 0.95, hat, pose="ride", brim=0.2)
    return herd(one, n, spread, seed)
