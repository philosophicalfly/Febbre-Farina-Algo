"""The words the track recipes are written in. A recipe says how a track drives and, for each of its
three sectors, the road surface, the land and the sector's three own items: (name, model, place). The
name is the one in docs/world_tour/dataset/tracks.json, which holds the descriptions. A model is one or more
makers with their numbers, or the name of a reusable asset (assets.py)."""
import scenery

TRACKS = {}


def x(builder, **params):
    """A model made by one of the makers (kit.py and its families)."""
    return (builder, params)


def _place(mode, own, kw):
    return dict(mode=mode, own=own, **kw)


def R(every, off=11.0, side="R", own=False, **kw):
    """In a row beside the road."""
    return _place("row", own, dict(every=every, off=off, side=side, **kw))


def S(n, near=11.0, far=45.0, side="B", own=False, **kw):
    """Scattered."""
    return _place("scatter", own, dict(n=n, near=near, far=far, side=side, **kw))


def M(at=0.5, off=14.0, side="R", own=True, **kw):
    """One landmark at a share of the sector, facing the road."""
    return _place("mark", own, dict(at=at, off=off, side=side, **kw))


def F(dist=260.0, side="R", at=0.5, own=True, **kw):
    """A backdrop far off."""
    return _place("far", own, dict(dist=dist, side=side, at=at, **kw))


def A(at=0.5, own=True, **kw):
    """Spanning the road."""
    return _place("arch", own, dict(at=at, **kw))


def P(side="R", off=9.0, own=False, **kw):
    """A flat strip on the ground beside the road, for the whole sector."""
    return _place("strip", own, dict(side=side, off=off, **kw))


def sector(surface, ground, items, t="|", hills=8.0, scene="", strata=None, water=None, cliff=(8.0, 26.0),
           high="6f6a62", snow=None):
    """t: what the land does left and right of the road, "left|right": sea, lake, drop, cliff, hill or nothing.
    scene: the country's own dressing, as placer.py reads it."""
    return dict(surface=surface, items=items, scene=scene,
                look=scenery.look(ground, t, hills, strata=strata, water=water, cliff=cliff, high=high, snow=snow))


def track(tid, sectors, kind, road, sky, clouds, horizon, lanes=(3, 4, 3), hills=5.0, heights=(0.0,) * 4,
          tunnels=(0, 0, 0), gorges=((), (), ()), marks="racing", season="summer", effect=None):
    """kind: long, regular, short, eight or sprint (algo_tracks.TYPES). road: a sentence for each sector, in the words
    of circuit.spell. sky, clouds, horizon: skies.py. The road's shape (algo_tracks.shape): lanes, tunnels and bridges sector by sector, heights at the lines. effect: what
    drifts through the air (weather_fx.gd)."""
    assert tid not in TRACKS and len(sectors) == 3, tid
    assert all(len(s["items"]) == 3 for s in sectors), tid
    TRACKS[tid] = dict(id=tid, sectors=sectors, kind=kind, road=road, sky=sky, clouds=clouds, horizon=horizon,
                       lanes=lanes, hills=hills, heights=heights, tunnels=tunnels, gorges=gorges, marks=marks,
                       season=season, effect=effect)
