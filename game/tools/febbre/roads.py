"""The road itself: a ribbon of verge, road and verge that the game paints per pixel (road.gdshaderinc),
so that stones, ruts, frayed edges and lane lines are sharp near by and cost no triangles.

`lay` returns the collision triangles and the ribbon in pieces. `paving` is one dict a sector: surface
(surfaces.py), marks (MARKINGS), verge (the colour of the bare earth beside it)."""
import math

import numpy as np

import exact
import scenery
from surfaces import MARKINGS, SURFACES, WIDE

EVERY = 2      # road samples (of 2 m) to a row of the ribbon
PIECE = 24     # rows to a piece, about a block of land
FADE = 40.0    # metres either side of a sector's end over which its surface wears into the next
PERIOD = 48.0  # metres after which every pattern along the road repeats
LAST_STRETCH = 384.0  # metres at the end of an open road that the game repeats for ever (whole periods)
OUTER = 9.5    # metres of verge the ribbon carries
VERGE = ((0.9, 0.12), (3.0, 0.55), (6.0, 1.0), (OUTER, 1.0))  # beyond the edge: metres, share of the land's own colour; all of it before the land comes up


def lay(c):
    """See above; `c`: the numbers and helpers of build_tracks.build."""
    pos, right, hw, soup, lin = c["pos"], c["right"], c["hw"], c["soup"], c["lin"]
    metres, race, closed, th = c["metres"], c["race"], c["closed"], c["th"]
    n, third = len(pos), race / 3
    berm = np.array([SURFACES[p["surface"]]["berm"] for p in c["paving"]])
    which = np.minimum((metres / third).astype(int), 2)
    mix = scenery.sector_weights(metres if closed else np.clip(metres, scenery.BLEND / 2, race - scenery.BLEND / 2), race)
    bare = exact.dot(mix.T, np.array([lin(p["verge"]) for p in c["paving"]]))
    walk = lin("a8a296")  # the footways of a bridge
    lamps = np.ones(n)
    if th.get("lamps"):
        lit = np.maximum(exact.cos((c["s"] % 36.0) / 36.0 * 2 * math.pi), 0.0)
        lamps += 1.6 * lit * lit * lit

    # the grid of points: across the road from the left verge to the right one
    outs = [m for m, _ in VERGE]
    across = [-m for m in outs[::-1]] + [0.0, 0.0, 0.0, 0.0, 0.0] + outs
    share = [-1.0] * len(outs) + [-1.0, -0.5, 0.0, 0.5, 1.0] + [1.0] * len(outs)
    lat = hw[:, None] * np.array(share) + np.where(c["bridge"][:, None], 0.92, 1.0) * np.array(across)  # inside a parapet
    wide = lat.shape[1]
    grid = c["across_road"](lat)
    first, last = len(outs), wide - len(outs) - 1  # the columns of the road's two edges
    solid = grid.copy()  # what a wheel would touch: without the heaped sides
    heap = exact.dot(mix.T, berm) * ~(c["bridge"] | c["tunnel"])
    for k in (first - 1, last + 1):
        grid[:, k, 1] += heap

    ends = n if closed else n - 1
    rows = np.arange(ends)
    nxt = (rows + 1) % n
    faces = lambda a, b: np.concatenate([np.stack([solid[rows, k], solid[rows, k + 1], solid[nxt, k + 1]], 1) for k in range(a, b)]
                                        + [np.stack([solid[rows, k], solid[nxt, k + 1], solid[nxt, k]], 1) for k in range(a, b)])
    road_col = faces(first, last)
    verge_col = np.concatenate([faces(0, first), faces(last, wide - 1)])

    x, z = grid[..., 0], grid[..., 2]
    land = sum(mix[i][:, None, None] * scenery.ground_colour(look, lin, x, z, i, np.zeros(x.shape, bool)) for i, look in enumerate(c["looks"]))
    land *= scenery.grain(x, z)[..., None]

    # a skirt from the verge's outer edge down into the land: no gap anywhere
    dry = rows[~(c["bridge"][rows] | c["bridge"][nxt])]  # a deck on pillars has no bank under it
    after = nxt[dry]
    skirt = np.empty((len(dry), 2, 2, 3, 3))  # the left and the right one, two triangles each
    for side, (k, sign) in enumerate(((0, -1), (wide - 1, 1))):
        outer = pos + right * (sign * (hw + 11.0))[:, None]
        outer[:, 1] = grid[:, k, 1] - c["deep"]
        skirt[:, side, 0] = np.stack([grid[dry, k], outer[dry], outer[after]], 1)
        skirt[:, side, 1] = np.stack([grid[dry, k], outer[after], grid[after, k]], 1)
    middle = np.repeat(skirt.reshape(-1, 6, 3).mean(1), 2, axis=0)
    soup.add(skirt.reshape(-1, 3, 3), np.repeat(land[dry][:, [0, -1]].reshape(-1, 3), 2, axis=0), middle, outward=soup.UP)

    # light and wear at every point
    d_along = np.roll(grid, -1, 0) - np.roll(grid, 1, 0)
    if not closed:
        d_along[0], d_along[-1] = d_along[1], d_along[-2]
    normal = np.cross(np.gradient(grid, axis=1), d_along)
    normal /= np.maximum(exact.norm(normal, axis=2, keepdims=True), 1e-9)
    normal = np.where(normal[..., 1:2] < 0, -normal, normal)
    facing = exact.dot(normal, soup.sun)
    day = 0.8 * np.maximum(facing, 0.0) + 0.1 * (facing + 1.0)
    level = 0.8 * max(soup.sun[1], 0.0) + 0.1 * (soup.sun[1] + 1.0)
    wear = scenery.noise(x, z, 0.16, 0.9) * 0.6 + scenery.noise(x, z, 0.043, 2.2)
    shade = (1.0 + 0.04 * wear) * lamps[:, None] * (0.35 + day) / (0.35 + level)
    lands = np.zeros((n, wide, 3))
    for k in range(wide):
        beyond = max(-across[k], across[k])
        t = exact.interp(beyond, outs, [t for _, t in VERGE]) if beyond else 0.0
        t = np.clip(t + 0.2 * wear[:, k] * (0 < t < 1), 0, 1)[:, None]
        tint = bare * (1 - t) + land[:, k] * t
        tint = np.where(c["bridge"][:, None], walk * (0.92 if beyond and beyond < 1.0 else 1.0), tint)
        lands[:, k] = tint * (soup.amb + soup.sun_col * day[:, k, None] * 0.95) * (t + (1 - t) * (1.0 + 0.06 * wear[:, k, None]) * lamps[:, None])

    # along the road in whole periods, so the patterns meet where a lap closes
    total = c["length"]
    along = c["s"] * (round(total / PERIOD) * PERIOD / total if closed else 1.0)
    step = total / n
    pieces = []
    for sector in range(3):
        own = np.flatnonzero(which == sector)
        own = own[np.argsort((c["s"][own] - c["s"][0]) if not closed else metres[own], kind="stable")]
        ids = list(own[::EVERY])
        if ids[-1] != own[-1]:
            ids.append(own[-1])
        after = (own[-1] + 1) % n
        if closed or own[-1] + 1 < n:
            ids.append(after)
        starts = list(range(0, len(ids) - 1, PIECE))
        tail = len(ids) - 1 - int(round(LAST_STRETCH / step / EVERY)) if sector == 2 and not closed else None
        if tail is not None:  # the repeated stretch begins with a row of its own
            starts = [a for a in starts if a < tail] + list(range(tail, len(ids) - 1, PIECE))
        for a, b in zip(starts, starts[1:] + [len(ids) - 1]):
            row = np.array(ids[a:b + 1])
            base = along[row[0]] // PERIOD * PERIOD
            v = along[row] - base
            v = np.where(v < 0, v + round(total / PERIOD) * PERIOD, v)
            gone = np.minimum((np.arange(a, b + 1) * EVERY), len(own)) * step  # metres into the sector
            into_last = 0.5 * np.clip(1.0 - gone / FADE, 0.0, 1.0) * (closed or sector > 0)
            into_next = 0.5 * np.clip(1.0 - (len(own) * step - gone) / FADE, 0.0, 1.0) * (closed or sector < 2)
            fade = into_last + into_next
            pieces.append(dict(sector=sector, skin=2 * sector + int(into_next.max() > 0), pos=grid[row], land=lands[row], lat=lat[row], along=v, hw=hw[row], shade=shade[row], fade=fade,
                               last=tail is not None and a >= tail))
    return road_col, verge_col, pieces


def pack(piece, blob):
    """Writes a piece as the game reads it (road_mesh.gd); returns its entry."""
    p = piece["pos"].reshape(-1, 3)
    rows, wide = piece["lat"].shape
    each = lambda v: np.repeat(np.asarray(v, float)[:, None], wide, 1)
    colour = np.sqrt(np.clip(piece["land"].reshape(-1, 3) / 1.6, 0, 1))
    custom = np.round(np.concatenate([colour, each(piece["fade"]).reshape(-1, 1)], 1) * 255).astype(np.uint8)
    uv = np.stack([piece["lat"].ravel(), each(piece["along"]).ravel()], 1)
    uv2 = np.stack([each(piece["hw"]).ravel(), piece["shade"].ravel()], 1)
    quads = (np.arange(rows - 1)[:, None] * wide + np.arange(wide - 1)[None]).ravel()
    index = np.stack([quads, quads + wide + 1, quads + 1, quads, quads + wide, quads + wide + 1], 1)
    a, b, c = p[index[0, :3]]
    if np.cross(b - a, c - a)[1] > 0:  # Godot's front faces wind clockwise
        index = index[:, [0, 2, 1, 3, 5, 4]]
    lo, hi = p.min(0), p.max(0)
    offset = len(blob)
    for part in (np.round(p * 128) / 128, custom, uv, uv2):
        blob.extend(part.tobytes() if part.dtype == np.uint8 else part.astype(np.float32).tobytes())
    blob.extend(index.astype(np.int32).tobytes())
    return dict(c=((lo + hi) / 2).round(2).tolist(), r=round(float(exact.norm(hi - lo)) / 2, 2), sector=piece["sector"], skin=piece["skin"], last=piece["last"],
                offset=offset, points=len(p), corners=int(index.size))


def paint(paving, th, lin):
    """What the shader needs to know about each sector's road, colours as the game reads them."""
    out = []
    for p in paving:
        s = SURFACES[p["surface"]]
        out.append(dict(texture=s["texture"], tile=16 if s["texture"] in WIDE else 8, edge=s["edge"], base=p.get("base", s["base"]), second=p.get("second", s["second"]),
                        rut=p.get("rut", s["rut"]), verge=p["verge"], marks=list(MARKINGS[p.get("marks", "racing")]),
                        glow=p["surface"] == "lava"))
    return out
