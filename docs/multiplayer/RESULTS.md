# Measured results

## Online 2, 2027-01-01 (protocol 7)

Every game builds the tracks and drives the bots itself. Measured on a MacBook Pro M4 Pro; the lab runs server and players on it.

| | Before | Now |
|---|---|---|
| New track, each player | 5 to 11 MB | 0 bytes (its picture, for who chooses: 25 KB) |
| Racing, each player, down | about 15 KB/s | 1.8 KB/s with 2 cars, 4 to 7 KB/s with 8 to 16 |
| Full rooms a core (8 players, 8 bots, tick p99 under 8 ms) | 6 | 15 |
| Empty server | two processes, 1.0 % of a core, 102 MB | one process, 0.5 %, 54 MB |

All 27 lab cases pass. Jumps are corrections of the own car over 2 m; a race of one lap lasts some 45 s, so one jump reads as 1.4 a minute.

| Case | Players | RTT ms | own p95 | near p95 | jumps/min | inputs missed | KB/s down |
|---|---|---|---|---|---|---|---|
| clean | 2 | 6 | 0.01 m | 0.07 m | 0 | 0 % | 1.8 |
| lan | 8 | 35 | 0.02 m | 0.08 m | 0 | 0 % | 4.8 |
| typical | 8 | 85 | 0.01 m | 0.08 m | 0 | 0.07 % | 4.6 |
| typical-full | 8 and 8 bots | 85 | 0.04 m | 0.09 m | 0 | 0.03 % | 6.3 |
| two-and-bots | 2 and 14 bots | 87 | 0.02 m | 0.07 m | 1.76 | 0.02 % | 6.0 |
| sixteen-players | 16 | 85 | 0.02 m | 0.10 m | 1.83 | 0.06 % | 7.3 |
| far | 8 | 150 | 0.02 m | 0.09 m | 3.22 | 0.01 % | 5.2 |
| bad | 8 | 250 | 0.02 m | 0.09 m | 5.27 | 0.05 % | 4.3 |
| mixed-world | 16 | 35 to 228 | 0.02 m | 0.10 m | 7.44 | 0.04 % | 7.2 |
| over-limit | 4 | 380 | 0.01 m | 0.09 m | 2.95 | 0.03 % | 2.7 |

A soak of 12 minutes: 35 races, none failed, memory flat, no room left behind.

## The first version, December 2026

Filled in while building. Empty cells are not yet measured.

Measured after porting onto main 94c21cbc (its handling, rivals and tracks) unless marked "before".

| Measure | Value | Date | How |
|---|---|---|---|
| game driver against main's own driver, 6 tracks, 15 s | identical (0.0000) | 2026-12-24 | tests/golden/record.gd -- --check |
| server simulation against the same runs, worst gap | under 2.1 cm on 4 tracks; 49 cm on 2 (two cars grazing at exactly one car width count as a touch in one and not the other) | 2026-12-24 | tests/sim/test_parity.gd |
| rooms per core (16 cars, 8 of them bots) | 6 at tick p99 5.9 ms; a 7th gives 8.5 ms. The server stays capped at 5 | 2026-12-24 | tests/capacity.gd |
| server tick p99, 16 cars (8 humans, 8 bots) | 1.6 to 2.0 ms | 2026-12-24 | lab |
| bytes per snapshot, 16 cars | about 510 (15 KB/s down, at the 15 KB/s limit) | 2026-12-24 | netbot |
| deploy dry run | deploys and passes the health check | 2026-12-24 | net-lab/deploy.sh local |
| rollback (before) | automatic on a broken build, and by hand | 2026-12-24 | net-lab/deploy.sh local |
| DTLS (before) | a race runs over it; a plain client gets no answer | 2026-12-24 | netbot, healthcheck |
| track size, generation time | 11 to 12 MB, about 25 to 60 s | 2026-12-24 | trackpool.py |

## Lab matrix, 2026-12-24 (one 4-core box runs server and all bots)

| case | cars | rtt / jitter / loss | own p95 | others p95 | own jumps over 2 m a minute (target) | inputs missed | verdict |
|---|---|---|---|---|---|---|---|
| clean | 2 | 0 | 0.012 m | 0.064 m | 0 (0) | 0 % | pass |
| lan | 8 | 30 / 2 / 0 | 0.015 m | 0.080 m | 0 (1) | 0 % | pass |
| typical | 8 | 80 / 10 / 1 | 0.027 m | 0.080 m | 0 (1) | 0 % | pass |
| typical-full | 16 (8 bots) | 80 / 10 / 1 | 0.04 to 0.08 m | 0.13 m | **1.4, 3.4, 3.9 in three runs (1)** | 0 % | **miss** |
| far | 8 | 150 / 30 / 3 | 0.009 m | 0.090 m | 0.75 (4) | 0 % | pass |
| bad | 8 | 250 / 30 / 5 | 0.034 m | 0.106 m | 3.7 (4) | 0.01 % | pass |

**Open miss, typical-full.** Traced in the containers: at the compared tick client and server usually agree,
and the jump comes from what the client cannot know yet (another car's new boost or a touch at top
speed; sometimes a roadside crash decided by under half a metre). Main's rivals boost far more and run
bunched, and the old handling passed this case. Not yet tried: running the bots' brains on the client
so their boosts are foreseen. How it feels needs a person playing it.

## Changes of plan
(what the build proved wrong, and what replaced it)

- Client replay of all 16 cars is too slow (12 ms). A full replay now happens only when the own car was wrong or a car near enough to touch it was, and covers cars within 15 m; other wrong cars are driven again alone.
- A fixed 3-tick input margin missed 5 % of inputs at 150 ms with jitter; the margin now follows the jitter.
- A lone generated track was always the same kind: `--kind` throws dice. Online uses the loop kinds; the long open road takes minutes to build.
- Server events are not sent in snapshots: each client makes its own effects from its prediction.
- One online screen holds the menu, lobby, results and leave prompt (the plan had two files); it reuses the name-entry keypad for the room code.
- Online races use the offline HUD and `RaceField` for places and gaps; the results come from the server.
- `RaceField` stays as it is: offline uses it, and the online client can use it for the HUD. The server judges with the node-free `sim/race_rules.gd`.
- The offline game keeps one `ArcadeDriver` per car calling `CarSim` (not one `RaceSim` per scene).
- The fast rivals' launch boost is state (`launch_left`), or a client could not replay it.
- The private Docker needs cgroup v1 here (the kernel lacks the BPF cgroup hooks).
- Loading waits 180 s, not 60: an 11 MB track did not arrive in time at 250 ms and 5 % loss.
