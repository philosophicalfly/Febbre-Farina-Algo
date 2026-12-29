#!/usr/bin/env python3
"""Draws assets/textures/fx/puffs.png, the dust clouds and clods the wheels throw up (shaders/dust.gdshader).

    python3 tools/febbre/build_puffs.py

Four clouds above four clods. Red and green: which way the round surface faces; blue: 0 outside, and inside the
later a spot goes: every lump shrinks into its own middle, the small ones first, so that a cloud breaks up into
round wisps."""
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/textures/fx/puffs.png")
SIZE, FINE = 128, 4  # pixels of one drawing, and how much larger it is drawn


def balls(rng, clod):
    """(x, y, radius) of the round lumps a drawing is made of, inside a circle of 1."""
    if clod:
        return [(0, 0, 0.7)] + [(0.3 * np.cos(a), 0.3 * np.sin(a), rng.uniform(0.38, 0.56)) for a in rng.uniform(0, 6.28, 3)]
    out = [(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0.42, 0.52)) for _ in range(3)]
    for k in range(7):  # lumps of all sizes round it, some of them half inside
        a, r = 2 * np.pi * (k / 7 + rng.uniform(-0.09, 0.09)), rng.uniform(0.2, 0.46)
        far = min(rng.uniform(0.42, 0.68), 0.93 - r)
        out.append((far * np.cos(a), far * np.sin(a), r))
    return out


def drawing(seed, clod):
    rng = np.random.default_rng(seed)
    n = SIZE * FINE
    y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]
    high, nx, ny, last = [np.zeros((n, n)) for _ in range(4)]
    for cx, cy, r in balls(rng, clod):
        inside = 1 - ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2
        z = np.sqrt(np.maximum(inside, 0)) * r
        stays = 1.0 if clod else 0.35 + 1.1 * r + rng.uniform(-0.12, 0.12)
        last = np.maximum(last, np.clip(inside, 0, 1) ** 0.5 * min(stays, 1.0))
        on = z > high
        high = np.where(on, z, high)
        nx, ny = np.where(on, (x - cx) / r, nx), np.where(on, (y - cy) / r, ny)
    # each lump a little, and the whole cloud as one ball
    nx, ny = (0.3 * nx + 0.8 * x) * (high > 0), (0.3 * ny + 0.8 * y) * (high > 0)
    over = np.maximum(np.hypot(nx, ny), 1.0)
    nx, ny = nx / over, ny / over
    out = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, last], -1)
    return out.reshape(SIZE, FINE, SIZE, FINE, 3).mean((1, 3))


if __name__ == "__main__":
    rows = [np.concatenate([drawing(10 * row + k + 3, row == 1) for k in range(4)], 1) for row in range(2)]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    Image.fromarray(np.round(np.concatenate(rows) * 255).astype(np.uint8)).save(OUT, optimize=True)
