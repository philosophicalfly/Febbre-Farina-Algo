#!/bin/bash
# check-race.sh <version>: two players race on the public server, from this machine, the way a game does:
# name lookup, encryption, track download, race, results.
# With GODOT=<engine> it runs without a container; FF_CA is a rehearsal's own authority for the web.
set -euo pipefail
cd "$(dirname "$0")"
. ./settings.sh
race=(--headless -s res://tests/netbot.gd -- --server "dtls://$DOMAIN:7400" --count 2 --create --max 2 --expect 2 --seconds 300)
if [ -n "${GODOT:-}" ]; then
  exec "$GODOT" --path ../game "${race[@]}"
fi
exec docker run --rm -v "$PWD/../game/server.crt:/app/server.crt:ro" --platform "linux/$(docker version -f '{{.Server.Arch}}')" "ff-lab:$1" godot --path /app "${race[@]}"
