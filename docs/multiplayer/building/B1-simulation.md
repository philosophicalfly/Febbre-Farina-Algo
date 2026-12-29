# B1. Simulation extraction

**Goal:** `scripts/sim/` runs the game's driving rules headless; offline play is unchanged. Design: [04](../04-simulation.md).

**Before starting:** the other session's publish is on `main`; merge it into `multiplayer`; import the project
(`--headless --path game --import`); re-read `arcade_driver.gd`, `rival_brain.gd`, `race_field.gd`.

## Steps
1. `tests/run_tests.gd`: a small headless runner (`-s`, `--only=`), exit code 1 on failure.
2. `tests/golden/record.gd`: record golden runs with the **unmodified** driver; commit them.
3. `sim/car_state.gd`, `sim/car_input_frame.gd`, `sim/car_specs.gd` (test: equals `Game.CARS`).
4. `sim/track_data.gd`: from the track `.json` + blob, reusing `Track.setup`; obstacle buckets as `ThemeWorld.obstacles_near`.
5. `sim/car_sim.gd`: move, in order, the code of `_physics_process`, `pull_at`, `go_wide`, `understeer`, `_obstacles`, `_crash`, `_snap_pole`, `_unstick`.
6. `sim/race_sim.gd`: slot loop, `_bumps`, pickups, events, `save`/`restore`.
7. `sim/race_rules.gd`: crossings, ranking, gaps, cut, from `RaceField`.
8. `rival_brain.gd` reads `CarState` and `RaceSim`, with seeded dice.
9. `arcade_driver.gd` becomes input and presentation around a `CarSim` step (one `RaceSim` per scene offline).
10. `tests/sim/`: parity, determinism, restore-and-replay equals a straight run, `bench_sim.gd`.

## Done when
- parity within 1e-4 on every golden run; identical states from two runs;
- restore at tick T and replay gives the same state at T+90;
- offline race, time trial, free roam and split screen start and finish (autopilot run);
- step cost recorded in RESULTS.md.

## Risks
The camera, sound and effects read the fields `_publish` sets on `Car`: keep it whole.
