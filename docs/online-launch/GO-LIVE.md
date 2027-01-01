# Go live: put Febbre Farina online

Follow this from top to bottom once. At the end your friends (or anyone) can download the game, type a room
code and race each other. More detail for running the server later is in the [runbook](../multiplayer/runbook.md).

## What you need

| What | Which | Notes |
|---|---|---|
| A VPS (rented server) | Debian 12/13 or Ubuntu 22.04/24.04, 1 or 2 cores, 1 GB memory, 20 GB disk or more | In São Paulo for players in Brazil: distance is what makes ping. x86 or ARM, both work |
| | with its own public IPv4 address, UDP allowed, protection against floods (DDoS) | Look for "DDoS protection" on the provider's page. Avoid providers that block UDP |
| | with enough traffic: 1 TB a month is plenty | Tracks cost none: each game builds them itself |
| A domain name | any, for example `example.com` | You will use a part of it, such as `play.example.com` |
| An SSH key on this Mac | `ls ~/.ssh/*.pub` shows one if you have it; else `ssh-keygen -t ed25519` | Give the **.pub** file to the provider when you create the VPS |
| OrbStack running on this Mac | it builds the server | `docker info` must answer |
| The Godot 4.7.2 editor on this Mac | it builds the game | already in `~/dev/personal/godot-engine` |
| A place for the downloads | GitHub Releases, itch.io, Google Drive... | Three files of 210 to 270 MB. On a private GitHub repository only its members can download |

## Step 1. Create the VPS

Choose the system and size above, add your SSH key, and note its **IP address**. Then try it:

    ssh root@YOUR_IP

If the provider has its own firewall page (many do), open there: **TCP 80, TCP 443, UDP 443, UDP 7400 to 7409**, and SSH (TCP 22).

## Step 2. Point the name at it

At the company where you bought the domain, open its DNS page and add:

| Type | Name | Value |
|---|---|---|
| A | `play` | the VPS's IP address |

On Cloudflare set it to **DNS only** (grey cloud): the orange one does not let the game through.
Wait until this prints your IP:

    dig +short play.example.com

## Step 3. Fill in the settings

    cd ~/dev/personal/Febbre-Farina-Algo/net-lab
    cp settings.env.example settings.env
    open -e settings.env

Only two lines matter; there are no spaces around the `=`:

    DOMAIN=play.example.com
    SSH=root@YOUR_IP

If your plan charges for traffic above a limit, set `TRAFFIC_LIMIT` a little below it: the game then stops until the next
month instead of costing more.

The file stays on this Mac; git ignores it.

## Step 4. Put the server online

    ./setup-vps.sh      # once: Docker, firewall, security updates, the traffic limit
    ./deploy.sh         # builds the server, sends it, starts it

`deploy.sh` finishes with two test players racing on your real server. When the last line says **`deployed`**, it is live.
The certificates are made and fetched by themselves. Keep a copy of `net-lab/server.key` and `game/server.crt`: games already
given out know your server by them. If it ends otherwise, see "If something goes wrong".

## Step 5. Build the game for the players

    GODOT=~/dev/personal/godot-engine/Godot.app/Contents/MacOS/Godot ./build_game.py

In `game/export/` you then have three files with your server's address already inside:

- `FebbreFarina-windows.zip`
- `FebbreFarina-macos.zip`
- `FebbreFarina-linux.zip` (also for Batocera)

Upload them and share the download link. **Do this after step 3**: a game built before it does not know your server.

Before you share it widely:

- **Try the Windows one on a Windows PC.** It could not be run on this Mac.
- **Have the cars checked.** Their names are made up but close to real ones, and their shapes follow real cars.
  Ask a lawyer before a public release. See [10-steam-path.md](../multiplayer/10-steam-path.md).

## Step 6. Race together, and tell your players this

Unpack the .zip first, then start the game. The builds are not signed by a paid certificate, so the first start shows a warning:

- **Windows:** More info, Run anyway.
- **macOS:** System Settings, Privacy & Security, Open Anyway.
- **Linux:** `./febbre-farina.x86_64` in the unpacked folder.

To race:

1. One player chooses **Online**, then **Create room**, then a single race or a championship of five, the track, and the car.
2. In the waiting room that player presses **Copy code** and sends it, for example `482 915`, by WhatsApp or Discord. There is
   also a page for each room that shows its code in large letters: `https://play.febbrefarina.com/j/482915`.
3. The others choose **Online**, **Join room**, and type or paste it. The game goes on by itself at the sixth digit.
4. With at least two players in the room, the host presses **Start race**. **Room options** sets
   the bots and how good they are. Up to 16 players may come in. Every game builds the same track by itself.
5. After the results all stay in the same room. The host chooses what comes next: the next race, a rematch, another track, or a
   championship. Who comes late watches, and drives in the next race.

There is no list of public rooms: only people with the code get in. A room closes a minute after the last player has left.

## Later

| I want to | Do, in `net-lab/` |
|---|---|
| see whether all is well | `./status.sh` |
| give out a new version | `./release.sh`, from a clean `main` (see the [runbook](../multiplayer/runbook.md)): every game then updates itself |
| go back to the version before | `./deploy.sh --rollback` |
| change laps, races at once and so on | edit `settings.env`, then `./deploy.sh` |

Keep a copy of `net-lab/update.key`: without it no game out there accepts an update. Downloads from before version 2 cannot
update themselves and must be replaced by hand once.

## If something goes wrong

| What you see | Likely reason |
|---|---|
| `setup-vps.sh` says "Permission denied" | the SSH key is not on the VPS, or the login in `SSH=` is another one (some providers use `ubuntu@` or `debian@`) |
| `deploy.sh` waits for the server and gives up | the name does not point at the VPS yet (step 2), or port 80 or 443 is closed in the provider's firewall |
| "the check race failed" | UDP 7400 to 7409 is closed in the provider's firewall; more in `net-lab/check.log` |
| players read "Cannot reach the server" | the same UDP ports, a game built before step 3, or a network that blocks games (try a phone's hotspot) |
| only one player lags | their own connection: the lobby shows everybody's ping |
