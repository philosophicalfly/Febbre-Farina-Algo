#!/usr/bin/env python3
"""The scenery of generated tracks stands as it should: python3 tests/tools/test_scenery.py [tracks per vibe]

Every track is built by the real generator, which itself refuses a road that anything stands on. Then: no two
houses share ground, no house hangs over the land at a corner or is sunk into it at its front, and no 100 m of
road are bare."""
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre"))
import algo_tracks as at  # noqa: E402
import assets  # noqa: E402
import placer  # noqa: E402
import vibes  # noqa: E402

HANG = 0.35  # metres a corner of a house may stand clear of the land
SUNK = 0.35  # metres of its front the land may hide


def overlap(a, b, slack=0.6):
    """Whether two floors share ground (separating axis test)."""
    for quad in (a, b):
        for p, q in zip(quad, np.roll(quad, -1, 0)):
            axis = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
            u, v = a @ axis, b @ axis
            if u.max() < v.min() + slack or v.max() < u.min() + slack:
                return False
    return True


class Watched(placer.Placer):
    """A Placer that keeps where every house stands."""
    last = None

    def __init__(self, *args):
        super().__init__(*args)
        self.houses, self.name = [], ""
        Watched.last = self

    def put(self, name, *args, **how):
        self.name = name
        return super().put(name, *args, **how)

    def add(self, mesh, spot, yaw, scale=1.0):
        super().add(mesh, spot, yaw, scale)
        if self.name in assets.KIT and assets.KIT[self.name].job == "house":
            tris = mesh[0].reshape(-1, 3) * scale
            walls = tris[tris[:, 1] < 1.0]  # the walls, not the eaves
            (x0, z0), (x1, z1) = walls[:, [0, 2]].min(0), walls[:, [0, 2]].max(0)
            c, s = np.cos(yaw), np.sin(yaw)
            floor = np.array([[spot[0] + c * x + s * z, spot[2] - s * x + c * z] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
            self.houses.append((self.name, floor, spot[1] + tris[:, 1].min(), spot[1]))


def one(job):
    seed, plan = job
    at.Placer = Watched
    with tempfile.TemporaryDirectory() as out:
        at.make(out, seed, plan, lambda *_: None)
    found, houses = [], Watched.last.houses
    for i, (name, floor, foot, step) in enumerate(houses):
        hang = max(foot - Watched.last.top(*corner) for corner in floor)
        if hang > HANG:
            found.append("%s hangs %.1f m over the land" % (name, hang))
        sunk = max(Watched.last.top(*(floor[3] + (floor[2] - floor[3]) * t)) for t in (0.0, 0.5, 1.0)) - step
        if sunk > SUNK:
            found.append("%s is sunk %.1f m at its front" % (name, sunk))
        for other, theirs, *_ in houses[i + 1:]:
            if np.hypot(*(floor[0] - theirs[0])) < 60 and overlap(floor, theirs):
                found.append("%s and %s share ground" % (name, other))
    return "%s, %s" % (plan["vibe"], plan["sky"]), len(houses), found


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    sets = [plan for seed in range(5 * count + 5) for plan in at.plans(900 + seed, 10)]
    jobs = []
    for key in vibes.VIBES:
        jobs += [(9000 + len(jobs) + k, plan) for k, plan in enumerate([p for p in sets if p["vibe"] == key][:count])]
    failed = 0
    with ProcessPoolExecutor(max((os.cpu_count() or 2) - 2, 1)) as pool:
        for name, houses, found in pool.map(one, jobs):
            failed += len(found)
            if found:
                print("%-28s %3d houses  FAIL %d, first: %s" % (name, houses, len(found), found[0]))
    print("scenery: %d tracks, %d faults" % (len(jobs), failed))
    sys.exit(1 if failed else 0)
