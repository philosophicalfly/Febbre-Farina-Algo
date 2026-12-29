# Faults found

Found by reading the code on 2026-12-26 (`main` at `2f55ece`). **All are fixed**, each with the test named beside it; the unit tests in `game/tests/net/test_launch.gd` carry the number of the fault in their name. What testing found on top is in [RESULTS.md](RESULTS.md).

Paths are under `game/` unless they start with `net-lab/`.

## A. Players lose their race or get stuck (critical)

| # | Fault | Where | Fix | Test |
|---|---|---|---|---|
| A1 | Someone who joins or rejoins while a room loads is never sent the track, and the room waits up to 180 s for them | `server/lobby_server.gd` `_join`, `_rejoin`, `race_tick` | Send the track; a newcomer never holds the others up | unit, lab |
| A2 | A reconnect before the server noticed the drop is refused as a bad code, and the seat is lost | `_rejoin`; `scripts/net/online_session.gd` `_on_error` | The token takes the seat back and closes the old link | unit, lab |
| A3 | A PC that builds its scene for longer than the ENet timeout (6 s) is disconnected | `scripts/net/enet_transport.gd` | Longer timeout, own silence rules | lab, slow PC |
| A4 | GO comes a fixed 4 s after the grid, built or not: slow PCs start late | `server/race.gd`; `scripts/main.gd` `_on_online_race` | `BUILT` and `GO` | unit, lab |
| A5 | A connection lost while the scene is being built can leave the screen covered for ever | `main.gd` `_on_online_race`, `_on_menu_requested` | Clear `_busy` on every way out; keep the menu request | game window |
| A6 | "Leave" while reconnecting does not end the race; `racing` stays true | `online_session.gd` `leave` | One way out for all states | unit |
| A7 | After the finish the server's AI drives the car, but the client still predicts it with the player's controls: it jitters | `scripts/net/race_client.gd` | Follow the server after the finish | unit, lab |
| A8 | On open roads the grid stands at negative distances, which the snapshot clamps to 0. 21 of the 63 World Tour tracks are open | `scripts/net/race_wire.gd` | Offset | unit |
| A9 | If all players drop for a moment the race ends at once, instead of holding seats for 30 s | `race.gd` `_check_end` | Wait for the seats to expire | unit, lab |
| A10 | A silent driver keeps the last controls, such as full throttle, until the timeout | `race.gd` `_step` | AI after 2 s, handed back at the next input | unit, lab |
| A11 | Joining during the results loads a race that is over | `_join`, `_rejoin` | Send the results, or wait in the lobby | unit |

## B. Exported games cannot play online (critical)

| # | Fault | Fix | Test |
|---|---|---|---|
| B1 | The version check hashes `.gd` source files. An export has none, and Windows line endings change them | A stored constant, kept right by a test | unit, exported build |
| B2 | The default address is `127.0.0.1:7400` and is saved in each player's settings | One address file; the setting is only an override | unit |
| B3 | There are no export presets, and an export cannot run the track generator (loose files, Python) | Presets; generator and Python beside the program | exported build |

## C. One person can take the server down (critical)

| # | Fault | Fix | Test |
|---|---|---|---|
| C1 | No limit for saying HELLO or sitting without a room, so a few addresses can fill all places | Time limits | unit, attack |
| C2 | No message limit; one `SET` goes to all members of a room | Budget per peer; room updates grouped | unit, attack |
| C3 | Two fake clients per race can hold every race place | Limit per address; idle rooms close | unit, attack |
| C4 | Refused peers are still listened to; server-only messages are decoded before refusal | Ignore after refusal; check type first | unit |
| C5 | With all places taken, players only see "Cannot reach the server" | A few reserved places that answer `SERVER_FULL` | attack |
| C6 | An IPv6 user has endless addresses | Count by /64 | unit |
| C7 | A late packet lowers the measured input margin and the client's lead wanders | Count only new inputs | unit, lab |

## D. The server gets worse over days (high)

| # | Fault | Fix | Test |
|---|---|---|---|
| D1 | Loaded tracks, limit records and each room's raced list only grow | Bounds and expiry | unit, soak |
| D2 | Loading a track stops the whole server for a moment | Worker thread | lab, tick p99 |
| D3 | After a restart of the generator, old track files are never deleted | Sweep at start | tool test |
| D4 | The health check starts a second engine every minute | Heartbeat file | pretend VPS |
| D5 | A hung server is not restarted; Compose does not do that by itself | The server ends itself, or a watcher does | pretend VPS |
| D6 | The loop runs 500 times a second with nobody playing | Loop speed follows the load | measured |

## E. Deployment (high)

| # | Fault | Fix | Test |
|---|---|---|---|
| E1 | The scripts in `net-lab/` use paths of the old Batocera box, bash 4 and host network tools: they cannot run on this Mac | Rewrite | lab |
| E2 | Images take the build machine's processor type; from this Mac they would not start on an x86 VPS | Build for the VPS | pretend VPS |
| E3 | A deploy cuts running races without a word | Drain | pretend VPS |
| E4 | Certificates are manual, and a renewed one is never read | Caddy, reload at a quiet moment | pretend VPS |
| E5 | Track files over plain HTTP, two of four not verified | HTTPS and four hashes | unit, lab |
| E6 | Containers run as root, without memory limits, unpinned; no firewall script | Hardened Compose file, `setup-vps.sh` | pretend VPS |
| E7 | Docker's port forwarding can hide player addresses, so all share one limit | Host networking | pretend VPS |
| E8 | Only one core is used for new rooms | One process per core | capacity |

## F. Smaller things players notice (medium)

| # | Fault |
|---|---|
| F1 | The ping shown in the lobby never refreshes |
| F2 | No download percentage |
| F3 | Pressing Start twice, or changing car as a race starts, shows "The server refused that" and counts as abuse |
| F4 | The reason for a refusal is overwritten by "Connection lost" |
| F5 | Looking up the server's name freezes the game |
| F6 | Menu presses on "Leave the race?" also steer the car |
| F7 | Repeated resets are predicted by the client but refused by the server |
| F8 | No way to copy the room code |
| F9 | Known from December: 1.4 to 3.9 jumps a minute in a full 16-car race; the target is 1 |

## Documents that are out of date

`docs/multiplayer/01` to `08` describe protocol 1, AWS only, 12 MB tracks and folders of the old box. They have been corrected from what was built.
