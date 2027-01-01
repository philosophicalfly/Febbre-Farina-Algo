# 05. Server

**Goal:** many rooms per cheap CPU core, safe against junk input, observable.

## Process

`godot --headless --path server_project -s res://server/server_main.gd -- --port 7400 --shard 0 --pool /srv/tracks`

`server_main.gd` (a `SceneTree` script) takes its tick from the clock: service ENet until empty, step every
racing room, send due snapshots, flush. It loops 500 times a second with a race on, 120 with players about, 10 alone. Lobbies do work only on messages. Configuration comes from
command-line flags or environment variables (`config.gd`).

## Room states

```
LOBBY ──START (host, ≥2 humans)──► LOADING ──all built or 120 s──► COUNTDOWN ──go_tick──► RACING
  ▲                                   │ (players not ready become spectators)              │
  └── RESULTS (until the host goes on, 2 minutes at most) ◄────────────────────────────────────────────────────────┘
```

| Rule | Value |
|---|---|
| players | whoever comes, up to 16 |
| minimum to start | 2 connected humans |
| bots | off, easy, normal or hard: the game's own rivals, names and speeds (`sim/bots.gd`); they fill the grid to 16, the slowest on pole, the strongest behind them in the fastest cars, the players last. Their pace follows the fastest car among the players (`CarSpecs.rival_pace`) |
| race end | all players home, or the host, once home, ends it; the rest are ranked by projected time. 15 minutes at most |
| idle | a player whose car has not gone 5 m in 10 s is named to the others. If that is the host, the longest-present player who is home becomes host |
| next race | the host picks a track, takes the one drawn (one the room has not raced), or starts a championship |
| championship | `cup.gd`: five tracks, the same bots in all, points 25, 18, 15, 12, 9, 7, 5, 2. Who joins late starts from 0, who comes back keeps the points, a new host carries on |
| host leaves | the longest-present player becomes host |
| fewer than 2 humans mid-race | race continues; the next START again needs 2 |
| empty room | closed after 60 s |
| idle lobby | closed after 30 minutes |
| start | when all have built the scene, 20 s at most |
| a silent driver | after 2 s the AI drives; after 10 s the seat is away and held 30 s |
| coming back | the token takes the seat, also from a link the server still believes in |

## Limits (configurable)

| Limit | Default |
|---|---|
| peers per shard | 256 |
| racing rooms per shard | `MAX_RACING`; from the capacity test |
| races at once per address | 2 |
| time to say HELLO; to sit without a room | 5 s; 60 s |
| connections per address | 20 (a household or a shared carrier address) |
| new rooms per address | 5 per minute |
| failed joins per address | 10 per minute |

A few places beyond the limit exist only to say so. An IPv6 address counts by its first 64 bits.

## Only the newest version

`HELLO` carries the number in `game/version.txt`, and the server accepts only its own. A refused game offers **Update**
(`net/updater.gd`): it reads `update.json` from the GitHub release page, checks our signature on it, fetches the one file of
game data (about 138 MB, the same for every system), checks its SHA-256, and restarts. `autoload/update.gd` then loads that file
over the built-in one; after three starts that never reached the menu, the built-in one plays again. A copy from git
pulls instead. `net-lab/release.sh` gives out a version in the right order: first the files, then the server.

## Logs and numbers

One JSON line per event (room created, race start and end, disconnect with reason, rejected message) and
one `stats` line every 10 s: rooms, players, tick time mean and 99th percentile, missed inputs, bytes in
and out. No names or addresses in logs. The sign of life is a file each process writes every second (`server/shards.gd`);
`net-lab/prod/run-server.sh` starts a process again whose file is 20 s old.

## Growing

1. More processes: `SHARDS` starts that many, one for each core, and `CREATE` is sent to the quietest with `MOVE`. 2. A bigger box. 3. More boxes, each with a range of
shards in a table on the client (a small JSON file fetched over HTTPS, so boxes can be added without a game update). A matchmaking service is added only when public matchmaking is wanted.

## Failure
A shard crash ends its races; the service restarts it. Clients show "server lost" and return to the menu.
A deploy drains: no new races, players are told, and the server stops when the races are over, 10 minutes at most.

**Done when:** the B2 room tests pass and the capacity test has a number. **Risk:** one slow room delays
its neighbours in the same process; the tick-time percentile shows it.
