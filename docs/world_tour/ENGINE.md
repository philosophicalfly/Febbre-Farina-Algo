# World Tour engine: specification

World Tour is a game mode: 21 countries on a drawn globe, 3 races in each, unlocked one country at a
time. This file specifies the mode and the machinery. Each track has its own file in `tracks/`; the
shared parts are listed in `ASSETS.md`. All paths are under `game/`.

## 1. Decisions

| Topic | Decision |
|---|---|
| Players | 1 to 4, local. The best human result counts; progress is shared |
| Antarctica | A normal country, opened by distance like any other |
| Rivals | Same difficulty in every country: the one chosen in Options (easy, normal, hard) |
| Tracks | Shipped prebuilt and compressed |
| Surfaces | Any that suits the place. Loose ones (dirt, sand, gravel, grass, snow, ice) throw bits and are 15 % harder to handle |
| Assets | Python makers, painted in Blender, stored as `.npz` |
| Road | Steeper hills and narrower road than other modes, point-to-point allowed, nothing on the road |
| Length | About 8.1 km of racing |
| Trophies | Gray locked, blue open, then bronze, silver or gold (the worst of the three medals) |

## 2. Menu and flow

`scripts/ui/screens/title_screen.gd`: "World Tour" is the first hub item, above Championship.

```
hub > World Tour > players (1-4) > globe > country (3 race cards) > car > race > results
results > country                (normal case)
results > globe                  (this race leaves all 3 of the country gold)
results > "New country" dialog   (a country opens): OK | OK, go there
```

Back / Esc goes one level up on every screen. The car step reuses the garage (1 player) and the
split-screen pick (2 to 4 players).

## 3. Globe

`scripts/ui/screens/world_screen.gd` and `scripts/ui/widgets/globe.gd`.

- `tools/febbre/world/build_globe.py` turns Natural Earth country shapes (public domain) into equirectangular
  pictures in `assets/world/`: `earth.png` (a cartoon planet: rounded land, flat colours, a few big drawings), `ids.png` (which race country each
  point lies in), `clouds.png`, and `globe.json` (per race country: name, trophy point, reach).
- The widget wraps them on one smooth sphere. The selected country is lit in gold with a white outline.
- Each open race country has a map pin with the cup of the track cards (`ui/widgets/trophy.gd`), each locked
  one a padlock, drawn over the globe; the selected one is larger, and points at a small country from above.
- A dotted line joins the opened countries in order; a plane flies its newest leg.
- Under the globe a card names the country and shows the medal of each race.
- A country whose three races each have an amethyst has one in its cup.

Pin and cup colours (`Trophy.METALS`): open blue, then bronze, silver and gold.

### Controls

- Arrows, d-pad and left stick pick the next trophy in that direction. Candidates are compared on
  screen as if the globe were unrolled around the current one: bearing and great-circle distance.
  `score = distance * (1 + 2.5 * (angle off the pressed direction / 90 deg)^2)`; only candidates
  within 80 degrees of the direction count. If none does, the cone widens to 135 degrees.
- A test proves every trophy is reachable from every other with the four directions alone.
- Stick: dead zone 0.5, one step per push, repeats after 0.4 s every 0.18 s while held.
- Mouse: click a trophy to select, click again to enter, drag to turn the globe.
- L1 / R1 (Q / E): previous / next open country in unlock order.
- Accept on an open country zooms in (0.6 s). On a locked one the trophy shakes and a line says
  which country opens next.

## 4. Rules

`scripts/world_tour/world_tour.gd`, no engine state, fully unit tested.

1. Brazil is open at the start.
2. A race's result is the best finishing place ever reached by any human in it.
3. A country is **complete** when 2 of its 3 races are won, or all 3 are finished in the top 3.
4. The first time a country completes, one country opens: the locked country nearest to it by
   great-circle distance. Improving results later opens nothing more.
5. Medal per race: 1st gold, 2nd silver, 3rd bronze, otherwise none.
6. Country trophy: shown once complete, the worst medal among races that have one.
7. A race can be replayed any number of times.
8. A country raced while "open all" is on counts when it opens for real: if it already qualifies it is
   complete at once, and the next one opens too, so progress can never stall.

Unlock order that follows from rule 4 when countries are completed as they open: Brazil, Bolivia,
Argentina, Antarctica, Namibia, Egypt, Jordan, Turkey, Montenegro, Italy, Morocco, Iceland, Norway,
Kyrgyzstan, China, Vietnam, Japan, Australia, New Zealand, Mexico, United States.

If the player completes an older country later, rule 4 applies from that country.

### Save

Section `world_tour` of `user://febbre_farina.cfg`: `best` (race id to place), `open` (country codes,
in the order opened), `complete` (country codes). The "open all" switch is the setting
`world_open_all`.

### Settings

"World Tour: Earned / All open" in Options. On: every country can be entered. Off: exactly
the earned progress is back, because `open` is never changed by the toggle. Races run while everything
is open still record their results.

"Progress: Reset / Complete" (developer options, asked first). Reset empties the progress, as on a new
save. Complete gives every race a random medal and some gold ones an amethyst, so every country is open
and complete. Neither touches lap records or the toggle above.

## 5. Surfaces

Per sector. Each has a road colour and pattern (baked by the generator) and maps to one of the
engine's sound and dust families.

| Surface | Family | Look |
|---|---|---|
| asphalt, wet_asphalt | tarmac | dark, wet one darker and bluer |
| cobbles, brick, stone_slab, marble | tarmac | joints in a regular pattern |
| wood, metal | tarmac | planks or grating across the road |
| concrete | tarmac | pale slabs with expansion joints |
| gravel, lava_gravel | gravel | speckled |
| dirt, red_dirt, mud, ash | dirt | ruts along the wheel lines |
| sand, wet_sand, salt | sand | soft ripples; salt has hexagons |
| grass | grass | two wheel tracks in grass |
| snow, ice | snow, ice use dirt / tarmac sounds | snow with ruts; ice pale blue |

## 6. Assets

`tools/febbre/world/`:

| File | Content |
|---|---|
| `kit.py`, `lib.py` | shapes and how a model is put together from makers |
| `plants.py`, `animals.py`, `buildings.py`, `structures.py`, `monuments.py`, ... | the makers, by family |
| `landmarks*.py`, `showpieces.py`, `settings.py` | landmarks with their own makers |
| `recipe.py`, `tracks_a.py`, `tracks_b.py` | the 63 tracks: the road in words, sectors, surfaces, items and where they stand |
| `make_assets.py` | run inside Blender: builds and paints every model, near, far and very far, and draws contact sheets |
| `build_world.py` | builds tracks from recipes |
| `docs.py` | writes the track files and `ASSETS.md` |

- **Reusable** models: `../models/kit/<name>.npz`, listed in `../assets.py` with a job and tags. The random
  generator places only these.
- **World Tour only** (landmarks and local things): `../models/tracks/<track>/<id>.npz`. Used by that track only.
- A model has at most 10,000 triangles near the road, and all copies of one item together at most 40,000 on a track.

### Placement

| Mode | Meaning |
|---|---|
| `row` | along the sector every N metres, on one side or both |
| `scatter` | N copies at random within a distance band |
| `mark` | a landmark at a set point of the sector, facing the road |
| `far` | a backdrop hundreds of metres off |
| `arch` | spans the road; its opening is scaled to clear the road and verges |
| `strip` | a flat ground pattern beside the road |

Things that are built (houses, landmarks, walls, stalls) stand with their front level with the land there: their walls are
carried down where the land falls away, and their backs dug in at most 1 m where it rises. Plants, rocks and animals stand on the
middle of their ground, boats on the water they are in.

Nothing but `arch` legs may be inside 7 m of the road edge, and those stay outside it too. Every
build is checked; a track with scenery in the drivable space is not written.

## 7. Generator

`build_world.py` uses the road, land, bridge and tunnel code of `algo_tracks.py` and
`build_tracks.py`. The recipe supplies the road, hills, widths, the three sector
looks, surfaces, sky and placements. The road is written out, one sentence of corner words a sector (`circuit.py`), after
the real one: eleven hairpins in a stack for Trollstigen, a flat straight of over a kilometre and one brutal corner for Uyuni. The seed is fixed per track, so a build repeats exactly.

World Tour limits (other modes keep theirs): grade up to 14 %, width from two lanes' worth (10.8 m) to five (24 m).

### Track files

The game ships `assets/world/tracks/<id>.json` (card, road line, roadside objects, checkpoints), `.road.gz` (road
samples), `_top.png` and `_route.json`: what the race is made of, the same on every machine and on the server.

The scenery (`<id>.scene.json`, `.bin.gz`, `.view`) is built on the player's machine with
`build_world.py --out`, into `user://world/v<WORLD_BUILD>/`, one process a track. It repeats the draw recorded in
`draws.json`. `scripts/world/world_forge.gd` keeps ahead of the player: what is waited for, the open countries,
then the next one to open. A block is float positions and four bytes of colour a vertex, gzip compressed; about
11 MB a track, 700 MB for all 63. The game loads them in `scripts/world/theme_world.gd`.

## 8. Racing

- A World Tour race is the normal race: 15 rivals, collisions, 3 sectors. Loops run 3 laps of about
  2.7 km; point-to-point runs once over about 8.1 km.
- `Game.request_world_race(track_id, players)` sets `world_race`; `notify_finished` records the best
  human place from the classification and emits what changed.
- Online play is unchanged.

After the finish of a point-to-point road the last stretch repeats for ever, dressed like the rest, so the race
never ends at a wall.

## 9. Production and review, one track at a time

1. Assets of the track are built; its contact sheet is looked at; faults fixed.
2. The track is built; automatic checks run (length, bends, grade, no overlap, nothing on the road,
   land under the road, file size).
3. The track is driven by the autopilot and photographed in each sector; faults are fixed in the
   recipe.
4. Its row in the status table of `WORLD_TOUR.md` is updated.

## 10. Tests

- Rules: completion by 2 wins, by 3 podiums, neither; one unlock per country; nearest order; medals;
  replays; toggle on and off; save and load; corrupt save.
- Globe: every trophy reachable; directions on the far side; stick repeat.
- Assets: every recipe id has a model, budgets hold, specific ids used by one track only.
- Tracks: 63 files load, road checks pass, size limit.
- Flow: a scripted run through menu, globe, country, race finish, unlock dialog, back.

## 11. Order of work

Format and recipe mode, then rules and globe, then Brazil as the pilot, then the other countries in
unlock order.
