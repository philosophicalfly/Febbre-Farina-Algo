#!/usr/bin/env python3
"""The small copy of a track that the menus draw behind the track cards (widgets/track_views.gd).

    preview.py BASE [BASE ...]      BASE is a track's path without suffix; writes BASE.view

A track is over a million vertices; the menu car only drives the first RUN metres of it. This keeps
what can be seen from there (near things whole, far ones only if big enough to show) and stores it
ready to be handed to the graphics chip: positions as 3 floats, colours as 4 bytes, no unpacking.
The file is gzip of: uint32 header length, header JSON (padded to 4), then the numbers.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np

import fast

RUN = 800.0      # metres the menu car drives before it starts again
SIGHT = 430.0    # everything of any size within this of the stretch
FAR = 950.0      # and the big shapes (hills, towers) this far
BIG = 14.0       # metres: a "big shape"
DETAIL = 0.012   # a triangle's longest side must be this share of its distance, or it is not seen
CLOSE = 25.0     # metres nearer than its middle that any triangle is taken to be
CELL = 130.0     # metres: blocks are regrouped into squares this size
COLS = 10        # of a road sample (world/track.gd)


def packed(v):
    """Rows of x y z r g b as the game takes a block: the positions, then four bytes of colour a corner."""
    colours = np.full((len(v), 4), 255, np.uint8)
    colours[:, :3] = np.clip(v[:, 3:6] * 255.0 + 0.5, 0, 255)
    return v[:, :3].astype(np.float32).tobytes() + colours.tobytes()


def unpacked(blob, block):
    """The rows of a block of a track file, also of one from before `packed`."""
    if "n" not in block:
        return np.frombuffer(blob, np.float32, block["bytes"] // 4, block["offset"]).reshape(-1, 6)
    n, at = block["n"], block["offset"]
    colours = np.frombuffer(blob, np.uint8, n * 4, at + n * 12).reshape(-1, 4)[:, :3] / np.float32(255.0)
    return np.hstack([np.frombuffer(blob, np.float32, n * 3, at).reshape(-1, 3), colours])


def make(base):
    """From the files of a generated track."""
    with open(base + ".json") as f:
        meta = json.load(f)
    with gzip.open(base + ".bin.gz") as f:
        write(base, meta, f.read())


def in_view(data, stretch, centre, radius):
    """The triangles that show from the stretch, and their middles. centre, radius: a circle round it."""
    if fast.LIB:
        seen, mid = np.empty(len(data), bool), np.empty((len(data), 3), np.float32)
        data, stretch, centre = fast.numbers(data, stretch, centre, kind=np.float32)
        fast.LIB.febbre_in_view(data.ctypes, len(data), stretch.ctypes, len(stretch), centre.ctypes, radius,
                                SIGHT, FAR, BIG, DETAIL, CLOSE, seen.ctypes, mid.ctypes)
        return data[seen], mid[seen]
    pos = data[:, :, :3]
    mid = pos.mean(1)
    edge = np.max([np.linalg.norm(pos[:, i] - pos[:, (i + 1) % 3], axis=1) for i in range(3)], axis=0)
    # most triangles are out of sight from any point of the circle round the stretch; never stricter than `seen` below
    least = np.hypot(mid[:, 0] - centre[0], mid[:, 2] - centre[2]) - radius
    maybe = (least < FAR) & (edge > (least - CLOSE) * DETAIL)
    data, mid, edge = data[maybe], mid[maybe], edge[maybe]
    dist = np.full(len(mid), 1e9, np.float32)
    for s in stretch:
        dist = np.minimum(dist, np.hypot(mid[:, 0] - s[0], mid[:, 2] - s[2]))
    seen = (edge > np.maximum(dist - CLOSE, 0.0) * DETAIL) & ((dist < SIGHT) | ((edge > BIG) & (dist < FAR)))
    return data[seen], mid[seen]


def write(base, meta, blob):
    t = meta["track"]
    floats = blob[t["offset"]:t["offset"] + t["bytes"]]
    road = np.frombuffer(floats, np.float32).reshape(-1, COLS)[:, :3]
    spacing = meta["road"]["length"] / len(road)
    first = int((meta["road"]["start_s"] - 60.0) / spacing)
    stretch = road[np.arange(first, first + int((RUN + 160.0) / spacing)) % len(road)][::max(int(14.0 / spacing), 1)]

    centre = (stretch.min(0) + stretch.max(0)) / 2
    radius = np.linalg.norm(stretch - centre, axis=1).max() + 1.0
    near = [c for c in meta["chunks"] if np.hypot(c["c"][0] - centre[0], c["c"][2] - centre[2]) - c["r"] - radius < FAR]
    data = np.concatenate([unpacked(blob, c) for c in near]).reshape(-1, 3, 6)
    data, mid = in_view(data, stretch, centre, radius)

    key = np.floor(mid[:, 0] / CELL).astype(np.int64) * 100000 + np.floor(mid[:, 2] / CELL).astype(np.int64)
    order = np.argsort(key, kind="stable")
    data, key = data[order], key[order]
    cuts = np.concatenate([[0], np.nonzero(np.diff(key))[0] + 1, [len(key)]])

    cells, body = [], bytearray(floats)
    for a, b in zip(cuts[:-1], cuts[1:]):
        v = data[a:b].reshape(-1, 6)
        lo, hi = v[:, :3].min(0), v[:, :3].max(0)
        centre = (lo + hi) * 0.5
        cells.append([round(float(x), 2) for x in centre] + [round(float(np.linalg.norm(hi - centre)), 2), len(v), len(body)])
        body += packed(v)

    ribbon = []
    for r in meta.get("roads", ()):
        if np.hypot(stretch[:, 0] - r["c"][0], stretch[:, 2] - r["c"][2]).min() < SIGHT + r["r"]:
            size = r["points"] * 32 + r["corners"] * 4
            ribbon.append(dict(r, offset=len(body)))
            body += blob[r["offset"]:r["offset"] + size]

    falls = []
    for f in meta.get("falls", ()):
        if np.hypot(stretch[:, 0] - f["c"][0], stretch[:, 2] - f["c"][2]).min() < SIGHT + f["r"]:
            falls.append(dict(f, offset=len(body)))
            body += blob[f["offset"]:f["offset"] + f["bytes"]]

    head = {k: meta[k] for k in ("horizon", "fog", "top", "amb", "sun", "sun_col", "road")}
    head.update({k: meta[k] for k in ("sky", "effect") if k in meta})
    head.update(paving=meta.get("paving", []), roads=ribbon, falls=falls, plumes=meta.get("plumes", []))
    head.update(closed=meta.get("closed", True), floats=len(floats), run=RUN, cells=cells)
    text = json.dumps(head).encode()
    text += b" " * (-len(text) % 4)
    with open(base + ".view.tmp", "wb") as f:
        f.write(fast.pack(struct.pack("<I", len(text)) + text + bytes(body)))
    os.replace(base + ".view.tmp", base + ".view")


if __name__ == "__main__":
    for b in sys.argv[1:]:
        make(b)
