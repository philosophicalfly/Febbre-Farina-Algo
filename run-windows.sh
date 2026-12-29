#!/bin/sh
# Runs the game from WSL with the native Windows engine, which is far faster than Godot inside WSL.
# The project is mirrored to the Windows disk first. WIN_HOME=/mnt/c/Users/name and GODOT_WIN
# override the guesses.
set -e
dir=$(dirname "$(readlink -f "$0")")
home=${WIN_HOME:-$(wslpath "$(cmd.exe /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r')")}
godot=${GODOT_WIN:-$home/godot-4.7.2/Godot_v4.7.2-stable_win64_console.exe}
copy=$home/godot-4.7.2/farina

mkdir -p "$copy"
# files deleted from the project must not linger in the copy; the import cache is kept
find "$copy" -mindepth 1 -maxdepth 1 ! -name .godot -exec rm -rf {} +
tar -C "$dir/game" --exclude=./.godot -cf - . | tar -C "$copy" -xf -
project=$(wslpath -w "$copy")
"$godot" --headless --path "$project" --import >/dev/null 2>&1
exec "$godot" --path "$project" "$@"
