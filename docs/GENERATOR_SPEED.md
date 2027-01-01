# How the generator became faster

> Since version 12 the circuit is drawn in another way (`circuit.py`, see [GENERATOR.md](GENERATOR.md)): a few laps with a
> character instead of thousands of tries. That takes about 0.1 s in Python, so the C search described below is gone. The
> rest of this report still holds.

The same seed gives the same track as before, many times faster. No rule, score or die changed: only the way each step
is computed. So variety and quality stay as they were, and the 63 World Tour tracks can still be rebuilt from their recipes.

## Result

MacBook Pro M4 Pro, the ten tracks of seed 500.

| | Before | Better Python | With C | |
|---|---|---|---|---|
| Ten tracks, one at a time | 79.8 s | 19.2 s | 8.0 s | 10 times faster |
| Ten tracks, `--jobs 6` | not possible | 6.8 s | 2.1 s | 38 times faster |
| Ten tracks, `--jobs 10` | not possible | | 1.7 s | 48 times faster |
| Slowest of the ten | about 31 s | 5.0 s | 1.1 s | 28 times faster |
| Slowest of 40 tracks | 57 s | 8.2 s | 1.4 s | 41 times faster |
| Memory, the heaviest track measured | 1375 MB | 822 MB | 626 MB | |

In a race the generator still gets no more than 0.8 of a core, so there the gain is the 10 times of a single track.
The Batocera PC was **not measured**. Expect a similar factor for each track, and less from `--jobs`: it has four threads.

## What took the time, and what changed

Seconds a track.

| Step | Before | After | What changed |
|---|---|---|---|
| Drawing the circuit | 4.95 | 0.08 | thousands of tries in C; see below |
| Shaping the land | about 1.1 | about 0.24 | rules only for the land they can reach; the distances to the road in C |
| Testing | 0.47 | 0.01 | only scenery near the road is held against the road, in C |
| Laying the road | 0.40 | 0.01 | whole rows of points at once, not one call for each |
| Dressing | 0.21 | 0.10 | triangles are collected, then turned, lit and filed all together, in C |
| Bridges and tunnels | 0.15 | 0.04 | the same |
| Saving, card and preview | 0.7 | 0.28 | `libdeflate` packs faster and smaller; the preview uses what is in memory |

**The circuit.** `search.c` throws the same dice as Python (numpy's PCG64) and takes the same decisions. It hands back no
number of the lap, only which try won. Python then repeats that one try, so every number is still numpy's. Where a decision is
too close to call for two kinds of arithmetic (about 1 search in 200), the C says so and Python searches alone.

**Several at once** (`--jobs`): one process a track. Only the parent writes the progress file. The game's budget counts in
cores, and the first unfinished track takes its core first. The workers end when the parent does.

The first pictures of tracks not yet built (`draft`) are gone: no screen showed them.

## Other platforms

The C is plain C11 with only the maths library: no threads, no globals, no memory of its own.

| Platform | State |
|---|---|
| macOS, ARM | used and tested |
| Linux, x86-64 and ARM | tested in Docker (Debian 13): the same tracks as on the Mac |
| macOS on Intel; Windows, x86-64 and ARM | the library builds; not run. The game on Windows needs a test of its own |
| Browser | builds to WebAssembly; 150 searches run in Node gave the same answers |
| Switch | not tried: it needs Nintendo's own tools, which take plain C |

A browser and a console have no Python, and the rest of the generator (the plans, dressing, land colours, card) is Python. To
make tracks there, that part has to move to C as well, and the game has to call it as a Godot extension. Until then such a
version can ship tracks made beforehand or fetch them from the server.

## How sameness was tested

- 40 generated tracks (seeds 500 to 503) against the first version, without tolerance: of 349 million numbers 13 differ,
  by 0.000000000002. In the text beside them, lengths differ by up to 0.00000000001 m.
- 12 World Tour tracks: all 49 million numbers equal, with the same tiny differences in the text.
- More than 1500 searches, C against Python: the same try won every time, and the dice were left in the same state.
- `game/tests/tools/test_generator.py` keeps watch: the C against Python, the fast Python against plain, one job against several.
