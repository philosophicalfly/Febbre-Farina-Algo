#!/usr/bin/env python3
"""Every model loads, keeps its triangle limit and stands on the ground; the generator only knows reusable ones,
and every World Tour track finds its own: python3 tests/tools/test_models.py"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../tools/febbre", part) for part in ("world", "")]
import assets  # noqa: E402
import catalog  # noqa: E402
import models  # noqa: E402
import placer  # noqa: E402
import vibes  # noqa: E402

LIMIT = 10_000  # triangles of the fullest landmark


def check(name):
    mesh = models.load(name)
    for part in ("0", "0far", "0mini"):
        tris, cols = mesh[part]
        assert len(tris) and tris.shape == cols.shape and np.isfinite(tris).all(), (name, part)
        assert cols.min() >= 0 and cols.max() <= 8, (name, part)
    assert len(mesh["0mini"][0]) <= len(mesh["0far"][0]) <= len(mesh["0"][0]) <= LIMIT, (name, len(mesh["0"][0]))
    flies = any(word in name for word in ("gulls", "crows", "parrots", "doves", "paraglider", "balloon", "kite", "eagle", "aurora", "cable_car", "cableway", "condor", "macaw", "bird", "seaplane"))
    height = np.ptp(mesh["0"][0][..., 1])
    for part in ("0far", "0mini"):  # a tree far away has its trunk too
        up = mesh[part][0][..., 1].min() - mesh["0"][0][..., 1].min()
        assert flies or up <= max(0.08 * height, 0.35), "%s: %s hangs %.1f m up" % (name, part, up)
    assert flies or mesh["0"][0][..., 1].min() < 1.0, "%s hangs in the air" % name


def overhangs(tris):
    """Whether land stands on a point: the ground it covers is a small part of its widest slice."""
    corners = tris.reshape(-1, 3)
    foot = corners[corners[:, 1] < corners[:, 1].min() + 0.15 * np.ptp(corners[:, 1])]
    return np.ptp(foot[:, 0]) < 0.6 * np.ptp(corners[:, 0])


for name, asset in assets.KIT.items():
    check("kit/" + name)
    if asset.job in ("land", "rock"):
        assert not overhangs(models.load("kit/" + name)["0"][0]), "%s is a hill upside down" % name

# the generator: every name of every scene is a reusable asset
for vibe in vibes.VIBES.values():
    for scene in vibe.scenes:
        rng = np.random.default_rng(1)
        jobs, _ = placer.parse(vibes.words(assets.KIT, vibe, scene, rng))
        used = {name for pool in jobs.values() for name, _ in pool}
        assert used <= set(assets.KIT), (vibe.key, used - set(assets.KIT))

# the World Tour: every own item has its model, and no model is left over from an older recipe
own = {catalog.model_path(t, item) for t in catalog.load().values() for sec in t["sectors"] for item in sec["items"]}
for name in sorted(own):
    check(name)
kept = {os.path.relpath(os.path.join(at, f), models.DIR)[:-4] for at, _, files in os.walk(os.path.join(models.DIR, "tracks"))
        for f in files if f.endswith(".npz")}
assert kept == {name for name in own if name.startswith("tracks/")}, "a model is unused or missing"
for t in catalog.load().values():
    for sec in t["sectors"]:
        jobs, _ = placer.parse(sec["scene"])
        assert {name for pool in jobs.values() for name, _ in pool} <= set(assets.KIT), (t["gid"], sec["name"])
print("models: ok, %d reusable, %d of the World Tour" % (len(assets.KIT), len(kept)))
