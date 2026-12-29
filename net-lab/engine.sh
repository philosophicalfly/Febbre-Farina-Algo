#!/bin/bash
# engine.sh <amd64|arm64>: prints the path of the Linux engine for that processor, fetched and checked once.
set -euo pipefail
version=4.7.2-stable
case $1 in
  amd64) name=linux.x86_64 sum=9aa00f7a605200940bce3027a567b782f49bd8e940dd06ae9e987bd65aee1b1467edd56ed84fcdcbdd44354bf613bdbb4e5d2913e925850368e150c59ed54c65 ;;
  arm64) name=linux.arm64 sum=dd59918da086bd49bde2f5450b5e567ff8650cbde9abbd7b8f4ca1197ff8c609baa38834666d032deafb47099078d7822279e2a0e06e5665745468f26533e7e2 ;;
  *) echo "engine.sh: amd64 or arm64, not '$1'" >&2; exit 2 ;;
esac
cache=$(cd "$(dirname "$0")" && pwd)/.cache
file=Godot_v${version}_$name
if [ ! -f "$cache/$file" ]; then
  work=$(mktemp -d "${TMPDIR:-/tmp}/ff-engine.XXXXXX")
  curl -fsSL "https://github.com/godotengine/godot-builds/releases/download/$version/$file.zip" -o "$work/e.zip"
  got=$(openssl dgst -sha512 -r "$work/e.zip" | cut -d' ' -f1)
  [ "$got" = "$sum" ] || { echo "engine.sh: $file.zip has the wrong SHA-512" >&2; exit 1; }
  unzip -q "$work/e.zip" -d "$work"
  mkdir -p "$cache"
  mv "$work/$file" "$cache/$file"
fi
echo "$cache/$file"
