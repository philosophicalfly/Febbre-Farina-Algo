# 03. Protocol

**Goal:** small, fixed binary messages that reject anything malformed. Little-endian throughout.

## Connection

ENet, 2 channels. Channel 0 reliable ordered (lobby, results). Channel 1 `FLAG_UNSEQUENCED` (inputs,
snapshots, ping). `VERSION = 9`. `RULES` is a fingerprint of the files both ends must share, kept as a constant because an
exported game has no source to hash; `tests/net/test_rules.gd` fails and names the new value when they change.
On a public server all of it is DTLS, with the server's own certificate, which is built into the game.

Every message: `u8 type`, then the body. Strings: `u8 length` + UTF-8, names at most 16 characters.

## Lobby (channel 0)

| # | Name | Direction | Body |
|---|---|---|---|
| 1 | HELLO | c→s | u16 protocol, u32 version of the game (`version.txt`), u32 rules, str name. All three must be the server's own |
| 2 | WELCOME | s→c | u32 player_id, u16 tick_rate, u16 snapshot_every |
| 3 | CREATE | c→s | u8 bots (off, easy, normal, hard), u8 car, u8 colour, u8 flags (sent on by another shard; the host picks the track first), u8 gems (amethysts, 255 when all cars are open: the owner's decide which cars the bots may drive) |
| 4 | JOIN | c→s | str code, u8 car, u8 colour, u8 gems (for when this player becomes the owner) |
| 5 | REJOIN | c→s | str code, u64 token |
| 6 | ROOM | s→c | str code, u8 bots, u8 phase, u32 host_id, u64 your_token, u8 n, n × (u32 id, str name, u8 car, u8 colour, u8 bits (away, idle), u16 ping_ms, u8 state, u8 loaded %), str track, u8 round, the championship's tracks, its table of (u32 id, u8 bot, str name, u16 points) |
| 7 | SET | c→s | u8 car, u8 colour, u8 bots (host only), u8 state (choosing, waiting, ready), u8 loaded % |
| 8 | START | c→s | — (host only). Over the results: back to the lobby at once |
| 9 | TRACK | s→c | str id, str url, the SHA-256 of its four files, u32 bytes of all together: what the game builds itself is checked against them. Sent in the lobby already, for the next race |
| 10 | TRACK_READY | c→s | str id, u8 ok |
| 11 | GRID | s→c | u32 first tick, u32 go_tick, u64 seed, u8 laps, u8 bots, u8 n, n × (u32 player_id or 0 for a bot, u8 car, u8 colour, u8 bot rank, str name). Seed and ranks give every game the same bots |
| 12 | RESULTS | s→c | u8 n, n × (u8 slot, u32 time_ms, u32 best_lap_ms, u8 laps, u8 flags: home, and the three sectors in which the car holds the best time) |
| 13 | LEAVE | c→s | — |
| 14 | ERROR | s→c | u8 code, u8 final (the link ends) |
| 15 | BUILT | c→s | — (my cars and road stand) |
| 16 | GO | s→c | u32 go_tick: all are built, or 20 s are over |
| 17 | MOVE | s→c | u8 shard: create the room on that quieter server process |
| 18 | TRACKS | s→c | str url, u8 n, n × (str id, name, chip, style, u8 laps, u16 metres, SHA-256 of picture and route, u8 offered). On entering, and when the pool changes |
| 19 | PICK | c→s | u8 championship, str track, or "" for a surprise (host only, in the lobby) |
| 20 | END | c→s | — (host only, when home): end the race for those still out |

Errors: 1 version mismatch, 2 bad code, 3 room full, 4 not host, 5 not enough players, 6 server full,
7 rate limited, 8 track unavailable, 9 bad message, 10 busy (all races taken), 11 closing (an update), 12 idle, 13 that track has left the pool.

## Race (channel 1)

**INPUT (30), c→s**
`u32 newest_tick, u8 runs (1..12), runs × (u8 ticks, i8 steer, u8 throttle<<4|brake, u8 buttons)`
oldest first, ending at `newest_tick`, 12 ticks at most. Size at most 54 bytes; with the controls held still, 10.

**SNAPSHOT (31), s→c**
`u32 tick, i8 input_margin, u16 finished, u8 n_cars, u16 told, CAR for each bit of told, 2 × u16 ticks until each nitro bottle is back, u8 n_down, n × (u16 obstacle, u16 ticks left)`

`told` says which cars are in it; the rest are driven on by the game ([02](02-netcode.md)).

**CAR**, 17 bytes, and 13 more while it is doing something special:

| Field | Type | Unit |
|---|---|---|
| s | u24 | cm along the road, plus 1000 m: the grid of an open road stands before its start |
| lat | i16 | cm |
| v | u16 | 0.01 m/s |
| steer | i8 | 1/127 |
| yaw | i16 | 0.01 degree |
| flags | u8 | rolling, crash side, crashing, drifting, held, busy (the second part follows), sliding left, right |
| nitro | u8 | charges |
| top_mult | u16 | 1/10000 of the top speed: a bot's cap moves |
| input | 3 bytes | as in INPUT |
| *busy:* shove, crash_t, nitro_left, safe_left, launch_left, drift_t, slip, drift_from, rev, spin_left | 13 bytes | see `race_wire.gd` |

**PING (32)** `u32 client_ms`. **PONG (33)** `u32 client_ms, u32 server_tick, u8 fraction`.

Gear, revs, wheel spin, smoke and skid marks are not sent: each client derives them from speed and state.

## Size

Measured in the lab ([RESULTS](RESULTS.md)). A bot far away costs 17 bytes a second.

## Limits
A client may say 5 lobby messages and 120 race messages a second (bursts of 25 and 300); more is not read, and 500 too many end the link.
Reject and count: unknown type, one only the server sends, wrong length, out-of-range value, message for the wrong room phase.
10 bad messages disconnect the peer. No message over 1200 bytes on channel 1.

**Done when:** every message round-trips in `tests/net/test_codec.gd`, quantization error is within one
unit, and random bytes never crash the decoder.
