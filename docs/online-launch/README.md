# Online launch: plan

**Status: built and tested, on branch `online-launch`.** What was measured is in [RESULTS.md](RESULTS.md); to go live, follow [GO-LIVE.md](GO-LIVE.md). The plan below is kept as it was approved.

Goal: the owner puts a domain and an SSH address in one file, runs one command, and the server is live. Players download a build and race. The base design (the server decides, clients predict) stays.

- [01-issues.md](01-issues.md): every fault found, with its fix and its test.
- [RESULTS.md](RESULTS.md): measured numbers, and what could not be tested here.

## Decided by the owner (2026-12-26)

- Private room codes only; no public matchmaking.
- A domain, with encryption: DTLS for the game, HTTPS for the files.
- Player builds for Windows, macOS and Linux (Batocera).
- The result is pushed to branch `online-launch`. The owner merges.

## Order of work

For each fault: a failing test first, then the fix, then a commit. The branch is pushed after each group.

### 1. Netcode and session
`game/scripts/net/*`, `game/scripts/sim/*`, `game/scripts/main.gd`, `game/scripts/ui/screens/online_screen.gd`

- Protocol 3, with two new messages: `BUILT` (my scene stands) and `GO` (start tick). The countdown starts when everyone is ready, or after 20 s.
- A valid token always takes its seat back and closes the old link. Each reconnect has a number, so old timers cannot act.
- ENet timeout of 30 s, plus our own silence rules: the AI drives after 2 s, the seat is away after 10 s, the client reconnects after 5 s without packets.
- Distances are sent with an offset, so negative ones survive.
- Jumps in 16-car races: measure first, then try running the bots' own brain in the client's replay. Keep it only if the lab shows fewer jumps within the 3 ms replay budget.
- The server address lives in one file. The saved setting becomes an override for tests, and the old localhost value is dropped.
- Lobby: live pings, download percentage, "Copy code", and a clear text for each refusal.

### 2. Server
`game/server/*`

- Time limits for HELLO (5 s) and for sitting without a room (60 s), a message budget per peer, a limit on races per address, a proper "server full" answer, and IPv6 users counted by network.
- Tracks loaded in a worker thread; caches bounded; old track files swept at start.
- Loop speed follows the load. A heartbeat file makes the health check cheap, and a hung server restarts.
- Drain before a deploy: no new races, players told, running races end (10 minutes at most), then exit. A renewed certificate uses the same way at a quiet moment.
- One server process per core. A new room goes to the least busy one.

### 3. Deployment
`net-lab/*`

- Caddy instead of nginx: automatic HTTPS and certificates, shared with the game server.
- Host networking for the game port, no root, read-only containers, memory limits, pinned images.
- `setup-vps.sh` (Docker, firewall, security updates), `deploy.sh` (build for the VPS's processor, drain, start, check race, automatic rollback), `status.sh`. All settings in one `.env`.
- A new runbook: buy, DNS, two commands, watch, update, roll back.

### 4. Player builds
- Export presets and one script (`net-lab/build_game.py`) for Windows x86_64, macOS universal and Linux x86_64.
- Each build carries a small Python with numpy and Pillow, so the track generator also works there.

## Tests, all local

1. **Unit:** at least one per fault; fuzzing of the new messages; all existing suites stay green.
2. **Docker lab, rewritten to run on this Mac.** Delay, jitter and loss come from `tc netem` inside the containers, or from the existing `lagproxy.py` in a container if the kernel lacks it.

| Case | Round trip / jitter / loss | Cars |
|---|---|---|
| clean, lan, typical, far, bad | 0 to 250 ms, up to 30 ms, up to 5 % | 2 to 8 |
| typical, full room | 80 ms / 10 ms / 1 % | 16 |
| burst loss, reordering with duplicates, asymmetric | 80 to 200 ms | 8 |
| mixed world: 30, 100 and 220 ms in one room | 10 ms / 1 % | 16 |
| pile-up, everyone rams | 100 ms / 10 ms / 1 % | 16 |
| beyond the limit | 400 ms / 60 ms / 10 % | 4 |

3. **Events under 100 ms and loss:** crash and return, a changed port, cuts of 2 s and 20 s, everyone cut at once, the host leaves, joining during loading, race and results, a slow PC, server restart, drain, wrong version, full room, full server.
4. **Attack:** junk flood, valid-message flood, 300 silent connections, held race places, seat stealing. Running races must stay within the acceptance limits.
5. **The real game window** through lag at 30, 100 and 200 ms, with screenshots, including an open road, a spectator and a reconnect.
6. **Capacity and soak:** rooms per core on this Mac; one hour of rooms opening and closing with flat memory and disk and no script errors.
7. **A pretend VPS:** a fresh x86 Debian machine in OrbStack, reached only by SSH. Set up and deployed from zero with local test certificates, then an update during a race, a broken build that rolls back, a reboot and a hung server.
8. **Builds:** the macOS and Linux builds race against the pretend VPS, and generate a track with their own Python. The Windows build can only be inspected here.

Limits are those of [04-acceptance.md](../multiplayer/testing/04-acceptance.md). A miss is written down with its number.

Last: clean-up of the diff, code review, all tests again, and the guide and `docs/multiplayer/` brought up to date.

## What stays with the owner

- Buying the VPS and the domain, and pointing one DNS record at the VPS.
- The first deploy to the real machine. Real routes and shared processors cannot be simulated; `deploy.sh` runs a check race there.
- Trying the Windows build on Windows. Unsigned Windows and macOS builds show a warning.
- The real car makes (Fiat, Alfa Romeo, Lancia, Maserati) need a licence decision before a public release; see [10-steam-path.md](../multiplayer/10-steam-path.md).
- A large flood attack can still fill a cheap VPS's line. The runbook will say what to look for in a provider.

## Effects to know

- OrbStack is started, with one test machine and containers of this project; only those are removed afterwards.
- Downloads from official sources, kept out of git: Linux engine, export templates, Python packages.
- Old copies of the game cannot join the new server.
