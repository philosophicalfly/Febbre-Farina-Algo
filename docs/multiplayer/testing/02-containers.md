# Container lab

    cd net-lab
    ./images.sh arm64 latest lab server      # or amd64: this machine's processor
    python3 lab/lab.py                       # clean, typical, far: 3 minutes
    python3 lab/lab.py matrix events attack  # everything: about 25 minutes
    python3 lab/soak.py --minutes 60

Each case is a Compose project of its own, so several run at once: a server (built like the public one), a web server for
the tracks, and up to three groups of players, each group in a container with its own bad network. The players are
`tests/netbot.gd`: the game's own connection code with an AI at the wheel. Results: `net-lab/out/<case>/`.

**The network** is spoilt inside each player's container (`lab/lag.sh`): `tc netem` on what leaves, and through an `ifb` device on
what arrives, half of the delay each way. The host needs nothing but Docker.

**The game window:** `lab/lagproxy.py --listen 7500 --to 127.0.0.1:7400 --rtt 100 --jitter 10 --loss 1`, then start the game with
`--server 127.0.0.1:7500`. `tests/online_smoke.gd` drives the window by itself and takes pictures.

**Capacity:** `tests/capacity.gd` finds how many full races one core carries.
