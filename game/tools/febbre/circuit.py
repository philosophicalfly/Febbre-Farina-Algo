"""The shape of a road, seen from above. How it works, step by step: docs/GENERATOR.md.

A road is written in words: "s900 closingR s120 hairpinL stack6R", straights and the corners one knows from real roads,
each with the way it turns. The dice write the words of a generated track, after one of the CHARACTERS; people wrote those
of the World Tour (world/tracks_a.py). `settle` then finds the lengths and angles with which the road closes on itself,
and `trace` draws it."""
import math
import re
from types import SimpleNamespace

import numpy as np

import build_tracks as bt
import exact
import roads

STEP = 2.0
APART = 76.0  # two stretches of road never come nearer than this, but at the crossing
NEAR_X = 240.0  # metres along the road either side of a crossing that may come nearer
ALONG = 210.0  # ... nor are two places this near along the road held apart
RUN_UP, RUN_OFF = 260.0, 484.0  # metres of an open road before the start and after the finish; the last of them
# (roads.LAST_STRETCH) are straight and level, with nothing else ahead: the game repeats them for ever
GRID = 190.0
EASE = 11  # samples: how long the wheel takes into and out of a corner, twice
EASED = 34.0  # metres of straight that this takes from beside every corner
TOP, GRIP, BRAKE, PULL = 79.0, 64.0, 24.0, 9.0  # m/s and m/s^2: about what a car does (car_sim.gd)


# ---------------------------------------------------------------- words
# What each corner is made of: (degrees, radius) for an arc, a number for the metres of straight between two. Every
# entry is a range. A negative angle turns against the word's own way.

WORDS = {
    "hairpin": [((150, 182), (40, 56))],
    "square": [((78, 102), (42, 70))],
    "medium": [((48, 92), (92, 150))],
    "sweeper": [((55, 125), (190, 340))],
    "kink": [((11, 28), (240, 420))],
    "carousel": [((185, 255), (92, 135))],
    "closing": [((38, 62), (260, 400)), ((28, 42), (115, 150)), ((58, 98), (42, 60))],  # huge, then small
    "opening": [((58, 92), (44, 64)), ((28, 42), (115, 150)), ((34, 55), (230, 360))],
    "double": [((48, 72), (62, 92)), (45, 95), ((45, 78), (46, 74))],
    "chicane": [((38, 58), (46, 72)), (10, 30), ((-58, -38), (46, 72))],
    "esses": [((42, 64), (92, 150)), (0, 30), ((-72, -48), (130, 210)), (0, 30), ((36, 56), (84, 130))],
    "omega": [((-52, -38), (80, 120)), (0, 20), ((205, 245), (66, 92)), (0, 20), ((-52, -38), (80, 120))],
}
LEG = (95, 190)  # metres between the hairpins of a stack
PIN = ((166, 180), (40, 47))  # ... and the hairpins
TURNS = {name: sum((p[0][0] + p[0][1]) / 2 for p in parts if isinstance(p[0], tuple)) for name, parts in WORDS.items()}
HARD = {name: sum(isinstance(p[0], tuple) and max(p[1]) < 100 and abs(p[0][0]) > 45 for p in parts) for name, parts in WORDS.items()}
STRAIGHTS, CORNERS = (0.55, 1.6), 0.16  # how far a straight and an angle may give for the road to close
TOKEN = re.compile(r"(?:s(\d+)|stack(\d+)(?:x(\d+))?([LR])|([a-z]+)([LR])(\d+)?)$")


def piece(turn, size, low, high, sector):
    """turn: an arc's angle in radians (+ right) with the radius `size`, or None for a straight `size` long; low and
    high bound what may change, the angle or the length."""
    return SimpleNamespace(turn=turn, size=size, low=low, high=high, sector=sector)


def arc(rng, degrees, radius, way, sector, give=CORNERS):
    angle = math.radians(way * rng.uniform(*degrees))
    low, high = sorted((angle * (1 - give), angle * (1 + give)))
    return piece(angle, rng.uniform(*radius), low, high, sector)


def line(length, sector, give=STRAIGHTS):
    return piece(None, length, length * give[0], length * give[1], sector)


def spell(rng, sentences):
    """The pieces of a road from its words, one sentence a sector. A word is sN, a straight of about N metres; a name of
    WORDS with L or R, and the radius of its tightest arc if that matters; or stackN with the way of its first
    hairpin: N of them, one above the other, legs of M metres between them with xM."""
    out = []
    for k, sentence in enumerate(sentences):
        for token in sentence.split():
            found = TOKEN.match(token)
            if not found or found[5] and found[5] not in WORDS:
                raise KeyError("no such word: " + token)
            length, pins, leg, stack_way, name, way, radius = found.groups()
            if length:
                out.append(line(float(length), k))
            elif pins:
                d = 1 if stack_way == "R" else -1
                for i in range(int(pins)):
                    if i:
                        out.append(line(float(leg) * rng.uniform(0.85, 1.15) if leg else rng.uniform(*LEG), k))
                    out.append(arc(rng, *PIN, d * (-1) ** i, k, 0.06))
            else:
                parts, d = WORDS[name], 1 if way == "R" else -1
                tight = min((p[1][0] + p[1][1]) / 2 for p in parts if isinstance(p[0], tuple))
                scale = float(radius) / tight if radius else 1.0
                for p in parts:
                    if isinstance(p[0], tuple):
                        out.append(arc(rng, p[0], [r * scale for r in p[1]], d, k))
                    else:
                        out.append(line(rng.uniform(*p), k))
    return out


# ---------------------------------------------------------------- making it meet

def solved(rows, right):
    """Few equations, by elimination."""
    n = len(right)
    m = [list(row) + [b] for row, b in zip(rows, right)]
    for c in range(n):
        best = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[best][c]) < 1e-9:
            return None
        m[c], m[best] = m[best], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            for k in range(c, n + 1):
                m[r][k] -= f * m[c][k]
    out = [0.0] * n
    for r in reversed(range(n)):
        rest = m[r][n]
        for k in range(r + 1, n):
            rest -= m[r][k] * out[k]
        out[r] = rest / m[r][r]
    return out


def settle(pieces, lengths, turned=None):
    """Changes the lengths and angles within their bounds until the pieces of each sector are `lengths` long together
    (one length: of them all) and, with `turned` (radians in all), the road ends where it began. Whether it could."""
    sectors = len(lengths)
    closing = 3 if turned is not None else 0
    for _ in range(14):
        heading, x, z, state = 0.0, 0.0, 0.0, []
        left = list(lengths)
        for p in pieces:
            group = p.sector if sectors > 1 else 0
            if p.turn is None:
                c, s = exact.cos(heading), exact.sin(heading)
                x, z = x + p.size * c, z + p.size * s
                state.append((c, s, x, z, 1.0, group))
                left[group] -= p.size
            else:
                r = math.copysign(p.size, p.turn)
                x, z = x - r * exact.sin(heading), z + r * exact.cos(heading)
                heading += p.turn
                c, s = exact.cos(heading), exact.sin(heading)
                x, z = x + r * s, z - r * c
                state.append((r * c, r * s, x, z, r, group))
                left[group] -= r * p.turn
        miss = ([-x / 100, -z / 100, turned - heading] if closing else []) + [v / 100 for v in left]
        if max(map(abs, miss)) < 0.004:
            return True
        # how the end and the lengths answer to each piece; those at their bounds stay there
        columns = []
        for p, (c, s, px, pz, longer, group) in zip(pieces, state):
            own = [0.0] * sectors
            own[group] = longer / 100
            if p.turn is None:
                columns.append(([c / 100, s / 100, 0.0] if closing else []) + own)
            else:  # all that follows swings round the end of the arc
                columns.append(([(c - (z - pz)) / 100, (s + (x - px)) / 100, 1.0] if closing else []) + own)
        free = [p.high - p.low for p in pieces]
        for _ in range(4):
            count = len(miss)
            square = [[0.0] * count for _ in range(count)]
            for column, give in zip(columns, free):
                g = give * give
                if g:
                    for i in range(count):
                        for j in range(count):
                            square[i][j] += column[i] * column[j] * g
            pull = solved(square, miss)
            if pull is None:
                return False
            moves, held = [], False
            for k, (p, column, give) in enumerate(zip(pieces, columns, free)):
                move = give * give * sum(a * b for a, b in zip(column, pull))
                now = p.size if p.turn is None else p.turn
                if give and not p.low - 1e-9 <= now + move <= p.high + 1e-9:
                    move, free[k], held = min(max(now + move, p.low), p.high) - now, 0.0, True
                    miss = [m - a * move for m, a in zip(miss, column)]
                    if p.turn is None:
                        p.size += move
                    else:
                        p.turn += move
                    move = 0.0
                moves.append(move)
            if not held:
                break
        for p, move in zip(pieces, moves):
            if p.turn is None:
                p.size = min(max(p.size + move, p.low), p.high)
            else:
                p.turn = min(max(p.turn + move, p.low), p.high)
    return False


def trace(pieces, closed):
    """The road as points every STEP metres and their curvature, eased into and out of every corner."""
    at, turned = [0.0], [0.0]
    for p in pieces:
        at.append(at[-1] + (p.size if p.turn is None else p.size * abs(p.turn)))
        turned.append(turned[-1] + (p.turn or 0.0))
    n = int(round(at[-1] / STEP)) if closed else int(at[-1] // STEP)
    step = at[-1] / n if closed else STEP
    k = np.diff(exact.interp(np.arange(n + 1) * step, at, turned)) / step
    for _ in range(2):
        half = EASE // 2
        k = exact.smoothed(np.concatenate([k[-half:], k, k[:half]]) if closed else np.pad(k, half, mode="edge"), EASE)
    heading = np.cumsum(k * step)
    xz = np.cumsum(np.stack([exact.cos(heading), exact.sin(heading)], 1) * step, axis=0)
    if closed:  # what is left open is spread over the lap
        xz -= np.outer(np.arange(1, n + 1) / n, xz[-1] - xz[0] + np.array([exact.cos(heading[0]), exact.sin(heading[0])]) * step)
    return xz - xz.mean(0), k


# ---------------------------------------------------------------- whether it is sound

def seg_cross(xz):
    """Where a closed polyline crosses itself: [(i, j, acute angle in degrees)]."""
    d = np.roll(xz, -1, 0) - xz
    # only pieces that start within two lengths of each other can meet
    i, j = bt.near_pairs(xz, 2 * np.sqrt((d * d).sum(1).max()) + 1, 2)
    (ax, az), one, two = (xz[j] - xz[i]).T, d[i], d[j]
    den = one[:, 0] * two[:, 1] - one[:, 1] * two[:, 0]
    safe = np.where(np.abs(den) < 1e-9, 1.0, den)
    t = (ax * two[:, 1] - az * two[:, 0]) / safe
    u = (ax * one[:, 1] - az * one[:, 0]) / safe
    hit = (np.abs(den) > 1e-9) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)
    out = []
    for p, q in zip(i[hit], j[hit]):
        c = abs(float(exact.dot(d[p], d[q])) / (exact.norm(d[p]) * exact.norm(d[q])))
        out.append((int(p), int(q), math.degrees(exact.acos(min(c, 1.0)))))
    return sorted(out)


def arc_gap(a, b, length):
    return np.abs((a - b + length / 2) % length - length / 2)


def separated(xz, length, cross=None, closed=True):
    """No two stretches of road near each other, save the two branches around a crossing."""
    n = len(xz)
    s = np.arange(n) * length / n
    i, j = bt.near_pairs(xz, APART, ALONG * n / length - 1, closed)
    bad = (arc_gap(s[i], s[j], length) if closed else s[j] - s[i]) > ALONG
    if cross:
        na = arc_gap(s, s[cross[0]], length) < NEAR_X
        nb = arc_gap(s, s[cross[1]], length) < NEAR_X
        bad &= ~((na[i] & nb[j]) | (nb[i] & na[j]))
    return not bad.any()


def crossing(xz, k, length):
    """Where a figure of eight crosses itself, in samples, or None if that is no place for a bridge."""
    hits = seg_cross(xz[::4])
    if len(hits) != 1 or hits[0][2] < 55.0:
        return None
    i, j = 4 * hits[0][0], 4 * hits[0][1]
    n = len(xz)
    if arc_gap(i, j, n) * length / n < 700.0:
        return None
    straight = all(np.abs(k[np.arange(c - 40, c + 41) % n]).max() < 1.0 / 220.0 for c in (i, j))
    return (i, j) if straight else None


def runs_on(xz):
    """Whether the whole road lies behind its last stretch, so that this can go on for ever."""
    ahead = xz[-1] - xz[-20]
    past = exact.dot(xz - xz[-1], ahead / exact.norm(ahead))
    return past[:-int(roads.LAST_STRETCH / 2) - 1].max() < -roads.LAST_STRETCH + 1.0


# ---------------------------------------------------------------- what it is like to drive

def speeds(k, step, closed=True):
    """The speed (m/s) at every fourth sample that a good driver holds on a road of curvature `k`."""
    k = np.abs(k)[:len(k) // 4 * 4].reshape(-1, 4).max(1)
    v = np.minimum(np.sqrt(GRIP / np.maximum(k, 1e-5)), TOP).tolist()
    step *= 4
    for _ in range(2 if closed else 1):  # round again, for the start of a lap hangs on its end
        for i in range(len(v)):
            if i or closed:
                v[i] = min(v[i], math.sqrt(v[i - 1] * v[i - 1] + 2 * PULL * step))
        for i in reversed(range(len(v))):
            if i + 1 < len(v) or closed:
                after = v[(i + 1) % len(v)]
                v[i] = min(v[i], math.sqrt(after * after + 2 * BRAKE * step))
    return np.array(v)


def entropy(bins):
    share = np.unique(bins, return_counts=True)[1] / len(bins)
    return float(-(share * exact.log(share)).sum())


def profile(k, step, closed=True):
    """The measures a road is judged by: its share of straight road, the longest straight (m), how many hard corners it
    has (tighter than the yellow boards' radius; a carousel has those boards for its length alone), and how varied its curvature and its speed are (entropy, after Loiacono, Cardamone and Lanzi)."""
    ak = np.abs(k)
    straight = ak < 1 / 600
    bounds = np.flatnonzero(np.diff(np.concatenate([[False], np.roll(straight, -int(np.argmin(straight))) if closed else straight, [False]]).astype(int)))
    runs = (bounds[1::2] - bounds[::2]) * step
    tight = np.concatenate([[False], ak > 1 / bt.HARD_UNDER])
    hard = int((tight[1:] & ~tight[:-1]).sum())
    band = np.digitize(ak, [1 / 600, 1 / 220, 1 / 120, 1 / 75]) * np.where(k >= 0, 1, -1)
    v = speeds(k, step, closed)
    return SimpleNamespace(straight=float(straight.mean()), longest=float(runs.max()) if len(runs) else 0.0, hard=hard,
                           curves=entropy(band), pace=entropy(np.digitize(v, [32, 44, 56, 68, 77])), time=float((4 * step / v).sum()))


def hull_area(pts):
    pts = sorted(map(tuple, pts))

    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    h = np.array(half(pts) + half(pts[::-1]))
    return abs(float(exact.dot(h[:, 0], np.roll(h[:, 1], -1)) - exact.dot(h[:, 1], np.roll(h[:, 0], -1)))) / 2


def bays(xz):
    """How far the lap is from a blob: the share of its hull that lies outside it."""
    area = abs(float(exact.dot(xz[:, 0], np.roll(xz[:, 1], -1)) - exact.dot(xz[:, 1], np.roll(xz[:, 0], -1)))) / 2
    return 1.0 - min(area / hull_area(xz[::6]), 1.0)


# ---------------------------------------------------------------- tempers of generated tracks

def temper(tells, must, rest, straight, longest, hard, climb, hills, grade, lanes):
    """tells: what the card says. must: words a lap has; rest: those the others are drawn from. straight: the share of
    straight road, longest: the longest straight (m), hard: hard corners of a 2.7 km lap. climb: metres between the
    lowest and the highest sector line of a 2.7 km lap. hills: how much the road rolls. grade: the steepest it may be."""
    return SimpleNamespace(tells=tells, must=must.split(), rest=rest.split(), straight=straight, longest=longest, hard=hard, climb=climb,
                           hills=hills, grade=grade, lanes=lanes)


NARROW, MIXED, WIDE = ((2, 3, 2), (3, 2, 2), (2, 2, 3)), ((3, 4, 3), (4, 3, 4), (3, 2, 4), (3, 3, 4)), ((4, 5, 3), (4, 4, 5), (5, 4, 4))
# by the five styles the game keeps on its shelf (algo_lib.gd STYLES)
CHARACTERS = {
    "power": [
        temper("Long straights into heavy braking", "hairpin square", "square kink double medium", (0.46, 0.58), (560, 850), (3, 5), 10, 4, 0.06, MIXED),
        temper("One endless straight, then a hairpin", "hairpin", "sweeper kink opening square", (0.52, 0.66), (850, 1250), (2, 3), 4, 2, 0.05, WIDE),
        temper("Stop and go round square corners", "square square", "square double chicane kink medium", (0.44, 0.58), (380, 600), (4, 6), 6, 3, 0.06, MIXED)],
    "flowing": [
        temper("Fast sweepers that never end", "sweeper carousel", "sweeper medium kink opening", (0.18, 0.32), (260, 480), (1, 3), 18, 7, 0.08, MIXED),
        temper("Up and down through the esses", "esses closing", "medium sweeper kink omega", (0.2, 0.34), (240, 420), (1, 3), 22, 15, 0.11, MIXED),
        temper("Long bends that close on you", "closing closing", "sweeper medium opening kink", (0.28, 0.42), (320, 560), (2, 4), 20, 9, 0.09, MIXED)],
    "technical": [
        temper("Hairpins stacked up the mountain", "stack", "hairpin medium closing kink", (0.24, 0.42), (220, 420), (4, 9), 62, 5, 0.12, NARROW),
        temper("Tight, blind and never straight", "double chicane", "square medium omega hairpin", (0.18, 0.34), (160, 320), (4, 8), 24, 9, 0.1, NARROW),
        temper("Old streets with sharp corners", "square chicane", "square hairpin double kink medium", (0.3, 0.46), (240, 420), (4, 7), 30, 8, 0.11, NARROW)],
    "speedway": [
        temper("Flat out, and then flat out", "square", "sweeper kink carousel", (0.5, 0.68), (800, 1300), (1, 2), 2, 1, 0.04, WIDE),
        temper("Huge bends, one nasty corner", "closing sweeper", "sweeper kink carousel", (0.34, 0.52), (520, 860), (1, 2), 8, 4, 0.06, WIDE)],
    "grand prix": [
        temper("A bit of everything", "hairpin esses closing", "sweeper chicane double square medium", (0.32, 0.46), (460, 720), (3, 6), 14, 6, 0.08, MIXED),
        temper("Every corner a different one", "omega square sweeper", "closing opening chicane hairpin medium", (0.26, 0.4), (340, 560), (3, 6), 20, 9, 0.09, MIXED),
        temper("Hills, hairpins and a long way down", "hairpin carousel", "closing medium double sweeper", (0.3, 0.46), (420, 680), (3, 5), 44, 10, 0.12, MIXED)],
}


def sentence(rng, mood, total, eight):
    """The words of a lap `total` metres long in this temper, its main straight first; None where they will not add up."""
    roomy = total / 2700.0
    share = rng.uniform(*mood.straight)
    names = [("stack%d" % int(rng.integers(3, 6) + (roomy > 1.2))) if n == "stack" else n for n in mood.must]
    bends = (1.0 - share) * total

    def long(name):
        if name.startswith("stack"):
            return int(name[5:]) * 132.0
        return sum(math.radians(abs(sum(p[0])) / 2) * sum(p[1]) / 2 for p in WORDS[name] if isinstance(p[0], tuple))

    def hard(name):
        return int(name[5:]) if name.startswith("stack") else HARD[name]

    most = mood.hard[1] * max(roomy, 1.0)
    while sum(map(long, names)) + EASED * len(names) < bends - 60.0:
        fits = [name for name in mood.rest if sum(map(hard, names)) + hard(name) <= most]
        names.append(fits[int(rng.integers(0, len(fits)))])
    if names.count("esses") > 1 or len(names) < 3 or sum(map(hard, names)) < mood.hard[0]:
        return None
    names = [names[i] for i in rng.permutation(len(names))]
    # the same corner never twice running; and a slow one where the long straight ends
    for _ in range(8):
        clash = [i for i in range(len(names)) if names[i][:5] == names[i - 1][:5]]
        if not clash:
            break
        a, b = clash[0], int(rng.integers(0, len(names)))
        names[a], names[b] = names[b], names[a]
    else:
        return None
    slow = [i for i, n in enumerate(names) if n in ("hairpin", "square", "double", "chicane")]
    if slow and rng.random() < 0.75:
        names = names[slow[0]:] + names[:slow[0]]
    # which way each turns: the lap goes round once, or for an eight one way and then the other
    sizes = [(180.0 if int(n[5:]) % 2 else 0.0) if n.startswith("stack") else TURNS[n] for n in names]
    best = None
    for _ in range(40):
        ways = [1 if rng.random() < 0.68 else -1 for _ in names]
        if eight:
            half = len(names) // 2
            ways = [w if i < half else -w for i, w in enumerate(ways)]
        turned, strays = 0.0, 0.0  # a loop that strays far from turning evenly runs into itself
        for i, (w, size) in enumerate(zip(ways, sizes)):
            turned += w * size
            strays = max(strays, 0.0 if eight else abs(turned - 360.0 * (i + 1) / len(ways)) - 90.0)
        off = abs(turned - (0.0 if eight else 360.0))
        flips = sum(ways[i] != ways[i - 1] and 0.6 < (sizes[i] + 9) / (sizes[i - 1] + 9) < 1.6 for i in range(len(ways)))
        cost = off + 2.0 * strays + 40.0 * max(flips - 2, 0)
        if best is None or cost < best[0]:
            best = (cost, off, ways)
    if best[1] > 0.12 * sum(sizes) + 10.0:
        return None
    # straights: the main one, and the rest of the share unevenly between the corners
    main = min(rng.uniform(*mood.longest) * min(max(roomy, 0.8), 1.25), share * total * 0.8)
    parts = [rng.uniform(0.15, 1.0) ** 2 for _ in names[1:]]
    left = (total - sum(map(long, names)) - main) / (sum(parts) or 1.0)
    words = ["s%d" % main]
    for i, (name, way) in enumerate(zip(names, best[2])):
        if i:
            words.append("s%d" % max(min(parts[i - 1] * left, main * 0.85), 24.0))
        words.append(name + ("R" if way > 0 else "L"))
    return " ".join(words)


def liking(made, mood):
    """How good a lap is of its kind: its own measures met, its curvature and its speed varied, and no blob."""
    def off(value, span):
        return max(span[0] - value, value - span[1], 0.0)

    m = made.profile
    return (1.6 * m.curves + 1.6 * m.pace + 5.0 * min(bays(made.xz), 0.4) - 9.0 * off(m.straight, mood.straight)
            - 0.004 * off(m.longest, mood.longest) - 0.8 * off(m.hard, mood.hard))


def closed_lap(pieces, race, eight, sectors=1):
    """The lap these pieces make: its points `xz` every STEP or so metres, its `length`, where it crosses itself (metres)
    and its `profile`; or None if it does not close or is not sound."""
    if not settle(pieces, [race / sectors] * sectors, 0.0 if eight else 2 * math.pi):
        return None
    xz, k = trace(pieces, True)
    n = len(xz)
    length = float(exact.norm(np.diff(np.vstack([xz, xz[:1]]), axis=0), axis=1).sum())
    cross = crossing(xz, k, length) if eight else None
    if eight and cross is None or not eight and seg_cross(xz[::8]):
        return None
    if not separated(xz[::4], length, cross and (cross[0] // 4, cross[1] // 4)):
        return None
    return SimpleNamespace(xz=xz, length=length, cross=cross and tuple(c * length / n for c in cross), profile=profile(k, length / n), start=None)


def lap(rng, mood, race, eight):
    """The best of several sound laps in a temper."""
    best, found = None, 0
    for _ in range(4000):
        if found >= (4 if eight else 7):
            break
        words = sentence(rng, mood, race, eight)
        made = words and closed_lap(spell(rng, [words]), race * rng.uniform(0.985, 1.015), eight)
        if not made:
            continue
        found += 1
        made.words, made.score = words, liking(made, mood)
        if best is None or made.score > best.score:
            best = made
    if best is None:
        raise ValueError("no lap found")
    return best


def written(rng, sentences, race, closed):
    """The road people wrote, one sentence a sector (spell). Its first word is the straight after the start line; a loop
    ends with the grid's, of GRID metres."""
    for _ in range(400):
        pieces = spell(rng, sentences)
        if closed:
            made = closed_lap(pieces + [line(GRID, 2, (1.0, 1.0))], race, False, 3)
            if made:
                made.start = 0.0
                return made
            continue
        if not settle(pieces, [race / 3] * 3):
            continue
        xz, k = trace([line(RUN_UP, 0)] + pieces + [line(RUN_OFF, 2)], False)
        if runs_on(xz) and separated(xz[::4], len(xz) * STEP, closed=False):
            inner = k[int(RUN_UP / STEP):int((RUN_UP + race) / STEP)]
            return SimpleNamespace(xz=xz, length=len(xz) * STEP, cross=None, profile=profile(inner, STEP, False), start=RUN_UP)
    raise ValueError("these words make no road")
