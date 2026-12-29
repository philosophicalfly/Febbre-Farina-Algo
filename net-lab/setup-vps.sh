#!/bin/bash
# setup-vps.sh: prepares a fresh Debian or Ubuntu VPS over SSH: Docker, a firewall, automatic security
# updates, swap, and buffers for the game's traffic. May be run again at any time.
set -euo pipefail
cd "$(dirname "$0")"
. ./settings.sh

vps 'bash -s' <<'VPS'
set -euo pipefail
root=; [ "$(id -u)" = 0 ] || root=sudo
export DEBIAN_FRONTEND=noninteractive
. /etc/os-release
case $ID in debian|ubuntu) ;; *) echo "this script knows Debian and Ubuntu, not $ID" >&2; exit 1 ;; esac

$root apt-get update -q
$root apt-get install -yq ca-certificates curl ufw unattended-upgrades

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
echo "ready: $(nproc) cores, $(awk '/MemTotal/ {printf "%.1f GB", $2 / 1e6}' /proc/meminfo) of memory, $(docker --version)"
VPS
