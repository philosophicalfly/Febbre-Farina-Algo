#!/usr/bin/env python3
"""Easy bends have white arrow boards, hard ones yellow boards and a big diamond ahead, all pointing the right way:
python3 tests/tools/test_signs.py BASE [BASE ...]      a track's path without suffix; default: a fresh set of ten"""
import glob
import gzip
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "febbre"))
import build_tracks as bt  # noqa: E402

bases = sys.argv[1:]
if not bases:
    fresh = tempfile.mkdtemp()
    subprocess.run([sys.executable, bt.__file__.replace("build_tracks", "algo_tracks"), "--out", fresh, "--seed", "77", "--count", "10"], check=True)
    bases = [p[:-7] for p in glob.glob(os.path.join(fresh, "*.bin.gz"))]
for base in bases:
    with open(base + ".json") as f:
        meta = json.load(f)
    with gzip.open(base + ".bin.gz") as f:
        blob = f.read()
    at = meta["track"]
    road = np.frombuffer(blob[at["offset"]:at["offset"] + at["bytes"]], np.float32).reshape(-1, 10).astype(float)
    xz, s, length, closed = road[:, [0, 2]], road[:, 8], meta["road"].get("total", meta["road"]["length"]), meta["closed"]
    signs = [o for o in meta["obstacles"] if bt.TURN_SIGN <= o["kind"] < bt.HARD_BOARD]
    boards = {hard: [o for o in meta["obstacles"] if o["kind"] in (first, first + 1)]
              for hard, first in ((False, bt.EASY_BOARD), (True, bt.HARD_BOARD))}
    curve = 1.0 / bt.radii(xz, length / len(xz))
    tight = np.flatnonzero(bt.radii(xz, length / len(xz)) < bt.HARD_UNDER - 5.0)
    if not closed:
        tight = tight[(tight > 8) & (tight < len(xz) - 8)]
    entries = [i for k, i in enumerate(tight) if k == 0 or i - tight[k - 1] > 25]
    for i in entries:
        before, after = xz[i] - xz[i - 6], xz[(i + 6) % len(xz)] - xz[i]
        left = before[0] * after[1] - before[1] * after[0] < 0
        near = [o for o in signs if 25.0 < ((s[i] - o["s"]) % length if closed else s[i] - o["s"]) < 260.0
                and (o["kind"] - bt.TURN_SIGN) % 2 == (0 if left else 1)]
        assert near, "%s: no sign before the turn at %.0f m" % (base, s[i])
        yellow = [o for o in boards[True] if abs((o["s"] - s[i] + length / 2) % length - length / 2) < 120.0]
        assert yellow, "%s: no yellow boards round the turn at %.0f m" % (base, s[i])
    # a yellow board belongs to a hard bend: a tight one, or one that turns right round
    for hard, group in boards.items():
        for o in group:
            i = int(np.argmin(np.abs(s - o["s"])))
            tight_here = curve[np.arange(i - 60, i + 90) % len(curve)].max() > 1 / (bt.HARD_UNDER + 4.0)
            whole_turn = np.abs(curve[np.arange(i - 160, i + 190) % len(curve)]).sum() * length / len(xz) > bt.U_TURN * 0.8
            assert not hard or tight_here or whole_turn, "%s: a yellow board on an easy bend at %.0f m" % (base, o["s"])
    assert len(meta["junk"]) > max(o["kind"] for o in meta["obstacles"])
    print("%s: %d hard corners, %d diamonds, %d yellow and %d white boards" % (
        os.path.basename(base), len(entries), len(signs), len(boards[True]), len(boards[False])))
print("signs: ok")
