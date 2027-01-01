#!/bin/bash
# Runs SHARDS server processes (one, if it is not set), starts one again that dies or hangs, and on SIGTERM
# lets the running races end before it stops. `run-server.sh healthy` tells whether all of them are well.
set -u
run=${FF_RUN_DIR:?}
shards=${SHARDS:-1}
[ "$shards" -le 10 ] || shards=10 # a room code has one digit for it
stuck_after=20 # seconds without a sign of life (server/shards.gd writes one a second)

age() { echo $(( $(date +%s) - $(stat -c %Y "$run/shard-$1.json" 2>/dev/null || echo 0) )); }

if [ "${1:-}" = healthy ]; then
  for ((i = 0; i < shards; i++)); do [ "$(age $i)" -lt "$stuck_after" ] || { echo "shard $i is not well"; exit 1; }; done
  exit 0
fi

keep_running() {
  local shard=$1 pid
  while [ ! -e "$run/drain" ]; do
    echo '{}' > "$run/shard-$shard.json"
    godot --headless --path /app -s res://server/server_main.gd -- --shard "$shard" &
    pid=$!
    while kill -0 $pid 2>/dev/null; do
      sleep 3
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
