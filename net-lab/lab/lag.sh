#!/bin/bash
# lag.sh "<netem out>" ["<netem in>"], inside a container that may change its network: spoils eth0 in each
# direction, e.g. lag.sh "delay 40ms 5ms loss 0.5%". One argument counts for both; an empty one clears it.
set -e
tc qdisc del dev eth0 root 2>/dev/null || true
tc qdisc del dev eth0 ingress 2>/dev/null || true
[ -n "$1" ] || exit 0
tc qdisc add dev eth0 root netem $1 limit 20000
ip link show ifb0 >/dev/null 2>&1 || ip link add ifb0 type ifb
ip link set ifb0 up
tc qdisc add dev eth0 handle ffff: ingress
tc filter add dev eth0 parent ffff: protocol all u32 match u32 0 0 action mirred egress redirect dev ifb0
tc qdisc replace dev ifb0 root netem ${2:-$1} limit 20000
