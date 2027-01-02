#!/bin/bash
# check-upgrade.sh [commit]: the built game (game/export) over the user folder that the release before left, made by that
# release's own track generator: by default the version before the last change of game/version.txt.
# Needs GODOT=<engine> and PYTHON=<one with numpy and Pillow>.
set -euo pipefail
cd "$(dirname "$0")/.."
old=${1:-$(git log -1 --format=%h^ -- game/version.txt)}
pack=${PACK:-$PWD/game/export/linux/febbre-farina.pck} # its data is the same for every system
smoke=$PWD/game/tests/upgrade_smoke.gd
python=${PYTHON:-python3}
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
case $(uname) in
  Darwin) user="$home/Library/Application Support/Godot/app_userdata/Febbre Farina" ;;
  *) user="$home/.local/share/godot/app_userdata/Febbre Farina" ;;
esac
mkdir -p "$home/old" "$user/algo"
git archive "$old" game/tools/febbre game/scripts/world/algo_lib.gd game/version.txt docs/WORLD_TOUR.md docs/world_tour/dataset/tracks.json net-lab | tar -x -C "$home/old"
(cd "$home/old/net-lab" && "$python" -c 'import build_game; build_game.pack_generator("../generator.zip")')
unzip -q "$home/old/generator.zip" -d "$user/generator"
cp "$home/old/game/version.txt" "$user/generator/version"
build=$(sed -n 's/^const WORLD_BUILD := \([0-9]*\).*/\1/p' "$home/old/game/scripts/world/algo_lib.gd")
"$python" "$user/generator/algo_tracks.py" --out "$user/algo" --seed 1128 --count 3 --kind any >/dev/null
"$python" "$user/generator/world/build_world.py" --only wt_it_1 --out "$user/world/v$build" >/dev/null
cd "$home" # not a project: the engine takes the pack alone
HOME=$home "$GODOT" --headless --main-pack "$pack" -s "$smoke"
