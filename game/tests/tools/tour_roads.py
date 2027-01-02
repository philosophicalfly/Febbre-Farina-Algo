#!/usr/bin/env python3
"""Every World Tour road as this machine builds it, against the one the game ships: the scenery that players build
stands beside the shipped road (.github/workflows/tracks.yml runs it on Windows, Linux and macOS)."""
import gzip
import os
import sys
import tempfile
import zlib
from multiprocessing import Pool

FEBBRE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre")
sys.path[:0] = [os.path.join(FEBBRE, "world"), FEBBRE]
import build_world
import catalog


def fits(track):
    with tempfile.TemporaryDirectory() as out:
        gid, done, failures = build_world.build(track, out)
        with gzip.open(os.path.join(build_world.OUT, gid + ".road.gz")) as f:
            scene = "%s-%08x.scene.json" % (gid, zlib.crc32(f.read()))
        return gid, done and os.path.exists(os.path.join(out, scene)), failures[-1:]


if __name__ == "__main__":
    with Pool() as pool:
        wrong = [(gid, why) for gid, fit, why in pool.imap_unordered(fits, list(catalog.load())) if not fit]
    print("roads:", "ok" if not wrong else wrong)
    sys.exit(bool(wrong))
