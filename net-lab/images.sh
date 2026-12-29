#!/bin/bash
# images.sh <amd64|arm64> <tag> <lab|server>...: builds the images for that processor: for `lab` the test
# image, for `server` the three that run on the VPS.
set -euo pipefail
cd "$(dirname "$0")"
arch=$1 tag=$2; shift 2
./context.sh "$arch"
build() { docker build --quiet --platform "linux/$arch" "$@" .ctx >/dev/null; }
for what in "$@"; do
  case $what in
    lab) build --target lab -t "ff-lab:$tag" -f .ctx/Dockerfile ;;
    server)
      build --target server -t "ff-server:$tag" -f .ctx/Dockerfile
      build -t "ff-tools:$tag" -f .ctx/Dockerfile.tools
      build -t "ff-web:$tag" -f .ctx/Dockerfile.web ;;
  esac
done
