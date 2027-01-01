#!/usr/bin/env python3
"""Algo Tracks: circuits drawn by rules and dice. How it works, step by step: docs/GENERATOR.md.

The game runs this while its loading screen is up (scripts/world/algo_lib.gd):

    algo_tracks.py --out DIR --seed N --count 6 --progress FILE

A track is: a closed layout (a loop, or a figure eight that crosses itself on a bridge), a gentle
height profile, a start straight, bridges and tunnels, and a vibe (vibes.py): one sky and three scenes with
their roads, land and assets. build_tracks.py turns that into geometry. Before a track is written it is tested
(`check`): a layout or a piece of scenery that breaks a rule is thrown away and drawn again. Same seed, same tracks. No network, no models: numpy and Pillow only."""
import argparse
import ctypes
import signal
import json
import math
import multiprocessing
import os
import queue
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

# one core only: the game may be racing while the next tracks are built
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets  # noqa: E402
import bridges  # noqa: E402
import build_tracks as bt  # noqa: E402
import circuit  # noqa: E402
from circuit import RUN_OFF, RUN_UP, arc_gap  # noqa: E402
import exact  # noqa: E402
import fast  # noqa: E402
import scenery  # noqa: E402
import preview  # noqa: E402
import roads  # noqa: E402
import skies  # noqa: E402
import vibes  # noqa: E402
from placer import Placer, emptiest  # noqa: E402
from surfaces import LANES, SURFACES  # noqa: E402

VERSION = 12  # algo_lib.gd replaces undriven tracks older than its own VERSION
# The kinds of track, one of each in turn: every race is about 8.1 km. race = metres of one lap as
# built (or of the whole road), laps = how often it is driven.
TYPES = {"long": dict(race=4050.0, laps=2),
         "regular": dict(race=2700.0, laps=3), "short": dict(race=2025.0, laps=4),
         "eight": dict(race=4050.0, laps=2)}
SPRINT = dict(race=8100.0, laps=1)  # point to point: World Tour only
BUMP, BUMP_HALF = 10.5, 270.0  # the over road climbs this much, over this far each side
DRIVE = 6.9                # drivable metres beyond the road edge (ArcadeDriver.VERGE)
CEIL = 8.5                 # tunnel height
GOLD = 1.2                 # the time of a gold medal over that of circuit.speeds

lin = bt.lin


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# Bridges over a gorge: metres long, and metres kept free of them round the lines
GORGE_LONG, GORGE_OFF = (96.0, 190.0), 90.0
HUMP, HUMP_HALF = 9.0, 250.0  # the road rises this much onto such a bridge, over this far each side


def shape(heights=(0.0, 0.0, 0.0, 0.0), hills=(5.0, 5.0, 5.0), lanes=(3, 4, 3), tunnels=(0, 0, 0), gorges=((), (), ()), over="concrete"):
    """What a road does, sector by sector: its height (m) at the start, both sector lines and the finish (a
    loop comes back to the first), how much it rolls about that, its width in lanes, its tunnels and the
    styles of its bridges over gorges (bridges.py). over: the style of the bridge of a figure of eight."""
    return dict(heights=heights, hills=hills, lanes=lanes, tunnels=tunnels, gorges=gorges, over=over)


def climb(metres, race, heights, closed):
    """The height at each distance: through those of the lines, without ever overshooting one."""
    x = np.arange(4) * race / 3
    y = np.array(heights, float)
    if closed:
        y[3] = y[0]
        x, y = np.concatenate([[x[2] - race], x, [x[1] + race]]), np.concatenate([[y[2]], y, [y[1]]])
    slope = np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    inner = slope[:-1] * slope[1:] > 0
    m[1:-1][inner] = 2.0 / (1.0 / slope[:-1][inner] + 1.0 / slope[1:][inner])  # Fritsch and Carlson
    d = metres if closed else np.clip(metres, 0.0, race)
    k = np.clip(np.searchsorted(x, d, side="right") - 1, 0, len(x) - 2)
    h, t = (x[k + 1] - x[k]), (d - x[k]) / (x[k + 1] - x[k])
    t2 = t * t
    t3 = t2 * t
    return ((2 * t3 - 3 * t2 + 1) * y[k] + (t3 - 2 * t2 + t) * h * m[k]
            + (-2 * t3 + 3 * t2) * y[k + 1] + (t3 - t2) * h * m[k + 1])


def road(rng, kind, plot, form, grade=0.075):
    """A road by its `form` (shape): the array build_tracks works on (a: x y z fx fz hw surf flags dist bank,
    every 2 m), the road dictionary (info), its bridge and tunnel samples, where it crosses itself (cross),
    its bridges (spans, bridges.py) and what it is like (circuit.profile). `kind`: one of TYPES, or sprint. `plot`: its
    temper (circuit.CHARACTERS), or the words of its three sectors."""
    target = (SPRINT if kind == "sprint" else TYPES[kind])["race"]
    closed = kind != "sprint"
    for tried in range(12):
        made = circuit.written(rng, plot, target, closed) if isinstance(plot, tuple) else circuit.lap(rng, plot, target, kind == "eight")
        xz, length, cross = made.xz, made.length, made.cross
        n = len(xz)
        step = length / n
        s = np.arange(n) * step
        bend = bt.radii(xz, step, 8)
        if not closed:
            bend[:10] = bend[-10:] = 1e6

        def span(a, b):
            """Samples from a to b metres along the road (wrapping on a loop)."""
            ids = np.arange(int(a / step), int(b / step) + 1)
            return ids % n if closed else np.clip(ids, 0, n - 1)

        over = under_at = None
        crossing = np.zeros(n, bool)  # where it passes over itself, and all round that
        keep_off = np.zeros(n, bool)
        if cross:
            over, under_at = cross if rng.random() < 0.5 else cross[::-1]
            under = arc_gap(s, under_at, length) < 320.0
            near = exact.hypot(xz[:, None, 0] - xz[None, under, 0], xz[:, None, 1] - xz[None, under, 1]).min(1)
            crossing = (arc_gap(s, over, length) < 200.0) & (near < 52.0)
            keep_off = (arc_gap(s, over, length) < 330.0) | (arc_gap(s, under_at, length) < 330.0)

        # the start: a straight with room for the grid behind it, clear of the crossing, sector lines too
        if made.start is not None:
            race, start = length if closed else length - RUN_UP - RUN_OFF, made.start
        else:  # on the main straight, with which a lap's words begin, if that is free
            race, start = length, None
            for a in np.concatenate([rng.permutation(np.arange(160.0, made.profile.longest, 12.0)), rng.permutation(np.arange(0.0, length, 12.0))]):
                if (bend[span(a - 160, a + 80)] < 200.0).any() or keep_off[span(a - 130, a + 90)].any():
                    continue
                if not any(crossing[span(a + length * k / 3 - 45, a + length * k / 3 + 45)].any() for k in (1, 2)):
                    start = float(a)
                    break
            if start is None:
                continue
        metres = (s - start) % race if closed else s - start
        third = race / 3

        # tunnels and bridges, each in its own sector on a straight enough stretch
        tunnel, bridge = np.zeros(n, bool), crossing.copy()
        spans = [(over_ids(crossing, n), form["over"], None)] if cross else []
        taken = keep_off.copy()
        wanted = [(k, "tunnel", None) for k in range(3) for _ in range(form["tunnels"][k])]
        wanted += [(k, "gorge", style) for k in range(3) for style in form["gorges"][k]]
        missed = 0
        for k, what, style in wanted:
            for _try in range(300):
                long_ = rng.uniform(110.0, 180.0) if what == "tunnel" else rng.uniform(*GORGE_LONG)
                a = start + k * third + rng.uniform(GORGE_OFF, third - GORGE_OFF - long_)
                ids = span(a, a + long_)
                if (bend[ids] < (150.0 if what == "tunnel" else 260.0)).any() or taken[span(a - 150, a + long_ + 150)].any():
                    continue
                if what == "gorge":  # no other road near the valley it needs
                    mid = xz[ids[len(ids) // 2]]
                    off = np.abs(s - s[ids[len(ids) // 2]])
                    off = np.minimum(off, length - off) if closed else off
                    if exact.hypot(*(xz[off > long_ + 120.0] - mid).T).min() < long_ / 2 + 110.0:
                        continue
                    bridge[ids] = True
                    spans.append((ids, style, None))
                else:
                    tunnel[ids] = True
                taken[ids] = True
                break
            else:
                missed += 1
        if missed and tried < 8:
            continue

        # heights: the climb from line to line, and the rolling of each sector about it
        waves = max(int(round(length / 2700.0)), 1)  # hills about as long on every track
        ph, u = rng.uniform(0, 6.28, 3), 2 * math.pi * s / length
        relief = exact.dot(np.array(form["hills"], float), scenery.sector_weights(metres if closed else np.clip(metres, scenery.BLEND / 2, race - scenery.BLEND / 2), race))
        rolling = relief * (0.6 * exact.sin(2 * waves * u + ph[0]) + 0.3 * exact.sin(3 * waves * u + ph[1]) + 0.15 * exact.sin(5 * waves * u + ph[2]))
        base = climb(metres, race, form["heights"], closed)
        for amp in (1.0, 0.85, 0.7, 0.55, 0.4, 0.25, 0.12, 0.0):  # as hilly as the slopes allow
            y = base * min(amp * 1.8, 1.0) + rolling * amp
            if cross:
                w = np.clip(smoothstep((320.0 - arc_gap(s, over, length)) / 200.0) + smoothstep((320.0 - arc_gap(s, under_at, length)) / 200.0), 0, 1)
                flat = (y[int(over / length * n) % n] + y[int(under_at / length * n) % n]) / 2
                y = y * (1 - w) + flat * w
                d = arc_gap(s, over, length)
                y = y + np.where(d < BUMP_HALF, BUMP * (1 + exact.cos(math.pi * d / BUMP_HALF)) / 2, 0.0)
            for ids, *_ in spans[1 if cross else 0:]:  # a bridge arches up, well clear of what is under it
                d = np.abs(s - s[ids[len(ids) // 2]])
                d = np.minimum(d, length - d) if closed else d
                y = y + np.where(d < HUMP_HALF, HUMP * (1 + exact.cos(math.pi * d / HUMP_HALF)) / 2, 0.0)
            if not closed:  # the last stretch is level
                w = smoothstep((s - (length - RUN_OFF - 300.0)) / 380.0)
                y = y * (1 - w) + y[int((length - RUN_OFF) / 2)] * w
            if np.abs(np.roll(y, -4) - np.roll(y, 4))[4:-4].max() / (8 * step) < grade:
                break
        y = y - y.min() + 14.0

        hw = bt.widths(metres, race, [LANES[k] for k in form["lanes"]], closed)
        fx, fz = np.roll(xz[:, 0], -1) - np.roll(xz[:, 0], 1), np.roll(xz[:, 1], -1) - np.roll(xz[:, 1], 1)
        norm = exact.hypot(fx, fz)
        a = np.stack([xz[:, 0], y, xz[:, 1], fx / norm, fz / norm, hw, np.minimum(np.clip(metres, 0, race - 1) // third, 2),
                      bridge + 4.0 * tunnel, s, np.zeros(n)], 1).astype(np.float32)
        if not closed:
            a[0, 3:5], a[-1, 3:5] = a[1, 3:5], a[-2, 3:5]
        info = dict(length=float(race), total=float(length), closed=closed, target=target,
                    start_s=float(start), surfaces=["tarmac"] * 3, verge=bt.BAND)
        return SimpleNamespace(a=a, info=info, bridge=bridge, tunnel=tunnel, cross=cross, spans=spans, profile=made.profile)
    raise ValueError("no room for the start line")


def over_ids(mask, n):
    """The samples of the one run of a mask, in order, also where it runs over the end of a loop."""
    first = int(np.flatnonzero(mask & ~np.roll(mask, 1))[0])
    return (first + np.arange(int(mask.sum()))) % n


# ---------------------------------------------------------------- looks, sky, names

_LOOP = ("Ring", "Run", "Circuit", "Loop", "Speedway", "Raceway", "Autodrome", "Park", "Trail", "Dash", "Rally", "Sprint", "Drive", "Grand Prix")
TAILS = {"long": _LOOP, "regular": _LOOP, "short": _LOOP,
         "eight": ("Eight", "Crossing", "Knot", "Twister", "Tangle", "Crossroads", "Double", "Pretzel")}
SEASON = {"petals": "spring", "leaves": "autumn", "snow": "winter"}
TIME_CHIP = {"noon": "SUNNY DAY", "golden": "GOLDEN HOUR", "neon": "NEON NIGHT", "starry": "STARRY NIGHT", "aurora": "AURORA",
             "mist": "MIST", "snow": "WINTER SUN"}


def design(rng, plan):
    """What a track of this plan is made of: a vibe, its light, three scenes with their land, road surface and
    dressing, and the shape of its road. The dice decide everything the vibe leaves open."""
    vibe = vibes.VIBES[plan["vibe"]]
    scenes = [vibe.scenes[k] for k in rng.permutation(len(vibe.scenes))[:3]]
    looks, dressing, paving = [], [], []
    for scene in scenes:
        cold = scene["ground"] in ("snow", "ice")
        water = dict(ice=True) if cold else dict(water=("1a94a8", "8ae0d4")) if scene["ground"] in ("white", "sand") else {}
        lava = "lava" in scene["land"]
        look = scenery.look(scene["ground"], scene["land"].replace("lava", "lake"), vibe.hills * float(rng.uniform(0.7, 1.3)),
                            high=ROCK.get(scene["ground"], "6f6a62"), snow="eef4fa" if cold else None, lava=lava, **water)
        looks.append(dict(look, name=scene["name"]))
        dressing.append(vibes.words(assets.KIT, vibe, scene, rng))
        paving.append(dict(surface=scene["road"], marks=vibe.marks, verge=scenery.shade(scenery.GROUND[scene["ground"]][1], 0.82)))
    if vibe.over and rng.random() < 0.6:
        dressing[int(rng.integers(0, 3))] += " " + vibes.pick(rng, vibe.over)
    sky = plan["sky"]
    clouds = vibes.pick(rng, vibe.clouds)
    light = skies.theme(sky, clouds, vibes.pick(rng, vibe.far), snow="e2eaf2")
    share = [0, 0, 0]
    for _ in range(plan["tunnels"]):
        share[int(rng.integers(0, 3))] += 1
    gorges = [(), (), ()]
    if plan["bridge"]:
        gorges[int(rng.integers(0, 3))] = (vibe.bridge,)
    # a temper of the plan's style that suits the height of the place
    tempers = circuit.CHARACTERS[plan["character"]]
    suits = [1.0 / (0.2 + abs(float(exact.log((mood.climb + 6.0) / (1.5 * vibe.climb + 6.0))))) * rng.random() for mood in tempers]
    mood = tempers[suits.index(max(suits))]
    top = (mood.climb + vibe.climb) / 2 * float(rng.uniform(0.7, 1.1)) * TYPES[plan["kind"]]["race"] / 2700.0
    form = shape(heights=(0.0, top * float(rng.uniform(0.3, 1.0)), top * float(rng.uniform(0.0, 1.0)), 0.0),
                 hills=[(mood.hills + vibe.hills * 0.7) / 2] * 3, lanes=mood.lanes[int(rng.integers(0, len(mood.lanes)))],
                 tunnels=share, gorges=gorges)
    return SimpleNamespace(vibe=vibe, looks=looks, dressing=dressing, paving=paving, sky=sky, clouds=clouds, light=light, form=form, mood=mood)


# the colour of bare rock on each kind of ground
ROCK = {"redsand": "a85438", "redrock": "984a2c", "redearth": "8a4428", "black": "2e2a2a", "lava": "3a2c2a", "dark": "3c3a38", "sand": "b89a70",
        "white": "d8ccb0", "tan": "a08058", "ochre": "a06a34", "snow": "7a8090", "ice": "8aa0b4", "salt": "c8c0b8", "clay": "b8a890"}


def lit(sky):
    """Whether lamps and windows are on under this sky."""
    return skies.SKIES[sky]["lit"]


def lamplight(th, sky):
    """A night's road has the pools of light of its lamps."""
    return dict(th, lamps=("ff62b0", "4ae4f4") if sky == "neon" else ("ffb040", "ffd870")) if skies.SKIES[sky]["dark"] else th


# ---------------------------------------------------------------- bridges and tunnels

def structures(ctx):
    bridges.build(ctx, ctx["spans"])
    k, soup, looks = ctx["kit"], ctx["soup"], ctx["looks"]
    box = k["box"]
    pos, fwd, right, hw = ctx["pos"], ctx["fwd"], ctx["right"], ctx["hw"]
    tunnel, night = ctx["tunnel"], ctx["night"]
    n = len(pos)
    up = np.array([0.0, 1.0, 0.0])

    def at(i, lat, rise):
        return pos[i] + right[i] * lat + up * rise

    def quad(a, b, c, d, col, behind, glow=False):
        """A face a-b-c-d seen from the side away from `behind`."""
        tris = np.array([[a, b, c], [a, c, d]])
        soup.add(tris, col, (a + c) / 2, glow=glow, outward=tris.mean(1) - behind)

    red, white = lin("c8201a"), lin("e8e8e4")
    dim = 0.5 if night else 1.0
    if not tunnel.any():
        return
    frac = np.clip((np.arange(n) * (ctx["length"] / n) - ctx["start"]) % ctx["length"], 0, ctx["race"] - 1)
    mix = scenery.sector_weights(frac, ctx["race"])
    land = exact.dot(mix.T, np.array([lin(lk["ground"][0]) for lk in looks]))
    rock = exact.dot(mix.T, np.array([lin(lk["high"]) for lk in looks]))
    wall, roof_ = lin("55565e") * (0.75 if night else 1.0), lin("1c1e24")
    lamp = lin("ffd060")

    closed = ctx.get("closed", True)
    total = ctx["length"]
    step_m = total / n
    mouths = np.flatnonzero(tunnel & ~(np.roll(tunnel, 1) & np.roll(tunnel, -1)))
    flat = pos[:, [0, 2]]
    idx = np.arange(n)
    ids = np.flatnonzero(tunnel)
    width = np.full(n, 13.0)
    for i in ids:  # as broad as the room to the next stretch of road allows
        gap = np.abs(idx - i)
        if closed:
            gap = np.minimum(gap, n - gap)
        other = gap * step_m > 170.0
        free = (exact.hypot(*(flat[other] - flat[i]).T) - hw[other]).min() - hw[i] - 22.0 if other.any() else 60.0
        width[i] = min(max(free, 13.0), 55.0)
    narrow = width.copy()
    for k in range(-12, 13):
        narrow = np.minimum(narrow, np.where(np.roll(tunnel, k), np.roll(width, k), 60.0))
    width = narrow
    deep = {int(i): float(min(np.abs(mouths - i).min() * step_m / 60.0, 1.0)) for i in ids}

    def mound(i):
        """The mountain over sample i, left to right: (metres across, metres above the road)."""
        off, w = hw[i] + 9.7, width[i]
        d = deep.get(int(i), 0.0)
        top = CEIL + 5.0 + (6.0 + 22.0 * d * d * (3 - 2 * d)) * min(w / 40.0, 1.0)
        half = [(off + w, -4.0), (off + 0.65 * w, 0.34 * top), (off + 0.35 * w, 0.64 * top),
                (off + 1.6, max(0.8 * top, CEIL + 2.0)), (off * 0.45, 0.94 * top)]

        def rough(k, rise):
            return rise * (1.0 + 0.13 * exact.sin(i * 0.19 + k * 2.3) + 0.08 * exact.sin(i * 0.067 + k * 5.1))

        out = [(-x, max(rough(k, h), CEIL + 1.4) if x <= off + 2 else (h if k == 0 else rough(k, h))) for k, (x, h) in enumerate(half)]
        out.append((0.0, max(rough(5, top), CEIL + 2.0)))
        out += [(x, max(rough(10 - k, h), CEIL + 1.4) if x <= off + 2 else (h if k == 0 else rough(10 - k, h)))
                for k, (x, h) in reversed(list(enumerate(half)))]
        return out

    for i in np.flatnonzero(tunnel):
        j = (i + 1) % n
        o0, o1 = hw[i] + 9.7, hw[j] + 9.7
        mid = (pos[i] + pos[j]) / 2
        if tunnel[j]:
            for side in (1, -1):
                far = mid + right[i] * side * 60
                quad(at(i, side * o0, -0.8), at(j, side * o1, -0.8), at(j, side * o1, CEIL), at(i, side * o0, CEIL), wall, far, True)
                in0, in1 = side * (o0 - 0.05), side * (o1 - 0.05)
                quad(at(i, in0, 0.9), at(j, in1, 0.9), at(j, in1, 1.7), at(i, in0, 1.7),
                     red if (i // 3) % 2 else white * 0.85, far, True)
                quad(at(i, in0, 5.6), at(j, in1, 5.6), at(j, in1, 5.9), at(i, in0, 5.9), lamp * 0.8, far, True)
            quad(at(i, -o0, CEIL), at(i, o0, CEIL), at(j, o1, CEIL), at(j, -o1, CEIL), roof_, mid + up * 40, True)
            if i % 4 < 2:
                for side in (1, -1):
                    lat = side * 4.0
                    quad(at(i, lat - 0.4, CEIL - 0.06), at(i, lat + 0.4, CEIL - 0.06), at(j, lat + 0.4, CEIL - 0.06),
                         at(j, lat - 0.4, CEIL - 0.06), lamp, mid + up * 40, True)
            a, b = mound(i), mound(j)
            third_i = int(np.argmax(mix[:, i]))
            snow = looks[third_i].get("snow")
            for seg in range(10):
                q = [at(i, *a[seg]), at(i, *a[seg + 1]), at(j, *b[seg + 1]), at(j, *b[seg])]
                high_ = (a[seg][1] + a[seg + 1][1]) / 2
                stone = min(max((high_ - 6.0) / 18.0, 0.0), 0.85)
                col = land[i] * (1 - stone) + rock[i] * stone
                if snow and high_ > 22.0:
                    col = lin(snow) * (0.6 if night else 0.92)
                grain = 1.0 + 0.09 * exact.sin((i // 3) * 1.7 + seg * 2.1) + 0.06 * exact.sin((i // 5) * 2.9 + seg)
                soup.add([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], col * grain, mid, outward=soup.UP)
    for i in np.flatnonzero(tunnel):
        for step in (-1, 1):
            if tunnel[(i + step) % n]:
                continue
            off = hw[i] + 9.7
            o = [at(i, *m) for m in mound(i)]
            a, b, c, d = at(i, -off, -1.5), at(i, -off, CEIL), at(i, off, CEIL), at(i, off, -1.5)
            mid_ = len(o) // 2
            tris = [[o[0], a, b], [b, c, o[mid_]], [c, d, o[-1]]]
            tris += [[o[k], b, o[k + 1]] for k in range(mid_)]
            tris += [[c, o[k + 1], o[k]] for k in range(mid_, len(o) - 1)]
            inside = pos[i] - fwd[i] * step * 20 + up * 3
            # the cliff face is the mountain's own rock, darkest over the mouth
            face = np.array(tris)
            rise = np.clip((face[..., 1] - pos[i, 1]) / 30.0, 0.0, 1.0)[..., None]
            soup.add(face, (rock[i] * 0.75 + land[i] * 0.25) * (0.62 + 0.6 * rise), pos[i], outward=face.mean(1) - inside)
            # a portal of cast concrete stands out from it
            stone, yaw = lin("8c8a86") * dim, exact.atan2(fwd[i, 0], fwd[i, 2])
            for side in (1, -1):
                p = at(i, side * (off + 0.9), CEIL / 2 - 0.6) + fwd[i] * step * 0.5
                soup.add(box(p, (1.9, CEIL + 4.4, 1.6), yaw), stone, pos[i])
            p = at(i, 0.0, CEIL + 1.75) + fwd[i] * step * 0.5
            soup.add(box(p, (2 * off + 5.0, 1.5, 2.0), yaw), stone * 1.12, pos[i])
            # a hazard band over the mouth
            out = fwd[i] * step * 0.25
            blocks = 16
            for seg in range(blocks):
                l0, l1 = -off + 2 * off * seg / blocks, -off + 2 * off * (seg + 1) / blocks
                quad(at(i, l0, CEIL) + out, at(i, l1, CEIL) + out, at(i, l1, CEIL + 1.0) + out, at(i, l0, CEIL + 1.0) + out,
                     red if seg % 2 else white, inside, True)


# ---------------------------------------------------------------- the test

def sample_tris(tris, spacing=2.0):
    """Points over triangles, no further apart than about `spacing`."""
    edges = np.stack([exact.norm(tris[:, 1] - tris[:, 0], axis=1), exact.norm(tris[:, 2] - tris[:, 1], axis=1),
                      exact.norm(tris[:, 0] - tris[:, 2], axis=1)])
    n = np.clip(np.ceil(edges.max(0) / spacing), 1, 24).astype(int)
    out = []
    for k in np.unique(n):
        ij = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k
        bary = np.stack([1 - ij[:, 0] - ij[:, 1], ij[:, 0], ij[:, 1]], 1)
        out.append(sum(bary[:, c, None] * tris[n == k][:, None, c] for c in range(3)).reshape(-1, 3))
    return np.concatenate(out)


def intrusions(tris, pos, hw, fwd):
    """How many points of the world stand inside the space a car can drive through."""
    # each sample answers for its own metre of road, a strip straight across: which samples does each square of land meet?
    square, half = 4.0, 1.15
    lo = pos[:, [0, 2]].min(0) - 48.0
    wide, deep = ((pos[:, [0, 2]].max(0) - lo) / square).astype(int) + 13

    def square_of(x, z):
        return ((x - lo[0]) / square).astype(int) * deep + ((z - lo[1]) / square).astype(int)

    lat = np.arange(-1.0, 1.01, 0.1) * (hw[:, None] + DRIVE)
    x, z = pos[:, :1] - fwd[:, 1:] * lat, pos[:, 2:] + fwd[:, :1] * lat
    meets = np.unique(np.concatenate([square_of(x + dx, z + dz) * len(pos) + np.arange(len(pos))[:, None]
                                      for dx in (-1.7, 1.7) for dz in (-1.7, 1.7)]))  # no point of a strip is further from these
    squares, samples = np.divmod(meets, len(pos))
    first = np.searchsorted(squares, np.arange(wide * deep + 1))
    # how low and how high the road runs there and in the two squares all round
    low, high = np.full(wide * deep, np.inf), np.full(wide * deep, -np.inf)
    np.minimum.at(low, squares, pos[samples, 1])
    np.maximum.at(high, squares, pos[samples, 1])
    low, high = [grid.reshape(wide, deep) for grid in (low, high)]
    for axis in (0, 1):
        low = np.min([np.roll(low, k, axis) for k in range(-2, 3)], axis=0)
        high = np.max([np.roll(high, k, axis) for k in range(-2, 3)], axis=0)

    # triangles that may reach in: those with their middle by the road, small ones only if at the right height
    cell = 24.0
    by_road = np.zeros((int(wide * square / cell) + 2, int(deep * square / cell) + 2), bool)
    x, z = ((pos[:, [0, 2]] - lo) / cell).astype(int).T
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            by_road[x + dx, z + dz] = True
    if fast.LIB:
        road = dict(zip(("pos", "hw", "fwd", "low", "high"), fast.numbers(pos, hw, fwd, low, high)))
        road.update(zip(("first", "samples"), fast.numbers(first, samples, kind=np.int64)), by_road=by_road)
        rules = fast.Clearance(**{name: part.ctypes.data for name, part in road.items()}, lo=tuple(lo), square=square, cell=cell, half=half,
                               drive=DRIVE, wide=wide, deep=deep, cells_wide=by_road.shape[0], cells_deep=by_road.shape[1])
        return fast.LIB.febbre_intrusions(tris.ctypes, len(tris), tris.strides[1] // 8, ctypes.byref(rules))
    mid = (tris[:, 0] + tris[:, 1] + tris[:, 2]) / 3
    x, z = np.floor((mid[:, [0, 2]] - lo) / cell).astype(int).T
    near = np.flatnonzero((x >= 0) & (z >= 0) & (x < by_road.shape[0]) & (z < by_road.shape[1]))
    near = near[by_road[x[near], z[near]]]
    tris, mid = tris[near], mid[near]
    at = square_of(mid[:, 0], mid[:, 2])
    big = np.abs(tris - mid[:, None])[..., [0, 2]].max((1, 2)) > 2 * square
    tris = tris[big | ((tris[..., 1].max(1) > low.ravel()[at] + 0.16) & (tris[..., 1].min(1) < high.ravel()[at] + 5.5))]
    if not len(tris):
        return 0
    pts = sample_tris(tris)
    pts = pts[(pts[:, 0] > lo[0]) & (pts[:, 2] > lo[1]) & (pts[:, 0] < lo[0] + wide * square) & (pts[:, 2] < lo[1] + deep * square)]
    at = square_of(pts[:, 0], pts[:, 2])
    count = first[at + 1] - first[at]
    point = np.repeat(np.arange(len(pts)), count)
    i = samples[np.repeat(first[at] - np.cumsum(count) + count, count) + np.arange(len(point))]
    # across and along each sample's own metre of road: heights are compared abreast
    rise = pts[point, 1] - pos[i, 1]
    in_height = (rise > 0.16) & (rise < 5.5)
    rise, point, i = rise[in_height], point[in_height], i[in_height]
    dx, dz = pts[point, 0] - pos[i, 0], pts[point, 2] - pos[i, 2]
    d = np.abs(dz * fwd[i, 0] - dx * fwd[i, 1])
    inside = (np.abs(dx * fwd[i, 0] + dz * fwd[i, 1]) <= half) & (d < hw[i] - 0.3 + np.where(rise > 0.75, DRIVE, 0.0))
    return len(np.unique(point[inside]))


def check(way, tris, ground, steepest=0.085, deepest=6.0):
    """Every rule a finished track has to keep; returns what it breaks (nothing: [])."""
    a, info, bridge, cross = way.a, way.info, way.bridge, way.cross
    pos = a[:, :3].astype(float)
    hw = a[:, 5].astype(float)
    n = len(pos)
    broken = []
    closed = info["closed"]
    length = info["total"]
    if not 0.94 * info["target"] <= info["length"] <= 1.06 * info["target"]:
        broken.append("length %.0f" % info["length"])
    steps = exact.norm(np.diff(np.vstack([pos, pos[:1]]) if closed else pos, axis=0), axis=1)
    if steps.max() > 2.6 or steps.min() < 1.5:
        broken.append("uneven samples %.2f..%.2f" % (steps.min(), steps.max()))
    bends = bt.radii(pos[:, [0, 2]], length / n)
    radius = (bends if closed else bends[8:-8]).min()
    if radius < 34.0:
        broken.append("bend radius %.0f" % radius)
    rises = np.abs(np.roll(pos[:, 1], -4) - np.roll(pos[:, 1], 4))
    grade = (rises if closed else rises[4:-4]).max() / (8 * length / n)
    if grade > steepest:
        broken.append("grade %.3f" % grade)
    i, j = bt.near_pairs(pos[:, [0, 2]], 2 * (hw.max() + DRIVE), 150.0 * n / length, closed)
    close = exact.hypot(*(pos[i] - pos[j])[:, [0, 2]].T) < hw[i] + hw[j] + 2 * DRIVE
    i, j = i[close], j[close]
    if cross is None and len(i):
        broken.append("two stretches of road overlap")
    if cross is not None:
        rise = pos[i, 1] - pos[j, 1]
        if (np.abs(rise) < bridges.DECK + 6.3).any():
            broken.append("crossing too low")
        if not bridge[np.where(rise > 0, i, j)].all():
            broken.append("over road not on the bridge")
    count = intrusions(tris, pos, hw, a[:, 3:5].astype(float))
    if count:
        broken.append("%d points of scenery on the drivable road" % count)
    for ids, *_ in way.spans:
        mid = pos[ids[len(ids) // 2]]
        if way.cross is None and mid[1] - ground(mid[0], mid[2]) < 8.0:
            broken.append("a bridge over nothing")
    right = np.stack([-a[:, 4], np.zeros(n), a[:, 3]], 1)
    for i in range(0, n, 3):
        if bridge[i]:
            continue
        for lat in (0.0, hw[i] + 8.0, -hw[i] - 8.0):
            p = pos[i] + right[i] * lat
            drop = pos[i, 1] - ground(p[0], p[2])
            if not (-0.9 if lat else 0.05) <= drop <= (deepest if lat else 3.0):  # beside it the land meets the verge
                broken.append("land %.1f m under the road at %.0f m" % (drop, i * length / n))
                return broken
    return broken


# ---------------------------------------------------------------- one track

def srgb(linear):
    """Linear colours as picture bytes."""
    return (exact.power(np.clip(linear, 0.0, 1.0), 1 / 2.2) * 255).astype(np.uint8)


def land_picture(size, origin, world, land):
    """The land from above, `size` pixels."""
    W, H = size
    step = land["xs"][1] - land["xs"][0]
    dz, dx = np.gradient(land["height"], step)
    shade = np.clip(1.0 - 0.9 * dx - 1.1 * dz, 0.5, 1.5)[..., None]  # the sun comes from the top left
    colour = np.where(land["wet"][..., None], land["water"], land["colour"] * shade)
    # the land the driver knows runs on to every edge: past what was modelled it is repeated, turned back on itself
    # and bent this way and that, so no seam or mirror shows
    colour = colour[12:-12, 12:-12]
    high, wide = colour.shape[:2]
    x, z = [(origin[k] + (np.arange(n) + 0.5) / n * world[k] - land[axis][12]) / step
            for k, n, axis in ((0, W, "xs"), (1, H, "zs"))]
    x, z = np.meshgrid(x, z)
    beyond = exact.hypot(x - np.clip(x, 0, wide - 1), z - np.clip(z, 0, high - 1))
    bend = np.clip(beyond * 0.6, 0.0, 130.0 / step)
    x, z = [at + bend * (exact.sin(x * step / a + z * step / b) + 0.5 * exact.sin(z * step / c - x * step / d + 2.0))
            for at, a, b, c, d in ((x, 210.0, 330.0, 90.0, 140.0), (z, 370.0, -190.0, 120.0, 80.0))]
    x, z = [np.abs((at + n - 1) % (2 * n - 2) - (n - 1)) for at, n in ((x, wide), (z, high))]
    col, row = np.minimum(x.astype(int), wide - 2), np.minimum(z.astype(int), high - 2)
    fx, fz = (x - col)[..., None], (z - row)[..., None]
    top = colour[row, col] * (1 - fx) + colour[row, col + 1] * fx
    low = colour[row + 1, col] * (1 - fx) + colour[row + 1, col + 1] * fx
    return Image.fromarray(srgb(top * (1 - fz) + low * fz))


def scattered(origin, world, pos, land, placed):
    """More of the same houses, trees and rocks over the country away from the road, in clumps, so the
    picture is a whole land and not a little scene round the street."""
    rng = exact.Rng(len(pos))
    kinds = [p for p in placed if p[4] < 12.0]
    if not kinds:
        return []
    step = land["xs"][1] - land["xs"][0]
    road = pos[::6][:, [0, 2]]
    # from further up (a long road, a wide picture) they are specks: fewer clumps, or they turn into noise
    share = min(1.0, 1500.0 / world[0])
    clumps = int(world[0] * world[1] / 9000.0 * share * share * share)
    out = []
    for centre in origin + rng.random((clumps, 2)) * world:
        colour, square, _, _, half = kinds[rng.integers(len(kinds))]
        for x, z in centre + rng.normal(0.0, 22.0, (rng.integers(3, 14), 2)):
            col, row = int((x - land["xs"][0]) / step), int((z - land["zs"][0]) / step)
            wet = 0 <= row < land["wet"].shape[0] and 0 <= col < land["wet"].shape[1] and land["wet"][row, col]
            if not wet and exact.hypot(road[:, 0] - x, road[:, 1] - z).min() > 90.0:
                out.append((colour, square, x, z, half * rng.uniform(0.8, 1.1)))
    return out


def card(path, th, data, way):
    """The picture the menus show: the land of the three sectors from above, its woods, water and
    houses, the road with its bridge and tunnels."""
    W, H = 904, 520
    info, bridge, tunnel = way.info, way.bridge, way.tunnel
    pos = data["pos"]
    mn, mx = pos[:, [0, 2]].min(0), pos[:, [0, 2]].max(0)
    size = max((mx[0] - mn[0]) / 0.78, (mx[1] - mn[1]) / 0.68 * W / H)
    world = np.array([size, size * H / W])
    origin = (mn + mx) / 2 - world / 2
    uv = lambda p: ((np.array([p[0], p[2]]) - origin) / world).round(4).tolist()
    fine = 2  # drawn at twice the size, for smooth edges
    img = land_picture((W * fine, H * fine), origin, world, data["land"])
    d = ImageDraw.Draw(img)
    metre = W * fine / size
    windows = []
    things = data["placed"] + scattered(origin, world, pos, data["land"], data["placed"])
    for colour, square, x, z, half in sorted(things, key=lambda p: p[3]):
        px, pz = (np.array([x, z]) - origin) / world * [W * fine, H * fine]
        r = float(np.clip(half * metre, 2.0, 16.0 * fine))  # a great hall is not a slab over the map
        fill = "#%02x%02x%02x" % tuple(srgb(np.asarray(colour) * (1.0 + 0.2 * exact.sin(x * 3.1 + z))))
        if square:
            d.rectangle((px - r + 2, pz - r * 0.8 + 3, px + r + 3, pz + r * 0.8 + 4), fill="#1c1e22")
            d.rectangle((px - r, pz - r * 0.8, px + r, pz + r * 0.8), fill=fill)
            windows.append((px, pz))
        else:
            d.ellipse((px - r + 1, pz - r + 2, px + r + 2, pz + r + 3), fill="#%02x%02x%02x" % tuple(srgb(np.asarray(colour) * 0.3)))
            d.ellipse((px - r, pz - r, px + r, pz + r), fill=fill)
    if th.get("lamps"):
        img = Image.blend(img, Image.new("RGB", img.size, "#070a1c"), 0.55)
        d = ImageDraw.Draw(img)
        for px, pz in windows:
            d.rectangle((px - 2, pz - 2, px + 2, pz + 2), fill="#ffd070")
    pts = [tuple((np.array(uv(p)) * img.size).tolist()) for p in pos]
    lap = pts + pts[:2] if info["closed"] else pts

    def line(run, colour, width):
        d.line(run, fill=colour, width=width * fine, joint="curve")

    line(lap, "#d8d4c8", 21)
    line(lap, "#15161a", 16)
    for mask, edge in ((tunnel, "#ffd060"), (bridge, "#d11a1a")):
        ids = np.flatnonzero(mask)
        for part in np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1) if len(ids) else []:
            run = [pts[i] for i in part]
            line(run, edge, 28)
            line(run, "#15161a", 16)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(path + "_top.png")
    at = data["at"]
    finish = info["start_s"] + (0.0 if info["closed"] else info["length"])
    # the line drawn on the card: a lap, or start to finish of an open road
    line = pos if info["closed"] else pos[at(info["start_s"]):at(finish) + 1]
    route = dict(closed=info["closed"], image_size=[W, H], world_rect=[*origin.tolist(), *world.tolist()],
                 points=[uv(p) for p in line[::3]], surface=["tarmac"] * len(line[::3]),
                 start=uv(pos[at(info["start_s"])]), finish=uv(pos[at(finish)]),
                 checkpoints=[uv(c["pos"]) for c in data["checkpoints"]])
    with open(path + "_route.json", "w") as f:
        json.dump(route, f)


def named(rng, vibe, kind):
    return "%s %s" % (vibes.pick(rng, vibe.names), vibes.pick(rng, TAILS[kind]))


def chip(vibe, sky):
    return "%s  ·  %s" % (vibe.chip, TIME_CHIP.get(sky, sky.upper()))


def kind_of(plan):
    """The kind of road it gets: a technical lap has no stretch straight enough for a figure of eight to cross itself on."""
    return "long" if plan["kind"] == "eight" and plan["character"] == "technical" else plan["kind"]


def make(out, seed, plan, tell):
    """Draws, builds, tests and writes one track; `plan` says what it should be. Returns its id."""
    tid = "algo_%d" % seed
    failures = []
    for attempt in range(40):  # as many as it takes: the player is never told
        rng = exact.Rng([seed, attempt])
        kind, character, sky = kind_of(plan), plan["character"], plan["sky"]
        if attempt >= 5:  # something in this plan keeps failing: without tunnels and valleys
            plan = dict(plan, tunnels=0, bridge=False)
        try:
            tell(0.01, "Drawing the circuit")
            made = design(rng, plan)
            vibe, looks = made.vibe, made.looks
            th = lamplight(made.light, sky)
            way = road(rng, kind, made.mood, made.form, made.mood.grade)
            name = named(rng, vibe, kind)
            info, tunnel, cross = way.info, way.tunnel, way.cross
            info["surfaces"] = [SURFACES[p["surface"]]["feel"] for p in made.paving]
            world, written = {}, {}

            def dress(ctx, hooks):
                placer = Placer(ctx, hooks, exact.Rng([seed, attempt, 2]), lit(sky))
                for k, scene in enumerate(made.dressing):
                    tell(0.46 + 0.08 * k, "Dressing the %s" % looks[k]["name"])
                    placer.dress(k, scene)
                least = emptiest(ctx)
                if least < 3:
                    raise ValueError("a bare stretch: %d things in 100 m" % least)

            def finish(meta, blob, data):
                tell(0.82, "Testing every metre")
                broken = check(way, world["soup"].triangles(), world["ground"], made.mood.grade + 0.01, 40.0 if any(lk["drop"] or lk["lakes"] for lk in looks) else 9.0)
                if broken:
                    raise ValueError("; ".join(broken))
                tell(0.95, "Saving")
                n_tunnels = int((tunnel & ~np.roll(tunnel, 1)).sum())
                extras = (["crossing"] if cross else []) + (["bridge"] if len(way.spans) > bool(cross) else []) + (
                    ["%d tunnel%s" % (n_tunnels, "s" if n_tunnels > 1 else "")] if n_tunnels else [])
                km, laps = info["length"] / 1000.0, TYPES[kind]["laps"]
                meta.update(sky=th["sky"], night=skies.SKIES[sky]["dark"], look=vibe.key, effect=vibe.effect,
                            ground=looks[0]["ground"], stone=looks[0]["high"], weather="cloudy" if made.clouds in ("overcast", "storm") else "clear")
                meta["algo"] = dict(version=VERSION, seed=seed, character=character, kind=kind, vibe=vibe.key, mood=sky,
                                    clouds=made.clouds, tunnels=n_tunnels, looks=[lk["name"] for lk in looks], dressing=made.dressing)
                meta["card"] = dict(
                    id=tid, laps=laps, open=False, name=name, name_jp="", chip=chip(vibe, sky),
                    tagline="%d laps of %.1f km. %s%s." % (laps, km, made.mood.tells, ", " + ", ".join(extras) if extras else ""),
                    season=SEASON.get(vibe.effect, "summer"), medals=medals(way.profile))
                path = os.path.join(out, tid)
                with open(path + ".bin.gz", "wb") as f:
                    f.write(fast.pack(blob))
                with open(path + "_shade.gz", "wb") as f:
                    f.write(fast.pack(data["shade"]))
                data.update(land=world["land"], placed=world["placed"])
                card(path, th, data, way)
                preview.write(path, meta, blob)  # what the menus draw behind its card
                with open(path + ".json.tmp", "w") as f:
                    json.dump(meta, f)
                os.replace(path + ".json.tmp", path + ".json")  # the .json last: it marks the track whole
                written["ok"] = True

            def bridges_and_tunnels(ctx):
                structures(ctx)
                world.update(ctx)

            bt.build(tid, dict(th=th, way=way, looks=looks, seed=[seed, attempt, 1], night=skies.SKIES[sky]["dark"],
                               tell=tell, dress=dress, structures=bridges_and_tunnels, finish=finish, paving=made.paving))
            if written:
                return tid
        except Exception as e:  # any failure: draw again with fresh dice
            failures.append("%s: %s" % (type(e).__name__, e))
            print("track %s attempt %d rejected: %s" % (tid, attempt, failures[-1]), file=sys.stderr)
    raise RuntimeError("could not build %s: %s" % (tid, failures[-1]))


def medals(profile):
    """Seconds a lap for gold, silver and bronze, from how fast the road can be driven."""
    gold = profile.time * GOLD
    return dict(gold=round(gold, 1), silver=round(gold * 1.08, 1), bronze=round(gold * 1.26, 1))


def plans(seed, count, recent=()):
    """What the tracks of a set are: every kind and character in turn, no vibe twice, first those the player has
    not seen lately (recent), at most a third of them by night, two to four with tunnels, about half over a valley."""
    rng = exact.Rng([seed, 77])

    def deal(cards):
        """`count` cards off a pack that is shuffled again each time it runs out."""
        out = []
        while len(out) < count:
            out += [cards[k] for k in rng.permutation(len(cards))]
        return out[:count]

    kinds, characters = deal(list(TYPES)), deal(list(circuit.CHARACTERS))
    order = [str(v) for v in rng.permutation(list(vibes.VIBES))]
    order.sort(key=lambda v: v in recent)
    nights = max(count // 3, 1)
    chosen, times = [], []
    while len(chosen) < count:
        if not order:
            order = [str(v) for v in rng.permutation(list(vibes.VIBES))]
        vibe = vibes.VIBES[order.pop(0)]
        choices = [sky for sky in vibe.sky if times.count(sky) < 2] or vibe.sky  # a set shows many hours of the day
        if sum(skies.SKIES[t]["dark"] for t in times) >= nights:
            day = [sky for sky in choices if not skies.SKIES[sky]["dark"]]
            if not day and order:
                continue
            choices = day or choices
        chosen.append(vibe.key)
        times.append(vibes.pick(rng, choices))
    tunnels = set(rng.choice(count, min(count, int(rng.integers(2, 5))), replace=False).tolist())
    return [dict(vibe=chosen[i], sky=times[i], character=characters[i], kind=kinds[i], bridge=bool(rng.random() < 0.5),
                 tunnels=int(rng.integers(1, 3)) if i in tunnels else 0) for i in range(count)]


def throttle(path, ahead):
    """Never more than a share of one core: the game writes how many cores all the builders may use to `path`, as it
    sees its own frame rate. The `ahead` tracks before this one take theirs first; what is left of the next core is
    this one's. After every slice of CPU time this sleeps the rest away."""
    slice_s = 0.05

    def pause(_sig, _frame):
        while True:
            try:
                with open(path) as f:
                    cores = float(f.read())
            except (OSError, ValueError):
                cores = 0.8
            duty = max(min(cores - ahead(), 1.0), 0.0)
            if duty >= 0.02:
                break
            time.sleep(0.25)
        time.sleep(slice_s * (1.0 - duty) / duty)

    signal.signal(signal.SIGPROF, pause)
    signal.setitimer(signal.ITIMER_PROF, slice_s, slice_s)


_worker = None  # in a process of `--jobs`: where its reports go and which tracks are finished


def start_worker(reports, finished, duty):
    global _worker
    _worker = SimpleNamespace(reports=reports, finished=finished, track=0)

    def end_with_parent():
        multiprocessing.parent_process().join()
        os._exit(1)

    threading.Thread(target=end_with_parent, daemon=True).start()
    if duty:
        throttle(duty, lambda: _worker.track - sum(_worker.finished[:_worker.track]))


def work(out, i, seed, plan):
    """Track i of a set, in a process of its own."""
    _worker.track = i
    make(out, seed, plan, lambda share, text: _worker.reports.put((i, share, text)))
    _worker.finished[i] = 1


def be_quiet(duty):
    """A builder the game started goes when the game does, takes only time nothing else wants, and with a `duty`
    file only its share of a core. Returns that file, "" where it cannot be followed."""
    try:
        # go when the game does, however it ends (Batocera's exit hotkey kills it): PR_SET_PDEATHSIG
        ctypes.CDLL(None).prctl(1, signal.SIGKILL)
    except (OSError, AttributeError, TypeError):  # not on this system
        pass
    try:
        os.nice(19)
        # and only time nothing else wants: the game may be racing on these cores
        os.sched_setscheduler(0, os.SCHED_IDLE, os.sched_param(0))
    except (OSError, AttributeError):
        pass
    if sys.platform == "win32":  # the same there; it has no timer for `throttle`
        ctypes.windll.kernel32.SetPriorityClass(-1, 0x40)
        duty = ""
    return duty


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--count", type=int, default=6)
    ap.add_argument("--progress", default="")
    ap.add_argument("--duty", default="")
    ap.add_argument("--jobs", type=int, default=1, help="tracks built at the same time")
    # for single tracks (the online pool); a set of several keeps its own mix
    ap.add_argument("--kind", choices=list(TYPES) + ["any"], default="")
    # the styles (and looks) asked for, one per track in order, comma separated
    ap.add_argument("--character", default="")
    ap.add_argument("--vibe", default="")
    ap.add_argument("--recent", default="", help="vibes the player has just had, to come last")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    args.duty = be_quiet(args.duty)
    # shares: how far each track has got that is being built, 0 to 1
    state = dict(seed=args.seed, count=args.count, shares={}, text="Rolling the dice", done=[], finished=False, error="")

    def publish():
        if not args.progress:
            return
        with open(args.progress + ".tmp", "w") as f:
            json.dump(state, f)
        os.replace(args.progress + ".tmp", args.progress)

    def tell(i, share, text):
        if ids[i] not in state["done"]:  # a track drawn again must not send its bar backwards
            state["shares"][ids[i]] = max(state["shares"].get(ids[i], 0.0), round(float(share), 3))
            state["text"] = text
            publish()

    def ready(i):
        state["done"].append(ids[i])
        state["shares"].pop(ids[i], None)
        publish()
        print(ids[i], flush=True)

    def build_together(wanted):
        """`jobs` at a time and the first ones first; only this process writes the progress."""
        reports, finished = multiprocessing.Queue(), multiprocessing.RawArray("b", [i not in wanted for i in range(args.count)])
        pool = ProcessPoolExecutor(min(args.jobs, len(wanted)), initializer=start_worker, initargs=(reports, finished, args.duty))
        try:
            building = {pool.submit(work, args.out, i, args.seed * 10 + i, every[i]): i for i in wanted}
            while building:
                try:
                    tell(*reports.get(timeout=0.1))
                except queue.Empty:
                    pass
                for job in [job for job in building if job.done()]:
                    job.result()  # raises what went wrong in there
                    ready(building.pop(job))
        finally:
            pool.shutdown(cancel_futures=True)

    publish()
    try:
        every = plans(args.seed, args.count, args.recent.split(","))
        for key, asked, known in (("character", args.character, circuit.CHARACTERS), ("vibe", args.vibe, vibes.VIBES)):
            for plan, value in zip(every, asked.split(",") if asked else []):
                if value not in known:
                    raise ValueError("unknown %s: %s" % (key, value))
                plan[key] = value
        for i, plan in enumerate(every):
            allowed = vibes.VIBES[plan["vibe"]].sky
            if plan["sky"] not in allowed:  # another vibe was asked for
                plan["sky"] = allowed[(args.seed + i) % len(allowed)]
        if args.kind or (args.character and args.count < len(TYPES)):
            args.kind = args.kind or "any"
            # a lone track would always be a figure eight with a tunnel: throw dice instead
            for i, plan in enumerate(every):
                dice = exact.Rng([args.seed, i, 5])
                loops = list(TYPES)
                plan["kind"] = loops[int(dice.integers(0, len(loops)))] if args.kind == "any" else args.kind
                plan["tunnels"] = int(dice.integers(1, 3)) if dice.random() < 0.5 else 0
        ids = ["algo_%d" % (args.seed * 10 + i) for i in range(args.count)]
        whole = lambda tid: all(os.path.exists(os.path.join(args.out, tid + x))
                                for x in (".json", ".bin.gz", "_top.png", "_route.json"))
        wanted = [i for i in range(args.count) if not whole(ids[i])]
        for i in set(range(args.count)) - set(wanted):  # a set taken up again keeps what it already has
            ready(i)
        if min(args.jobs, len(wanted)) > 1:
            build_together(wanted)
        else:
            if args.duty:
                throttle(args.duty, lambda: 0)
            for i in wanted:
                make(args.out, args.seed * 10 + i, every[i], lambda share, text: tell(i, share, text))
                ready(i)
        state.update(finished=True, text="All tracks ready")
    except Exception as e:
        state.update(error=str(e))
        publish()
        raise
    finally:
        # the throttle's timer must not outlive its handler: SIGPROF would kill the way out
        if args.duty:
            signal.setitimer(signal.ITIMER_PROF, 0)
    publish()


if __name__ == "__main__":
    main()
