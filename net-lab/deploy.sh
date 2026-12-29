#!/bin/bash
# deploy.sh             builds the server for the VPS's processor, ships it, lets the running races end,
#                       starts it, and races on it; if that fails, the version before it comes back.
# deploy.sh --rollback  goes back to the version before.
# Add --now not to wait for running races (else 10 minutes at most).
set -euo pipefail
cd "$(dirname "$0")"
. ./settings.sh
# On the VPS, in the login's home: febbre/<version>/ with its compose.yml and .env, the link febbre/current
# to the one that runs, and in febbre/previous the name of the one before.

cert=../game/server.crt
patience=660
rollback=
for arg in "$@"; do
  case $arg in
    --now) patience=1 ;;
    --rollback) rollback=yes ;;
    *) sed -n '2,5p' "$0"; exit 2 ;;
  esac
done

compose() { vps "cd febbre/current && docker compose $*"; }

# start <version>: the running races end first
start() {
  [ -z "$current" ] || compose "stop -t $patience server"
  vps "ln -sfn $1 febbre/current"
  compose "up -d --remove-orphans"
}

well() {
  echo "waiting for the server (a first certificate for the web takes a minute)"
  for _ in $(seq 60); do
    if [ "$(compose 'ps server --format "{{.Health}}"')" = healthy ] && curl -ks -o /dev/null "https://$DOMAIN/"; then
      echo "a race to check it"
      ./check-race.sh "$1" > check.log 2>&1 || true
      if grep -q '"ok":true' check.log; then rm check.log; return 0; fi
      echo "the check race failed: see net-lab/check.log"
      return 1
    fi
    sleep 5
  done
  compose "logs --tail 30 server web"
  return 1
}

current=$(vps "readlink febbre/current || true")
if [ -n "$rollback" ]; then
  previous=$(vps "cat febbre/previous 2>/dev/null || true")
  [ -n "$previous" ] || { echo "there is no version before this one"; exit 1; }
  start "$previous"
  vps "echo $current > febbre/previous"
  well "$previous" && echo "back on $previous"
  exit
fi

case $(vps uname -m) in x86_64) arch=amd64 ;; aarch64) arch=arm64 ;; *) echo "unknown processor"; exit 1 ;; esac
tag=$(date +%Y%m%d-%H%M%S)
if [ ! -f server.key ]; then # every built game trusts this certificate and no other, so it is made once
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -noenc -days 7300 -keyout server.key -out $cert \
    -subj "/CN=$DOMAIN" -addext "subjectAltName=DNS:$DOMAIN" 2>/dev/null
fi
echo "building $tag for $arch"
./images.sh "$arch" "$tag" server
./images.sh "$(docker version -f '{{.Server.Arch}}')" "$tag" lab # for the check race, which runs here

echo "sending it"
docker save "ff-server:$tag" "ff-tools:$tag" "ff-web:$tag" | gzip -1 | vps "gunzip | docker load -q && mkdir -p febbre/$tag"
{
  echo "TAG=$tag"
  echo "ACME_OPTION='${ACME_EMAIL:+email $ACME_EMAIL}'"
  echo "TLS_OPTION='${TLS_OPTION:-}'"
  for name in DOMAIN REGION LAPS SHARDS MAX_RACING POOL SERVER_MEMORY; do echo "$name=${!name:-}"; done
} | vps "cat > febbre/$tag/.env"
vps "cat > febbre/$tag/compose.yml" < prod/compose.yml
tar -c -C ../game server.crt -C ../net-lab server.key | vps "mkdir febbre/$tag/tls && tar -x -C febbre/$tag/tls && chmod 644 febbre/$tag/tls/*" # the container's own user reads them

start "$tag"
if well "$tag"; then
  [ -z "$current" ] || vps "echo $current > febbre/previous"
  # versions older than the previous one, there and here
  keep="-e $tag -e ${current:-$tag}"
  old_images="docker images --format '{{.Repository}}:{{.Tag}}' | grep '^ff-.*:20' | grep -v $keep | xargs docker rmi"
  vps "$old_images; cd febbre && ls -d 20*/ | grep -v $keep | xargs -r rm -r" >/dev/null 2>&1 || true
  bash -c "$old_images" >/dev/null 2>&1 || true
  echo "deployed $tag"
elif [ -n "$current" ]; then
  echo "going back to $current"
  patience=1
  start "$current"
  well "$current" && echo "back on $current"
  exit 1
else
  exit 1
fi
