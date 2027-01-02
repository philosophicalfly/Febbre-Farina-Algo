"""The 63 tracks and every asset they use: recipes joined with the names and notes of the dataset."""
import json
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
import recipe
import tracks_a  # noqa: F401  (fills recipe.TRACKS)
import tracks_b  # noqa: F401

# the repository's docs, or the copy a player's build has beside these scripts (net-lab/build_game.py)
DOCS = os.path.join(HERE, "docs")
if not os.path.isdir(DOCS):
    DOCS = os.path.join(HERE, "../../../../docs")
DATASET = os.path.join(DOCS, "world_tour/dataset")

COUNTRIES = [  # code, name, track number prefix, folder number
    ("br", "Brazil", "1"), ("bo", "Bolivia", "2"), ("ar", "Argentina", "3"), ("us", "United States", "4"),
    ("mx", "Mexico", "5"), ("it", "Italy", "6"), ("no", "Norway", "7"), ("is", "Iceland", "8"), ("me", "Montenegro", "9"),
    ("eg", "Egypt", "10"), ("ma", "Morocco", "11"), ("na", "Namibia", "12"), ("jp", "Japan", "13"), ("vn", "Vietnam", "14"),
    ("cn", "China", "15"), ("jo", "Jordan", "16"), ("tr", "Turkey", "17"), ("kg", "Kyrgyzstan", "18"),
    ("au", "Australia", "19"), ("nz", "New Zealand", "20"), ("aq", "Antarctica", "B"),
]


def slug(text):
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", plain.lower()).strip("_")


def game_id(tid):
    """1.2 -> wt_br_2."""
    number, race = tid.split(".")
    code = next(c for c, _, n in COUNTRIES if n == number)
    return "wt_%s_%s" % (code, race)


def places():
    """Name, coordinates, why, trackside and track line of every place, from docs/WORLD_TOUR.md."""
    with open(os.path.join(DOCS, "WORLD_TOUR.md"), encoding="utf-8") as f:
        text = f.read()
    out = {}
    for m in re.finditer(r"^\*\*([0-9B]+\.\d) (.+?)\*\*.*?`(-?[\d.]+), (-?[\d.]+)`(.*?)(?=^\*\*[0-9B]+\.\d |^## |\Z)", text, re.M | re.S):
        tid, name, lat, lon, body = m.groups()
        fields = {k.lower(): v.strip() for k, v in re.findall(r"^-\s*\*\*(Why|Trackside|Track):\*\*\s*(.+)$", body, re.M)}
        needed = {"trackside", "track"} if tid.startswith("B") else {"why", "trackside", "track"}  # Antarctica gives no reason
        if needed - set(fields):
            raise ValueError("WORLD_TOUR.md: %s has no %s" % (tid, ", ".join(sorted(needed - set(fields)))))
        out[tid] = dict(name=name.strip(), lat=float(lat), lon=float(lon), **fields)
    return out


def _sector(tid, number, written, recipe_sector, owner, seen):
    """One sector of the dataset joined with its recipe; items are matched by name."""
    mine = {name: (spec, place) for name, spec, place in recipe_sector["items"]}
    names = {info["name"] for info in written["items"]}
    if names != set(mine):
        raise ValueError("%s sector %d: %s" % (tid, number, ", ".join(sorted(names ^ set(mine)))))
    items = []
    for i, info in enumerate(written["items"]):
        spec, place = mine[info["name"]]
        aid = slug(info["name"])
        if seen.get(aid, owner) != owner:
            aid = "%s_%s" % (aid, owner[3:])
        seen[aid] = owner
        items.append(dict(id=aid, name=info["name"], note=info["note"], query=info.get("query", ""),
                          spec=spec, place=place, key="%s-%d-%d" % (tid, number, i + 1)))
    return dict(recipe_sector, name=written["name"], road=written["road"], land_left=written["left"],
                land_right=written["right"], items=items)


def load():
    """{track id: recipe with title, place and named sectors and items}, in the dataset's order."""
    with open(os.path.join(DATASET, "tracks.json"), encoding="utf-8") as f:
        data = json.load(f)
    found, seen, out = places(), {}, {}
    for row in data:
        tid, gid = row["id"], game_id(row["id"])
        mine = recipe.TRACKS[tid]
        sectors = [_sector(tid, k + 1, written, mine["sectors"][k], gid, seen) for k, written in enumerate(row["sectors"])]
        out[tid] = dict(mine, title=row["title"], gid=gid, place=found[tid], sectors=sectors)
    return out


def model_path(track, item):
    """Where an item's model lives: its own, or the reusable one it names."""
    return "kit/" + item["spec"] if isinstance(item["spec"], str) else "tracks/%s/%s" % (track["gid"], item["id"])
