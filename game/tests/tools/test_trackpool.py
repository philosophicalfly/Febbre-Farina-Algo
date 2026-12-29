#!/usr/bin/env python3
"""trackpool.py keeps what the pool and the fresh retirees need and deletes the rest, also after a crash."""
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "server"))
import trackpool as tp  # noqa: E402


def track(out, name):
    for suffix in tp.SUFFIXES:
        with open(os.path.join(out, name + suffix), "w") as f:
            f.write("x")
    return {"id": name, "made": 1, **{key: "0" for key in tp.SUFFIXES.values()}}


with tempfile.TemporaryDirectory() as out:
    pool, fresh, stale = track(out, "algo_1"), track(out, "algo_2"), track(out, "algo_3")
    track(out, "algo_4")  # in no list: a crash between building and listing
    os.mkdir(os.path.join(out, ".work123"))
    tp.write_list(out, "pool.json", [pool])
    tp.write_list(out, "retired.json", [{**fresh, "retired": time.time() - 60}, {**stale, "retired": time.time() - 3 * 3600}])
    tp.sweep(out)
    left = {n.split(".")[0].replace("_top", "").replace("_route", "") for n in os.listdir(out)}
    assert left == {"algo_1", "algo_2", "pool", "retired"}, left
    assert [r["id"] for r in json.load(open(os.path.join(out, "retired.json")))] == ["algo_2"]
print("ok")
