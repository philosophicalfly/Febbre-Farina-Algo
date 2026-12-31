# 03. Protocol

**Goal:** small, fixed binary messages that reject anything malformed. Little-endian throughout.

## Connection

ENet, 2 channels. Channel 0 reliable ordered (lobby, results). Channel 1 `FLAG_UNSEQUENCED` (inputs,
snapshots, ping). `VERSION = 6`. `RULES` is a fingerprint of the files both ends must share, kept as a constant because an
exported game has no source to hash; `tests/net/test_rules.gd` fails and names the new value when they change.
On a public server all of it is DTLS, with the server's own certificate, which is built into the game.

Every message: `u8 type`, then the body. Strings: `u8 length` + UTF-8, names at most 16 characters.

## Lobby (channel 0)

| # | Name | Direction | Body |
|---|---|---|---|
| 1 | HELLO | c→s | u16 protocol, u32 rules, str name |
| 2 | WELCOME | s→c | u32 player_id, u16 tick_rate, u16 snapshot_every |
| 3 | CREATE | c→s | u8 max_players (2..16), u8 car, u8 colour, u8 flags (bot fill; the host picks the track first) |
| 4 | JOIN | c→s | str code, u8 car, u8 colour |
| 5 | REJOIN | c→s | str code, u64 token |
| 6 | ROOM | s→c | str code, u8 max, u8 flags, u8 phase, u32 host_id, u64 your_token, u8 n, n × (u32 id, str name, u8 car, u8 colour, u8 bits, u16 ping_ms, u8 state, u8 loaded %), str track, u8 round, the championship's tracks, its table of (u32 id, u8 bot, str name, u16 points) |
| 7 | SET | c→s | u8 car, u8 colour, u8 max, u8 flags (max and flags: host only), u8 state (choosing, waiting, ready), u8 loaded % |
| 8 | START | c→s | — (host only). Over the results: back to the lobby at once |
| 9 | TRACK | s→c | str id, str url, the SHA-256 of its four files, u32 bytes of all together. Sent in the lobby already, for the next race |
| 10 | TRACK_READY | c→s | u8 ok |
| 11 | GRID | s→c | u32 go_tick, u64 seed, u8 laps, u8 n, n × (u8 slot, u32 player_id or 0 for a bot, u8 car, u8 colour, str name) |
| 12 | RESULTS | s→c | u8 n, n × (u8 slot, u32 time_ms, u32 best_lap_ms, u8 laps, u8 flags) |
| 13 | LEAVE | c→s | — |
| 14 | ERROR | s→c | u8 code |
| 15 | BUILT | c→s | — (my cars and road stand) |
| 16 | GO | s→c | u32 go_tick: all are built, or 20 s are over |
| 17 | MOVE | s→c | u8 shard: create the room on that quieter server process |
| 18 | TRACKS | s→c | str url, u8 n, n × (str id, name, chip, style, u8 laps, u16 metres, SHA-256 of picture and route, u8 offered). On entering, and when the pool changes |
| 19 | PICK | c→s | u8 championship, str track, or "" for a surprise (host only, in the lobby) |

Errors: 1 version mismatch, 2 bad code, 3 room full, 4 not host, 5 not enough players, 6 server full,
7 rate limited, 8 track unavailable, 9 bad message, 10 busy (all races taken), 11 closing (an update), 12 idle, 13 that track has left the pool.

## Race (channel 1)

**INPUT (20), c→s**
`u32 newest_tick, u8 count (1..12), u32 ack_snapshot_tick, count × (i8 steer, u8 throttle<<4|brake, u8 buttons)`
oldest first, ending at `newest_tick`. Size at most 46 bytes.

**SNAPSHOT (21), s→c**
`u32 tick, i8 input_margin, u8 n_cars, n × CAR, u8 n_taken, n × (u8 slot × 2 + bottle, u16 away_ticks), u8 n_down, n × (u16 obstacle, u16 down_ticks), u8 n_events, n × EVENT`

**CAR**, 28 bytes (also: nitro, boost and launch timers, held controls, drift time, slide amount and side, top-speed cap):

| Field | Type | Unit |
|---|---|---|
| s | u24 | cm along the road, plus 1000 m: the grid of an open road stands before its start |
| lat | i16 | cm |
| v | u16 | 0.01 m/s |
| steer | i8 | 1/127 |
| yaw | i16 | 0.01 degree |
| shove | i16 | 0.01 m/s |
| flags | u8 | rolling, crash_side, crashing, drifting, slip_side, held, finished |
| crash_t | u8 | 1/255 |
| drift_t | u8 | ticks, saturating |
| slip | u8 | 1/255 |
| nitro | u8 | charges |
| nitro_left | u16 | ticks |
| safe_left | u8 | ticks of crash immunity, saturating |
| input | 3 bytes | as in INPUT |

**EVENT**, 6 bytes: `u16 tick_offset, u8 kind, u8 slot, u8 other_or_param, u8 strength`
(kinds: crash, spin, roll, bump, pole, pickup, lap, finish). Events repeat in 3 snapshots, so a single
loss does not lose them.

**PING (22)** `u32 client_ms`. **PONG (23)** `u32 client_ms, u32 server_tick, u8 fraction`.

Gear, revs, wheel spin, smoke and skid marks are not sent: each client derives them from speed and state.

## Size estimate (to be measured)

16 cars: header 8 + 16 × 21 = 344, plus a few events: about 370 bytes, plus about 40 of UDP and ENet.
At 30 Hz that is **12 KB/s down** per player; inputs are about 3.5 KB/s up. A full room sends about
200 KB/s, or 0.7 GB an hour.

## Limits
A client may say 5 lobby messages and 120 race messages a second (bursts of 25 and 300); more is not read, and 500 too many end the link.
Reject and count: unknown type, one only the server sends, wrong length, out-of-range value, message for the wrong room phase.
10 bad messages disconnect the peer. No message over 1200 bytes on channel 1.

**Done when:** every message round-trips in `tests/net/test_codec.gd`, quantization error is within one
unit, and random bytes never crash the decoder.
