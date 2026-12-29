#!/usr/bin/env python3
"""Generated tracks vary and stay coherent over hundreds of plans: python3 tests/tools/test_vibes.py"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre"))
import algo_tracks as at  # noqa: E402
import assets  # noqa: E402
import placer  # noqa: E402
import skies  # noqa: E402
import vibes  # noqa: E402

SNOWY, HOT = {"ice", "snow", "packed_snow"}, {"cactus", "cactus_round", "coconut", "coconut_palm", "royal_palm", "date_palm", "banana"}

sets = [at.plans(seed, 10) for seed in range(40)]
every = [plan for one in sets for plan in one]
for one in sets:
    assert len({plan["vibe"] for plan in one}) == 10, "a vibe twice in one set"
    dark = sum(skies.SKIES[plan["sky"]]["dark"] for plan in one)
    assert dark <= 4, "%d of 10 by night" % dark
seen = collections.Counter(plan["vibe"] for plan in every)
assert set(seen) == set(vibes.VIBES), set(vibes.VIBES) - set(seen)

# vibes just raced come last
late = [v["vibe"] for v in at.plans(1, 10)]
assert not set(late) & {v["vibe"] for v in at.plans(1, 10, late)}

for a in assets.KIT.values():
    assert a.job in assets.JOBS, a.name
    assert a.tags <= assets.PLACES | assets.STYLES | assets.FEELINGS | assets.CLIMATES, (a.name, a.tags)

designs = set()
for k, plan in enumerate(every):
    design = at.design(np.random.default_rng(k), plan)
    designs.add(repr(design))
    vibe = vibes.VIBES[plan["vibe"]]
    assert plan["sky"] in {choice.split("*")[0] for choice in vibe.sky}
    for scene in vibe.scenes:
        jobs, _ = placer.parse(vibes.words(assets.KIT, vibe, scene, np.random.default_rng(k)))
        names = {n for pool in jobs.values() for n, _ in pool}
        assert not (SNOWY & set(str(scene["road"]).split()) and HOT & names), (plan["vibe"], scene["name"], HOT & names)
assert len(designs) == len(every), "%d of %d designs differ" % (len(designs), len(every))
print("vibes: ok, %d plans, each vibe %d to %d times" % (len(every), min(seen.values()), max(seen.values())))
