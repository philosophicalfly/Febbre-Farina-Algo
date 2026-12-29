#!/bin/bash
# setup-vps.sh: prepares a fresh Debian or Ubuntu VPS over SSH: Docker, a firewall, automatic security
# updates, swap, buffers for the game's traffic, and a stop at TRAFFIC_LIMIT. May be run again at any time.
set -euo pipefail
cd "$(dirname "$0")"
. ./settings.sh

vps "bash -s ${TRAFFIC_LIMIT:-0}" <<'VPS'
set -euo pipefail
traffic_limit=$1
root=; [ "$(id -u)" = 0 ] || root=sudo
export DEBIAN_FRONTEND=noninteractive
. /etc/os-release
case $ID in debian|ubuntu) ;; *) echo "this script knows Debian and Ubuntu, not $ID" >&2; exit 1 ;; esac

$root apt-get update -q
$root apt-get install -yq ca-certificates curl jq ufw unattended-upgrades vnstat

if ! command -v docker >/dev/null; then
  $root install -m 0755 -d /etc/apt/keyrings
  $root curl -fsSL "https://download.docker.com/linux/$ID/gpg" -o /etc/apt/keyrings/docker.asc
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/$ID $VERSION_CODENAME stable" \
    | $root tee /etc/apt/sources.list.d/docker.list >/dev/null
  $root apt-get update -q
  $root apt-get install -yq docker-ce docker-ce-cli containerd.io docker-compose-plugin
fi
$root systemctl enable --now docker
[ -z "$root" ] || $root usermod -aG docker "$USER"

# the firewall: this SSH connection's port, the web, and one game port for each server process
set -- ${SSH_CONNECTION:-x x x 22}
$root ufw allow "$4/tcp" comment SSH
$root ufw allow 80/tcp comment "certificates, web"
$root ufw allow 443 comment web
$root ufw allow 7400:7409/udp comment "Febbre Farina"
$root ufw --force enable

printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' | $root tee /etc/apt/apt.conf.d/20auto-upgrades >/dev/null
printf 'net.core.rmem_max=4194304\nnet.core.wmem_max=4194304\nnet.core.rmem_default=1048576\n' | $root tee /etc/sysctl.d/60-febbre.conf >/dev/null
$root sysctl -q --system

if [ "$(awk '/MemTotal/ {print $2}' /proc/meminfo)" -lt 3000000 ] && [ "$(wc -l < /proc/swaps)" = 1 ]; then
  $root fallocate -l 1G /swapfile && $root chmod 600 /swapfile && $root mkswap -q /swapfile
  grep -q ^/swapfile /etc/fstab || echo '/swapfile none swap sw 0 0' | $root tee -a /etc/fstab >/dev/null
  $root swapon /swapfile
fi
# at the traffic limit the game stops until the next month, because providers charge for more
$root tee /usr/local/bin/febbre-traffic >/dev/null <<'GUARD'
#!/bin/bash
# febbre-traffic <GB>: stops the game once the month's traffic, in and out, reaches the limit; starts it in the next month.
set -euo pipefail
stopped=/var/lib/febbre-traffic-stopped
line=$(ip route show default | grep -oP 'dev \K\S+' | head -1)
used=$(vnstat -i "$line" --json m 1 | jq -e '.interfaces[0].traffic.month[-1] | (.rx + .tx) / 1e9 | floor')
containers() { docker ps -q "$@" --filter label=com.docker.compose.project=febbre; }
echo "$used GB of $1 GB this month"
if [ "$used" -ge "$1" ]; then
  touch "$stopped"
  containers | xargs -r docker stop -t 30
elif [ -e "$stopped" ]; then
  containers -a | xargs -r docker start
  rm "$stopped"
fi
GUARD
$root chmod 755 /usr/local/bin/febbre-traffic
printf '[Service]\nType=oneshot\nExecStart=/usr/local/bin/febbre-traffic %s\n' "$traffic_limit" | $root tee /etc/systemd/system/febbre-traffic.service >/dev/null
printf '[Timer]\nOnCalendar=*:0/5\n[Install]\nWantedBy=timers.target\n' | $root tee /etc/systemd/system/febbre-traffic.timer >/dev/null
$root systemctl daemon-reload
if [ "$traffic_limit" -gt 0 ]; then $root systemctl enable --now febbre-traffic.timer; else $root systemctl disable --now febbre-traffic.timer; fi
echo "ready: $(nproc) cores, $(awk '/MemTotal/ {printf "%.1f GB", $2 / 1e6}' /proc/meminfo) of memory, $(docker --version)"
VPS
