#!/usr/bin/env python3
"""The shade map darkens what it should and nothing else: python3 tests/tools/test_shade_map.py"""
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre"))
import fast  # noqa: E402
import shade_map  # noqa: E402


def quad(a, b, c, d):
    return [[a, b, c], [a, c, d]]


def flat(x0, x1, z0, z1, y):
    return quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))


# flat ground 200 m each way; a road along x through z = 40; a house 6 m high at the origin;
# a beam 6 m over the road. The sun stands in the east (+x), 30 degrees up.
xs = zs = np.arange(-100.0, 101.0, 4.0)
land = dict(xs=xs, zs=zs, height=np.zeros((len(zs), len(xs))))
road = np.array(flat(-60, 60, 34, 46, 0.0), float)
house = np.array(flat(-5, 5, -5, 5, 6.0) + quad((-5, 0, -5), (5, 0, -5), (5, 6, -5), (-5, 6, -5)), float)
beam = np.array(flat(-2, 2, 34, 46, 6.0), float)
sun = (math.cos(math.radians(30)), math.sin(math.radians(30)), 0.0)
data = shade_map.bake(np.concatenate([house, beam, road]), road, land, sun)

magic, x0, z0, texel, base, width, height, count = struct.unpack_from("<4s4f3i", data)
assert magic == b"SHD2" and len(data) == 32 + width * height * 5 and count == 0
shade = np.frombuffer(data, np.uint8, width * height * 3, 32).reshape(height, width, 3) / 255.0
floor = np.frombuffer(data, "<f2", width * height, 32 + width * height * 3).reshape(height, width) + base


def at(x, z):
    col, row = int((x - x0) / texel), int((z - z0) / texel)
    return shade[row, col, 0], shade[row, col, 1], floor[row, col]


far_sky, far_sun, far_floor = at(-30, -30)
assert far_sky > 0.99 and far_sun > 0.99 and abs(far_floor) < 0.1, "open flat ground is unshaded"
assert at(-6.5, 0)[0] < 0.8, "the foot of a wall sees less sky"
assert at(-9, 0)[1] < 0.2, "shadow on the side away from the sun"
assert at(9, 0)[1] > 0.9, "none on the side towards it"
assert at(-30, 0)[1] > 0.9, "a 6 m house under a 30 degree sun casts about 10 m"
for x in (-4.0, 0.0, 4.0):
    sky, lit, _ = at(x, 40)
    assert sky > 0.99 and lit > 0.99, "a beam over the road shades nothing on it"
assert (shade[[0, -1], :, :2] > 0.99).all() and (shade[:, [0, -1], :2] > 0.99).all(), "the border stays open"
# water is marked beside the road, not on it
wet = np.zeros((len(zs), len(xs)), bool)
wet[:, xs > 50] = True
data = shade_map.bake(road, road, dict(land, wet=wet), sun, np.array([[1.0, 5.0, 2.0, 1.0, 0.5, 0.1]]))
shade = np.frombuffer(data, np.uint8, width * height * 3, 32).reshape(height, width, 3)
assert shade[int((0 - z0) / texel), int((80 - x0) / texel), 2] == 255
assert shade[int((40 - z0) / texel), int((55 - x0) / texel), 2] == 0 and shade[..., 2][:, :width // 2].max() == 0
assert struct.unpack_from("<i", data, 28)[0] == 1 and data[-24:] == np.array([1, 5, 2, 1, 0.5, 0.1], "<f4").tobytes()

# a lamp is a small glowing face a few metres over the roadside; a lit wall is none
glow = lambda c: (c[..., 0] > 0.8) & (c[..., 2] < 0.3)
pos, hw = np.array([[x, 0.0, 40.0] for x in range(-60, 61, 2)], float), np.full(61, 6.0)
faces = np.array(quad((0, 5, 49), (0.5, 5, 49), (0.5, 5.5, 49), (0, 5.5, 49)) + quad((0, 2, 49), (9, 2, 49), (9, 8, 49), (0, 8, 49)), float)
found = shade_map.lamps(faces, np.broadcast_to((1.0, 0.6, 0.1), faces.shape), pos, hw, glow)
assert len(found) == 1 and abs(found[0, 1] - 5.25) < 0.3 and found[0, 3] == 1.0

# the C gives the bytes that the Python gives
assert fast.LIB, "no native library for this machine: see tools/febbre/native/build.sh"
rng = np.random.default_rng(0)
heap = rng.uniform((-90, 0, -90), (90, 12, 90), (4000, 3))[:, None] + rng.uniform(-9, 9, (4000, 3, 3))
fast_one = shade_map.bake(heap, road, land, sun)
library, fast.LIB = fast.LIB, None
assert shade_map.bake(heap, road, land, sun) == fast_one
print("OK")
