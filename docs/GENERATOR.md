# How the game invents a race track

The random tracks of Quick Play, Championship and Online are made by one program,
`game/tools/febbre/algo_tracks.py`. It uses rules and dice. There is no internet and no AI in it.
Each step below has a simple story first and the exact version after it.

## The story, for a five-year-old

Imagine you are building a toy race track on the floor.

1. **You pick a place.** Today: a snowy village! Or a beach! Or a spooky forest!
2. **You draw a loop with a crayon.** You use curves you know: a tight one, a wiggly one, a long round
   one. The end must meet the beginning, or the cars fall off.
3. **You draw a lot of loops, and keep the most fun one.** Boring circles go in the bin.
4. **You make hills.** Up, up, up... and down.
5. **Where there is a river, you build a bridge. Where there is a mountain, you dig a tunnel.**
6. **You put down the road.** Stones in the old town, snow on the mountain, sand on the beach.
7. **You put toys beside the road.** Trees, houses, cows. Only toys that belong: no penguins in the desert.
8. **You put up signs** before the scary corners.
9. **You check everything with your finger.** Is a tree on the road? Is there a hole? Then you throw it
   away and start again.
10. **You take a photo** for the menu. Done. Let's race!

## The steps, exactly

### 1. The plan (`plans`)
A set of ten is planned together, so its tracks differ from each other. Every kind (two long laps, three
laps, four short laps, a figure eight) and every style (power, flowing, technical, speedway, grand prix) is
dealt like cards from a pack. Each track gets a different **vibe**, first those that the player has not
seen lately. At most a third are at night. Every race is about 8.1 km.

### 2. The vibe (`vibes.py`, `assets.py`, `skies.py`)
There are 48 vibes with 240 scenes between them, 17 skies and 349 reusable things to place. A track takes
one vibe, one sky that suits it and three scenes, one for each sector. A thing has tags such as `snow`, `japan`
or `cosy`, and a vibe has a list of what may stand in it. Real landmarks are not in that catalogue: they
belong to the World Tour alone, and a test fails if one gets in.

### 3. The circuit (`circuit.py`)
- A road is a sentence of **corner words** from real circuits (`circuit.py`): hairpin, square, medium, sweeper, kink,
  carousel, chicane, esses, double apex, omega, a stack of hairpins, and big curves that close into a small one or open
  out of it. Straights join them, and the lengths and radii are solved so that the loop closes.
- Each track first draws one of 14 **characters**, each with targets of its own: how much of it is straight (17 to 65 %),
  how long its longest straight is (up to over 1 km), how many hard corners it has (1 to 12 a lap), how steep it is, which
  words it must have and which it may. So tracks are not pulled to the same average.
- The same word never comes twice in a row, except in a stack that is meant, and long runs of left, right, left are not
  allowed.
- A lap that crosses itself, comes too close to itself or bends too tightly is thrown away. The first laps that are sound
  are held against their character's targets, and the closest is built.
- The time for the medals comes from the speeds that the road's corners allow, not from its length.

This follows two articles. Luke McMillan's
[A rational approach to racing game track design](https://www.gamedeveloper.com/design/a-rational-approach-to-racing-game-track-design)
gives the corner variety and straights with a purpose. Loiacono, Cardamone and Lanzi's work on automatic
track generation measures variety on the curvature and on the speed along the lap. We draw laps from a character and keep
the one that fits it; they evolve them. More in [the site's post on it](../site/content/blog/what-we-read-about-tracks.md).

### 4. Hills, width, bridges and tunnels (`road`, `structures`, `bridges.py`)
Each sector line has a height, and the road climbs smoothly between them (at most 12 % on a mountain, much less elsewhere). Each sector is as wide as
two to five lanes. A bridge is built only where the land falls away under the road, over water or over another road. A
tunnel always has a mountain on top.

### 5. Road and land (`build_tracks.py`, `roads.py`, `surfaces.py`, `scenery.py`)
The road is a ribbon with the cross-section, edges and markings of its surface. The land is a grid that
meets the road's edge, with cliffs, lakes, sea or valleys. Between two sectors the grounds wear into each
other over a long, uneven stretch.

### 6. Dressing (`placer.py`)
Things are placed by their job: trees in groves, houses in streets, one showpiece per sector, small things at the edge
and big ones far away. Each claims its own ground, so nothing overlaps. A 100 m stretch with fewer than
three things fails the track.

### 7. Signs (`turn_signs` in `build_tracks.py`)
Easy curves get white boards with black arrows. Hard ones get yellow boards, and a big yellow diamond ahead of them.

### 8. The test (`check`)
Every metre is measured: lap length, tightest bend, slope, headroom under bridges, nothing in the drivable space,
and land just under the road. One fault, and the whole track is drawn again with new dice.

### 9. Saving (`card`, `preview.py`)
The geometry, the map picture for the card and a light copy of the first 800 m for the menu are written.

## What takes the time

Measured on a MacBook Pro M4 Pro, one core, ten tracks (seed 500): 0.75 s a track. The slowest took 1.1 s. In the game the
program gives way to the race, so it takes longer there.

| Step | Average | Share |
|---|---|---|
| Saving, with the card and preview | 0.28 s | 37 % |
| Shaping the land, and the rest | 0.24 s | 31 % |
| Dressing | 0.10 s | 13 % |
| Drawing the circuit | 0.08 s | 10 % |
| Bridges and tunnels | 0.04 s | 5 % |
| Testing every metre | 0.01 s | 2 % |
| Laying the road | 0.01 s | 1 % |

The crayon needs thousands of tries to find 30 good laps, so that part and the other heavy loops are written in C
(`game/tools/febbre/native`). Without the library for a machine, Python does the same work and gives the same track, in
1.9 s. How it all became ten times faster: [GENERATOR_SPEED.md](GENERATOR_SPEED.md).

`--jobs N` builds N tracks at once, each in its own process. The files are the same for any N.

## Try it

```
python3 game/tools/febbre/algo_tracks.py --out /tmp/tracks --seed 7 --count 10 --jobs 4
python3 game/tests/tools/test_vibes.py     # the plans: variety, nothing out of place
python3 game/tests/tools/test_scenery.py   # built tracks: nothing floating, crossing or bare
python3 game/tests/tools/test_signs.py     # the signs
python3 game/tests/tools/test_generator.py # the fast parts give what the plain ones would
```
The same seed always gives the same tracks, bit for bit, on every system: online races count on it
([multiplayer/06-tracks.md](multiplayer/06-tracks.md)).
