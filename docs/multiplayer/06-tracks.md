# 06. Tracks

**Goal:** every race gets a new Algo Track with no waiting and little bandwidth.

## What a track is

`tools/febbre/algo_tracks.py` writes `<id>.json`, `<id>.bin.gz`, `<id>_top.png`, `<id>_route.json`.
Measured on this machine: 7 to 14 MB and about 1 to 2 minutes each. The server needs from them: road
samples (`meta["track"]`, floats in the blob), `road`, `closed`, `obstacles`, `checkpoints`, laps.

## Generation

Players' machines cannot be expected to run Python and numpy, so the server side generates.
`server/trackpool.py` keeps `POOL` tracks (default 12) ready: it runs the generator with `--count 1`
and a new seed, checks the four files, writes `<id>.sha256`, and adds the id to `pool.json` by atomic
rename. Niced, one at a time.

`algo_tracks.py` needs `--kind {p2p,long2,three,four,eight,any}` (today a set of five is one of each);
with `--count 1` the kind, theme and character are drawn from the seed.

## Bandwidth is the real cost

A full room downloading 12 MB each is about 200 MB per race, far more than the race itself. So:

1. **The pool is shared and rotates**, instead of one track per room. A room gets a track its players have
   not raced; a player downloads each track once.
2. Replace the oldest 2 tracks every hour (configurable): at most about 600 MB a day per active player in
   the worst case, typically far less.
3. **Serve from CloudFront** once public: 1 TB a month free.
4. Later, measure a stronger compression (the blob is raw float vertex data) and quantized vertices; a
   2 to 3 times reduction is likely but unmeasured.

## What the host sees

On entering a room each player gets the list of what is on offer (`TRACKS`): name, setting, style, laps, length. The
server reads these from each track's own `.json`. A host who is choosing downloads the pictures (about 0.5 MB each), one
at a time; the full track comes only when it is picked. A track that a room has picked, and all five of a running
championship, stay in the server's memory after they leave the pool; their files stay for two hours.

## Delivery

`TRACK` carries id, sizes, SHA-256 of both files and the base URL. The client (`track_fetch.gd`, Godot
`HTTPRequest`) downloads to `user://net_tracks/`, verifies both hashes, then loads. The minimap files
(`_top.png`, `_route.json`) come with it. Cache cap 300 MB, oldest removed. The id is checked against
`^algo_[0-9]+$` before it is used in any path.

`AlgoLib` learns a second directory: ids found in `user://net_tracks` load through the same
`card()` and `ThemeWorld._load`. Online tracks never appear in the saved-track list; `AlgoLib.prune`
must not touch them.

## Fallbacks
Download fails twice → that player spectates this race. Pool empty (generator broken) → use a designed
track (`thunder`, `ember`, ...) and log an alarm.

**Done when:** three races run back to back on three different tracks with no wait at the results screen
beyond the download. **Risks:** generation steals CPU from races on a small box (run it off the race
cores, or on a second machine); generated files come from our own server but are still parsed data, so
sizes are capped before decompression.
