# B2. Network core

**Goal:** a headless server and headless clients create, join, race and agree on results. Design: [03](../03-protocol.md), [05](../05-server.md).

## Part A: rooms (needs no simulation)
1. `net/protocol.gd`, `net/codec.gd` (strict decode), `net/enet_transport.gd`, `net/clock_sync.gd`, `net/net_client.gd`.
2. `server/config.gd`, `room_codes.gd`, `room.gd`, `lobby_server.gd` (all decisions, no socket), `server_main.gd`.
3. `tests/netbot.gd`: many clients in one process; creates or joins, reports ping and clock error.
4. `tests/run_tests.gd net`: codec round trips and 100 000 random buffers; rooms: create, join, bad code, full,
   one player, not host, version mismatch, host leaves, rejoin, expiry, rate limits.

## Part B: racing (after B1)
5. Snapshot, input, TRACK, GRID and RESULTS messages; the race states of 05.
6. `START` stops answering "track unavailable" (`ERROR 8`), as part A does.
7. Netbots drive with `RivalBrain` (`ram` steers into the nearest car); snapshots applied directly, no prediction.

## Done when
A: room tests pass and bots form a room of 16 over a real socket. B: two bots finish a race and get
identical results; a minute of junk packets leaves the server running; bytes per snapshot recorded.

## Risks
ENet polled once a frame adds latency; the server polls up to 500 times a second.
