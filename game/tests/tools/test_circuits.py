#!/usr/bin/env python3
"""No two laps alike, and each like its temper, over 200 plans: python3 tests/tools/test_circuits.py"""
import collections
import os
import re
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre"))
import algo_tracks as at  # noqa: E402
import build_tracks as bt  # noqa: E402
import circuit  # noqa: E402
import exact  # noqa: E402

CORNER = re.compile(r"([a-z]+)\d*[LR]")


def one(job):
    """What the lap of a plan is like, or why there is none."""
    k, plan = job
    rng = exact.Rng([k, 77])
    mood = at.design(rng, plan).mood
    began = time.process_time()
    try:
        made = circuit.lap(rng, mood, at.TYPES[at.kind_of(plan)]["race"], at.kind_of(plan) == "eight")
    except ValueError as fault:
        return k, plan, str(fault), time.process_time() - began
    radius = bt.radii(made.xz, made.length / len(made.xz)).min()
    return k, plan, dict(vars(made.profile), words=made.words, radius=radius, tells=mood.tells, mood=(mood.straight, mood.hard)), time.process_time() - began


def same_car():
    """The medal times are worked out for the car that the game drives."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts", "sim", "car_sim.gd")) as f:
        game = {name: float(value) for name, value in re.findall(r"^const (\w+) := ([\d.]+)", f.read(), re.M)}
    assert abs(circuit.TOP - game["TOP"] * game["PACE"]) < 1.0 and circuit.GRIP == game["GRIP_LIMIT"], game


if __name__ == "__main__":
    same_car()
    plans = [plan for seed in range(20) for plan in at.plans(seed, 10)]
    with Pool(6) as pool:
        found = pool.map(one, list(enumerate(plans)), chunksize=4)
    lost = [(plan["character"], plan["kind"]) for _, plan, got, _ in found if isinstance(got, str)]
    laps = [got for _, _, got, _ in found if not isinstance(got, str)]
    spent = np.array([t for *_, t in found])
    if "-v" in sys.argv:
        by = collections.defaultdict(list)
        for lap in laps:
            by[lap["tells"]].append(lap)
        for tells, those in sorted(by.items()):
            print("%-38s %3d  " % (tells, len(those)) + "  ".join("%s %.2f-%.2f" % (key, min(t[key] for t in those), max(t[key] for t in those))
                                                                  for key in ("straight", "longest", "hard", "radius", "curves", "pace")))
        print("lost:", collections.Counter(lost), " seconds: mean %.2f, longest %.2f" % (spent.mean(), spent.max()))
    assert len(lost) <= 4, lost  # make() throws other dice then
    for lap in laps:
        corners = CORNER.findall(lap["words"])
        assert all(a != b for a, b in zip(corners, corners[1:])), "a corner twice running: " + lap["words"]
        assert corners.count("esses") <= 1, lap["words"]
        assert lap["radius"] > 34.0, (lap["radius"], lap["words"])
    straight, hard, longest = (np.array([lap[key] for lap in laps]) for key in ("straight", "hard", "longest"))
    assert np.percentile(straight, 5) < 0.24 and np.percentile(straight, 95) > 0.52, np.percentile(straight, [5, 95])
    assert np.percentile(hard, 5) <= 2 and np.percentile(hard, 95) >= 8, np.percentile(hard, [5, 95])
    assert np.percentile(longest, 5) < 250 and np.percentile(longest, 95) > 750, np.percentile(longest, [5, 95])
    assert len({lap["words"] for lap in laps}) == len(laps)
    print("circuits: ok, %d laps, %.0f to %.0f %% straight, %d to %d hard corners, longest straights %.0f to %.0f m"
          % (len(laps), *(100 * straight[[straight.argmin(), straight.argmax()]]), hard.min(), hard.max(), longest.min(), longest.max()))
