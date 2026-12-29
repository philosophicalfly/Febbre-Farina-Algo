# 04. Simulation extraction

**Goal:** the driving rules of `scripts/vehicle/arcade_driver.gd` run with no scene tree, and offline play
behaves exactly as before. Names below are as read on 2026-12-24; re-check after merging the publish.

## New classes

| Class | Holds |
|---|---|
| `CarState` (RefCounted) | the numbers below, with `copy_from`, `equals_within` |
| `CarInputFrame` | thr, brk, turn, drift, fire, reset |
| `CarSpec` / `car_specs.gd` | top and accel multipliers per car id |
| `TrackData` | a `Track`, obstacles, checkpoints, closed, grid poses; no meshes |
| `CarSim` (static) | `step(state, input, spec, track_data, tick, dt, events)` |
| `RaceSim` | cars in slot order, obstacle and pickup state, `step(inputs)`, `save()`, `restore()` |

## State: from `ArcadeDriver` to `CarState`

| Now | In CarState | Note |
|---|---|---|
| `_s`, `_lat`, `_v`, `_steer`, `_yaw`, `_shove` | same | |
| `_drifting`, `_drift_t`, `_slip`, `_slip_side` | same | |
| `_crash_t`, `_rolling`, `_crash_side` | same | |
| `_safe_until` (milliseconds) | `safe_left` (ticks) | wall clock removed |
| `nitro`, `nitro_left` | `nitro`, `nitro_ticks` | |
| `car.launch_hold` | `held` | |
| `crashes`, `rolls` | same | statistics |
| `top_mult`, `accel_mult` | from `CarSpec` | bots override |

Presentation stays in `ArcadeDriver` and is derived: `_wobble*` (body rocking, started by a bump event),
`_skid_*`, `_puffs`, flames, smoke, sounds, `_gearbox` (gear and revs do not affect speed), `_publish`.

## Impurities and replacements

| Impurity | Where | Replacement |
|---|---|---|
| `Input.*` reads | `_physics_process`, `_reset_down` | the caller builds a `CarInputFrame` |
| `Time.get_ticks_msec()` | `_obstacles`, `_crash` | the tick counter |
| `randf()` for a dead-centre rear hit | `_bumps` | hash of (race seed, tick, slot) |
| `randf_range` for bottle placement | `_spawn_pickup` | race seed; positions fixed at grid |
| `get_nodes_in_group(GROUP)` order | `_bumps`, `RivalBrain.think` | `RaceSim.cars`, slot order |
| older-instance pairing | `_bumps` | lower slot settles the pair |
| `world.obstacles_near`, `down_until` | `_obstacles` | `TrackData` buckets, state in `RaceSim` |
| `world.knock` (tween) | `_obstacles` | event; `ThemeWorld.knock` stays for the picture |
| `car.impact.emit`, sounds, `CrashFX` | `_crash`, `_knock_fx`, `_snap_pole` | events consumed by presentation |
| `game.post_notice` | `_pickup_check` | event |
| `car.global_transform` for position | `_sync` resync if moved over 1.5 m | state is the truth; a teleport calls `RaceSim.place` |

**Order of work inside one tick** must stay as today: for each car in slot order: brain, move, obstacles,
bumps against later slots, pickup check. Today each driver does all of that before the next one moves.
Changing it to "move all, then collide" would change the handling.

`RivalBrain.setup` and `think` take a `CarState` and the `RaceSim` instead of the driver node, and use a
seeded `RandomNumberGenerator` in place of `randf()` (launch wait, nitro cooldown). It runs on the server
only; clients treat bots like any remote car.

Progress (today `RaceField` searches the nearest road sample from the car's position) is computed in
`RaceSim` directly from `s`. Offline keeps `RaceField`; its crossing and ranking logic is moved into a
node-free `RaceRules` that both use.

## Proof that nothing changed

Before editing, `tests/golden/record.gd` runs the unmodified driver with scripted inputs (straight launch,
full-lock weaving, held drift, nitro, driving into junk and poles, rear-ending and side-swiping a bot) on
the five designed tracks and one fixed Algo Track, writing `s, lat, v, yaw, crash_t` every tick, with the
random seed fixed. After the change `tests/sim/test_parity.gd` must match within 1e-4.

## Cost
`bench_sim.gd` measures microseconds per car step on this machine. The netcode budget (02) assumes
under 8 µs; record the real figure in `RESULTS.md` and apply the partial replay if needed.

**Done when:** parity and determinism pass, and an offline race, a time trial and a split-screen race
play as before. **Risk:** hidden reliance on node order or on `Car` signals; the golden run is the guard.
