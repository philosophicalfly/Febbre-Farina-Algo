# B3. Containers and ping lab

**Goal:** one command starts server and clients in containers with a chosen ping, jitter and loss.
Details: [testing/02](../testing/02-containers.md).

## Docker on this box
Official static binaries 29.10.2 and compose v5.8.1 in `/userdata/system/docker/bin`, data in `data/`.
`dockerctl start|stop|status`: mounts cgroup2 on `/sys/fs/cgroup` if missing, starts `dockerd` on its own
socket (`env.sh` sets `DOCKER_HOST`). Not started at boot. While running it adds firewall rules (the
rules from before the first start are saved in `iptables.before`); `stop` also removes `docker0`.
Uninstall: stop, delete the folder.

## Steps
1. `dockerctl`; `docker run --rm hello-world`.
2. `net-lab/Dockerfile` (debian slim, engine copied from the local install, only the server's files).
3. `net-lab/compose.yml`, `lag.sh`, `lagproxy.py`, `run_matrix.sh`.
4. A self-check: a 100 ms setting measures about 100 ms from the clients' own statistics.
5. With B6: a generator image (python slim, numpy, Pillow) and nginx.

## Done when
`net-lab/run_matrix.sh smoke` goes from nothing to PASS.

## Risks
Disk (2.2 GB free after Docker): prune images after tests, stop below 800 MB.
