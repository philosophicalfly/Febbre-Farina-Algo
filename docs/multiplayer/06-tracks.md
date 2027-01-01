# 06. Tracks

**Goal:** every race gets a new Algo Track with no waiting, and the server sends next to nothing for it.

## The seed is the track

The id of a track holds its seed: `algo_61230` is seed 6123. `tools/febbre/algo_tracks.py --seed 6123 --count 1 --kind any`
writes the same files, byte for byte, on Windows, macOS and Linux, on Intel and ARM. So each game builds the track itself,
in about two seconds, while its player is in the waiting room.

What makes that hold:

- Every sine, arctangent, logarithm and power comes from `exact.py` and `native/exact.h`, which use only `+ - * /` and square
  root. These are the operations that IEEE 754 fixes to the last bit; the system's own maths library differs between machines.
- No sum depends on how NumPy happens to split it, and no compiler may fuse two operations (`-ffp-contract=off`).
- `tests/tools/test_exact.py` checks the maths. `.github/workflows/tracks.yml` builds 300 tracks on Windows, Linux and macOS
  and compares them whole.

## Nobody has to trust that

`TRACK` names the id, the address of the files and the SHA-256 of each. `track_fetch.gd` asks `track_twin.gd` to build the
track, and compares the road, the scenery and the route with the server's. What differs, or cannot be built because Python is
missing, is downloaded instead (5 to 11 MB) and checked again. The picture is only looked at, so it is not compared: its
pixels are equal, but PNG compression varies.

The remaining tracks of a championship are built one race ahead. The id is checked against `^algo_[0-9]+$` before it is used
in any path. Files are kept in `user://net_tracks/`, 300 MB at most, oldest removed.

## The server's stock

`server/trackpool.py` keeps `POOL` tracks (12) ready, so that the host has something to choose from.

- A new track is made only when one has been raced: the server leaves a file with its id in `/srv/raced`. While nobody plays,
  nothing is built and nothing is sent.
- A track that has left the list keeps its files for two hours, for the rooms that still race on it.
- A release that changes the generator also replaces the stock, because the games could no longer build the old tracks.

## What the host sees

On entering a room each player gets the list (`TRACKS`): name, setting, style, laps, length. A host who is choosing downloads
the pictures, about 25 KB each, one at a time.

## Fallbacks

The download fails twice: that player watches this race. The stock is empty: five World Tour tracks are raced, which every
game has.
