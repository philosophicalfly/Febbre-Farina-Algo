# Acceptance targets

First values, chosen before measuring. A changed target is written here with the reason.

## Feel (netbot metrics)
| Measure | clean | typical (80 ms, 1 %) | far (150 ms, 3 %) |
|---|---|---|---|
| own car error p95 | < 0.05 m | < 0.3 m | < 0.8 m |
| other cars' error p95 | < 0.2 m | < 1.0 m | < 2.0 m |
| corrections over 2 m per minute per client | 0 | < 1 | < 4 |
| cancelled predicted crashes per race | 0 | < 1 | < 3 |
| inputs missing at the server | < 0.1 % | < 0.5 % | < 2 % |

"Error" is the client's predicted state for tick T against the server's state at T.

## Performance
| Measure | Target |
|---|---|
| server tick, one 16-car room, p99 | < 5 ms |
| 16-car rooms per core at 60 % load | measure; 5 or more wanted |
| down per player, 16 cars | < 15 KB/s |
| up per player | < 5 KB/s |
| clock estimate error | < 1 tick at typical, < 3 at far |
| client replay per frame, p99 | < 3 ms |
| on-screen frame rate | within 2 fps of offline |
| START to countdown, track cached | < 5 s |

## Release of this round
Unit and smoke cases pass; the full matrix is recorded; the owner has played the manual list and accepts
the feel. Anything missed is listed in RESULTS.md with its number.
