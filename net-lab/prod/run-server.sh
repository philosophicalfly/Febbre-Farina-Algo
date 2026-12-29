#!/bin/bash
# Runs one server process per core ("shard"), starts one again that dies or hangs, and on SIGTERM lets
# the running races end before it stops. `run-server.sh healthy` tells whether all of them are well.
set -u
run=${FF_RUN_DIR:?}
shards=${SHARDS:-$(nproc)}
[ "$shards" -le 10 ] || shards=10 # a room code has one digit for it
stuck_after=20 # seconds without a sign of life (server/shards.gd writes one a second)

age() { echo $(( $(date +%s) - $(stat -c %Y "$run/shard-$1.json" 2>/dev/null || echo 0) )); }

if [ "${1:-}" = healthy ]; then
  for ((i = 0; i < shards; i++)); do [ "$(age $i)" -lt "$stuck_after" ] || { echo "shard $i is not well"; exit 1; }; done
  exit 0
fi

# the newest certificate Caddy holds for the domain, with its key beside it
certificate() { find /caddy/caddy/certificates -name "$DOMAIN.crt" -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -1 | cut -d' ' -f2; }

keep_running() {
  local shard=$1 pid
  while [ ! -e "$run/drain" ]; do
    if [ -n "${DOMAIN:-}" ]; then
      until FF_TLS_CERT=$(certificate); [ -n "$FF_TLS_CERT" ]; do
        [ ! -e "$run/drain" ] || return
        [ "$shard" != 0 ] || echo "waiting for the certificate of $DOMAIN"
        sleep 5
      done
      FF_TLS_KEY=${FF_TLS_CERT%.crt}.key
      export FF_TLS_CERT FF_TLS_KEY
    fi
    echo '{}' > "$run/shard-$shard.json"
    godot --headless --path /app -s res://server/server_main.gd -- --shard "$shard" &
    pid=$!
    while kill -0 $pid 2>/dev/null; do
      sleep 1
      if [ "$(age "$shard")" -ge "$stuck_after" ]; then
        echo "shard $shard hangs: starting it again"
        kill -9 $pid
      fi
    done
    wait $pid
    sleep 1
  done
}

rm -f "$run/drain"
trap 'touch "$run/drain"' TERM INT
for ((i = 0; i < shards; i++)); do keep_running $i & done
while [ -n "$(jobs -pr)" ]; do wait; done # a signal ends one `wait`, not the shards
