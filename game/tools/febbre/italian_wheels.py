"""The factory wheels of the Italian cars (all in the same grey)."""
import math

from mathutils import Matrix, Vector

import car_kit as kit
from car_kit import add_cylinder, loft

# 1 for the normal models; 2 for the High preset (set by build_italians.py)
HI = 1

# the plain-armed wheels: number of arms, and (radius, half width) along one
ARMS = {
    "star": (5, ((0.040, 0.042), (0.110, 0.033), (0.192, 0.023))),                      # Lanza 256
    "broad": (5, ((0.040, 0.056), (0.085, 0.047), (0.125, 0.036), (0.192, 0.032))),     # Cavallari 256: thick, rounded into the hub
    "bolted": (5, ((0.040, 0.042), (0.110, 0.033), (0.192, 0.023))),                    # Cavallari F04: in a riveted ring
    "fivearm": (5, ((0.040, 0.030), (0.085, 0.019), (0.140, 0.016), (0.192, 0.026))),   # Cavallari F535: waisted
    "sevenarm": (7, ((0.040, 0.028), (0.080, 0.020), (0.150, 0.020), (0.192, 0.031))),  # Buggio 100: flaring into the rim
    "eight": (8, ((0.045, 0.011), (0.192, 0.021))),                                     # Mascherati Catorode
    "ten": (10, ((0.045, 0.010), (0.192, 0.013))),                                      # Tomatti Tiger
    "wires": (20, ((0.045, 0.0055), (0.192, 0.0085))),                                  # Bizarro 2000: in a bolted lip
}



def spoke(bm, a, inner, outer, w0, w1, mat="Rim", twist=0.0):
    def at(r, w, x, ang):
        ca, sa = math.cos(ang), math.sin(ang)
        return Vector((x, 0, 0)) + Vector((0, ca, sa)) * r + Vector((0, -sa, ca)) * w

    v_in = [at(inner, -w0, 0.072, a), at(inner, w0, 0.072, a), at(inner, w0, 0.048, a), at(inner, -w0, 0.048, a)]
    b = a + twist
    v_out = [at(outer, -w1, 0.096, b), at(outer, w1, 0.096, b), at(outer, w1, 0.074, b), at(outer, -w1, 0.074, b)]
    loft(bm, [v_in, v_out], closed=True, cap_start=True, cap_end=True, mat_fn=lambda a_, j_: mat, cap_mat=mat)


def disc(bm, r, x, mat, depth=0.014, y=0.0, z=0.0, segs=24):
    segs *= HI
    m = Matrix.Translation((x, y, z)) @ kit.rot_y(math.pi / 2).to_4x4()
    add_cylinder(bm, r, depth, segs, mat, m)


def blade(bm, path, mat="Rim", x0=0.088, x1=0.098):
    """A flat curved strip in the wheel face: `path` = [(radius, angle, half width)]."""
    rings = []
    for r, a, w in path:
        ca, sa = math.cos(a), math.sin(a)
        at = lambda side, x: Vector((x, 0, 0)) + Vector((0, ca, sa)) * r + Vector((0, -sa, ca)) * side
        rings.append([at(-w, x1), at(w, x1), at(w, x0), at(-w, x0)])
    loft(bm, rings, closed=True, cap_start=True, cap_end=True, mat_fn=lambda a_, j_: mat, cap_mat=mat)


def dots(bm, n, r, size, x, mat, turn=0.0, segs=10):
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / 2 + turn
        disc(bm, size, x, mat, 0.008, r * math.cos(a), r * math.sin(a), segs)


def face(bm, r=0.19, x=0.080, mat="Rim"):
    disc(bm, r, x, mat, 0.022, segs=40)


def spokes(style):
    """Each car's factory wheel (tools photos): all in the same grey, dark where it is open."""
    five = lambda i, n=5: 2 * math.pi * i / n + math.pi / 2
    lugs = {"swirl": 4, "petal": 4, "curved": 4, "slots": 4}.get(style, 5)

    def make(bm):
        if style == "swirl":  # Fido Cupola: a full face with four comma-shaped openings
            face(bm)
            for i in range(4):
                a = five(i, 4)
                blade(bm, [(0.072 + 0.095 * t, a + 1.15 * t, 0.010 + 0.034 * math.sin(math.pi * min(t * 0.72, 1.0)))
                           for t in (k / 6 for k in range(7))], "Trim", 0.090, 0.094)
        elif style == "petal":  # Fido Bravata: five wide rounded openings, narrow at the hub
            face(bm)
            for i in range(5):
                a = five(i) + math.pi / 5
                blade(bm, [(r, a, w) for r, w in ((0.068, 0.005), (0.095, 0.017), (0.130, 0.031), (0.156, 0.035), (0.170, 0.020))],
                      "Trim", 0.090, 0.094)
        elif style == "vpairs":  # Lanza Cappa: five spokes that split in two
            for i in range(5):
                a = five(i)
                for side in (-1, 1):
                    blade(bm, [(0.045, a + side * 0.10, 0.012), (0.11, a + side * 0.13, 0.010), (0.19, a + side * 0.24, 0.013)])
        elif style == "curved":  # Fido Maretta: five thick curved spokes, a riveted lip
            for i in range(5):
                a = five(i)
                blade(bm, [(0.045, a, 0.027), (0.095, a + 0.10, 0.022), (0.140, a + 0.30, 0.022), (0.188, a + 0.52, 0.030)])
            dots(bm, 20, 0.180, 0.006, 0.101, "Rim", segs=8)
        elif style == "twins":  # Rino Ginevra: five twin spokes, yellow cap
            for i in range(5):
                a = five(i)
                for side in (-1, 1):
                    blade(bm, [(0.048, a + side * 0.20, 0.010), (0.19, a + side * 0.085, 0.009)])
        elif style == "pairs":  # Pago Vento: seven twin spokes in a deep bolted lip
            for i in range(7):
                a = five(i, 7)
                for side in (-1, 1):
                    blade(bm, [(0.048, a + side * 0.16, 0.0075), (0.168, a + side * 0.105, 0.0085)])
            dots(bm, 28, 0.181, 0.0055, 0.101, "Trim", segs=8)
        elif style == "seven":
            for i in range(7):
                spoke(bm, five(i, 7), 0.05, 0.19, 0.018, 0.028)
        elif style == "campag":  # Mascherati Merat: slotted disc, two rings of openings
            face(bm)
            for i in range(14):
                a = five(i, 14)
                blade(bm, [(0.122, a, 0.011), (0.166, a, 0.017)], "Trim", 0.090, 0.094)
            for i in range(10):
                a = five(i, 10)
                blade(bm, [(0.078, a, 0.008), (0.100, a, 0.011)], "Trim", 0.090, 0.094)
        elif style == "slots":  # Elfa GVT6: a smooth disc with a ring of fine slots
            face(bm)
            for i in range(28):
                blade(bm, [(0.112, five(i, 28), 0.0050), (0.168, five(i, 28) + 0.10, 0.0085)], "Trim", 0.090, 0.093)
        elif style == "teledial":  # Elfa GVT: five big round holes
            face(bm)
            dots(bm, 5, 0.118, 0.047, 0.093, "Trim", math.pi / 5, 20)
        elif style == "rings":  # Elfa 561: five big holes, each with a raised ring
            face(bm)
            dots(bm, 5, 0.120, 0.058, 0.092, "Rim", math.pi / 5, 24)
            dots(bm, 5, 0.120, 0.043, 0.096, "Trim", math.pi / 5, 24)
        elif style == "zs":  # Elfa ZS: two rings of round holes, a bolted lip
            face(bm)
            dots(bm, 12, 0.139, 0.025, 0.093, "Trim", 0.0, 14)
            dots(bm, 6, 0.090, 0.017, 0.093, "Trim", math.pi / 6, 12)
            dots(bm, 24, 0.178, 0.0055, 0.093, "Trim", 0.0, 8)
        elif style in ARMS:
            n, arm = ARMS[style]
            for i in range(n):
                blade(bm, [(r, five(i, n), w) for r, w in arm])
            if style == "bolted":
                dots(bm, 25, 0.178, 0.007, 0.101, "Rim", segs=8)
            elif style == "wires":
                dots(bm, 30, 0.184, 0.0055, 0.101, "Trim", segs=8)
        else:
            raise ValueError("unknown wheel " + style)
        # centre cap and wheel bolts, in front of the face
        disc(bm, 0.060, 0.092, "Rim", 0.016)
        dots(bm, lugs, 0.042, 0.009, 0.101, "Trim", math.pi / 4, 8)
        disc(bm, 0.019, 0.102, "Accent" if style in ("twins", "star", "broad") else ("Chrome" if style != "swirl" else "Trim"), 0.008, segs=14)

    return make
