# B6. Tracks

**Goal:** each race on a new generated track with no waiting. Design: [06](../06-tracks.md).

## Steps
1. `--kind` for `algo_tracks.py` (each kind builds; same seed gives the same bytes; the set of five is unchanged without it).
2. `server/trackpool.py`: fill, hash, rotate, atomic `pool.json`.
3. A room picks a track its players have not raced.
4. nginx serves `/tracks/`.
5. `net/track_fetch.gd`; second directory in `AlgoLib`.
6. `ThemeWorld` (client) and `TrackData` (server) load a fetched track and give the same road samples.

## Done when
Three races in a row on three tracks in the lab; a corrupted file is rejected and fetched again; sizes and
generation times recorded.

## Risks
The other session changed `algo_tracks.py`: start from its published version. Generation is heavy here.
