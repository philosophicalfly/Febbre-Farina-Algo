#!/usr/bin/env python3
"""The built World Tour tracks are what docs/WORLD_TOUR.md asks for: python3 tests/tools/test_world.py"""
import itertools
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../tools/febbre", part) for part in ("world", "")]
import algo_tracks as at  # noqa: E402
import catalog  # noqa: E402
import circuit  # noqa: E402
import exact  # noqa: E402
import skies  # noqa: E402
from surfaces import SURFACES  # noqa: E402

TRACKS = os.path.join(HERE, "../../assets/world/tracks")
RACE = (8000, 8400)  # metres raced, laps and all
LAPS = dict(long=2, eight=2, regular=3, short=4, sprint=1)
WATER = r"\b(sea|ocean|beach|lake|river|fjord|bay|lagoon|harbour|surf)\b"
faults = []


def expect(gid, ok, what):
    if not ok:
        faults.append("%s: %s" % (gid, what))


tracks = catalog.load()
assert len(tracks) == 63 and len({t["gid"][3:5] for t in tracks.values()}) == 21
for t in tracks.values():
    gid = t["gid"]
    with open(os.path.join(TRACKS, gid + ".json")) as f:
        meta = json.load(f)
    road, card, race = meta["road"], meta["card"], meta["road"]["length"]
    laps = card["laps"]
    expect(gid, laps == LAPS[t["kind"]], "%d laps" % laps)
    expect(gid, card["open"] == (t["kind"] == "sprint"), "open or closed")
    expect(gid, RACE[0] <= race * laps <= RACE[1], "%.0f m raced" % (race * laps))
    expect(gid, t["sky"] in skies.SKIES, "sky")
    expect(gid, road["surfaces"] == [SURFACES[s["surface"]]["feel"] for s in t["sectors"]], "surfaces %s" % road["surfaces"])
    where = {item["id"]: item for item in meta["world"]["items"]}
    for k, sec in enumerate(t["sectors"]):
        # water asked for on one side only never lies on the other side only
        asked = {side for side, words in ((-1, sec["land_left"]), (1, sec["land_right"])) if re.search(WATER, words.lower())}
        lies = {side for side, _ in sec["look"]["lakes"]}
        expect(gid, len(asked) != 1 or len(lies) != 1 or asked == lies, "water on the wrong side in sector %d" % (k + 1))
        expect(gid, len(sec["items"]) == 3, "three items in sector %d" % (k + 1))
        for item in sec["items"]:
            expect(gid, item["id"] in where, "%s is missing" % item["id"])
            if item["id"] in where:
                s = (where[item["id"]]["s"] - road["start_s"]) % road["total"]
                expect(gid, k * race / 3 - 60 <= s <= (k + 1) * race / 3 + 60, "%s stands at %.0f of %.0f m, not in sector %d" % (item["id"], s, race, k + 1))
    for suffix in (".road.gz", "_top.png", "_route.json"):
        expect(gid, os.path.exists(os.path.join(TRACKS, gid + suffix)), "no " + suffix)

# every road has a character of its own: no two of a kind alike in straights, hard corners and changes of pace
likes = {}
for t in tracks.values():
    closed = t["kind"] != "sprint"
    made = circuit.written(exact.Rng(1), t["road"], (at.TYPES[t["kind"]] if closed else at.SPRINT)["race"], closed).profile
    expect(t["gid"], made.hard >= 1, "no hard corner")
    likes[t["gid"]] = (t["kind"], t["road"], np.array([made.straight * 10, made.longest / 150, made.hard, made.pace * 5, made.curves * 5]))
for (one, (kind, words, like)), (two, (other_kind, other_words, other)) in itertools.combinations(likes.items(), 2):
    expect(one, words != other_words and (kind != other_kind or np.abs(like - other).max() > 0.35), "drives like %s" % two)
straight, longest, hard = np.array([like[:3] for *_, like in likes.values()]).T
expect("all", straight.min() < 4.5 and straight.max() > 7.5 and longest.max() * 150 > 1500 and hard.max() >= 14, "too much alike")
print("\n".join(faults[:40]))
print("world: %d tracks, %d faults" % (len(tracks), len(faults)))
sys.exit(1 if faults else 0)
