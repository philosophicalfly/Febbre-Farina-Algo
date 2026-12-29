# 01. Architecture

**Goal:** the fewest moving parts that can grow by adding machines.

## Components

| Component | What it is | Runs where |
|---|---|---|
| Game client | the existing Godot game plus `scripts/net/` | player's machine |
| Game server (shard) | headless Godot running `server/server_main.gd`; holds many rooms | server box, one per CPU core |
| Track generator | `algo_tracks.py` in a loop, keeping a pool | server box (later its own) |
| Web | static files: track files and the join page | Caddy on the box, which also gets the certificate |

There is **no database and no separate matchmaking service**. A room lives in one shard's memory; its code
says which region and shard it is on. This keeps it cheap, and it grows by adding shards and boxes.

```
                         region "br" (one Lightsail box)
 client ──UDP 7400+n──►  shard 0 │ shard 1        (headless Godot)
    │                          ▲ reads the pool
    │                      /srv/tracks  ◄── generator (python)
    └──HTTP(S)──────────►  Caddy: /tracks/<id>.*  and  /j/<code>
```

## Room codes

6 characters. Character 1 = region (`B` Brazil, `N` North America, `E` Europe, `L` local test),
character 2 = shard digit, then 4 random characters from `ABCDEFGHJKMNPQRSTVWXYZ23456789`
(no 0/O, 1/I/L, U). The client maps the region to a hostname from a small table and connects to
port `7400 + shard`.

## Folder layout (inside the worktree)

```
game/scripts/sim/   car_state.gd input_frame.gd car_sim.gd race_sim.gd track_data.gd car_specs.gd
game/scripts/net/   transport.gd enet_transport.gd protocol.gd codec.gd clock_sync.gd
                    prediction.gd net_client.gd track_fetch.gd net_stats.gd
game/scripts/ui/screens/  online_screen.gd lobby_screen.gd
game/server/        server_main.gd lobby_server.gd room.gd room_codes.gd config.gd
game/tests/         run_tests.gd sim/ net/ netbot.gd golden/
net-lab/            setup-vps.sh deploy.sh status.sh build_game.py, prod/ (images), lab/ (tests)
docs/multiplayer/   this plan
```

The server image holds only `sim/`, `net/`, `server/`, `scripts/world/track.gd` and the bot brain, with its
own small `project.godot`: no autoloads, no art, no sound. Nothing under `sim/`, `net/` or `server/` may
`preload` an art or audio file or use the `Game` or `Sound` autoloads. A test enforces this.

## Flows

**Create and join**
```
Host                     Shard                         Guest
 │─HELLO(version)────────►│
 │◄──WELCOME──────────────│
 │─CREATE(max, name, car)►│ makes a code
 │◄──ROOM(code, roster)───│
 │        (host sends the link to a friend)
 │                        │◄──────HELLO, JOIN(code, name, car)────
 │◄──ROOM(roster)─────────│────────ROOM(roster)──────────────────►
```

**Race**
```
Host ─START──► shard: needs at least 2 humans; takes a track from the pool
shard ─TRACK(id, sha256, size)─► all; each client downloads it if not cached ─TRACK_READY─►
shard ─GRID(slots, seed, start_tick)─► all
clients sync clocks and count down;  INPUT ►  ◄ SNAPSHOT at 30 Hz
shard ─RESULTS─► all; the room returns to the lobby with the next track announced
```

**Drop and return**
```
silence 3 s  → slot driven by RivalBrain, token kept 30 s
JOIN(code, token) within 30 s → same car, state from the next snapshot
later → joins as a spectator until the next race
```

## Decisions

| Decision | Why | Cost |
|---|---|---|
| Server simulates everything | one truth for crashes and results; hard to cheat | server CPU |
| Same GDScript sim on both sides | no drift between two implementations | GDScript speed; measured in B1 |
| Many rooms per process | idle rooms cost little; few processes | a crash loses that shard's rooms |
| One process per core, separate ports | no threads, no load balancer | codes carry the shard |
| Lobby and race traffic on one connection | one port, one firewall rule | none |

**Done when:** the B2 bots complete the create, join, race and rejoin flows as drawn.
**Risks:** a shard crash ends its races (accepted for now; the service manager restarts it).
