# B8. Deploy package

**Goal:** the same images go to a real box with one script. Design: [08](../08-hosting-aws.md).

## Steps
1. `net-lab/compose.prod.yml` (restart, log rotation, limits, DTLS certificate mount).
2. `net-lab/deploy.sh user@host`: save, load, up, health check, roll back by tag.
3. `tests/healthcheck.gd`.
4. One-page runbook: box, firewall, DNS, certificate, budget alarm, deploy, rollback.
5. Capacity run: add rooms until tick p99 passes 8 ms; write rooms per core to RESULTS and cap rooms.
6. Dry run against the local daemon under another project name.

## Done when
The dry run deploys, passes the health check and rolls back. **No AWS resource is created without the
owner's account and explicit go-ahead.**

## Risks
The lab cannot show real routing or burstable CPU: the first real box is a test, not a launch.
