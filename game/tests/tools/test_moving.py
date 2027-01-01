#!/usr/bin/env python3
"""Running water, smoke and rows of arches: python3 tests/tools/test_moving.py"""
import glob
import json
import math
import os
import sys
import tempfile

import numpy as np

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre")
sys.path[:0] = [os.path.join(TOOLS, "world"), TOOLS]
import build_world  # noqa: E402
import catalog  # noqa: E402
import models  # noqa: E402
import placer  # noqa: E402

FALLS = ["kit/waterfall", "tracks/wt_is_1/skogafoss", "tracks/wt_no_3/stigfossen_waterfall", "tracks/wt_nz_1/stirling_falls",
         "tracks/wt_br_2/road_waterfall", "tracks/wt_bo_2/waterfall_over_the_road", "tracks/wt_us_3/mcway_falls"]
SMOKE = ["kit/lava_vent", "kit/steam_vent", "kit/great_vent", "kit/ash_cone", "kit/lone_volcano", "tracks/wt_aq_3/mount_erebus",
         "tracks/wt_nz_3/pohutu_geyser", "tracks/wt_nz_3/champagne_pool", "tracks/wt_bo_3/sol_de_manana_geysers"]

# a waterfall is a whole mountain, and its water runs down
for name in FALLS:
    asset = models.load(name)
    falls, _ = models.moving(asset)
    corners = asset["0"][0].reshape(-1, 3)
    assert np.ptp(corners[:, 2]) > 0.9 * corners[:, 1].max(), "%s is too thin" % name
    assert len(falls), "%s has no running water" % name
    order = np.argsort(falls[..., 4].ravel())  # by the seconds since the spring
    y = falls[..., 1].ravel()[order]
    assert y[:6].mean() > y[-6:].mean() + 0.5 * corners[:, 1].max(), "%s runs up" % name

for name in SMOKE:
    assert len(models.moving(models.load(name))[1]), "%s does not smoke" % name

# what moves stands where its rock stands
stood = placer.Placer.__new__(placer.Placer)
stood.ctx = dict(falls=[], plumes=[], notches=[])
water = np.zeros((1, 3, 7))
water[..., :3] = 1.0, 2.0, 3.0
stood.move((water, [[1.0, 2.0, 3.0, 10.0, 1.0, 0.5, 0.5, 0.5, 0]]), np.array([100.0, 10.0, 50.0]), math.pi / 2, 2.0, 5.0)
assert np.allclose(stood.ctx["falls"][0][0, 0, :3], [106.0, 14.0, 48.0])
assert np.allclose(stood.ctx["plumes"][0][:5], [106.0, 14.0, 48.0, 20.0, 2.0])

# the gates of a row stand on straight road, close enough to be a tunnel; its falls and smoke reach the files
for gid, item in (("wt_jp_2", "senbon_torii"), ("wt_mx_1", "papel_picado_banners"), ("wt_nz_3", None), ("wt_no_3", None)):
    tid = next(k for k, t in catalog.load().items() if t["gid"] == gid)
    gates = []
    arch = build_world.Items.arch

    def watched(self, thing, meshes, ids, place):
        add = self.add
        self.add = lambda mesh, at, yaw, scale=1.0: (gates.append((thing["id"], np.array(at), yaw)), add(mesh, at, yaw, scale))
        arch(self, thing, meshes, ids, place)
        self.add = add

    build_world.Items.arch = watched
    with tempfile.TemporaryDirectory() as out:
        build_world.build(tid, out)
        with open(glob.glob(os.path.join(out, gid + "-*.scene.json"))[0]) as f:
            meta = json.load(f)
    build_world.Items.arch = arch
    if item:
        row = [(at, yaw) for name, at, yaw in gates if name == item]
        gaps = [np.linalg.norm(b[0] - a[0]) for a, b in zip(row, row[1:])]
        assert len(row) > 2 and max(gaps) < 5.0, (gid, gaps)
        turn = abs(math.remainder(row[-1][1] - row[0][1], math.tau))
        assert turn < 0.2, "%s: the row turns %.2f" % (gid, turn)
    elif gid == "wt_no_3":
        assert meta["falls"] and any(p[-1] == 2 for p in meta["plumes"])
    else:
        assert any(p[-1] == 1 for p in meta["plumes"]), "no geyser"
print("moving: ok")
