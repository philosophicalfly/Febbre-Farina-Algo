# 05. Server

**Goal:** many rooms per cheap CPU core, safe against junk input, observable.

## Process

`godot --headless --path server_project -s res://server/server_main.gd -- --port 7400 --shard 0 --pool /srv/tracks`

`server_main.gd` (a `SceneTree` script) takes its tick from the clock: service ENet until empty, step every
racing room, send due snapshots, flush. It loops 500 times a second with a race on, 120 with players about, 20 alone. Lobbies do work only on messages. Configuration comes from
command-line flags or environment variables (`config.gd`).

## Room states

```
LOBBY ──START (host, ≥2 humans)──► LOADING ──all ready or 120 s──► COUNTDOWN ──go_tick──► RACING
  ▲                                   │ (players not ready become spectators)              │
  └── RESULTS (15 s, or until the host goes on) ◄────────────────────────────────────────────────────────┘
```

| Rule | Value |
|---|---|
| max players | chosen by the host, 2 to 16; can be changed in the lobby, not below the current count |
| minimum to start | 2 connected humans |
| bot fill | off by default; fills to the maximum |
| race end | all humans finished, or 30 s after the first finisher; rest ranked by projected time (today's `_close`) |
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
| racing rooms per shard | 5 (`MAX_RACING`; from the capacity test) |
| races at once per address | 2 |
| time to say HELLO; to sit without a room | 5 s; 60 s |
| connections per address | 20 (a household or a shared carrier address) |
| new rooms per address | 5 per minute |
| failed joins per address | 10 per minute |

A few places beyond the limit exist only to say so. An IPv6 address counts by its first 64 bits.

## Logs and numbers

One JSON line per event (room created, race start and end, disconnect with reason, rejected message) and
one `stats` line every 10 s: rooms, players, tick time mean and 99th percentile, missed inputs, bytes in
and out. No names or addresses in logs. The sign of life is a file each process writes every second (`server/shards.gd`);
`net-lab/prod/run-server.sh` starts a process again whose file is 20 s old.

## Growing

1. More cores: there is one shard for each, and `CREATE` is sent to the quietest with `MOVE`. 2. A bigger box. 3. More boxes, each with a range of
shards in a table on the client (a small JSON file fetched over HTTPS, so boxes can be added without a game update). A matchmaking service is added only when public matchmaking is wanted.

## Failure
A shard crash ends its races; the service restarts it. Clients show "server lost" and return to the menu.
A deploy drains: no new races, players are told, and the server stops when the races are over, 10 minutes at most.

**Done when:** the B2 room tests pass and the capacity test has a number. **Risk:** one slow room delays
its neighbours in the same process; the tick-time percentile shows it.
