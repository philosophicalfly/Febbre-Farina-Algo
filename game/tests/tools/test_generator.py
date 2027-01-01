#!/usr/bin/env python3
"""The fast parts of the generator give what the plain ones would: python3 tests/tools/test_generator.py"""
import filecmp
import gzip
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre"))
import algo_tracks as at  # noqa: E402
import build_tracks as bt  # noqa: E402
import circuit  # noqa: E402
import exact  # noqa: E402
import fast  # noqa: E402
import preview  # noqa: E402

# near_pairs finds what the table of all distances shows
rng = np.random.default_rng(0)
for k in range(200):
    n, closed = int(rng.integers(20, 600)), bool(k % 2)
    heading = np.cumsum(rng.normal(0, 0.12, n))
    xz = np.cumsum(np.stack([np.cos(heading), np.sin(heading)], 1) * 4, axis=0)
    reach, apart = rng.uniform(5, 120), rng.uniform(1, 60)
    i, j = np.nonzero(np.triu(np.hypot(*(xz[:, None] - xz[None]).transpose(2, 0, 1)) < reach, 1))
    far = (np.minimum(j - i, n - j + i) if closed else j - i) >= apart
    assert set(zip(i[far], j[far])) == set(zip(*bt.near_pairs(xz, reach, apart, closed)))

# intrusions counts what a look at every point and every metre of road counts
way = at.road(exact.Rng(3), "eight", circuit.CHARACTERS["flowing"][0], at.shape()).a.astype(float)
pos, hw, fwd = way[:, :3], way[:, 5], way[:, 3:5]
at_road = pos[rng.integers(0, len(pos), 6000)] + rng.uniform((-25, -4, -25), (25, 9, 25), (6000, 3))
tris = at_road[:, None] + rng.uniform(-3, 3, (6000, 3, 3))
points, count = at.sample_tris(tris), 0
for part in np.array_split(points, 60):
    dx, dz, rise = part[:, None, 0] - pos[:, 0], part[:, None, 2] - pos[:, 2], part[:, None, 1] - pos[:, 1]
    across, along = np.abs(dz * fwd[:, 0] - dx * fwd[:, 1]), np.abs(dx * fwd[:, 0] + dz * fwd[:, 1])
    hit = ((across < hw - 0.3) & (rise > 0.16)) | ((across < hw + at.DRIVE - 0.3) & (rise > 0.75))
    count += int((hit & (along <= 1.15) & (rise < 5.5)).any(1).sum())
assert count > 1000 and at.intrusions(tris, pos, hw, fwd) == count, (count, at.intrusions(tris, pos, hw, fwd))

assert fast.LIB, "no native library for this machine: see tools/febbre/native/build.sh"

# a track built with the C is the track built without it
with tempfile.TemporaryDirectory() as native, tempfile.TemporaryDirectory() as python:
    jobs = [subprocess.Popen([sys.executable, at.__file__, "--out", out, "--seed", "32", "--count", "1"], stdout=subprocess.DEVNULL,
                             env=dict(os.environ, FEBBRE_NATIVE=use)) for out, use in ((native, "1"), (python, "0"))]
    assert not any([job.wait() for job in jobs])
    blobs, metas = [], []
    for out in (native, python):
        with gzip.open(os.path.join(out, "algo_320.bin.gz")) as f, open(os.path.join(out, "algo_320.json")) as g:
            blobs.append(np.frombuffer(f.read(), np.uint8))
            metas.append(json.load(g))
    assert [c["bytes"] for c in metas[0]["chunks"]] == [c["bytes"] for c in metas[1]["chunks"]]
    first, last = metas[0]["chunks"][0]["offset"], metas[0]["chunks"][-1]["offset"] + metas[0]["chunks"][-1]["bytes"]
    for c in metas[0]["chunks"]:
        a, b = (preview.unpacked(blob, c) for blob in blobs)
        assert np.abs(a[:, :3] - b[:, :3]).max() < 1e-5 and np.abs(a[:, 3:] - b[:, 3:]).max() < 1.5 / 255
    assert np.array_equal(blobs[0][:first], blobs[1][:first]) and np.array_equal(blobs[0][last:], blobs[1][last:])

# a set is the same however many are built at once
with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as several:
    jobs = [subprocess.Popen([sys.executable, at.__file__, "--out", out, "--seed", "31", "--count", "3", "--jobs", n], stdout=subprocess.DEVNULL)
            for out, n in ((one, "1"), (several, "3"))]
    assert not any([job.wait() for job in jobs])
    names = sorted(os.listdir(one))
    assert len(names) == 18 and names == sorted(os.listdir(several))
    assert filecmp.cmpfiles(one, several, names, shallow=False)[0] == names
print("generator: ok")
