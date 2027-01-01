#!/usr/bin/env python3
"""The hashes of generated tracks, a line each: track_hashes.py FROM TO. Every machine must print the same
(.github/workflows/tracks.yml compares Windows, Linux and macOS): online races are built from the seed alone."""
import hashlib
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

GENERATOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "febbre", "algo_tracks.py")


def one(seed):
    with tempfile.TemporaryDirectory() as out:
        subprocess.run([sys.executable, GENERATOR, "--out", out, "--seed", str(seed), "--count", "1", "--kind", "any"], check=True, capture_output=True)
        digests = []
        for suffix in (".json", ".bin.gz"):
            with open(os.path.join(out, "algo_%d%s" % (seed * 10, suffix)), "rb") as f:
                digests.append(hashlib.sha256(f.read()).hexdigest())
    return " ".join([str(seed)] + digests)


if __name__ == "__main__":
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for line in pool.map(one, range(int(sys.argv[1]), int(sys.argv[2]))):
            sys.stdout.buffer.write((line + "\n").encode())
