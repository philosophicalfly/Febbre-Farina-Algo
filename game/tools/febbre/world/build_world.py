"""Builds the World Tour tracks from their recipes, with the road, land and checks of the generator.

    python3 tools/febbre/world/build_world.py [--only 1.1,wt_br_2] [--jobs 8]

writes what ships with the game to assets/world/tracks: <id>.json (card, road line, roadside objects,
checkpoints), <id>.road.gz (the road's samples), _top.png and _route.json. draws.json keeps which draw made
each road.

    python3 tools/febbre/world/build_world.py --only wt_br_1 --out DIR [--progress FILE] [--duty FILE]

builds the scenery of those draws on the player's machine: ROAD.view, ROAD.bin.gz, ROAD_shade.gz and, last,
ROAD.scene.json, where ROAD is <id>-<checksum of the road that the scenery stands beside>."""
import argparse
import gzip
import json
import math
import os
import signal
import sys
import traceback
import zlib
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import algo_tracks as at  # noqa: E402
import build_tracks as bt  # noqa: E402
import assets  # noqa: E402
import catalog  # noqa: E402
import exact  # noqa: E402
import fast  # noqa: E402
import lib  # noqa: E402,F401  (fills CATEGORY)
import models  # noqa: E402
import placer  # noqa: E402
import preview  # noqa: E402
import scenery  # noqa: E402
from kit import CATEGORY  # noqa: E402
import skies  # noqa: E402
from surfaces import SURFACES  # noqa: E402

OUT = os.path.join(HERE, "../../../assets/world/tracks")
VERSION = 3
STEEPEST = 0.13
FAR_SIGHT = 0.3  # a distant landmark stands at least this tall for its distance from the road
FAR_GROW = 2.5
BUDGET = 40_000  # triangles one item may spend on a track, all its copies together
WALLED = {"building", "structure", "monument", "furniture"}  # families of makers whose things stand like buildings
STEEPEST_SITE = 5.0  # metres the land may differ under one, unless there is no better place
# which draw each road came from (0: the first): a player's machine makes that one, and a change of the land leaves
# the roads, and the records and ghosts driven on them, as they are
DRAWS = os.path.join(HERE, "draws.json")
SHIPPED = ("card", "look", "night", "world", "road", "closed", "obstacles", "checkpoints", "spawn")
ARCH_GAP = 4.0  # metres between the arches of a row
BARE = 4  # at least so many things beside any 100 m


def walled(spec):
    """Whether an item is something built, which must not sink into a slope."""
    if isinstance(spec, str):
        return walled(assets.KIT[spec].spec)
    return any(CATEGORY.get(name) in WALLED for name, _ in ([spec] if isinstance(spec, tuple) else spec))


class Items(placer.Placer):
    """Stands a sector's own nine things where the recipe says."""

    def __init__(self, ctx, hooks, rng, t, strict):
        super().__init__(ctx, hooks, rng, at.lit(t["sky"]))
        self.strict = strict
        self.t = t
        self.copies, self.spent = {}, {}  # item key -> how many stand, and their triangles
        self.where = {}  # item id -> its first copy's road sample and place, for looking at it

    def model(self, item):
        """(near, far, mini) of an item."""
        mesh = models.load(catalog.model_path(self.t, item))
        return mesh["0"], mesh["0far"], mesh["0mini"]

    def moving(self, item):
        return models.moving(models.load(catalog.model_path(self.t, item)))

    def record(self, item, i, p, tris):
        self.where.setdefault(item["id"], (i, p))
        self.copies[item["key"]] = self.copies.get(item["key"], 0) + 1
        self.spent[item["key"]] = self.spent.get(item["key"], 0) + tris

    def in_view(self, i, p, height):
        """Whether the land lets a driver some way before sample i see that far up the thing at p."""
        eye = self.pos[max(i - int(38.0 / self.step), 0)] + [0, 3.2, 0]
        ray = p + [0, height * 0.6, 0] - eye
        return all(self.ground(*(eye + ray * t)[[0, 2]]) < (eye + ray * t)[1] for t in np.linspace(0.1, 0.85, 14))

    def item(self, item, meshes, i, side, off, turn=0.0, scale=1.0, far=False, lift=0.0, seen=False, anywhere=False):
        """One copy `off` metres beyond the road's edge at sample i; False if that ground is not free. lift: the
        hill it stands on. seen: only where the driver sees it. anywhere: on steep land too."""
        version = 1 if off > 45.0 and not far or self.copies.get(item["key"], 0) > 6 else 0
        mesh = meshes[version]
        if self.copies.get(item["key"]) and self.spent[item["key"]] + len(mesh[0]) > BUDGET:
            return False
        lo, hi = [corner * scale for corner in self.extent(mesh[0])]
        half_w, half_d = max(-lo[0], hi[0]), max(-lo[2], hi[2])
        yaw = self.facing(i, side) + turn
        if lift:
            half_w = half_d = max(half_w, half_d) + lift * 1.2
        depth = abs(math.cos(turn)) * half_d + abs(math.sin(turn)) * half_w
        p = self.pos[i] + self.right[i] * side * (self.hw[i] + off + depth)
        if not self.clear(p[0], p[2], yaw, half_w, half_d, min(off - 0.3, placer.RESERVED)):
            return False
        if self.is_wet(p[0], p[2]):  # it floats, or stands in the water on its own foot
            p[1] = self.level(p[0], p[2])
        elif walled(item["spec"]) and not far and not lift:
            mesh = self.build(mesh, p, yaw, scale, 99.0 if anywhere else STEEPEST_SITE)
            if mesh is None:
                return False
        else:
            ca, sa = math.cos(yaw), math.sin(yaw)
            lie = [self.top(p[0] + ca * u + sa * v, p[2] - sa * u + ca * v)
                   for u in (-half_w * 0.7, 0, half_w * 0.7) for v in (-half_d * 0.7, 0, half_d * 0.7)]
            if not (far or lift or anywhere) and max(lie) - min(lie) > max(1.2, hi[1] * 0.35):
                return False  # half of it would be in the slope
            p[1] = self.lip(p, yaw, half_w, half_d, hi[1]) if len(self.moving(item)[0]) else float(np.median(lie))
            if off < 12 and not far:  # at the roadside it stands level with the road
                p[1] = max(p[1], self.pos[i, 1] - 0.5)
        if seen and not self.in_view(i, p, hi[1]) or not far and not self.claim(p, yaw, half_w * 0.85, half_d * 0.85):
            return False
        if lift:
            self.add(knoll(half_w - lift * 1.2 + 1.0, lift, self.hill_colour), p, 0.0)
            p[1] += lift
        self.add(mesh, p, yaw, scale)
        self.move(self.moving(item), p, yaw, scale, half_w)
        self.mark(mesh, p, half_w, True)
        self.record(item, i, p, len(mesh[0]))
        return True

    def stubbornly(self, item, meshes, ids, share, side, off, **how):
        """Tries round the asked place until the model stands, at first only where it can be seen."""
        for seen in (True, False):
            for extra in (0.0, 6.0, 14.0, 28.0, 50.0):
                for shift in (0.0, 0.08, -0.08, 0.18, -0.18, 0.3, -0.3, 0.42, -0.42):
                    i = ids[int(min(max(share + shift, 0.02), 0.98) * (len(ids) - 1))]
                    if self.item(item, meshes, i, side, off + extra, seen=seen, anywhere=not seen, **how):
                        return True
        return False

    def arch(self, item, meshes, ids, place):
        """Over the road, widened to span it; a row of them stands close, where the road is straightest."""
        near = meshes[0]
        inside = placer.opening(near)
        count, gap = place.get("every", 1), max(int(ARCH_GAP / self.step), 1)
        first = int(place["at"] * (len(ids) - 1)) if count == 1 else self.straightest(ids, (count - 1) * gap)
        for k in range(count):
            i = ids[first + k * gap]
            scale = max(1.0, (self.hw[i] + 8.6) / inside) * (1.0 + 0.03 * (k * 7 % 3))
            self.add(near, self.pos[i] - [0, 0.3, 0], math.atan2(-self.fwd[i, 0], -self.fwd[i, 2]), scale)
            self.record(item, i, self.pos[i], len(near[0]))

    def straightest(self, ids, run):
        """Where in ids the road turns least over the next `run` samples."""
        turn = 1.0 - (self.fwd[ids[:-1]] * self.fwd[ids[1:]]).sum(1)
        edge = len(ids) // 20  # clear of the next sector
        sums = np.convolve(turn, np.ones(run), "valid")[edge:-edge]
        return edge + int(sums.argmin())

    def strip(self, item, meshes, ids, side, off):
        """A paved strip along the whole sector."""
        mesh = meshes[0]
        length, deep = np.ptp(mesh[0][..., 0]), np.abs(mesh[0][..., 2]).max()
        for i in ids[::max(int(length / self.step), 1)]:
            if self.spent.get(item["key"], 0) + len(mesh[0]) > BUDGET:
                break
            yaw = self.facing(i, side)
            p = self.pos[i] + self.right[i] * side * (self.hw[i] + off + deep)
            if self.clear(p[0], p[2], yaw, length / 2, deep, placer.RESERVED):
                p[1] = max(self.ground(p[0], p[2]) + 0.05, self.pos[i, 1] - 0.4)
                self.add(mesh, p, yaw)
                self.record(item, i, p, len(mesh[0]))

    def furnish(self):
        """All the items, those that need the most particular place first; then the country's own dressing."""
        order = {"arch": 0, "strip": 1, "far": 2, "mark": 3, "row": 4, "scatter": 5}
        todo = [(k, item) for k, sec in enumerate(self.t["sectors"]) for item in sec["items"]]
        for k, item in sorted(todo, key=lambda x: order[x[1]["place"]["mode"]]):
            self.hill_colour = self.t["sectors"][k]["look"]["ground"][0]
            self.put_item(item, item["place"], self.sector(k))
        missing = [item["id"] for _, item in todo if not self.copies.get(item["key"])]
        if missing and self.strict:
            raise ValueError("no room for " + ", ".join(missing))
        for k, sec in enumerate(self.t["sectors"]):
            self.dress(k, sec["scene"])

    def put_item(self, item, place, ids):
        meshes, mode = self.model(item), place["mode"]
        sides = {"L": (-1,), "R": (1,), "B": (-1, 1), None: (1,)}[place.get("side")]
        turn, lift = place.get("turn") or 0.0, place.get("height", 0.0)
        height = float(meshes[0][0][..., 1].max())
        if mode == "arch":
            self.arch(item, meshes, ids, place)
        elif mode == "strip":
            for side in sides:
                self.strip(item, meshes, ids, side, place["off"])
        elif mode == "far":
            for j in range(place.get("every", 1)):
                spread = (j + 1) // 2 * (0.2 if j % 2 else -0.2)
                scale = (self.rng.uniform(0.65, 0.95) if j else 1.0) * float(np.clip(FAR_SIGHT * place["dist"] / max(height, 0.1), 1.0, FAR_GROW))
                self.stubbornly(item, meshes, ids, place["at"] + spread, sides[0], place["dist"] + (j % 3) * 25.0,
                                far=True, scale=scale, turn=turn, lift=lift)
        elif mode == "mark":
            for side in sides:
                self.stubbornly(item, meshes, ids, place["at"], side, place["off"], turn=turn, lift=lift)
        elif mode == "row":
            every = max(int(place["every"] / self.step), 1)
            for side in sides:
                for i in ids[every // 2::every]:
                    self.item(item, meshes, i, side, place["off"], turn=turn)
        else:
            for _ in range(place["n"]):
                for _try in range(12):
                    side, i = sides[int(self.rng.integers(len(sides)))], ids[int(self.rng.integers(len(ids)))]
                    off = self.rng.uniform(place["near"], place["far"])
                    if self.item(item, meshes, i, side, off, turn=self.rng.uniform(-0.6, 0.6), scale=self.rng.uniform(0.88, 1.12)):
                        break
        if not self.copies.get(item["key"]):
            self.stubbornly(item, meshes, ids, 0.5, sides[0], place.get("off", place.get("near", 12.0)), turn=turn)


def knoll(top, height, colour, sides=11):
    """The hill a thing stands on: a flat crown `top` metres round, falling `height` to a wider foot."""
    tris = bt.prism(0, 0, height, 0, top + height * 1.2, top, sides)
    flank = [bt.lin(scenery.shade(colour, k)) for k in (0.9, 1.0)]
    cols = []
    for k in range(sides):  # two triangles of flank, then the crown's slice
        cols += [flank[k % 2]] * 2 + [bt.lin(colour)]
    return tris, np.repeat(np.array(cols)[:, None, :], 3, 1)


def describe(t, meta, th, way, items):
    """What a track's files say about it, besides the land itself."""
    gid, info, place = t["gid"], way.info, t["place"]
    laps = (at.SPRINT if t["kind"] == "sprint" else at.TYPES[t["kind"]])["laps"]
    km = info["length"] / 1000.0
    first = t["sectors"][0]["look"]
    meta.update(sky=th["sky"], night=skies.SKIES[t["sky"]]["dark"], look=gid, effect=t["effect"] or "", ground=first["ground"],
                stone=first["high"], weather="cloudy" if t["clouds"] in ("overcast", "storm") else "clear")
    meta["card"] = dict(
        id=gid, laps=laps, open=not info["closed"], name=t["title"], name_jp="", season=t["season"],
        chip=next(name for code, name, _ in catalog.COUNTRIES if code == gid[3:5]).upper(),
        tagline="%s. %s." % ("Point to point, %.1f km" % km if laps == 1 else "%d laps of %.1f km" % (laps, km),
                             " · ".join(s["name"] for s in t["sectors"])), medals=at.medals(way.profile))
    meta["world"] = dict(version=VERSION, lat=place.get("lat"), lon=place.get("lon"), items=[
        dict(id=key, s=round(float(way.a[i, 8]), 1), pos=[round(float(c), 1) for c in p]) for key, (i, p) in items.where.items()])


def put(path, data):
    """A file that is whole or not there."""
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)


def road_of(meta, blob):
    """The samples of the road, which all files of a track share."""
    line = meta["track"]
    return bytes(blob[line["offset"]:line["offset"] + line["bytes"]])


def ship(meta, blob, data, th, way, world):
    """The files the game comes with. The road and what stands on it are the same for everyone, so a player's own
    build takes them from here."""
    path = os.path.join(OUT, meta["card"]["id"])
    road = road_of(meta, blob)
    put(path + ".road.gz", gzip.compress(road, 9, mtime=0))
    data.update(land=world["land"], placed=world["placed"])
    at.card(path, th, data, way)
    slim = {key: meta[key] for key in SHIPPED}
    slim["track"] = dict(offset=0, bytes=len(road))
    put(path + ".json", json.dumps(slim, separators=(",", ":")).encode())


def on_road(gid, road):
    return "%s-%08x" % (gid, zlib.crc32(road))


def keep(out, meta, blob, shade):
    """The files built on the player's machine; scene.json last, for it says the others are whole. They are named after
    their road: the game shows nothing that was made for another one (algo_lib.gd `path`)."""
    path = os.path.join(out, on_road(meta["card"]["id"], road_of(meta, blob)))
    preview.write(path, meta, blob)
    put(path + ".bin.gz", fast.pack(bytes(blob)))
    put(path + "_shade.gz", fast.pack(shade))
    put(path + ".scene.json", json.dumps(meta, separators=(",", ":")).encode())


def build(tid, out="", tell=lambda *_: None):
    """One track: shipped files, or with `out` the player's own, which repeats the recorded draw and judges nothing."""
    t = catalog.load()[tid]
    gid, seed = t["gid"], zlib.crc32(t["gid"].encode())
    dark = skies.SKIES[t["sky"]]["dark"]
    looks = [dict(s["look"], name=s["name"]) for s in t["sectors"]]
    names = [s["surface"] for s in t["sectors"]]
    paving = [dict(surface=n, marks=t["marks"], verge=scenery.shade(look["ground"][1], 0.82)) for n, look in zip(names, looks)]
    th = at.lamplight(skies.theme(t["sky"], t["clouds"], t["horizon"]), t["sky"])
    with open(DRAWS) as f:
        first = json.load(f).get(gid, 0)
    failures = []
    for attempt in [first] if out else range(first, 60):
        rng = exact.Rng([seed, attempt])
        try:
            ease = 1.0 if attempt < 14 else 0.75 if attempt < 30 else 0.5  # if a road cannot keep its grade or its land
            form = at.shape([h * ease for h in t["heights"]], [t["hills"] * ease] * 3, t["lanes"], t["tunnels"], t["gorges"])
            way = at.road(rng, t["kind"], t["road"], form, STEEPEST)
            way.info["surfaces"] = [SURFACES[n]["feel"] for n in names]  # what the car hears and throws up
            world, done = {}, {}

            def dress(ctx, hooks):
                world["items"] = Items(ctx, hooks, np.random.default_rng([seed, 7]), t, not out)
                world["items"].furnish()
                world["bare"] = placer.emptiest(ctx)
                if not out and world["bare"] < BARE:
                    raise ValueError("a bare stretch: %d things in 100 m" % world["bare"])

            def structures(ctx):
                at.structures(ctx)
                world.update({key: ctx[key] for key in ("soup", "land", "placed", "ground")})

            def finish(meta, blob, data):
                tris = world["soup"].triangles()
                describe(t, meta, th, way, world["items"])
                if out:
                    keep(out, meta, blob, data["shade"])
                else:
                    low = any(look["drop"] or look["lakes"] for look in looks)
                    broken = at.check(way, tris, world["ground"], STEEPEST + 0.01, 40.0 if low else 12.0)
                    if broken:
                        raise ValueError("; ".join(broken))
                    ship(meta, blob, data, th, way, world)
                done.update(length=way.info["length"], tris=len(tris), attempt=attempt, bare=world["bare"])

            bt.build(gid, dict(th=th, way=way, looks=looks, seed=[seed, attempt, 1], night=dark, tell=tell,
                               structures=structures, finish=finish, paving=paving, dress=dress, lean=True))
            if done:
                return gid, done, failures
        except Exception as e:  # draw again with fresh dice
            failures.append("%s: %s" % (type(e).__name__, e))
            if not isinstance(e, ValueError):
                failures.append(traceback.format_exc())
                break
    return gid, None, failures


def report(path):
    """A `tell` that leaves how far the track has got, 0 to 1, in `path`."""
    def tell(share, _text):
        put(path, b"%.3f" % share)
    return tell


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--out", default="")
    ap.add_argument("--progress", default="")
    ap.add_argument("--duty", default="")
    args = ap.parse_args()
    recipes = catalog.load()
    numbers = {t["gid"]: tid for tid, t in recipes.items()}
    ids = [numbers.get(i, i) for i in args.only.split(",")] if args.only else list(recipes)
    if args.out:  # the game starts one of these a track, and decides how many at once
        duty = at.be_quiet(args.duty)
        os.makedirs(args.out, exist_ok=True)
        if duty:
            at.throttle(duty, lambda: 0)
        try:
            for tid in ids:
                gid, done, failures = build(tid, args.out, report(args.progress) if args.progress else lambda *_: None)
                if not done:
                    sys.exit("FAILED %s: %s" % (gid, "\n".join(failures[-6:])))
        finally:
            if duty:  # the timer must not outlive its handler: SIGPROF would kill the way out
                signal.setitimer(signal.ITIMER_PROF, 0)
        return
    os.makedirs(OUT, exist_ok=True)
    bad = 0
    drawn = {}
    with Pool(min(args.jobs, len(ids))) as pool:
        for gid, done, failures in pool.imap_unordered(build, ids):
            if done:
                drawn[gid] = done["attempt"]
                print("OK %s %.0f m %d triangles (%.0f/m) barest %d attempt %d%s" % (
                    gid, done["length"], done["tris"], done["tris"] / done["length"], done["bare"], done["attempt"],
                    " (%s)" % failures[-1][:120] if failures else ""), flush=True)
            else:
                bad += 1
                print("FAILED %s: %s" % (gid, "\n".join(failures[-6:])), flush=True)
    with open(DRAWS) as f:
        drawn = dict(json.load(f), **drawn)
    with open(DRAWS, "w") as f:
        json.dump(dict(sorted(drawn.items())), f, indent=0)
    print("%d built, %d failed" % (len(ids) - bad, bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
