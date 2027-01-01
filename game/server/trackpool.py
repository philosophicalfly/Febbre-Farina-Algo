#!/usr/bin/env python3
"""Keeps a pool of generated tracks ready for the game server and the players' downloads
(docs/multiplayer/06-tracks.md).

    trackpool.py --out /srv/tracks [--size 12] [--raced DIR] [--once]

A track stays until it is raced: the game server then leaves a file with its name in DIR, and a new track is built
in its place. One at a time, niced, and nothing at all while nobody races. pool.json lists the whole tracks with the
SHA-256 of their files, which players check; it is replaced atomically, so the server never reads half of it."""
import argparse
import glob
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

from PIL import Image

PICTURE = (640, 368)  # for the list the host chooses from; who races the track draws the full one
SUFFIXES = {".json": "json_sha", ".bin.gz": "bin_sha", "_top.png": "top_sha", "_route.json": "route_sha"}
RETIRED_SECONDS = 2 * 3600  # a track out of the pool stays this long: somebody may still be fetching or racing it
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATOR = os.environ.get("FF_GENERATOR", os.path.join(HERE, "..", "tools", "febbre", "algo_tracks.py"))


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def generator_id():
    """Changes with the generator: the players' games build the same track only with the same one."""
    folder = os.path.dirname(GENERATOR)
    parts = sorted(glob.glob(folder + "/*.py") + glob.glob(folder + "/native/bin/*"))
    return hashlib.sha256("".join(map(sha, parts)).encode()).hexdigest()


def read_list(out, name):
    """Rows of `name` whose files are all there."""
    try:
        with open(os.path.join(out, name)) as f:
            rows = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in rows if all(key in r for key in SUFFIXES.values())
            and all(os.path.exists(os.path.join(out, r["id"] + s)) for s in SUFFIXES)]


def write_list(out, name, rows):
    path = os.path.join(out, name)
    with open(path + ".tmp", "w") as f:
        json.dump(rows, f)
    os.replace(path + ".tmp", path)


def sweep(out):
    """Deletes every track that is neither in the pool nor freshly retired, and what a crash left."""
    retired = [r for r in read_list(out, "retired.json") if time.time() - r["retired"] < RETIRED_SECONDS]
    write_list(out, "retired.json", retired)
    kept = {r["id"] + s for r in read_list(out, "pool.json") + retired for s in SUFFIXES}
    for name in os.listdir(out):
        if name.startswith(".work"):
            shutil.rmtree(os.path.join(out, name), ignore_errors=True)
        elif name.startswith("algo_") and name not in kept:
            os.remove(os.path.join(out, name))


def retire(out, raced, generator):
    """Takes out of the pool the tracks named in `raced`, and those of another generator."""
    names = os.listdir(raced) if raced else []
    rows = read_list(out, "pool.json")
    old = [r for r in rows if r["id"] in names or r.get("generator") != generator]
    if old:
        write_list(out, "retired.json", read_list(out, "retired.json") + [{**r, "retired": int(time.time())} for r in old])
        write_list(out, "pool.json", [r for r in rows if r not in old])
    for name in names:
        os.remove(os.path.join(raced, name))


def generate(out, generator):
    """One new track into `out`; returns its pool row, or None."""
    work = tempfile.mkdtemp(dir=out, prefix=".work")
    try:
        started = time.time()
        seed = random.SystemRandom().randrange(1, 100_000_000)
        run = subprocess.run([sys.executable, GENERATOR, "--out", work, "--seed", str(seed), "--count", "1",
                              "--kind", "any"], capture_output=True, text=True, timeout=1200)
        made = run.stdout.split()
        if run.returncode or not made:
            print("generator failed:", run.stderr[-500:], flush=True)
            return None
        track = made[-1]
        picture = os.path.join(work, track + "_top.png")
        Image.open(picture).resize(PICTURE, Image.Resampling.LANCZOS).quantize(32, dither=Image.Dither.NONE).save(picture, optimize=True)
        for suffix in SUFFIXES:
            os.replace(os.path.join(work, track + suffix), os.path.join(out, track + suffix))
        path = os.path.join(out, track)
        row = {"id": track, "generator": generator, **{key: sha(path + s) for s, key in SUFFIXES.items()},
               "bytes": sum(os.path.getsize(path + s) for s in SUFFIXES), "seconds": round(time.time() - started, 1)}
        print(json.dumps({"event": "track", **row}), flush=True)
        return row
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=12)
    ap.add_argument("--raced", default="", help="where the game server names the tracks raced")
    ap.add_argument("--once", action="store_true", help="fill the pool and stop")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    try:
        os.nice(10)  # races come first
    except OSError:
        pass
    generator = generator_id()
    while True:
        retire(args.out, args.raced, generator)
        sweep(args.out)
        rows = read_list(args.out, "pool.json")
        if len(rows) < args.size:
            row = generate(args.out, generator)
            if row:
                write_list(args.out, "pool.json", rows + [row])
            else:
                time.sleep(30)
            continue
        if args.once:
            return
        time.sleep(5)


if __name__ == "__main__":
    main()
