#!/bin/bash
# context.sh <amd64|arm64>...: gathers in .ctx what the images are built from: the engine, the files a
# headless server or test player needs, the track generator and the web pages.
set -euo pipefail
cd "$(dirname "$0")"
game=../game
rm -rf .ctx
mkdir -p .ctx/app/scripts/{world,ai} .ctx/app/assets .ctx/world .ctx/tools/{models,native/bin} .ctx/web
for arch in "$@"; do cp "$(./engine.sh "$arch")" ".ctx/godot.$arch"; done
cp prod/Dockerfile prod/Dockerfile.tools prod/Dockerfile.web prod/run-server.sh lab/lag.sh .ctx/

cp -r $game/server $game/version.txt .ctx/app/
cp -r $game/scripts/net $game/scripts/sim .ctx/app/scripts/
# the two game files the rules and the bots stand on
cp $game/scripts/world/track.gd .ctx/app/scripts/world/
cp $game/scripts/ai/{rival_brain,driver_style}.gd .ctx/app/scripts/ai/
cp $game/assets/names_it.json .ctx/app/assets/
cp -r $game/tests .ctx/tests
cp prod/project.godot .ctx/app/
# the World Tour tracks raced while there is no generated one (server/config.gd)
ids=$(sed -n 's/^var tracks := "\([^"]*\)".*/\1/p' $game/server/config.gd | tr ',' ' ')
[ -n "$ids" ] || { echo "context.sh finds no tracks in config.gd" >&2; exit 1; }
for id in $ids; do
  cp "$game/assets/world/tracks/$id.json" "$game/assets/world/tracks/$id.road.gz" .ctx/world/
done

cp $game/tools/febbre/*.py $game/server/trackpool.py .ctx/tools/
cp -r $game/tools/febbre/models/kit .ctx/tools/models/
cp $game/tools/febbre/native/bin/linux-* .ctx/tools/native/bin/
cp -r web/j prod/Caddyfile .ctx/web/
