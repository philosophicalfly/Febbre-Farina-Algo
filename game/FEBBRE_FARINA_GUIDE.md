# Febbre Farina: guide for AIs and maintainers

A red, loud, 90s-style arcade racer for Batocera (Intel HD 620, 1280x720), built on an MIT-licensed
Godot rally project (credit in `LICENSE`; keep it). This file and the code are the only
documentation: how each part works and how to rebuild and test it. The World Tour mode has its own
specification in `../docs/world_tour/ENGINE.md` and one file per track.

## 0. Owner's rules (do not break these)
- Red and racy. Any place, colour or culture that suits a track may appear.
- The name is Febbre Farina everywhere. No tagline listing terrains or track counts.
- Cars must look like the real ones: compare front **and** rear with several photos, proportions
  and lamp sizes included.
- Arcade driving: no turning round, no reversing, road plus about four car widths only.
- 60 fps **without lowering resolution** in Low and Medium (split too); High may go down to 30.
  Nothing behind the camera is drawn.
- No whitish light, flash, screen bloom or colour grading: colours and light are the same in every
  preset and never change on screen. Film grain, speed lines and the blur of speed are fine (filters
  only). Drawn glow is allowed (owner, 27 Dec 2026): faint, soft, in the lamp's own colour, never white.
  Warm sunlight in the air is allowed too (owner, 28 Dec 2026): orange, strongest at golden hour, never white.
- Nothing may block the drivable area; roadside junk slows, spins or rolls you but never stops you.
- A big yellow diamond stands 40-120 m before every harsh turn (tighter than 80 m, or turning 130 degrees or more): left, right,
  U-turn left, U-turn right (`turn_signs` in `build_tracks.py`). Test: `python3 tests/tools/test_signs.py`.
- One-way roads of 3 or 4 lanes: a whole sector is one or the other, 15 m or 19 m wide, and it changes only
  at a sector line, edges running diagonally. **One or two really hard curves per lap** (designed and Algo),
  which need braking or the drift button; every other bend can be held with the wheel.
- **The car never drifts on its own**, only while the drift button is held.
- UI red, never orange. Selection outlines run parallel to what they surround (same lean, inner corner smaller).
- First place in a race must be possible but not easy.
- Test by actually running the game, repeatedly, before saying something works.
- Only stop processes you started. Never launch while the game is already running.

## 1. Where things are
| What | Path |
|---|---|
| Game (Godot project) | `/userdata/roms/ports/FebbreFarina/game` |
| Engine (Godot 4.7.2, run from source, "mobile" renderer, physics 90 Hz) | `../engine/` |
| Ports launcher | `/userdata/roms/ports/Febbre Farina.sh` (+ `.sh.keys`: hotkey+start quits) |
| Log | `/userdata/roms/ports/FebbreFarina/febbrefarina.log` |
| Save | `/userdata/system/.local/share/godot/app_userdata/Febbre Farina/febbre_farina.cfg` |
| Tools outside the game (Blender 4.2.9, photo refs `refs_front/` `refs_rear/`, Python venv, scripts) | `/userdata/system/febbre-farina-tools/` |
| Backups (older versions of the game and of edited files) | `/userdata/system/febbre-farina-backups/` |
| Git repository | `git@github.com:philosophicalfly/Febbre-Farina-Algo.git`, working copy `/userdata/system/febbre-farina-algo-repo` (never edit there; a clone, so that `publish.py` can push). Everything before 28 December 2026 are in the old repository, `Febbre-Farina`, which nothing uses any more |

**Publishing changes:** Batocera has no `git`. Run
`/userdata/system/febbre-farina-tools/venv/bin/python /userdata/system/febbre-farina-tools/publish.py "message"`:
it copies the game into the working copy, commits and pushes (dulwich, deploy key
`/userdata/system/.ssh/febbre_farina_github`). Push only when the owner asks.

**Ports trap:** never leave a `.sh` file in any subfolder of `/userdata/roms/ports/<game>`.
Batocera then shows a folder instead of the launcher.

After adding or changing assets:
`engine/Godot_v4.7.2-stable_linux.x86_64 --headless --path game --import`

Python build tools need numpy, scipy, soundfile, pyloudnorm and Pillow:
`/userdata/system/febbre-farina-tools/venv/bin/python`, plus `ffmpeg`. Run them from `game/`.

## 2. Code map
| File | Role |
|---|---|
| `scripts/vehicle/arcade_driver.gd` | **The** driving model, for player and rivals: speed, steering, gears, revs, boost, flames, crashes, pickup |
| `scripts/ai/driver_style.gd` | How each rival drives, by name |
| `scripts/ai/rival_brain.gd` | Works a rival's controls (throttle, brake, steer, drift, nitro) |
| `scripts/ai/pace_bot.gd` | Only the menu/title car now, plus `flatten()` (rival mesh merge) and `blob_shadow()` |
| `scripts/world/theme_world.gd` | Loads a baked track, culls blocks and junk, knocks junk, builds the boost bottle |
| `scripts/main.gd` | Spawns the player and the rivals, sets each car's stats |
| `scripts/autoload/game.gd` | Tracks and medals, cars and their colours, rivals, settings, input map |
| `scripts/camera/chase_camera.gd` | The one chase camera, look back |
| `scripts/ui/screens/hud.gd`, `widgets/minimap.gd` | In-race screen layout |
| `scripts/vehicle/car_audio.gd`, `scripts/autoload/sound.gd` | Engine sound, mix levels |
| `scripts/ui/screens/title_screen.gd` | Press Start, main menu |
| `scripts/ui/screens/garage_panel.gd`, `widgets/car_selector.gd`, `widgets/paint_tabs.gd` | Garage: car and colour |
| `scripts/game/split_view.gd` | Split screen for 2 to 4 and its HUDs |
| `widgets/track_card.gd`, `widgets/track_backdrop.gd` | The one track card of both menus; the scene behind that follows the selected track |
| `scripts/game/split_layout.gd` | Split screen geometry: views, cuts, HUD and panel areas |
| `scripts/ui/widgets/race_board.gd` | Diagonal split: track name, players, full standings |
| `scripts/ui/widgets/track_map.gd` | Diagonal split: whole circuit with every car |
| `scripts/ui/screens/split_pick.gd` | Car selection for 2 to 4 players |
| `scripts/game/race_field.gd` | Positions, laps, the 8th-car cut, estimated times |
| `scripts/fx/crash_fx.gd` | Crash debris, sparks and tyre marks |
| `scripts/fx/car_fx.gd`, `shaders/dust.gdshader`, `tools/febbre/build_puffs.py` | Dust and clods off the rear wheels: drawn clouds in the ground's colour, `THROWN` says how much and how large on each surface |
| `scripts/fx/post_fx.gd`, `shaders/post_grade.gdshader` | Filter overlay: grain, speed lines, letterbox, fade |
| `scripts/game/quality.gd`, `scripts/world/high_detail.gd` | Low / Medium / High presets, High-only grass and stones |
| `scripts/world/painted_sky.gd`, `tools/febbre/build_sky.py`, `tools/build/sky_bake.gd` | The sky, drawn flat: sun or crescent moon, stars, cel clouds (clear, fair, cloudy, night) and two rows of mountains per theme. It is seen through the same lens as the road: a lens of its own made it slide faster than the land in front of it. A track may name its `weather` in its json; without it the id picks one |
| `scripts/world/falls.gd`, `scripts/world/plumes.gd` | Falling water and rising smoke: drawn by the game at the places the track's builder wrote down |
| `scripts/world/sun_air.gd`, `scripts/world/sun_shafts.gd` | Warm haze towards the sun and shafts of light where a house or tree cuts it; strength and colour per sky |
| `scripts/world/rain_fx.gd`, `scripts/world/view_feed.gd`, `scripts/fx/lens_rain.gd` | Rain: drops round every camera, bursts on ground and cars, drops on the lens |
| `scripts/ui/ui_theme.gd` | The only source of menu colours, text sizes, fonts and the focus outline |
| `scripts/camera/cine_camera.gd` | Menu, intro, finish and garage cameras |
| `scripts/ui/screens/time_attack_panel.gd` | Quick Play: type and track (the car comes after) |

The player's car is frozen (no tyre physics) and carried along the road by `ArcadeDriver`. Older
files such as `car.gd`, `drivetrain.gd` and `tyre_model.gd` do not drive it; `car.external_drive`
is set. Do not tune handling there.

## 3. Driving and physics (`arcade_driver.gd`)
- **`PACE` 1.2:** the car covers road 20 % faster than the speedometer says (owner's wish: feels
  fast, dials unchanged). `_v`, gears and revs are speedometer values; distance, `linear_velocity`
  and wheel spin are multiplied by `PACE`. All speeds below are speedometer values.
- Top speed `TOP` 66 m/s (238 km/h), nitro 87 m/s (~317), each times the car's `top`.
- **Acceleration is a logistic (S) curve** of speed over time (owner's wish): `pull_at()` with
  `RISE` 0.55 and `RISE_FROM` 0.15, times the car's `accel`. About 11 s to flat out. Nitro 30 m/s².
- Off the throttle it loses 6 m/s²; brakes 34 m/s². Off the tarmac speed is capped at 46 m/s.
- **No driving help** (owner's wish). Hands off, the car runs straight on and goes wide in a bend
  (`go_wide`: `v²·curvature·WIDE`, at most `WIDE_MAX` 11 m/s). Holding the wheel into the bend
  cancels that completely, so a car being steered into a bend **never slides the other way**.
  The wheel moves the car at `SIDE` 11 m/s, times `GRIP_STEER` 0.85 when not drifting (`scripts/sim/car_sim.gd`). Do not add auto-aim, kerb clamps or reduced steering.
- **Hard corners** (radius under `HARD_FROM` 80 m, full by `HARD_FULL` 68 m): `understeer()` pushes
  wide even with the wheel held, when `v²·curvature` passes `GRIP_LIMIT` 64 (`DRIFT_LIMIT` 120
  while drifting). In a 60 m corner: brake below about 185 km/h shown, or drift. Gentler bends are
  never affected.
- **Drift** (Mario Kart style, owner's wish) only while the button is held: the button alone skids
  straight and eases the speed down, never more than `DRIFT_LOSS` 15 % under the speed it started at; the first left or right **locks** that side until the button is released
  (`drift_dir`, also sent online). The opposite arrow only widens the arc. Tyre marks, smoke and
  noise follow the slide, not the button.
  `DRIFT_BITE` 1.48 and `SLIDE` 5.4: the car turns about as hard as with grip while sliding
  sideways (owner asked twice for less turn and more slide). It stands `DRIFT_ANGLE` 34° across the road, and
  the angle and the extra steering take `DRIFT_IN` 0.4 s to build up (owner, 1 Jan 2027).
- **The camera leans** at most 3 degrees, a little more in a drift, and only in a hard corner while the player steers into it
  (owner's wish): to the left it rolls counterclockwise (`chase_camera.gd`). Each split view has its own.
- **One-player HUD** (owner's layout): track/round top left, time/lap and then position (numbers
  only) top right, sector times top centre, map bottom left with boost on its right, rev counter
  bottom right with speed on its left. Every item keeps the same margin (`hud.gd: EDGE`). The cards
  on the right lean the other way (HUD only); the sector cards are leaning cuts (rounded squares were
  tried and rejected by the owner). Horizontal and
  vertical split use this same HUD, scaled; the diagonal layout and 3-4 players keep their own.
- **Corners cost very little:** at most `CORNER_LOSS` 4 % of top speed. The owner rejected scrub,
  slope speed changes and hard coasting (tried and reverted on 24 Dec 2026).
- The nose turns at most `MAX_YAW` 26°.
- Lateral limit: half road width + `VERGE` 6.9 m.

### Gears and revs
- Six gears. `GEARS` holds each gear's top as a share of the car's top speed, so **6th reaches
  `SHIFT_RPM` 7000 flat out**; nitro pushes to 7800.
- One gear at a time.
- Braking or coasting **in a bend** can kick down up to two gears. Otherwise downshift below 90 % of
  the lower gear's top.
- Uphill the revs sag and downhill they rise: `SLOPE_RPM` 4500 per unit of grade, max ±600.

### After the race
The results come with one tip (`ui/widgets/tip_card.gd`): a red TIP header, a picture of the thing itself and
two lines. Drawn at random; none comes twice before all have been seen. The pictures in `assets/ui/tips/` are
taken from the game, the rev counter and the cup are drawn live. A changed rule needs its tip changed.

### Start revs (players only, `CarSim.rev`)
On the grid the throttle revs the engine up to the limiter (9200, cutting back to 8800). At GO, 5000 to
8000 rpm (the green arc) is a free boost as long as any other (3 s), shown as a fourth bottle beside the
other three while it lasts (`ArcadeDriver.bottle_shown`); below is a plain start, above spins the tyres.

### Boost
A boost makes a fast car faster (`CarSim.boost_at`): `NITRO_PUSH` 30 m/s² at full speed, but up to three quarters of it a car
has only its engine's pull. So nobody passes the field from a standstill or after a crash.
The player sees only the word **boost** and plain red bottles (never NOS, nitro or turbo); the code still
says `nitro`. Players start with 3 charges, 3 s each. Two bottles lie on every road, in the
same places for all players (`CarSim.bottle_spots`, drawn anew each race). **Each player can take both**: a
bottle taken is gone for that player alone (`CarState.bottles_away`, and a render layer per split-screen
view) and back 6 s later. The check covers the whole stretch driven each tick, 3.2 m to
each side, so speed cannot skip over it. Three HUD bottles always show (spent ones faint, the one in use glows); extra ones widen the card and
leave when used (`nos_gauge.gd`).
Flames come from each model's real tailpipes: `"exhaust"` in `Game.CARS`. A new or remodelled car
needs that entry (`build_italians.py` prints `EXHAUST x y z` for each pipe).

### Drift and smoke
See §3. Smoke, on tarmac only (loose ground throws dust instead): one particle stream per rear wheel with cel-shaded cloud sprites (`_build_smoke`),
thrown back and between the wheels more than sideways.

### Speech bubbles (`game/bubbles.gd`, `bubble_view.gd`)
Small white cartoon bubbles with black text, English only; size follows distance and position follows
the car's interpolated transform. The balloon goes up and to the side, towards the middle of the picture; the side is chosen once and kept while it is up (2.64 s). Rivals shout one at a time; the player's car talks now and then.
Six rivals (`Game.STARS`) are always the six strongest, in random order.

### Race end, points, sectors
Points 25-18-15-12-9-7-5-2 (`Game.POINTS`), the rest 0; there is no sprint. At the flag the camera
stays on the line, the car drives away, `widgets/celebration.gd` plays, then the results. Championship:
race result, Next, standings, next race; after the last one `widgets/podium.gd` (trophies only, no
real podium: owner's wish). Equal points share a trophy and a height; no confetti anywhere (owner's wish). Quick race: results, Continue, back to the track grid. Sectors
(`widgets/sector_strip.gd`, times in `game/race_field.gd`): purple best of all, green own best,
yellow slower; they stay 10 s after the lap. The race's first sector is
timed from the start line, so the back of the grid pays nothing for its place. A race can therefore be lost
with all three best sectors: the metres to the line count in the race and in no sector.
On a road with two ends a finished car goes back to the start before the built road runs out: the
player's own behind a fade, any other just leaves the picture. It is then a ghost that touches nothing
(offline only; online has no drive-on ending).

## 4. Rivals (`rival_brain.gd`, `game.gd`: `RIVAL_TEAMS`, `rival_field()`)
- **They start in the wrong order** (owner's wish): slowest on pole, fastest at the back, so they have to pass each other to
  finish in the order of their strength. No rubber band.
- **The field comes apart bit by bit** (`RivalBrain._pace`, owner's wish): all leave at the pace of the strongest (`even`), a
  little more or less for a quick or a slow starter (`WARM`). Then they drop off it one by one, the weakest first, over `FADE`
  of the race: the player passes them one at a time. Good and bad spells (`SPELL`) make neighbours change places. All of it
  goes by the share of the race driven, so it is the same for every length, offline and online.
- **They follow the player's car** (`CarSpecs.rival_pace`), its top speed and its pull: no car wins by itself. `FOLLOW` is a
  little over 1, because a fast car gains more from the same driving.
- **They go a little faster the shorter the lap** (`RivalBrain.LAP_WORTH`): every race is about 8 km, but each lap has
  two more bottles for the player. It goes by the length of the lap, so it also holds online, where the owner sets the laps.
- **The strongest drive the fastest cars** that the amethysts allow (`CarSpecs.bot_grid`), give or take a few places.
- **Everybody has the good start** (owner's wish): each rival leaves the line in the green like a good player and boosts on for
  `OFF_THE_LINE`; most keep one boost for later, so a good start keeps the player's place and a bad one loses some. The styles show after it.
- **Everyone has a way of driving** (`driver_style.gd`), which comes from the name and is the same in every race; it is not
  how fast they are. It says how late they brake (who brakes early is faster on the straights), how far inside and how soon
  they turn in, where they drive on a straight, how boldly they pass and how closely they follow, whether they cover their
  side, how often they get a hard corner wrong (more so when followed), how readily they drift, and how fast they
  react. The six regulars are written by hand (`KNOWN`), the others are drawn from their name.
- **A boost needs a reason:** each driver has two habits of `Boost` (all its boosts at the start, out of a hard corner, to pass, in answer to
  being passed, saved for the end). Three at the start as the player has, and one a lap at a
  place of each one's own: never on the finish line, where they once all boosted together.
- What a brain decides by chance depends on its seed and the place on the road (`_luck`), not on dice thrown as it goes:
  so the server and every player's machine decide alike. One that takes over late works out the lap (`under_way`).
- To pass, a rival picks the side with more room and stays there until it is by, never in a hard corner.
- Fifteen rivals (16 cars), same `ArcadeDriver`. Laps come from the track (`Game.laps_of(id)`).
- **Grid** (`Game.starting_order`, owner's wish): the first race has the players last and the rivals slowest
  first with a little luck. After that, in a championship and in the World Tour, the last race's finish is turned
  round, the winner last. A quick race always has the first kind. A race that is left changes nothing.
- **Caps fall with strength** (owner's wish); pull and launch are the same for all.
  `Bots.DIFFICULTY` gives each level its strongest and weakest cap; the cap falls in a straight line, rounded to
  whole percents with a little luck each race, so neighbours sometimes tie and fight for the place.
  Aims, measured with `tests/bench_rivals.gd` on all 63 World Tour roads, whatever the car: on Easy a good driver wins three
  in four; on Normal a good driver wins about one in four and is mostly on the podium; on Hard a good driver does not win, the
  best stand-in ("ace", who won every race before) wins about one in five, and gets the amethyst about one time in ten when it
  saves boosts for it ("gems"). No road may be one that the ace never wins. Run it again after any change to cars, rivals or roads. It also
  counts the most rivals on 40 m of road, and how many boosts fall together or right after the line.
- Names are Italian, drawn from `assets/names_it.json` (200 men, 200 women, 198 surnames): fifteen per
  championship and fifteen for the whole World Tour (saved with each as `roster`; name, team, car and strength stay
  together), and fifteen per single race.
- Ending (`race_field.gd`): when the 8th car (`CUT`) finishes the race is over for everyone and the
  others get estimated times from the distance left. Results show only when every human has
  finished, or at that cut. Finished player cars are driven on by AI.
- One in the player's own car and paint takes the next paint. Their wheels turn in the shader
  (`inc/wheels.gdshaderinc`, hubs stored by `PaceBot.flatten`), in the ice too.
- Cars collide (`Car.car_contacts`): the car behind slows and the one ahead is pushed; side hits
  push both apart. Rivals try to steer round each other.
- They steer into bends, brake for hard corners and, with enough skill, drift through them. Braking
  ends their boost (a player's boost ignores the brake), so a boost cannot carry them off a corner.

## 5. Tracks
Every track is generated on the player's machine (§5b, `docs/GENERATOR.md`) or belongs to the World Tour
(`docs/world_tour/ENGINE.md`). No other track is shipped.

`tools/febbre/`: `build_tracks.py` (road, signs, mesh blocks), `roads.py` and `surfaces.py` (road types), `scenery.py`
(land), `bridges.py`, `placer.py` (what stands where), `assets.py` (the reusable things), `skies.py`, `vibes.py`,
`models.py` (reads `models/`; some shapes come from Sakura Rally's low-poly models, MIT).
Test: `python3 tests/tools/test_models.py`.

### Track previews (`<id>.view`, `tools/febbre/preview.py`, `widgets/track_views.gd`)
The scene behind the cards is not the whole track (1-3 million vertices, which took up to a second to
unpack): it is the first 800 m, with only what is big enough to be seen from there, stored ready for
the graphics chip (positions, RGBA8 colours, shader `track_raw.gdshader`). A tab's previews are all
loaded ahead, so changing card costs nothing. `algo_tracks.py` writes one with every track; a missing
one is made when first asked for.

## 5b. Algo Tracks (`tools/febbre/algo_tracks.py`)

Circuits generated on the player's machine by rules and seeded dice (the first Python with numpy and Pillow that
`AlgoLib.python()` finds; no network, no AI). `docs/GENERATOR.md` explains every step. The game starts the script, shows its progress file on the loading
screen and loads the result from `user://algo/` (about 11 MB a track).

**All tracks are circuits** (`TYPES`, `plans`), each race about 8.1 km: two long laps (4.05 km), three laps (2.7 km), four short laps (2.0 km) and a long figure eight (2 laps,
crossing on a bridge). Track cards carry `laps` and `open`.

**Design** (`circuit.py`): a road is a sentence of corner words ("s900 closingR s120 hairpinL stack6R"). Each generated lap
draws one of 14 characters in `CHARACTERS`, with its own share of straight, longest straight, number of hard corners, height and
words; the World Tour's sentences are written by hand (`world/tracks_a.py`, `tracks_b.py`). `settle` solves lengths and radii
so that the loop closes.

**Tunnels** always have a mountain over them in the sector's colours, following the road (`mound()`).

**Then:** height profile (slopes up to 12 % on a mountain), bridges and tunnels, a start straight, and a **vibe** (`vibes.py`): one sky
and three scenes. A set of ten has ten vibes, and those seen lately come last. At most a third are by night.
Test: `python3 tests/tools/test_vibes.py`.

**Guarantee** (`check`): before writing, every track is measured: length, bend radius, slope, no two
road stretches overlapping (bridge clearance), no scenery triangle in the drivable space, land just
under the road everywhere. A failure draws it again with new dice.

**In the game:** `scripts/world/algo_lib.gd` (files, saved list, pruning, starting the generator),
`ui/screens/cup_screen.gd` (the championship page, over the menu scene: five cards in a row,
map only, the five scenes taking turns behind; leaving it drops the run), `ui/widgets/name_entry.gd` (saving from the results
card). Undriven tracks from an older generator are replaced first (`AlgoLib.up_to_date`; raise `VERSION` there and in `algo_tracks.py` together). A track raced to the finish and not saved is deleted at once (`AlgoLib.vanish`). Tool runs (`-s`) use `user://algo_test/`.

**Background building** (`track_forge.gd`): keeps a shelf of two unraced tracks of each style (ten), from game
start, in menus and races; a raced track is replaced by one of the same style. The script runs at idle priority on a
budget of cores that the game writes to a file (`_pace`). While nobody drives, from the flag on: one core for each track it
may build at once (`AlgoLib.jobs`: the cores less one, one for each 3 GB of memory, at most 10), whatever the frame rate.
In a race: at most 0.8 of a core (20 % of the machine), less when fps drops under 58 (28 on high quality). With no
unraced track ready it never goes below 0.35 (about 9 %, costs a race about 6 fps at 1080p); otherwise down to 0.05.
The first tracks of a set take the budget first, so in a race they are still built one after another. When the game or the generator ends, its processes end
too (on macOS the generator finishes its set if the game is killed). **REGEN**, at the bottom of Options in the menu, deletes all generated tracks
(saved ones stay), their records and the championship on them, and builds ten new ones (`Game.regenerate_tracks`).

**The C part** (`tools/febbre/native`, called through `fast.py`): the loops over
triangles and land (`mesh.c`) and the packing (`libdeflate`, MIT). `native/bin` holds the libraries for macOS, Linux and
Windows; `native/build.sh` builds them all on any machine. Python does the same without them (`FEBBRE_NATIVE=0`), only slower.
**These rules stand in both languages, so change both, then run `native/build.sh`**; `test_generator.py` fails when they disagree:
- `mesh.c`: `bt.daylight`, `Soup.blocks`, `as_drawn`, `intrusions`, `beside_road`, `mesh_grid`, `Placer.clear`, `Placer.add`, `in_view`

**Testing after a change:** generate many tracks (`algo_tracks.py --out DIR --seed N --count 5`,
many seeds), run `python3 tests/tools/test_generator.py` (fast parts equal the plain ones, `--jobs` changes nothing) and
`python3 tests/tools/test_scenery.py` (no window off its wall, no building inside another
or above the ground), look at the card pictures, then drive them in the game.

## 6. Cars
Twenty-four Italian cars, one list (`Game.CARS`), a row per `engine` in the car picker
(`widgets/car_selector.gd` sorts each row by `top`, slowest first; the list itself keeps its order,
because online messages name a car by its index).

The **8 CYL row is a faster class** (`CarSpecs.V8_FROM` on) and the **12+ CYL row the fastest** (`V12_FROM` on; its `engine`
is `v12` for all six, and the Dermoro's own V16 sound is named in its scene). Whatever the players drive, every rival's cap follows
the fastest of their cars (`CarSpecs.rival_pace`), offline and online (§4). The first two rows are
close together: keep the best within 2 % of the next.
After a change run `tests/bench_rivals.gd -- --car ID` for the row's slowest and fastest car.

| id | car | engine | factory colour |
|---|---|---|---|
| fido_cupola | Fido Cupola | 5 cyl | blue |
| elfa_gvt | Elfa GVT | V6 | red |
| fido_bravata | Fido Bravata HT | 5 cyl | silver |
| lanza_cappa | Lanza Cappa Coupé | 5 cyl | blue |
| fido_maretta | Fido Maretta Weekend Turbo (wagon) | 5 cyl | dark red |
| elfa_561 | Elfa 561 | 5 cyl | red |
| rino_ginevra | Rino Ginevra | V6 | orange red |
| mascherati_merat | Mascherati Merat S | V6 | red |
| elfa_gvt6 | Elfa GVT6 | V6 | silver |
| mascherati_racer | Mascherati Racer | V6 | red |
| elfa_zs | Elfa ZS | V6 | red |
| lanza_256 | Lanza 256 | V8 | dark red |
| mascherati_catorode | Mascherati Catorode | V8 | dark blue |
| mascherati_nordi | Mascherati Nordi | V8 | red |
| tomatti_tiger | Tomatti Tiger | V8 | orange |
| cavallari_f535 | Cavallari F535 | V8 | yellow |
| bizarro_2000 | Bizarro 2000 (open) | V8 | red |
| cavallari_f04 | Cavallari F04 | V8 | red |
| cavallari_256 | Cavallari 256 | flat 12 | red |
| lataura_devil | Lataura Devil | V12 | purple |
| dermoro_16 | Dermoro 16 | V16 | red |
| zago_rexo | Zago Rexo | V12 | teal |
| pago_vento | Pago Vento | V12 | silver |
| buggio_100 | Buggio 100 | V12 | yellow |

Each `Game.CARS` entry has: `engine`, `paints` (its own six colours, launch colours first), `top`, `accel` (multipliers,
0.94 to 1.1; the same numbers in `sim/car_specs.gd`), `exhaust`, `scene`, `stats` (garage bars only, one scale for all cars). Colour 0 is the
factory paint; the rivals and the garage pictures wear it. The colours have no names in the game: they
are slanted tabs over the car row (`widgets/paint_tabs.gd`). Materials named `Paint` / `Paint2` get recoloured.

### Models
- **Number plates** read FEBBRE or FARINA (picked at random per car) in the logo's lettering and colours
  on dark grey: the models carry a blank black-rimmed `Plate` face at each end and
  `scripts/fx/car_plates.gd` lays `assets/textures/plates/*.png` (from `tools/febbre/build_plates.py`)
  over it. Blender renders (garage cards, box art) use `tools/febbre/plate_render.py`.
- Every car is modelled from photos of the real one, seen from all sides. The Fido Cupola's front is
  measured on the factory drawing: clear lamp covers on the bonnet, one slim slot with a lamp and an
  indicator at each end, a row of nine vents under the plate. The Elfa GVT's front is measured too.
- Interiors come from `tools/febbre/italian_interior.py`: `hollow` opens the body under the cabin,
  `cut_windows` cuts the side windows, `fittings` adds seats, dashboard and wheel in a style of the
  car's own. The seats' colour (`Seat`) is picked at random per car in `car_look.gd`. No wipers.
  The headrests are `LOW`, so that the driver is seen from behind.
- **Somebody drives every car, in races only** (`scripts/vehicle/pilot.gd`, models from `tools/febbre/build_drivers.py`): a man
  and a woman with a skeleton each, in a jacket, a racing suit or a polo shirt, of several skin tones, hair colours and cuts.
  `pilot_pose.gd` seats them in any car, turns its `SteeringWheel` with their hands, sways them, and turns the head to where the
  road goes (`Car.gaze`). A rival looks like their name and stays the same through a championship; players are drawn at random
  each race. Hair moves on a spring: lightly in a closed car, streaming in the open Bizarro, the only car with long ponytails.
  The look (`shaders/pilot.gdshader`, `pilot_ink.gdshader`): flat colours with sharp edges, dark folds and ink round them, all
  computed from the sculpture.
- Window panes use the material `Window` (`shaders/car_glass.gdshader`: dark, see-through, reflecting
  the sky). `Glass` is only for smoked lamp covers.
- Black dividing lines are slim: `LINE` 0.6 and `FRAME` 0.019 in `build_italians.py`.
- Models are generated, all in metres: `tools/febbre/italian_specs.py` (the shape and every
  detail of each car), `italian_shapes.py` (lamp, grille, plate outlines), `build_italians.py`
  (the builder) and `italian_wheels.py`.
- Each car has its own end profiles (`nose`, `tail`, `sweep_f/r`); the body loft is pressed
  against them, so there is a real face for the lamps. `wing`, `waist`, `shoulder`, `step`, `tuck`,
  `flare` and `plan` give each car its own flanks; every key is listed at the top of
  `italian_specs.py`. Body facets are kept simple; the detail is in the parts: shallow solids
  `(points, material, depth, mirrored)` in head-on metres.
- `round` gives a car one smooth front: bonnet, nose and flanks are three surfaces joined by true arcs
  (`Shape.outside`), and the front of the mesh is moved onto them (`Shape.mould`). Without it a fold runs over the
  lamps. Used by most cars. Round off lamp outlines with `soft()`. Renders named
  `*_clay.png` show the bare metal: check them for dents.
- `cut_side` presses a duct into both flanks. `sails` lets the rear pillars run on beside a sunken engine lid
  (F535, Tiger). `open` leaves only the windscreen and opens the cockpit, `humps` adds the fairings behind the seats (Bizarro).
  `crest` raises the front wings over the bonnet without a fold, `bubbles` makes a double-bubble roof, `visor` blackens the front
  pillars (Rexo), `mirror_at` puts the mirrors on stalks (Rexo, Vento, Buggio). A `wing_rear` path that starts off the centre line makes two wings (Vento).
- `cut_front` / `cut_rear` cut real openings (grilles, intakes). A part that lies wholly inside one is
  measured from the opening's floor, any other part from the body.
- Lamps that turn a corner go in `front_wrap` / `rear_wrap`: there x runs along the body from the
  centre line, so they keep their shape on the flank.
- A part drawn over a frame needs a larger `depth` than the frame, or it is hidden.
- The build **stops** with `[placement]` if a front or rear part lands on the bonnet or boot.
  Vents that belong there go in `top_parts`; lamps there need `bonnet_lamps=True` (Cupola).
  `--draft` only reports such parts and skips the `_hi` models.
- When a tailpipe moves, copy the `EXHAUST` lines of the build into `exhaust` in `game.gd`.
- Side lines, shut lines and bumper strips (`lines`, `seams`, `bands`) are solids that follow the
  body, so they do not sink into it. Car `.glb.import` files have `meshes/generate_lods=false`;
  keep it, or Godot simplifies the lamps and lines away.
- Rebuild and render: `bash /userdata/system/febbre-farina-tools/scripts/cars.sh [ids]`; compare
  the renders in `renders/` with photos (`refs_2026-12/`): `dev-tools/carcompare.py` puts both on one
  sheet per car. Then import, thumbnails, import.
- Wheels are **grey slim slicks** (owner's wish): one rim grey for all cars (`RIM_GREY`), tyre
  `TYRE_W` 0.19 with a low sidewall; the face is scaled by `RIM_GROW`/`RIM_NARROW` in `car_kit.py`.
- Each car has its **factory wheel design** (`wheel=` in `italian_specs.py`, drawn by `spokes()` in
  `italian_wheels.py`): swirl, teledial, petal, vpairs, curved, rings, twins, campag, slots, seven,
  zs, bolted, broad, sevenarm, pairs. The cap and bolts are part of each design.
- The body is raised over the wheel arches where the bonnet line is lower (`section()`, `arch_z`);
  side lines stop at the arches.
- Windows and glass must show no holes: `scripts/gaps.py` (Blender, magenta background) then
  `scripts/gapsheet.py`, for the normal and the `_hi` ids.
- Model contract: Blender Z up, front +Y; specs are drawn on axles Y +1.27 / -1.28 and the finished car
  is fitted to its real `wheelbase` (physics keeps 1.27 / 1.28); track ±0.78, wheel radius 0.33;
  nodes `Body`, `Wheel_FL/FR/RL/RR`, `Caliper_*`. No badges, emblems or lettering on any car (owner's wish).

- The frame round the glass and the shut lines are matte black strips of one width (`FRAME` in
  `build_italians.py`, material `Trim`). In `car_look.gd` match `trim` **before** `rim` ("trim"
  contains "rim", which made the frames shine). Paint has a faint tinted sheen.
  Every car in the race, player 2's included, goes through `CarLook.apply`.

### Adding a car
1. Add it to `italian_specs.py`, build it (`--import` afterwards).
2. Copy a `scenes/car/car_*.tscn`, change `model_path`, `engine_sound`, the drivetrain name.
3. Add a `Game.CARS` entry (all the fields above).
4. `sim/car_specs.gd` (same order, added at the end), `P.CARS` and `P.RULES` (`net/protocol.gd`), the wheel in `SHOWN_SPIN` (`car.gd`).
5. `tools/febbre/build_drivers.py`: it also writes where the driver of each car sits.
6. Silhouettes of the screen transitions: `tools/febbre/car_shapes_blender.py`.
7. Thumbnail: without a window, `tools/febbre/car_thumbs_blender.py`; or the in-game look, **windowed, not headless**:
   `godot --path game --resolution 640x360 -s res://tools/build/car_thumbs.gd -- <id>`, then import.

Cars are chosen everywhere with `widgets/car_selector.gd`: one endless carousel per engine,
one row in view, the next ones only a faded edge above or below; long names shrink to fit.
Each car has a `drive` (FWD/RWD/AWD) used by the garage dynamometer and car info only.

### Locked cars
The last five V8s and then the last five of the 12+ CYL row are locked, in the order of `sim/car_specs.gd`: every third amethyst of the World Tour opens one. A locked
car is never shown in a garage (owner's wish): it is a black shape, in the list and in the workshop, with the amethysts it still takes
on it, and has no name, figures or colours (`Game.shown_name`, `GarageView._black`). The bots drive every open car and the next locked one (`CarSpecs.bot_cars`); online
the room owner's amethysts count. Options > Developer > Cars opens them all or goes back to what was earned. Resetting
the World Tour takes the amethysts, and so locks them again.

## 7. Sound
### Engines
`tools/febbre/build_engines.py` (on `tools/audio/synth_engine.py`) builds `i4, i5, v6, i6, v8, v10`
into `assets/audio/engine/<key>/`. `level()` gives all six the same loudness (-13 LUFS); keep it.
A new engine needs: an entry there, and one in `ENGINE_SETS` (`car_audio.gd`).
`tools/febbre/build_big_engines.py` builds `v12` and `v16` on its own, as loud as the `v10`. The synthesiser under the older six
(`tools/audio/`) is not in the repository: their sound files cannot be built again.
There is no engine choice in Options: each car uses the `engine_sound` of its scene.

Volume also eases with revs: 100 % at 0 rpm to 85 % at 8000 (`REV_QUIET`, not a user setting).

### Music and effects
- Apex Fever is hand-composed in `tools/febbre/apex_fever.py` (E minor, 152 BPM, its own bass pattern and
  form, last lap a tone up), on the same instruments; `build_music.py` builds it too.
- Neon Horizon is hand-composed in `tools/febbre/neon_horizon.py` (F# minor, 130 BPM), between Midnight
  Highway and Rising Speed; it took the place of Canyon Charge.
- `tools/febbre/build_music.py` (run with the venv Python): seven selectable MP3 songs (the seventh, Rising Speed, is the owner's guitar tune,
  written bar by bar in 4/4 at 140 BPM, on the same synths, in `tools/febbre/rising_speed.py`), menu and
  results music, `nitro.wav`, `crash.wav`, `hit.wav`, and `stingers/finish.wav`, an original 16-bit
  winner's fanfare with arpeggios. A song is a row in `SONGS`. **Kick drum only: no clap or snare**
  (owner's wish). `LIFT` raises every song by that many semitones.
- Form of a `SONGS` entry (88 bars, every one over 2 minutes): intro 4, verse 8, chorus 8, verse 8,
  chorus 8, bass break 8, chorus 8, then bridge 8 (half-time kick), verse 8, second bass break 8, chorus 8 and
  outro 4, which ends on the home chord so the loop back to the intro is natural. The second half draws
  from its own random generator, so changing it leaves the first half as it is. The `menu` and `results`
  lengths are also recorded in `assets/audio/music/music.json`.
- The menus always play Midnight Highway (the slowest). The other six are shuffled for the races and none
  repeats until all have played (`sound.gd: _next_race_song`). The Radio screen (`radio_screen.gd`) plays
  any of them.
- The results music waits for the fanfare (`main.gd`, end of `_on_session_finished`).
- `tools/febbre/build_audio.py`: menu clicks, other stingers, wind beds.
- All volume sliders default to **100 %**. Mix trims are `BUS_TRIM_DB` in `sound.gd`.

## 8. Screen, camera, controls
- Every menu has its title top right and its Back button top left (owner's wish). Screen
  transitions: see below.
- One-player HUD: track name top left with the NOS bottles under it (more grow to the right),
  **speed top centre** (same top margin as the cards), timer top right with the position card
  under it, map bottom left, rev counter bottom right.
- Split HUD (`split_view.gd`): horizontal and vertical use the one-player HUD per view. In the diagonal layout the corner triangles,
  race board and circuit map stand on **solid black with no lines or borders** (owner's wish). In the diagonal layout P1's row
  reads rev lamps and gear, speed, NOS, and P2's NOS, speed, rev lamps and gear, so the big card sits in
  the wide end of each triangle. Speed streaks per
  half are wedges (`game/speed_lines.gd`), much cheaper than a second full-screen shader.
- One camera, close behind and above the car; it cannot be changed. Its tilt is
  fixed (`chase_camera.gd`, `view_pitch_deg`), car low on screen. For the sense of speed the FOV opens 66 → 84 by 260 km/h (more on nitro), the camera comes
  `speed_closer` nearer and shakes lightly above 180; streaks start at 90 (`PostFX.streaks`).
- Panels and menu cards are near-black, 90 % opaque (10 % see-through, every one), no border, in the "Coupé cut": `UITheme.cut()` (leaning
  shape, two corners sharp, two rounded). Use it for any new card or button.
- The minimap draws its road in two batched calls and shows at most `MOST` 800 m: a line at a time cost
  frames on the 8 km road with two maps.
- Minimap: heading always up, the map turns; you in the middle, a yellow dot for the leader (second
  place if you lead), pinned to the rim when out of view. Zoom is the `0.44` factor in `_load()`.

| Action | Keyboard | Pad (position; Nintendo name / PlayStation name) |
|---|---|---|
| Accelerate | W, up | RT, or bottom button (B / X) |
| Brake | S, down | LB (L1) |
| Steer | A D, arrows | left stick, d-pad left and right |
| Boost | Space, N, E | left button (Y / square), RB |
| Drift (hold) | Shift | LT (L2) |
| Look back (hold) | B | top button (X / triangle) |
| Car back to the middle, stopped | R | Select, each player their own |
| Pause | Esc, P | Start |

D-pad up and down do nothing while driving. In menus L1 / R1 change tabs.
With no pad, player 2 drifts with `.` and looks back with `/`.

Input actions are defined in code (`_setup_input_map` in `game.gd`), not in `project.godot`.

Menu pages fade out with tweens: anything faded on leave must be reset in `enter()`, or it vanishes
on the second visit (this happened to the track cards).

### Transitions
- All are minimalist, **red on black** (owner's wish: never yellow).
- The wipe (`shaders/ui/ink_wipe.gdshader`) is a racetrack seen from above, with new bends each time.
- The finish (`ui/widgets/celebration.gd`): the player's car shoots up the screen and lays the stripe the
  trophy lands on. Then three garage cars pull three black lanes over the picture. It must be fully black at
  `COVER_AT`, when the camera changes.
- The silhouettes (`assets/ui/cars/shapes`) come from `tools/febbre/car_shapes_blender.py`. Run it again after a
  car's model changes, and for a new car.
- Speed lines show in every preset, Low included, one player and two.

## 9. Flow and modes
- Boot: title with a Press Start prompt; the camera rides behind the Cupola's right side, looking
  diagonally down the road, car mid-height (`cine_camera.gd`, `_diagonal`).
- **Split screen for 2 to 4** (picker on the Multiplayer page). Two players choose one of three layouts;
  three or four take quarters, and with three the fourth quarter has the standings and map. Controls come
  from `Game.player_sources()`: a pad each, and short of pads player 1 uses WASD and one more the arrows.
  Split views cut the camera's far distance. All 16-car races run physics at `main.RACE_TICKS` 60.
- Menu: World Tour, Championship, Quick Play, Online, Garage, Radio, Options, Quit. The first three ask for the number of
  players first (`ui/widgets/player_cards.gd`). Quick Play for one then asks race or time trial; then comes a track
  grid with tabs Generated / World Tour (every track raced once, `world_tour.played`) / Saved
  (`ui/screens/time_attack_panel.gd`), generated ones the oldest first.
- Online: `scripts/net/` (client), `server/` (server), `scripts/sim/` (rules both share), `net-lab/` (deploy, builds, test lab).
  After a change in `scripts/sim/`, `track.gd` or a World Tour track, `tests/net/test_rules.gd` names the new `P.RULES`; server and
  game must then be released together. Going live and updating: `docs/multiplayer/runbook.md`.
- Text is Titillium Web (OFL): `titillium_bold.ttf`, and `titillium_title.ttf` for titles (Black slanted 11°,
  7.5 % larger, line height set). Take colours and sizes from `UITheme`, never by hand. The selected item
  has one steady red outline (`focus_ring.gd`, `FOCUS_LINE`).
- Car screen: comes **after** the track choice and is shared with the Garage. Left / right: car
  (carousel); up / down: the 5 or 6 cylinder row; L1 / R1 (Q / E): colour (split screen: the arrows
  player uses comma / full stop). The garage is a workshop with its own 3D world
  (`ui/widgets/garage_view.gd`, built when a garage is first opened, not at the start): the car on a dynamometer (with a ramp behind it) with its driven wheels turning, four full
  walls, no writing on them. The camera starts at the car's front corner (`HOME`, owner's wish) and the **right stick moves it** round the shop. On a built-in graphics chip over 900
  lines (`Quality.big_for_chip`) it drops its lamps and anti-aliasing to hold 60. The room is one mesh
  (`shaders/workshop.gdshader`: a vertex colour's alpha says what a thing is made of). The mirror in the floor, the car's
  shadow, the light in the air and the ink lines are for Medium and High, not for small rooms or built-in chips. Two or more players choose side by side (`split_pick.gd`).
  The radio (`radio_screen.gd`) is a dark grey 90s car stereo. Every light on it is the
  display's amber, no green, blue or red (owner's wish).
- Multiplayer: track, then both cars. The two-player layout is an Options row, "2 players" (setting
  `split_layout`):
  - `horizontal` (default): P1 on top. The views are very wide, so their cameras use
    `ChaseCamera.lens` (0.78): less height seen, same bottom edge, so the car is never cut off.
  - `vertical`: P1 on the left.
  - `optimized` ("Diagonal" on screen): two 16:10 views (0.6 x 2/3 of the screen) cut by a diagonal, drawn from
    SubViewports at the window's own pixels through `Polygon2D`s. P1's speed, gear and NOS sit in
    the top left triangle, P2's in the bottom right one; top right is the race board, bottom left
    the circuit map. P1 is red, P2 yellow.

  In every layout the two SubViewports render at the window's own pixels (not the 1920-wide
  canvas units) and are shown through `Polygon2D`s: that keeps about 59 fps on Low and Medium.
  Speed streaks (`speed_lines.gd`) are drawn inside each view.
  Geometry lives in `split_layout.gd`; after changing it check that every row still fits its area
  at 16:9, 16:10, 4:3 and ultrawide.
- Controls in split screen: P1 pad 1 and keyboard, P2 pad 2. With one pad P1 uses the keyboard
  and P2 the pad; with none P1 uses WASD and P2 the arrows (`Game.share_pads`). The split view is
  built under the loading wipe; rematch and Next map stay two-player.
  A player who finishes keeps a view held at the line, under their own red band with their place, while the AI drives the car on.
  Any pad pauses and works the menus; driving stays with each player's own. Each view listens for itself, and every
  player's car has the full sound of its own engine.
- Options: one card, tabs Game / Developer (L1 / R1, Q / E).
- Race modes are `race`, `time_trial`. An unknown mode id stalls in the intro.

## 10. Performance and art
Tracks are baked, vertex-lit blocks; blocks behind the camera or past the fog are hidden. Rivals
are one mesh each. Presets (`game/quality.gd`): Low has no shadows; Medium has short sun shadows;
High has longer ones (`shaders/track_lit.gdshader`, darkening only), embossed rock faces,
and `world/high_detail.gd` (grass, stones). The painted sky is the same in every preset. Edge smoothing of
the ink lines: SMAA in High, FXAA in Medium, none in Low or on a built-in chip. Measured: Low and Medium 60,
High about 42, split screen 60 in Low and Medium and about 36 in High. Split Medium turns the sun
shadows off (drawn once per view, they cost it the 60). `_end_split` removes the old split view from
the tree at once; leaving it to `queue_free` drew a third view in every later two-player race
(41 fps). The High figures were not re-measured after the 24 Dec 2026 track and drift changes.
**At 1080p on a built-in graphics chip** (the laptop; measured 25 Dec 2026, before the painted sky): Medium
turns anti-aliasing and sun shadows off (`Quality.big_medium`), and split screen also drops the ink outlines. Low and Medium hold 60
in every view, four players included; the track list drops to about 57 while a new scene loads.
What costs most: per-car work each tick (roadside junk is looked up in buckets) and the split HUDs
(the rev counter caches its face: redrawn whole, two of them cost split Medium the 60). Re-measure
after changes.

Opening: the game starts with `scenes/daleo.tscn` (`scripts/ui/screens/daleo.gd`), the maker's logo on black. Behind it
the game and the opening load in threads and get ready; it stays 3 s or as long as that takes, and a button skips it only
once all is ready. The engine's boot picture is its first moment (`tools/build/daleo_boot.gd`, needs a window: run it again
when the logo's pose or light changes). `--join` goes straight to the game.
Then `scripts/ui/screens/splash.gd` (3 s, any button skips; tests go without) plays
`splash_chase.gd`, a small 3D scene of its own with the game's cars, nobody in them (owner's wish), on a sunset coast road: four shots, the last of which
comes to rest as the title picture, where the logo lands. `tools/build/splash_art.gd` (needs a window) builds the coast
(`assets/ui/splash/coast.res`) and, from the last moment of the opening,
the loading picture (`assets/ui/splash.png`). Run the tool again when one of its cars or the last shot changes.
The Race and Time Trial cards of Quick Play (`scripts/ui/widgets/mode_art.gd`) run live on the same coast
(`widgets/coast_stage.gd`, `widgets/cruise.gd`): calm shots through a long lens, level and without shake (owner's wish).
Then `python3 tools/febbre/build_art.py [gameplay.png]` writes the logo and
`/userdata/roms/ports/images/febbre-farina-{cover,logo,screenshot}.png`.
Change the gamelist through EmulationStation, not by editing while it runs:
`curl -X POST http://127.0.0.1:1234/addgames/ports --data-binary @entry.xml`, then `/reloadgames`.

### Light, shade and shine
- **Shade map** (`tools/febbre/shade_map.py` -> `<id>_shade.gz` -> `world/shade_map.gd`, `inc/shade_map.gdshaderinc`):
  top-down, 1.5 m a texel: how much sky and sun reach the ground, where water lies, the floor's height (so roofs and
  decks are not shaded by what is under them) and the lamps beside a night road. Built with the track; a track without
  one (an older save, or one downloaded online: only the four race files travel) is drawn without. Rebuilding it
  leaves the mesh files and the golden runs alone. Test: `tests/tools/test_shade_map.py` (C and Python give the same bytes).
- Every preset: the shade map, sky light on walls (`world/sky_light.gd`, nine spherical harmonics), pooled paint and
  light through leaves and snow (`inc/land.gdshaderinc`), the soft car shadow (`car_shadow.gdshader`).
- Medium and High: road bumps lit by the sun, loose ground that does not repeat, mirrors in puddles, ice and lakes
  (`inc/reflect.gdshaderinc`: sky, mountains, sun path, lamp streaks; `world/live_lights.gd` sends the
  nearest 8 lamps), snow glints, puddles and rings in the rain, blur from 160 km/h (`fx/post_fx.gd`; not a built-in chip
  drawing a big picture).
- Every preset: the cars in the ice (`fx/car_mirror.gd`, `inc/car_mirror.gdshaderinc`): each car's merged mesh a
  second time, flipped through the road and laid on it. Two passes, depth then colour; the coarse copies of the
  mesh keep it to about 60,000 triangles with four cars near.
- Sunlight in the air (`world/sun_air.gd`): in every preset the haze towards the sun takes its colour
  (`inc/sun_air.gdshaderinc`); Medium and High add shafts (`world/sun_shafts.gd`):
  one quad follows every line of sight in 9 or 16 steps and asks the shade map where the sun reaches it, so they stand
  only where something really cuts the light. None under cloud, in rain, at night or in tunnels, nor on a built-in chip
  drawing a big picture. Measured on an M4 Pro at 1080p, High: about 1.7 ms.
- Rain (`world/rain_fx.gd`): the drops wrap round each camera in the vertex shader and stretch along their motion past it, so no
  speed outruns them; Medium and High add bursts on the ground and on the cars. `view_feed.gd` tells the shaders where each
  camera is, how fast it goes and whether a tunnel's roof covers it. Drops on the lens (`fx/lens_rain.gd`) need the
  same preset as the blur and are drawn after it: both read the screen, which Godot copies once for a canvas.
- Falling water and smoke are not in the baked land: a model marks them (`Mesh.falls`, `Mesh.plumes` in `world/kit.py`),
  the placer writes them to the track's json, and `waterfall.gdshader` and `plume.gdshader` move them.
- Night: the air round each lamp (`lamp_air.gdshader`, one draw) and the car's headlights (`headlight.gdshader`).
- Measured on an Apple M4 Pro with `tools/febbre/world/frametime.gd`: no preset slower than before. **Not measured
  on the HD 620.**

### Things that are easy to break
- `tools/febbre/build_italians.py` writes two models per car: `<id>.glb` and `<id>_hi.glb` (about
  twice the triangles). `main.gd: _detail` gives the finer one to the player only in High with one
  player; rivals and split screen keep the normal ones. Run the importer after rebuilding.
- After the flag `sound.gd: _fade_after_finish` silences the Engine and World buses while the
  cars drive on behind the results (their noise made a rumble). Note that `AudioEffectRecord`
  records before the bus volume, so check the bus dB, not a bus recording.
- A shader uniform must not share its name with a function (`light`, `vertex`, `fragment`): it broke the High preset's roads
  and nothing headless compiles shaders. Test: `tests/ui/test_shaders.gd`. After changing one, look at a track in High
  (`shots.gd -- <dir> high wt_br_1`).
- **A road shader that fails to compile draws grey, untextured streets.** `road.gdshaderinc` includes three more
  files: a name declared in two of them is enough. Look for `SHADER ERROR` in the output of `shots.gd`.
- Dust must stay low, beside the car and out of the lens: it keeps `CARRIED` of the car's speed and dies before the
  chase camera; the shader thins what comes between the camera and the car. No loose triangles.
- One world serves every race: `ThemeWorld.select_route` only changes the track. Whatever is added to the world in a race
  must go there. `tests/ui/test_wheel_fx.gd` compares a used world with a fresh one.
- Buildings stand with their doorstep level with the land in front (`Placer.build`), walls going down behind. Do not place
  them by the lowest ground under them: on a slope that buries the front.
- The land meets the verge at the verge's own height, banked bends included, and stays level for `scenery.FLAT` metres
  before it may fall to a sea or a drop. Lower than that, the road looks like a dam through the landscape.
- `tools/febbre/world/draws.json` pins the draw each World Tour road came from: a change of the land must not change the
  roads, which records and ghosts were driven on. A player's machine builds exactly that draw.
- A waterfall is a whole hillside (`waters.py: waterfall`), never a pillar of rock with water on it: about as deep as it is high.
  Test: `tests/tools/test_moving.py`.
- No rock hangs in the air with a tree on top (owner's wish): Sky Islands and Heaven have hills with trees (`knoll`).
- A row of arches needs a straight road (`Items.straightest`); Kyoto's gates stand 4 m apart, as at Fushimi Inari.
- No pale overlays: the pause backdrop dims to near black, the far mountains are solid tones.

## 11. Testing
`tests/run_tests.gd -- all` and `tests/offline_smoke.gd` (headless) first. Then run the real game with
a temporary driver script and delete it afterwards:
- `extends SceneTree`, load `res://scenes/main.tscn`, then send `InputEventAction`s, call
  `Game.request_start(map, mode)` / `Game.request_split(map)` / `Game.request_menu()`, save screenshots with
  `root.get_texture().get_image()`. Run it with `-s res://path.gd`.
- To drive the player's car automatically: give its `ArcadeDriver` a `RivalBrain`
  (`var b := RivalBrain.new(); b.skill = 1.0; b.setup(d); d.brain = b`).
- A `-s` driver script does not read or write the save. `--fixed-fps 60` (with `--headless`, or `--disable-vsync`)
  runs it as fast as the machine can, with the same physics.
- Cover: every track in time trial and race, every car, menus back and forth many times, championship and
  split screen, including after quitting a race (all five cup cards visible), pause and settings, crashes, fps >= 60,
  no `SCRIPT ERROR` in the output.
- A ready-made driver (real key and pad events, corner tests, race autopilot, fps) is in
  `/userdata/system/febbre-farina-tools/testdrive/` (`bash sc.sh <command file> <log>`, absolute paths).
- Finish by launching through `Febbre Farina.sh`.

Gamepad feel and how things sound can only be judged by the owner.

**Start lights** (`ui/screens/race_intro.gd`): five red lamps come on one by one over the three seconds, then
vanish on the start and "GO!" flashes on the right, in every player's view. No 3-2-1 numbers (owner's
wish).

## World Tour: rebuild and test

From `game/`, with a Python that has numpy and Pillow:

- The game ships only each track's road, roadside list, checkpoints, card and map (`assets/world/tracks`). The scenery
  is built on the player's machine into `user://world/v<WORLD_BUILD>/` (`scripts/world/world_forge.gd`).
- After a change to a recipe, a model or the builder: raise `WORLD_BUILD` in `scripts/world/algo_lib.gd`, so that
  players' machines build again.
- Shipped files: `python3 tools/febbre/world/build_world.py [--only 1.1,8.1]`, then
  record the golden runs again (`tests/golden/record.gd`; its driver steers in the 1/127 steps the server receives) and rewrite the documents (`tools/febbre/world/docs.py`).
- Globe: `python3 -I tools/febbre/world/build_globe.py <Natural Earth countries geojson>`.
- Race every track with the AI: `godot --headless --path . --fixed-fps 60 -s res://tools/febbre/world/drive.gd`.
- Look at what was built: `godot --path . -s res://tools/febbre/world/shots.gd -- <out dir> [items] [low|high] [ids]`.
- Time a frame per preset: `godot --path . -s res://tools/febbre/world/frametime.gd -- <ids>`.
