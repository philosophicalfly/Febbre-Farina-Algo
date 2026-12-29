# B4. Ping compensation

**Goal:** the targets of [testing/04](../testing/04-acceptance.md). Design: [02](../02-netcode.md).

## Steps (each measured before the next)
1. Baseline: snapshots applied as they arrive, errors recorded.
2. Lead and margin control on `clock_sync.gd`.
3. Server input ring with margin reporting and miss counting.
4. `net/prediction.gd`: own car, state history, compare, restore, replay.
5. Remote prediction with held inputs (every car in `RaceSim`).
6. Event keys and de-duplication.
7. Visual offset smoothing.
8. `net/net_stats.gd`: prediction error (own, others), corrections over 2 m, cancelled crashes, replay length
   and milliseconds, bytes; netbot writes them to its report.
9. Tune tolerance, margin and decay; record each change and its effect in RESULTS.md.

## Done when
Matrix targets met; two bots pushing head on show the same bump within 2 ticks at 80 ms; replay within
3 ms a frame on this machine.

## Risks
If others' error misses the target under jitter: snapshots at 45 Hz, or blend the held input toward
neutral steering after 150 ms. Choose by measurement.
