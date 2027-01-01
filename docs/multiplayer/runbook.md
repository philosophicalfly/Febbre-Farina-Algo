# Runbook: from nothing to a public server

Everything runs from this machine (a Mac or Linux PC with Docker), out of `net-lab/`. All of it was rehearsed on a
fresh x86 Debian machine; what was measured is in [../online-launch/RESULTS.md](../online-launch/RESULTS.md).

## Once

1. **Buy a VPS.** Debian 12/13 or Ubuntu 22.04/24.04, x86-64 or ARM, 1 or 2 cores, 1 GB of memory, near the players.
   Choose a provider with protection against UDP floods, and fixed-price traffic.
   Tracks cost none: each game builds them from the seed. Prefer cores that are not shared.
   Put your SSH key on it. If the provider has a firewall of its own, open there TCP 80 and 443, UDP 443 and UDP 7400-7409.
2. **Point a name at it:** a DNS A record, for example `play.example.com`. Add an AAAA record only if IPv6 works on the VPS.
   The record must be plain DNS: a web proxy such as Cloudflare's orange cloud does not carry the game.
3. **Settings:** `cp settings.env.example settings.env`, and fill in `DOMAIN` and `SSH`. This file is never committed.
4. **Prepare the VPS:** `./setup-vps.sh`. It installs Docker, a firewall, automatic security updates and swap if memory
   is small. It may be run again. A login other than root needs `sudo` without a password.
5. **Deploy:** `./deploy.sh`. The first time, the certificate takes about a minute. At the end two test players race
   on the public address; only if that works does it say `deployed`.
6. **Build the game:** `GODOT=/path/to/godot ./build_game.py`. The builds, with the server's address inside, are the
   three `.zip` files in `game/export/`.

## Every release

`GODOT=/path/to/godot ./release.sh`, from a clean `main`. It counts `game/version.txt` up, builds the game for the three systems, signs the
update, pushes, puts everything on the GitHub release page, and then deploys the server. From then on the server lets only
that version play online, and every older game offers to update itself. `./release.sh --prepare` only builds and signs.

Before the first one: `gh auth login`, once. And keep a copy of `net-lab/update.key` somewhere safe: **without that key no game
out there ever accepts an update again.** It is never committed.

`./deploy.sh` alone is for changes of the server only. When the engine or an autoload in `project.godot` changes, the update cannot be one file:
the game then says so, and the player downloads the whole build once.

- Running races end first (10 minutes at most); meanwhile nobody can start a new one. `--now` does not wait.
- If the check race fails, the version before comes back by itself. `./deploy.sh --rollback` goes back by hand.
- The test `tests/net/test_rules.gd` says when the rules of the race changed, and which number to write into `protocol.gd`.

## Watching

`./status.sh` shows the containers, load, rooms and players, races of the last day, errors, disk and certificate.

| Sign | Meaning | Do |
|---|---|---|
| `tick_ms_p99` above 8 at peak | the core cannot keep up | lower `MAX_RACING`, or a faster VPS |
| players read "The server is full" | places or races are all taken | `MAX_RACING` if `tick_ms_p99` has room; else `SHARDS=2` |
| "hangs: starting it again" | a server process stopped answering and was restarted | read the log before it |
| no answer over HTTPS | DNS or firewall | `ssh` in, `cd febbre/current`, `docker compose logs web` |

Logs: `cd febbre/current && docker compose logs -f server`, one JSON line for each event.

## What happens by itself

- One server process (`SHARDS`); with more, new rooms go to the quietest. One that dies or hangs is back within half a minute.
  Its races are lost; the others go on.
- After a reboot everything starts again.
- The web's certificate renews by itself. The game port's own is good for 20 years: keep a copy of `net-lab/server.key` and `game/server.crt`,
  because games already given out trust no other.
- The track pool puts a new track in the place of each one raced, and deletes old files. Until the first tracks are built, five World Tour tracks are raced.

## Limits

- A large flood can fill the VPS's line; only the provider can stop that.
- The Windows and macOS builds are not signed by a paid certificate, so both systems warn at the first start.
  On macOS: System Settings, Privacy & Security, Open Anyway.
- All players of one address (a household, or a mobile carrier's shared address) share its limits: 20 connections,
  2 races at once, 5 new rooms a minute (`game/server/config.gd`).
