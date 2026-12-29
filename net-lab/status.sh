#!/bin/bash
# status.sh: how the server is: containers, rooms and players, load, disk, certificate, recent trouble.
set -euo pipefail
cd "$(dirname "$0")"
. ./settings.sh
vps 'bash -s' <<'VPS'
cd febbre/current
docker compose ps --format 'table {{.Service}}\t{{.Image}}\t{{.Status}}'
echo; docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'
echo; echo "newest figures of each server process:"
docker compose logs --no-log-prefix --since 1m server 2>/dev/null | grep '"stats"' | tail -"$(docker compose exec -T server sh -c 'ls /run/ff/shard-*.json | wc -l')"
echo; echo "races in the last day: $(docker compose logs --no-log-prefix --since 24h server 2>/dev/null | grep -c '"event":"finish"')"
echo "trouble in the last day:"
docker compose logs --no-log-prefix --since 24h server tracks 2>/dev/null | grep -E 'ERROR|hangs|failed' | sort | uniq -c | sort -rn | head -10
echo; journalctl -qu febbre-traffic -n 20 -o cat 2>/dev/null | grep "this month" | tail -1
df -h / | tail -1
echo "load: $(cut -d' ' -f1-3 /proc/loadavg) on $(nproc) cores"
VPS
echo | openssl s_client -connect "$DOMAIN:443" -servername "$DOMAIN" 2>/dev/null | openssl x509 -noout -enddate 2>/dev/null | sed 's/^notAfter=/certificate good until /' \
  || echo "no answer over HTTPS from $DOMAIN"
