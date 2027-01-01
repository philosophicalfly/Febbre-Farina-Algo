#!/usr/bin/env python3
"""The generator's own mathematics is right, and nothing else decides about a track: python3 tests/tools/test_exact.py

GOLDEN was made on one machine; any other must find the same: every player's game draws the track of an online race."""
import hashlib
import math
import os
import re
import sys

import numpy as np

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre")
sys.path.insert(0, TOOLS)
import exact  # noqa: E402

GOLDEN = "f446be74c6678d99"

rng = np.random.default_rng(1)
angles, one, two, sizes = rng.random(50000) * 4000 - 2000, rng.random(50000) * 18 - 9, rng.random(50000) * 18 - 9, rng.random(50000) * 500 + 1e-9
results = {
    "sin": (exact.sin(angles), np.sin(angles)), "cos": (exact.cos(angles), np.cos(angles)),
    "atan2": (exact.atan2(one, two), np.arctan2(one, two)), "log": (exact.log(sizes), np.log(sizes)),
    "power": (exact.power(sizes / 500, 2.4), (sizes / 500) ** 2.4), "hypot": (exact.hypot(one, two), np.hypot(one, two)),
    "interp": (exact.interp(two, np.sort(one[:60]), two[:60]), np.interp(two, np.sort(one[:60]), two[:60])),
    "smoothed": (exact.smoothed(one, 17), np.convolve(one, np.ones(17) / 17, mode="valid")),
    "dot": (exact.dot(one.reshape(-1, 5), two[:20].reshape(5, 4)), one.reshape(-1, 5) @ two[:20].reshape(5, 4)),
    "uniform": (exact.Rng([5, 2]).uniform(3, 9, 50000), np.random.default_rng([5, 2]).uniform(3, 9, 50000)),
}
for name, (mine, library) in results.items():
    assert np.abs(mine - library).max() < 1e-12, name

# one number at a time gives what many at once give
for k in range(2000):
    assert exact.sin(float(angles[k])) == results["sin"][0][k] and exact.cos(float(angles[k])) == results["cos"][0][k]
    assert exact.atan2(float(one[k]), float(two[k])) == results["atan2"][0][k]
for y in (0.0, -0.0, 1.0, -1.0):
    for x in (0.0, -0.0, 1.0, -1.0):
        assert abs(exact.atan2(y, x) - math.atan2(y, x)) < 1e-15
assert exact.acos(1.0) == 0.0 and abs(exact.acos(-1.0) - math.pi) < 1e-15

seen = hashlib.sha256(b"".join(mine.tobytes() for mine, _ in results.values())).hexdigest()[:16]
assert seen == GOLDEN, "this machine calculates otherwise: %s" % seen

INEXACT = re.compile(r"(np|math)\.(sin|cos|tan|arctan2?|atan2?|arccos|acos|asin|arcsin|hypot|exp|log|power|pow|dist|interp|dot|matmul|einsum|convolve|linalg)\b"
                     r"|\w\)? @ [\w(]|(?<!10) \*\* *(\d*\.\d|[3-9(])|default_rng")
for name in ("algo_tracks", "circuit", "build_tracks", "bridges", "roads", "placer", "scenery"):
    with open(os.path.join(TOOLS, name + ".py")) as f:
        for number, line in enumerate(f, 1):
            assert not INEXACT.search(line), "%s.py:%d: use exact.py: %s" % (name, number, line.strip())
print("exact: ok")
