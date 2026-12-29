# B5. Race rules online

**Goal:** a complete, fair race with up to 16 drivers, decided by the server.

## Steps
1. Grid as `_grid_slot` (slot 0 pole, 5 m apart, 2.2 m either side); humans shuffled by the race seed.
2. `RaceRules` on the server: laps from the track card, checkpoints, gaps, finish, 30 s cut with projected times.
3. Pickups: one bottle per human, placed by the seed.
4. Reset button: stands still mid-road (as `_unstick`), at most once in 5 s.
5. After the flag the car is driven by `RivalBrain` (as `take_over`).
6. Disconnect, takeover, rejoin, spectate on a late join.
7. `RESULTS` and back to the lobby.

## Done when
16 slots with bots and 8 clients at mixed pings end with one classification everywhere; a dropped client
rejoins with its laps; a late joiner spectates, then races.

## Risks
Contact is deliberate, so griefing (parking, reversing) is possible; noted, not solved now.
