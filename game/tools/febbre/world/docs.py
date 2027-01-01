"""Writes the World Tour documents from the recipes, the dataset and the models, so they
cannot disagree: one file per track, ASSETS.md, and the plan and sector list of WORLD_TOUR.md.

    python3 tools/febbre/world/docs.py"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import assets  # noqa: E402
import catalog  # noqa: E402
import circuit  # noqa: E402
import models  # noqa: E402
import surfaces  # noqa: E402

DOCS = os.path.join(HERE, "../../../../docs")
OUT = os.path.join(DOCS, "world_tour")

KINDS = {"long": ("loop", "2 laps of about 4.05 km"), "regular": ("loop", "3 laps of about 2.7 km"),
         "short": ("loop", "4 laps of about 2.0 km"), "eight": ("figure eight", "2 laps of about 4.05 km"),
         "sprint": ("point to point", "once over about 8.1 km")}
CORNERS = {"closing": "a huge bend that closes into a tight one", "opening": "a tight bend that opens into a huge one", "square": "a square corner",
           "double": "a double corner", "medium": "a middling bend", "carousel": "a long carousel", "omega": "an omega",
           "esses": "esses", "stack": "%s hairpins one above the other"}
RIGHTS = {"christ_the_redeemer": "The statue's image is licensed by the Archdiocese of Rio; our model is a plain stylised figure.",
          "sydney_opera_house": "The building is a registered trade mark; keep it stylised and unnamed in the game.",
          "burana_tower": "", "atomium": ""}


def images():
    path = os.path.join(catalog.DATASET, "found.json")
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def links(found, item):
    rows = found.get(item["key"], [])[:3]
    out = ["[%s](%s) (%s)" % (re.sub(r"[\[\]]", "", r["title"].replace("File:", "")).rsplit(".", 1)[0][:60], r["page"], r.get("lic") or "see page")
           for r in rows]
    search = "https://commons.wikimedia.org/w/index.php?search=%s&title=Special:MediaSearch&type=image" % (
        (item["query"] or item["name"]).replace(" ", "+"))
    if len(out) < 3:
        out.append("%d more to choose: [image search](%s)" % (3 - len(out), search))
    return out


def placed(place):
    side = {"L": "left", "R": "right", "B": "both sides"}
    mode = place["mode"]
    if mode == "row":
        return "in a row, %s, every %g m, %g m from the road edge" % (side[place["side"]], place["every"], place["off"])
    if mode == "scatter":
        return "%d scattered, %s, %g to %g m from the road edge" % (place["n"], side[place["side"]], place["near"], place["far"])
    if mode == "mark":
        return "one, %s, %g m from the road edge, %d%% into the sector, facing the road" % (side[place["side"]], place["off"], place["at"] * 100)
    if mode == "far":
        more = ", repeated %d times" % place["every"] if place.get("every") else ""
        return "backdrop on the %s, %g m out, %d%% into the sector%s" % (side[place["side"]], place["dist"], place["at"] * 100, more)
    if mode == "arch":
        more = ", repeated %d times as a tunnel of gates" % place["every"] if place.get("every") else ""
        return "spans the road, %d%% into the sector%s; posts outside the drivable space" % (place["at"] * 100, more)
    return "flat strip along the whole sector, %s, %g m from the road edge" % (side[place["side"]], place["off"])


def width(t):
    halves = [surfaces.LANES[n] for n in t["lanes"]]
    return ", ".join("%d lanes' worth (%g m)" % (n, 2 * half) for n, half in zip(t["lanes"], halves))


def measured(path):
    """Size in metres and near triangles of a model."""
    tris = models.load(path)["0"][0]
    corners = tris.reshape(-1, 3)
    return "%.3g × %.3g × %.3g" % tuple(corners.max(0) - corners.min(0)), len(tris)


def built(look, side):
    """What the land does on one side of the road (-1 left, 1 right)."""
    for lake, reach in look["lakes"]:
        if lake == side:
            return "the sea" if reach > 200 else "a lake or river"
    if side in look["drop"]:
        return "a drop"
    return "a rock wall" if side in look.get("cliff_sides", []) else "open land with hills up to %g m" % look["hills"]


def corners(sentence):
    """A sector's road in words (circuit.spell), its short straights left out."""
    said = []
    for token in sentence.split():
        length, pins, _, _, name, _, _ = circuit.TOKEN.match(token).groups()
        if pins:
            said.append(CORNERS["stack"] % pins)
        elif name:
            said.append(CORNERS.get(name, "a " + name) + {"L": " left", "R": " right"}[token[-1]])
        elif float(length) >= 300:
            said.append("%s m straight" % length)
    return ", ".join(said) or "one long straight"


def crossings(t, n):
    words = ["a bridge (%s)" % style for style in t["gorges"][n]] + ["a tunnel"] * t["tunnels"][n]
    return ", ".join(words) or "none"


def track_file(t, found):
    shape, laps = KINDS[t["kind"]]
    p = t["place"]
    lines = ["# %s %s" % (t["id"], t["title"]), "",
             "Game id `%s`. Coordinates `%s, %s`. Part of the [World Tour](../../WORLD_TOUR.md); shared rules in"
             " [ENGINE.md](../ENGINE.md)." % (t["gid"], p["lat"], p["lon"]), ""]
    for title, key in (("Why here", "why"), ("Trackside", "trackside"), ("Driving idea", "track")):
        if key in p:
            lines += ["**%s.** %s" % (title, p[key]), ""]
    lines += ["## Road and sky", "", "| | |", "|---|---|",
              "| Layout | %s, %s |" % (shape, laps),
              "| Width, sector by sector | %s |" % width(t),
              "| Height at the start, the two sector lines and the end | %s m |" % ", ".join("%g" % h for h in t["heights"]),
              "| Sky | %s, clouds: %s, horizon: %s |" % (t["sky"], t["clouds"], t["horizon"]),
              "| Season | %s%s |" % (t["season"], ", in the air: " + t["effect"] if t["effect"] else ""), ""]
    for n, s in enumerate(t["sectors"]):
        lines += ["## Sector %d: %s" % (n + 1, s["name"]), "",
                  "- Road. Required: %s. Built: **%s**." % (s["road"], s["surface"]),
                  "- Left. Required: %s. Built: %s. Right. Required: %s. Built: %s." % (
                      s["land_left"], built(s["look"], -1), s["land_right"], built(s["look"], 1)),
                  "- Corners: %s." % corners(t["road"][n]),
                  "- Crossings: %s." % crossings(t, n),
                  "- The country's own dressing: %s." % ", ".join("`%s`" % w.split("*")[0] for w in s["scene"].split()), ""]
        for item in s["items"]:
            path = catalog.model_path(t, item)
            size, count = measured(path)
            lines += ["### %s" % item["name"], "", item["note"].rstrip(".") + ".", "",
                      "- Model: `tools/febbre/models/%s.npz` (%s), %s m, %d triangles near." % (
                          path, "reusable" if path.startswith("kit/") else "this track only", size, count),
                      "- Placement: %s." % placed(item["place"])]
            if RIGHTS.get(item["id"]):
                lines.append("- Rights: %s" % RIGHTS[item["id"]])
            lines += ["- References: %s" % " · ".join(links(found, item)), ""]
    return "\n".join(lines)


def assets_file(tracks):
    lines = ["# Assets", "", "Written by `game/tools/febbre/world/docs.py`. Two sets that never mix:", "",
             "- **Reusable** (`models/kit`): the only things the track generator may place. World Tour uses them too.",
             "- **World Tour only** (`models/tracks/<track>`): landmarks and local things, each used by its one track.", "",
             "`game/tests/tools/test_models.py` and `test_vibes.py` fail if a generated track could get a World Tour thing.", "",
             "## Reusable (%d)" % len(assets.KIT), ""]
    for job in sorted({a.job for a in assets.KIT.values()}):
        lines += ["### %s" % job, "", "| Asset | Size (m) | Triangles near | Tags |", "|---|---|---|---|"]
        for name in sorted(k for k, a in assets.KIT.items() if a.job == job):
            lines.append("| `%s` | %s | %d | %s |" % (name, *measured("kit/" + name), ", ".join(sorted(assets.KIT[name].tags))))
        lines.append("")
    rows = [(t, item) for t in tracks.values() for s in t["sectors"] for item in s["items"] if not isinstance(item["spec"], str)]
    lines += ["## World Tour only (%d)" % len(rows), "", "| Asset | Track | Size (m) | Triangles near |", "|---|---|---|---|"]
    for t, item in rows:
        lines.append("| %s | [%s](tracks/%s.md) | %s | %d |" % (item["name"], t["title"], t["gid"], *measured(catalog.model_path(t, item))))
    return "\n".join(lines) + "\n"


def status(track):
    built = os.path.exists(os.path.join(HERE, "../../../assets/world/tracks", track["gid"] + ".json"))
    return "built" if built else "spec"


def plan_and_list(tracks, found):
    head = ["# World Tour: plan", "",
            "A new mode: 21 countries on a drawn 3D globe, 3 races in each, 63 tracks, opened one country at a",
            "time. Full rules and machinery: [world_tour/ENGINE.md](world_tour/ENGINE.md). Assets:",
            "[world_tour/ASSETS.md](world_tour/ASSETS.md).", "",
            "## Tracks", "",
            "| Id | Track | Country | Layout | Sky | State |", "|---|---|---|---|---|---|"]
    names = {n: name for _, name, n in catalog.COUNTRIES}
    for tid, t in tracks.items():
        head.append("| %s | [%s](world_tour/tracks/%s.md) | %s | %s | %s | %s |" % (
            tid, t["title"], t["gid"], names[tid.split(".")[0]], KINDS[t["kind"]][0], t["sky"], status(t)))
    tail = ["# Sector list", "",
            "Three sectors per track, three things per sector, with reference images. Details, sizes and",
            "placement are in each track's own file.", ""]
    for tid, t in tracks.items():
        tail += ["## %s %s" % (tid, t["title"]), ""]
        for n, s in enumerate(t["sectors"], 1):
            tail += ["**Sector %d, %s.** Road: %s. Left: %s. Right: %s." % (n, s["name"], s["road"], s["land_left"], s["land_right"]), ""]
            for item in s["items"]:
                tail.append("- **%s**: %s. Images: %s" % (item["name"], item["note"].rstrip("."), " · ".join(links(found, item))))
            tail.append("")
    return "\n".join(head) + "\n", "\n".join(tail)


def main():
    tracks = catalog.load()
    found = images()
    os.makedirs(os.path.join(OUT, "tracks"), exist_ok=True)
    for t in tracks.values():
        with open(os.path.join(OUT, "tracks", t["gid"] + ".md"), "w") as f:
            f.write(track_file(t, found))
    with open(os.path.join(OUT, "ASSETS.md"), "w") as f:
        f.write(assets_file(tracks))
    head, tail = plan_and_list(tracks, found)
    path = os.path.join(DOCS, "WORLD_TOUR.md")
    with open(path) as f:
        text = f.read()
    research = text[text.index("# World Tour: tracks for an arcade racer"):]
    research = research.split("\n# Sector list\n")[0].rstrip() + "\n\n"
    with open(path, "w") as f:
        f.write(head + "\n" + research + tail)
    total = sum(len(found.get(i["key"], [])[:3]) for t in tracks.values() for s in t["sectors"] for i in s["items"])
    print("%d track files, %d reusable assets, %d image links" % (len(tracks), len(assets.KIT), total))


if __name__ == "__main__":
    main()
