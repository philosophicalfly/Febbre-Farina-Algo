# 08. Hosting on AWS

> Written before the launch work, as a comparison of costs. Any VPS will do; the steps are in [runbook.md](runbook.md).

**Goal:** the smallest bill that still plays well, with a clear way to grow. Nothing is created until the
owner provides the account and says go.

## Start: one box in São Paulo

Lightsail $12/month (2 GB, 2 vCPU, 1.5 TB transfer counting both directions there; see 00). It runs two
containers for shards, one for the generator, one nginx. Static IP, firewall open for UDP 7400-7401,
TCP 80 and 443, SSH only from the owner's address.

## What it can carry (estimates to replace with measurements)

| Resource | Per player racing | 1.5 TB / 2 vCPU allows |
|---|---|---|
| race traffic, both ways | about 56 MB an hour | about 26 000 player-hours a month |
| track download | about 12 MB per new track | why tracks move to CloudFront |
| CPU | unknown until the capacity test | |

At 26 000 player-hours, the box averages 36 players around the clock; CPU or evening peaks will bind
first. Burstable vCPUs drop to a baseline under sustained load: the real-host test must run long enough
(over an hour) to show it.

## Growth

| Step | When | Monthly |
|---|---|---|
| 1 box in São Paulo | launch tests | $12 |
| track files on S3 + CloudFront | public release | about $0 up to 1 TB |
| bigger box or second box | tick time p99 over 8 ms at peak | $24 to $44 each |
| US box, EU box | players there | $12+ each |
| generator on its own box | it affects tick times | $7 to $12 |

Above the transfer allowance, outbound is billed per GB (São Paulo rate not confirmed). Set an AWS
budget alarm before anything else.

## Deploy, update, roll back

`net-lab/deploy.sh user@host`: build images locally, `docker save | ssh docker load`, write the compose
file, `docker compose up -d`, run the health check. Images are tagged with the commit; rollback starts
the previous tag. Updating: drain (05), start the new one. A protocol or sim change needs client and
server released together.

## Monitoring
The `stats` log lines, `docker stats`, Lightsail's CPU and transfer graphs and alarms (CPU burst
capacity, transfer over 70 %). Add a metrics stack only when these stop being enough.

## Before launch
Real box test from Brazilian home and mobile connections; DDoS note in 09; decide the domain.
