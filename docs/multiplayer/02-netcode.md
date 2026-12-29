# 02. Netcode and ping compensation

**Goal:** your own car answers on the frame you press, other cars are where they really are, and a crash
happens on every screen in the same place. Designed for round trips up to 250 ms.

## Who decides what

| Thing | Decided by | Client may predict |
|---|---|---|
| car movement | server, from each player's inputs | yes, all cars |
| bumps, obstacle hits, spins, rolls | server | yes, with effects |
| nitro bottles taken (each driver has their own) | server | yes; rolled back if refused |
| laps, checkpoints, positions, finish | server | display only |

The client never sends a position. It sends inputs.

## Time

- One clock: the race tick, 90 per second. `GRID` names the tick of GO.
- **Clock sync:** `PING(client_ms)` / `PONG(client_ms, server_tick, fraction)`, 10 quick samples in the
  lobby, then one a second. Keep the lowest-RTT half of the last 16 and average their offsets.
- **Lead:** the client simulates at `server_tick + lead`, so each input arrives just before the server
  needs it. `lead = rtt/2 + margin`.
- **Margin control:** every snapshot says how many ticks early this player's last input arrived
  (`input_margin`). Target 3 ticks, plus up to 9 more when margin variance (jitter) is high. The client
  nudges its clock: one extra sim step or one skipped step, at most once every 15 ticks (under 7 %).
  A jump of more than 45 ticks resynchronises at once.

## Inputs

One input per tick: steer (int8), throttle (4 bit), brake (4 bit), buttons (drift, nitro, reset).
Packets go at 45 Hz and carry the newest 2 ticks plus the previous ones not yet acknowledged, up to 12.
A lost packet therefore costs nothing unless several in a row are lost.

Server, per player: a ring keyed by tick. If tick N is missing when simulated, reuse the last input with
nitro and reset cleared, and count a miss. Inputs for past ticks are dropped; inputs more than 90 ticks
ahead are dropped and counted as abuse.

## Prediction of every car

The client holds a full `RaceSim` and steps all cars each tick:
- own car with its real input,
- every other car (player or bot) with the **last input the server reported for it**, held.

Extrapolating this way covers the whole gap (lead plus snapshot age), about 0.15 to 0.25 s at 150 ms ping.
Nitro is state, so it continues correctly. What cannot be predicted is a change of another driver's mind;
the worst case is a full steering reversal, about 1.5 m sideways over 0.12 s, and it is smoothed.

## Reconciliation

The client keeps a ring of its predicted states for the last 90 ticks. On a snapshot for tick T:

1. Drop it if T is older than the newest applied (unsequenced channel).
2. Compare each car with the stored prediction at T. Tolerances: `s` 0.05 m, `lat` 0.05 m, `v` 0.2 m/s,
   identical crash state.
3. If all match, do nothing. This is the usual case and costs almost nothing.
4. Otherwise restore the server's state at T for **all** cars (partial restores would break pair order)
   and replay ticks T+1 to now with the stored own inputs and the newest remote inputs.

Replay cost bound: 16 cars x 22 ticks = 352 car steps. B1 measures a step; the budget is 3 ms per frame
on the target machine. If over budget: replay only mismatched cars and those within 15 m of them.

## Smoothing

The simulation snaps to the truth; the picture does not. Per car keep a visual offset
`(ds, dlat, dyaw)` = shown position minus simulated position, updated at each correction and decayed
with `offset *= exp(-dt / 0.08)` (about 100 ms to fade). If the offset would exceed 6 m, or a car is
reset by its driver, snap. The offset is applied along the road, so smoothing never cuts a corner.

## Collisions

`RaceSim` runs the current pairwise rules (`_bumps`) in slot order on both sides. Because both predict the
same future, a bump usually shows on screen at the tick the server has it.

- **Effects** (`impact`, sound, sparks, roll) are emitted as events keyed `(tick, slot, other, kind)`.
  Presentation plays a key once; replays do not repeat it. A predicted crash the server denies is not
  replayed backwards: the car is smoothed back, and its spin or roll pose stops.
- **A crash the client did not predict** arrives in the snapshot with `crash_t` already advanced; the
  animation starts from that point.
- **Spins and rolls** are part of the state (`crash_t`, `rolling`, `crash_side`), so late joiners and
  corrections show them correctly.

## Countdown and finish

Cars are held until tick `go_tick`; every side applies that by tick number, so a high-ping player does
not start late. The lobby delays `go_tick` until the slowest ready player has had 4 s of countdown.
The finish slow motion (`Engine.time_scale`) and pausing are off online: the menu opens over a running race.

## Bad connections

| Condition | Behaviour |
|---|---|
| RTT over 250 ms or loss over 8 % | warning icon; stays playable |
| no snapshot for 0.5 s | keep predicting, "connection" notice |
| no snapshot for 3 s | freeze remote cars, try to rejoin |
| replay longer than 45 ticks | skip replay, take the server state |

## Determinism

Not required. Windows clients and a Linux server may differ in the last float bits; snapshots correct it.
What is required: the same code and the same order of operations, so errors stay tiny.

## Done when
The targets of testing/04 are met across testing/03. **Risks:** GDScript replay cost on weak machines;
two predicted crashes disagreeing under high jitter (visible "cancelled crash"; counted as a metric).
