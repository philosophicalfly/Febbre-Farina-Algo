# Febbre Farina online multiplayer

Online races for Febbre Farina: a host creates a room, shares a code, 2 to 16 players race on a
newly generated Algo Track, and the next race follows. Server-authoritative over UDP, with client
prediction so it feels immediate at real ping.

## Owner's requirements

| # | Requirement | Designed in | Built in | Tested in |
|---|---|---|---|---|
| R1 | Built for a public Steam release, not a few friends | 01, 05, 08 | all | testing/04 (capacity) |
| R2 | Fast over reliable: UDP | 03 | B2 | testing/03 |
| R3 | As cheap as possible | 08 | B8 | RESULTS (bytes, rooms per core) |
| R4 | A server that can grow later | 05, 08 | B2, B8 | testing/04 (capacity) |
| R5 | Ping compensation: join, play and crash into each other | 02 | B1, B4 | testing/03, 04, 05 |
| R6 | Room with a host-chosen maximum, joined by a shared link | 05, 07 | B2, B7 | B2 room tests, testing/05 |
| R7 | At least 2 players to race | 05 | B2 | B2 room tests |
| R8 | Single races, each on a new generated track | 06 | B6 | B6 three-race run |
| R9 | Brazil first, then US and Europe | 08 | B8 | real-host test before launch |
| R10 | Built and tested locally in containers | testing/02 | B3 | testing/* |
| R11 | All work in a new worktree and branch | this file | Phase 0 | branch `multiplayer` |

## Reading order

1. [00-research.md](00-research.md): what is known, with sources
2. [01-architecture.md](01-architecture.md): the pieces and how they talk
3. [02-netcode.md](02-netcode.md): ping compensation (the core of the work)
4. [03-protocol.md](03-protocol.md): messages and bytes
5. [04-simulation.md](04-simulation.md): making the driving code run on a server
6. [05-server.md](05-server.md), [06-tracks.md](06-tracks.md), [07-client-ux.md](07-client-ux.md)
7. [08-hosting-aws.md](08-hosting-aws.md), [09-security.md](09-security.md), [10-steam-path.md](10-steam-path.md)
8. Building: [B1](building/B1-simulation.md) · [B2](building/B2-network-core.md) · [B3](building/B3-containers.md) ·
   [B4](building/B4-ping-compensation.md) · [B5](building/B5-race-rules.md) · [B6](building/B6-tracks.md) ·
   [B7](building/B7-game-screens.md) · [B8](building/B8-deploy.md)
9. Testing: [strategy](testing/01-strategy.md) · [containers](testing/02-containers.md) ·
   [network matrix](testing/03-network-matrix.md) · [acceptance](testing/04-acceptance.md) ·
   [manual](testing/05-manual.md)
10. [RESULTS.md](RESULTS.md): measured numbers

> `building/` and [RESULTS.md](RESULTS.md) tell how the first version was made in December 2026 and are kept as history. What
> changed for the public launch, and the numbers that count now, are in [../online-launch](../online-launch/README.md).
> To put a server online: [runbook.md](runbook.md).

## Where the code lives

| Folder | What |
|---|---|
| `game/scripts/net/`, `game/scripts/sim/` | the client's netcode; the rules both ends share |
| `game/server/` | the game server and the track pool |
| `net-lab/` | setup, deploy, status, players' builds; `prod/` is what runs on the VPS, `lab/` the test lab |

**Warning about `publish.py`:** it replaces the repository's `game/`, `batocera/` and `dev-tools/` with the
live folder. If `multiplayer` is merged into `main` and someone publishes before the live folder has the
multiplayer code, the publish would delete that code from `main`. Merge and install into the live folder in
one step, never one without the other. `docs/` and `net-lab/` sit at the repository root and are not touched.

## Glossary

| Term | Meaning |
|---|---|
| tick | one simulation step, 1/90 s |
| snapshot | the server's state of a race at one tick |
| input | what a player presses during one tick |
| prediction | the client simulating ahead of what the server has confirmed |
| reconciliation | rewinding to a snapshot and replaying inputs when the prediction was wrong |
| lead | how many ticks the client runs ahead of the server |
| slot | a car's index in the race (0 to 15), which also fixes the order of processing |
| room | one lobby and its races, identified by a 6-character code |
| shard | one server process; a machine runs several |

## Status

| Phase | State |
|---|---|
| 0 preparation | done |
| 1 this plan | written |
| B1 simulation | done: golden runs identical, offline modes smoke-tested |
| B2 network core | done |
| B3 containers and ping lab | done |
| B4 ping compensation | done; full matrix in RESULTS.md |
| B5 race rules online | done, including drop and rejoin, and joining a race to watch |
| B6 tracks | done: pool, download, three races in a row |
| B7 game screens | done: menu, lobby, race, results and back, checked in the game and by screenshot; join web page is part of B8 |
| B8 deploy package | done: dry run deploys, serves tracks and the join page, rolls back; no AWS resource created |
| Ported onto main 94c21cbc | handling, rival rules, open road and new tracks carried into the shared simulation; reference runs re-recorded from main's own driver |

## Open questions

| Question | Default taken | Effect if different |
|---|---|---|
| When does a race end online? | 30 s after the first car finishes; the rest are placed by projected time | B5 rule only |
| Do bots fill empty seats? | off; the host can turn it on | B5, B7 |
| May players pick any car? | yes, duplicates allowed | B7 |
| Domain name for join links | placeholder `join.example.com` | B7, B8 config |
| Real car names on Steam | not resolved | can block the release, see 10 |
