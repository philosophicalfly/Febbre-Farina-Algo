#!/bin/bash
# release.sh            gives out a new version: counts game/version.txt up, builds the game for every system, signs the
#                       update, commits and pushes, puts it on the GitHub release page, and deploys the server, which
#                       from then on lets nobody else play online. Every game and every copy from git updates itself.
# release.sh --prepare  only builds and signs, in game/export. Nothing leaves this computer.
# Needs `gh auth login` once, and update.key: without that key no game out there accepts an update. Keep a copy of it.
set -euo pipefail
cd "$(dirname "$0")"
. ./settings.sh
game=../game
out=$game/export

[ -z "${1:-}" ] || [ "$1" = --prepare ] || { sed -n '2,7p' "$0"; exit 2; }
if [ -z "${1:-}" ]; then
  gh auth status >/dev/null || exit 1
  [ "$(git branch --show-current)" = main ] && [ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "release from a clean main"; exit 1; }
fi

before=$(cat $game/version.txt)
version=$((before + 1))
given=
trap '[ -n "$given" ] || echo $before > $game/version.txt' EXIT # not given out: not counted
echo $version > $game/version.txt
python3 build_game.py

# the game's data is the same for every system, so one file updates them all
cp $out/linux/febbre-farina.pck $out/game.pck
for other in "$out/windows/Febbre Farina.pck" "$out/macos/Febbre Farina.app/Contents/Resources/Febbre Farina.pck"; do
  cmp "$other" $out/game.pck
done
python3 - $version $out <<'PY'
import hashlib, json, os, sys
import build_game
pack = os.path.join(sys.argv[2], "game.pck")
with open(pack, "rb") as f:
    news = {"version": int(sys.argv[1]), "base": build_game.base(), "size": os.path.getsize(pack), "sha256": hashlib.file_digest(f, "sha256").hexdigest()}
with open(os.path.join(sys.argv[2], "update.json"), "w") as f:
    json.dump(news, f)
PY
openssl dgst -sha256 -sign update.key -out $out/update.json.sig $out/update.json
openssl dgst -sha256 -verify $game/update.pub -signature $out/update.json.sig $out/update.json
PYTHON=${PYTHON:-python3} ./check-upgrade.sh "$(git log -1 --format=%h -- $game/version.txt)" # over what players have now
[ -z "${1:-}" ] || { echo "version $version is in $out"; exit; }

git commit -qm "Version $version" -- $game/version.txt
given=yes
git push -q origin main
gh release create "v$version" --title "Febbre Farina $version" --notes "Windows, macOS and Linux. The game updates itself from here." \
  $out/FebbreFarina-{windows,macos,linux}.zip $out/game.pck $out/update.json $out/update.json.sig
./deploy.sh
