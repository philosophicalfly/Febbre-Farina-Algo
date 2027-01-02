extends Node
## Autoload `Game`: game state, event bus, settings, input map and saved records.
##
## Ownership: UI calls the request_* / set_* methods; the Main scene listens to
## the *_requested signals and does the actual loading; the race session calls
## the notify_* methods, which re-emit as signals for the UI. See docs/CONTRACTS.md.

signal state_changed(new_state: int, old_state: int)
signal start_requested(map_id: String, mode: String)
signal restart_requested
signal online_requested ## the title's Online entry
signal online_closed ## back from the online screens to the title
signal menu_requested
signal session_started(map_id: String, mode: String)
signal countdown_tick(value: int) ## 3, 2, 1, then 0 = GO
signal race_started
## delta_to_best: in a time trial the split against the record's (NAN: no record); in a race the
## interval to the car ahead, negative when leading (minus the lead over the second car).
signal checkpoint_passed(index: int, total: int, split_time: float, delta_to_best: float)
signal race_finished(result: Dictionary)
signal paused_changed(paused: bool)
signal settings_changed
signal notice(text: String) ## short transient message for the HUD ("Car reset", "Wrong way")
signal menu_view_changed(view: String) ## "title" | "time_attack" | "garage" (Main parks the car in the garage)
## Campaign (docs/CONTRACTS.md, "Campaign in one world"). Main listens to the *_requested ones.
signal arrived ## the liaison car reached Ember's grid (re-emitted from RaceSession.arrived)
signal race_classification_changed(rows: Array)

## LIAISON: the untimed drive from Thunder's finish on to Ember's grid. ARRIVED: the car comes to
## rest there and the arrival card waits for the player to start the stage
## or quit.
enum State { BOOT, MENU, LOADING, INTRO, COUNTDOWN, RACING, FINISHED, LIAISON, ARRIVED, FINALE }

const MODE_TIME_TRIAL := "time_trial"
## Three laps of a stage loop from a standing start against the rivals (rival_field), cars colliding (Car.car_contacts); Main builds the grid and the RaceField.
const MODE_RACE := "race"
const RACE_LAPS := 3

const MENU_FPS := 60
const BACKGROUND_FPS := 10

var _focused := true

const SAVE_PATH := "user://febbre_farina.cfg"
const SAVE_FORMAT := 2 ## goes up when what was won no longer fits the game: an older save then keeps its settings only

## Stage catalogue: the two stage routes of the world (the ids are MapWorld route ids and the
## keys of records). Medal times are in seconds for one lap in time trial, set against the
## autopilot's clean reference lap in the default car, the Veloce (ep2 handling: thunder 113.3 s,
## ember 99.5 s; tools/physics/run_tests.gd only=maps): gold 1.1x, silver 1.22x, bronze 1.42x,
## rounded to 0.5 s.
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")

## Every car's second colour: the trim.
const TRIM := Color("1a1a1e")

## Garage catalogue. "scene" is a car scene whose root runs scripts/vehicle/car.gd; "stats" are
## 0..1 bars for the garage, set from the tuned cars' telemetry (docs/PHYSICS.md). "paints" are the
## car's own six colours, the ones it was launched and mostly sold in; the first is its factory paint,
## which its garage picture and the rivals wear.
const CARS: Array[Dictionary] = [
	{
		"id": "fido_cupola",
		"drive": "FWD",
		"exhaust": [Vector3(-0.45, 0.29, 1.96)], # tailpipe ends on the model
		"name": "Fido Cupola",
		"engine": "i5",
		"paints": [Color("1b3fa6"), Color("f4c20d"), Color("cf1420"), Color("14593f"), Color("5b636d"), Color("17171b")], # Blitz Blue, Broom Yellow, Speed Red, Chamonix Green, Crono Grey, black
		"top": 1.013,
		"accel": 1.025,
		"tagline": "Slashed arches, twin round tail lamps. The flagship.",
		"spec": "2.0 turbo five · 220 hp",
		"scene": "res://scenes/car/car_fido_cupola.tscn",
		"stats": {"speed": 0.61, "acceleration": 0.71, "grip": 0.86, "drift": 0.84},
	},
	{
		"id": "elfa_gvt",
		"drive": "FWD",
		"exhaust": [Vector3(-0.5, 0.28, 1.93), Vector3(-0.41, 0.28, 1.95)], # tailpipe ends on the model
		"name": "Elfa GVT",
		"engine": "v6",
		"paints": [Color("bd101c"), Color("74101f"), Color("3d7fc0"), Color("1b5a45"), Color("f3bf17"), Color("17171b")], # Elfa Red, Rosso Proteo, Azzurro Nuvola, Verde Sargassi, Giallo Ginestra, black
		"top": 1.013,
		"accel": 1.017,
		"tagline": "Wedge nose, four round lamps, sharpest handling.",
		"spec": "3.0 Busso V6 · 220 hp",
		"scene": "res://scenes/car/car_elfa_gvt.tscn",
		"stats": {"speed": 0.61, "acceleration": 0.68, "grip": 0.84, "drift": 0.86},
	},
	{
		"id": "fido_bravata",
		"drive": "FWD",
		"exhaust": [Vector3(-0.45, 0.27, 1.84)], # tailpipe ends on the model
		"name": "Fido Bravata HT",
		"engine": "i5",
		"paints": [Color("ee7a10"), Color("f5c60a"), Color("1d4da3"), Color("c8141b"), Color("2c6e4b"), Color("868f98")], # Margarita Orange, Superga Yellow, Sinfonia Blue, Enamel Red, Lichen Green, Steel Grey
		"top": 0.971,
		"accel": 0.976,
		"tagline": "Light three-door with a five-cylinder howl.",
		"spec": "2.0 20V five · 154 hp",
		"scene": "res://scenes/car/car_fido_bravata.tscn",
		"stats": {"speed": 0.48, "acceleration": 0.53, "grip": 0.92, "drift": 0.78},
	},
	{
		"id": "lanza_cappa",
		"drive": "FWD",
		"exhaust": [Vector3(-0.5, 0.29, 2.15), Vector3(-0.4, 0.29, 2.17)], # tailpipe ends on the model
		"name": "Lanza Cappa Coupé",
		"engine": "i5",
		"paints": [Color("1a3580"), Color("8c1226"), Color("16513f"), Color("2566c6"), Color("79828b"), Color("19191e")], # Lanza Blue, Rosso Power, Verde Plutone, Energy Blue, Grigio Mercurio, Black Storm
		"top": 1.013,
		"accel": 1.006,
		"tagline": "A quiet-looking GT with real punch.",
		"spec": "2.0 turbo five · 220 hp",
		"scene": "res://scenes/car/car_lanza_cappa.tscn",
		"stats": {"speed": 0.61, "acceleration": 0.64, "grip": 0.8, "drift": 0.9},
	},
	{
		"id": "fido_maretta",
		"drive": "FWD",
		"exhaust": [Vector3(-0.45, 0.28, 2.17)], # tailpipe ends on the model
		"name": "Fido Maretta Weekend Turbo",
		"engine": "i5",
		"paints": [Color("66121e"), Color("1b3270"), Color("1c5641"), Color("c4161c"), Color("737c85"), Color("18181c")], # Rosso Barocco, Blu Lord, Verde Tivoli, Rosso Smalto, Grigio Steel, Nero Seta
		"top": 0.989,
		"accel": 0.982,
		"tagline": "The sleeper wagon.",
		"spec": "2.0 turbo five · 182 hp",
		"scene": "res://scenes/car/car_fido_maretta.tscn",
		"stats": {"speed": 0.54, "acceleration": 0.55, "grip": 0.84, "drift": 0.86},
	},
	{
		"id": "elfa_561",
		"drive": "FWD",
		"exhaust": [Vector3(-0.5, 0.28, 2.03)], # tailpipe ends on the model
		"name": "Elfa 561",
		"engine": "i5",
		"paints": [Color("3f86c9"), Color("bd101c"), Color("7c1023"), Color("1a2c63"), Color("1f5f4b"), Color("17171b")], # Azzurro Nuvola, Elfa Red, Rosso Proteo, Blu Cosmo, Verde Argo, black
		"top": 0.96,
		"accel": 0.941,
		"tagline": "Sculpted sport sedan, heavy on torque.",
		"spec": "2.4 JTD five · 136 hp",
		"scene": "res://scenes/car/car_elfa_561.tscn",
		"stats": {"speed": 0.45, "acceleration": 0.4, "grip": 0.85, "drift": 0.85},
	},
	{
		"id": "rino_ginevra",
		"drive": "RWD",
		"exhaust": [Vector3(-0.45, 0.32, 1.86), Vector3(0.45, 0.32, 1.86)], # tailpipe ends on the model
		"name": "Rino Ginevra",
		"engine": "v6",
		"paints": [Color("e8431c"), Color("f7c80e"), Color("b80f18"), Color("2b7bbd"), Color("3b8a3c"), Color("98a1aa")], # Rino Red (nearly orange, as shown in Geneva), Fly Yellow, deep red; blue, green and silver are ours
		"top": 0.988,
		"accel": 0.984,
		"tagline": "A sixties show car, let out on the road.",
		"spec": "2.0 V6 · 160 hp",
		"scene": "res://scenes/car/car_rino_ginevra.tscn",
		"stats": {"speed": 0.54, "acceleration": 0.56, "grip": 0.85, "drift": 0.85},
	},
	{
		"id": "mascherati_merat",
		"drive": "RWD",
		"exhaust": [Vector3(-0.6, 0.29, 1.96), Vector3(-0.49, 0.29, 1.98), Vector3(0.49, 0.29, 1.98), Vector3(0.6, 0.29, 1.96)], # tailpipe ends on the model
		"name": "Mascherati Merat S",
		"engine": "v6",
		"paints": [Color("f4c312"), Color("ea6812"), Color("c4121a"), Color("9aa2aa"), Color("1d7446"), Color("1c4ea0")], # Fly Yellow, orange, red, Argento silver, green, blue
		"top": 1.011,
		"accel": 1.013,
		"tagline": "Low wedge with flying buttresses.",
		"spec": "3.0 V6 mid-engine · 217 hp",
		"scene": "res://scenes/car/car_mascherati_merat.tscn",
		"stats": {"speed": 0.61, "acceleration": 0.67, "grip": 0.83, "drift": 0.87},
	},
	{
		"id": "elfa_gvt6",
		"drive": "RWD",
		"exhaust": [Vector3(0.42, 0.31, 2.06), Vector3(0.52, 0.31, 2.05)], # tailpipe ends on the model
		"name": "Elfa GVT6",
		"engine": "v6",
		"paints": [Color("8b949d"), Color("c4141c"), Color("17171b"), Color("19316f"), Color("693c25"), Color("f1ebda")], # Grigio Nube, Elfa Red, Jet Black, dark blue, Sable Brown, Shell White
		"top": 0.974,
		"accel": 0.979,
		"tagline": "The sound of the eighties.",
		"spec": "2.5 Busso V6 · 158 hp",
		"scene": "res://scenes/car/car_elfa_gvt6.tscn",
		"stats": {"speed": 0.49, "acceleration": 0.54, "grip": 0.92, "drift": 0.78},
	},
	{
		"id": "mascherati_racer",
		"drive": "RWD",
		"exhaust": [Vector3(-0.62, 0.29, 1.99), Vector3(-0.52, 0.29, 2.01), Vector3(0.52, 0.29, 2.01), Vector3(0.62, 0.29, 1.99)], # tailpipe ends on the model
		"name": "Mascherati Racer",
		"engine": "v6",
		"paints": [Color("c01419"), Color("17171b"), Color("1b3b84"), Color("7f8891"), Color("17503a"), Color("f1ba10")], # red and black as sold; blue, grey, green and yellow are ours
		"top": 1.022,
		"accel": 1.035,
		"tagline": "Boxy, boosted and quick.",
		"spec": "2.0 twin-turbo V6 · 279 hp",
		"scene": "res://scenes/car/car_mascherati_racer.tscn",
		"stats": {"speed": 0.64, "acceleration": 0.75, "grip": 0.86, "drift": 0.84},
	},
	{
		"id": "elfa_zs",
		"drive": "RWD",
		"exhaust": [Vector3(-0.52, 0.31, 1.88)], # tailpipe ends on the model
		"name": "Elfa ZS",
		"engine": "v6",
		"paints": [Color("b8101a"), Color("17171b"), Color("f5c40c"), Color("98a0a8"), Color("efeadd"), Color("1d4cab")], # SZ red and the one black car; the RZ's yellow, silver and pearl white; the blue is ours
		"top": 1.005,
		"accel": 1.022,
		"tagline": "Brutal, with six square eyes.",
		"spec": "3.0 Busso V6 · 210 PS",
		"scene": "res://scenes/car/car_elfa_zs.tscn",
		"stats": {"speed": 0.59, "acceleration": 0.7, "grip": 0.89, "drift": 0.81},
	},
	{
		"id": "lanza_256",
		"drive": "FWD",
		"exhaust": [Vector3(-0.54, 0.31, 2.27), Vector3(-0.45, 0.31, 2.29)], # tailpipe ends on the model
		"name": "Lanza 256",
		"engine": "v8",
		"paints": [Color("6d1020"), Color("17171b"), Color("1d2f5e"), Color("14402f"), Color("8d949b"), Color("c9b98f")], # burgundy, black, blue, green, grey, champagne
		"top": 1.03,
		"accel": 1.02,
		"tagline": "A quiet saloon with a borrowed heart.",
		"spec": "2.9 V8 · 215 hp",
		"scene": "res://scenes/car/car_lanza_256.tscn",
		"stats": {"speed": 0.67, "acceleration": 0.69, "grip": 0.84, "drift": 0.86},
	},
	{
		"id": "mascherati_catorode",
		"drive": "RWD",
		"exhaust": [Vector3(-0.62, 0.405, 2.26), Vector3(-0.52, 0.405, 2.28), Vector3(0.52, 0.405, 2.28), Vector3(0.62, 0.405, 2.26)], # tailpipe ends on the model
		"name": "Mascherati Catorode",
		"engine": "v8",
		"paints": [Color("18245c"), Color("8f979f"), Color("5e0f1c"), Color("131317"), Color("1f4a3d"), Color("d8d2c0")], # blue, silver, bordeaux, black, green, ivory
		"top": 1.04,
		"accel": 1.03,
		"tagline": "Four doors, four pipes, two turbos.",
		"spec": "3.2 twin-turbo V8 · 336 hp",
		"scene": "res://scenes/car/car_mascherati_catorode.tscn",
		"stats": {"speed": 0.7, "acceleration": 0.73, "grip": 0.85, "drift": 0.85},
	},
	{
		"id": "mascherati_nordi",
		"drive": "RWD",
		"exhaust": [Vector3(-0.645, 0.37, 2.04), Vector3(-0.545, 0.37, 2.05), Vector3(0.545, 0.37, 2.05), Vector3(0.645, 0.37, 2.04)], # tailpipe ends on the model
		"name": "Mascherati Nordi",
		"engine": "v8",
		"paints": [Color("d4190f"), Color("121215"), Color("7c858e"), Color("f2c21a"), Color("1a3f8c"), Color("e9e6dc")], # red, black, grey, yellow, blue, white
		"top": 1.05,
		"accel": 1.05,
		"tagline": "Short, wide and always sideways.",
		"spec": "3.2 twin-turbo V8 · 326 hp",
		"scene": "res://scenes/car/car_mascherati_nordi.tscn",
		"stats": {"speed": 0.73, "acceleration": 0.81, "grip": 0.8, "drift": 0.92},
	},
	{
		"id": "tomatti_tiger",
		"drive": "RWD",
		"exhaust": [Vector3(-0.53, 0.4, 2.2), Vector3(-0.45, 0.4, 2.2), Vector3(0.45, 0.4, 2.2), Vector3(0.53, 0.4, 2.2)], # tailpipe ends on the model
		"name": "Tomatti Tiger",
		"engine": "v8",
		"paints": [Color("ef6a12"), Color("f5d00c"), Color("c8141c"), Color("2b2a30"), Color("1b57a8"), Color("eceae2")], # tiger orange, yellow, red, graphite, blue, white
		"top": 1.06,
		"accel": 1.045,
		"tagline": "A big-hearted wedge with a hoop on its tail.",
		"spec": "5.0 V8 mid-engine · 305 hp",
		"scene": "res://scenes/car/car_tomatti_tiger.tscn",
		"stats": {"speed": 0.76, "acceleration": 0.79, "grip": 0.84, "drift": 0.88},
	},
	{
		"id": "cavallari_f535",
		"drive": "RWD",
		"exhaust": [Vector3(-0.555, 0.275, 1.98), Vector3(-0.475, 0.275, 1.98), Vector3(0.475, 0.275, 1.98), Vector3(0.555, 0.275, 1.98)], # tailpipe ends on the model
		"name": "Cavallari F535",
		"engine": "v8",
		"paints": [Color("f6cd0a"), Color("c8101a"), Color("5a86b4"), Color("16161a"), Color("a3abb2"), Color("0f5238")], # yellow, red, light blue, black, silver, green
		"top": 1.075,
		"accel": 1.06,
		"tagline": "Five valves a cylinder, and it sings.",
		"spec": "3.5 40V V8 mid-engine · 380 hp",
		"scene": "res://scenes/car/car_cavallari_f535.tscn",
		"stats": {"speed": 0.81, "acceleration": 0.84, "grip": 0.94, "drift": 0.8},
	},
	{
		"id": "bizarro_2000",
		"drive": "RWD",
		"exhaust": [Vector3(-0.56, 0.2, 1.98), Vector3(-0.47, 0.2, 2.0), Vector3(0.47, 0.2, 2.0), Vector3(0.56, 0.2, 1.98)], # tailpipe ends on the model
		"name": "Bizarro 2000",
		"engine": "v8",
		"paints": [Color("d3121a"), Color("15418f"), Color("efc113"), Color("18181c"), Color("9ca4ab"), Color("4b1f63")], # red, blue, yellow, black, silver, violet
		"top": 1.085,
		"accel": 1.065,
		"tagline": "The one-off roadster from another planet.",
		"spec": "5.0 V8 mid-engine · 395 hp",
		"scene": "res://scenes/car/car_bizarro_2000.tscn",
		"stats": {"speed": 0.84, "acceleration": 0.86, "grip": 0.9, "drift": 0.86},
	},
	{
		"id": "cavallari_f04",
		"drive": "RWD",
		"exhaust": [Vector3(-0.1, 0.285, 2.07), Vector3(0.0, 0.285, 2.07), Vector3(0.1, 0.285, 2.07)], # tailpipe ends on the model
		"name": "Cavallari F04",
		"engine": "v8",
		"paints": [Color("c8101a"), Color("f4c808"), Color("17171b"), Color("e8e6de"), Color("1c3f94"), Color("8a929a")], # red, yellow, black, white, blue, silver
		"top": 1.095,
		"accel": 1.075,
		"tagline": "No carpets, no radio, no mercy.",
		"spec": "2.9 twin-turbo V8 · 478 hp",
		"scene": "res://scenes/car/car_cavallari_f04.tscn",
		"stats": {"speed": 0.87, "acceleration": 0.9, "grip": 0.95, "drift": 0.78},
	},
	{
		"id": "cavallari_256",
		"drive": "RWD",
		"exhaust": [Vector3(-0.487, 0.355, 2.07), Vector3(-0.413, 0.355, 2.07), Vector3(0.413, 0.355, 2.07), Vector3(0.487, 0.355, 2.07)], # tailpipe ends on the model
		"name": "Cavallari 256",
		"engine": "v12",
		"paints": [Color("c8121a"), Color("f3c60b"), Color("16161a"), Color("e9e6dd"), Color("1d3f8a"), Color("8c949c")], # red, yellow, black, white, blue, silver
		"top": 1.1,
		"accel": 1.078,
		"tagline": "Wide hips, combed flanks, twelve flat cylinders.",
		"spec": "4.9 flat twelve · 428 hp",
		"scene": "res://scenes/car/car_cavallari_256.tscn",
		"stats": {"speed": 0.88, "acceleration": 0.91, "grip": 0.9, "drift": 0.84},
	},
	{
		"id": "lataura_devil",
		"drive": "RWD",
		"exhaust": [Vector3(-0.392, 0.315, 2.063), Vector3(-0.3, 0.315, 2.065), Vector3(0.3, 0.315, 2.065), Vector3(0.392, 0.315, 2.063)], # tailpipe ends on the model
		"name": "Lataura Devil",
		"engine": "v12",
		"paints": [Color("4a1f86"), Color("f6c90c"), Color("c9141b"), Color("141417"), Color("1f7a45"), Color("dcdcd6")], # purple, yellow, red, black, green, white
		"top": 1.108,
		"accel": 1.083,
		"tagline": "Doors to the sky, manners to hell.",
		"spec": "5.7 V12 mid-engine · 492 hp",
		"scene": "res://scenes/car/car_lataura_devil.tscn",
		"stats": {"speed": 0.91, "acceleration": 0.93, "grip": 0.88, "drift": 0.88},
	},
	{
		"id": "dermoro_16",
		"drive": "RWD",
		"exhaust": [Vector3(-0.487, 0.58, 2.08), Vector3(-0.395, 0.58, 2.085), Vector3(0.395, 0.58, 2.085), Vector3(0.487, 0.58, 2.08)], # tailpipe ends on the model
		"name": "Dermoro 16",
		"engine": "v12",
		"paints": [Color("cf1319"), Color("f0eee6"), Color("1a1a1f"), Color("1c3c8e"), Color("f2c511"), Color("7d868f")], # red, pearl white, black, blue, yellow, grey
		"top": 1.115,
		"accel": 1.087,
		"tagline": "Sixteen cylinders, laid right across the car.",
		"spec": "6.0 V16 mid-engine · 540 hp",
		"scene": "res://scenes/car/car_dermoro_16.tscn",
		"stats": {"speed": 0.93, "acceleration": 0.94, "grip": 0.86, "drift": 0.86},
	},
	{
		"id": "zago_rexo",
		"drive": "AWD",
		"exhaust": [Vector3(-0.555, 0.41, 2.056), Vector3(-0.475, 0.41, 2.073), Vector3(0.475, 0.41, 2.073), Vector3(0.555, 0.41, 2.056)], # tailpipe ends on the model
		"name": "Zago Rexo",
		"engine": "v12",
		"paints": [Color("3f8f9e"), Color("b5151c"), Color("1b2f63"), Color("a2aab1"), Color("e8b90f"), Color("17171b")], # teal, red, dark blue, silver, yellow, black
		"top": 1.122,
		"accel": 1.091,
		"tagline": "A fighter canopy with a V12 behind it.",
		"spec": "5.7 V12 mid-engine · 492 hp",
		"scene": "res://scenes/car/car_zago_rexo.tscn",
		"stats": {"speed": 0.95, "acceleration": 0.96, "grip": 0.93, "drift": 0.82},
	},
	{
		"id": "pago_vento",
		"drive": "RWD",
		"exhaust": [Vector3(-0.042, 0.586, 2.18), Vector3(-0.042, 0.67, 2.165), Vector3(0.042, 0.586, 2.18), Vector3(0.042, 0.67, 2.165)], # tailpipe ends on the model
		"name": "Pago Vento",
		"engine": "v12",
		"paints": [Color("a9b0b7"), Color("1b4fa3"), Color("c5141c"), Color("17171b"), Color("f1c410"), Color("2f6b55")], # silver, blue, red, black, yellow, green
		"top": 1.13,
		"accel": 1.096,
		"tagline": "Four pipes in one ring: the wind has a voice.",
		"spec": "7.3 V12 mid-engine · 555 hp",
		"scene": "res://scenes/car/car_pago_vento.tscn",
		"stats": {"speed": 0.98, "acceleration": 0.98, "grip": 0.96, "drift": 0.8},
	},
	{
		"id": "buggio_100",
		"drive": "AWD",
		"exhaust": [Vector3(-0.185, 0.365, 2.084), Vector3(0.185, 0.365, 2.084)], # tailpipe ends on the model
		"name": "Buggio 100",
		"engine": "v12",
		"paints": [Color("f2c80a"), Color("2a56b0"), Color("9aa2aa"), Color("18181c"), Color("c4161d"), Color("eceadf")], # yellow, blue, silver, black, red, white
		"top": 1.138,
		"accel": 1.102,
		"tagline": "Four turbos, four driven wheels, no excuses.",
		"spec": "3.5 quad-turbo V12 · 611 hp",
		"scene": "res://scenes/car/car_buggio_100.tscn",
		"stats": {"speed": 1.0, "acceleration": 1.0, "grip": 1.0, "drift": 0.78},
	},
]

## A championship is five races, one generated track of each style in an order drawn for it, for one to
## four players. Points for the first eight of each race.
const CUP_RACES := 5
const NEW_CUP := {"round": 0, "points": {}, "tracks": [], "styles": [], "players": 1, "roster": [], "last": []}
const TrackForge := preload("res://scripts/world/track_forge.gd")
const POINTS := [25, 18, 15, 12, 9, 7, 5, 2]

## The fifteen rivals of every race, strongest first, each with its team. Their names are drawn
## anew (Bots.names) for every single race and every championship; the World Tour keeps its own.
const RIVAL_TEAMS: Array[String] = ["Wolf Works", "Team Raptor", "Ironside Racing", "Falcon Motorsport",
		"Mason Garage", "Team Viper", "Scuderia Nord", "Officina Sala", "Redline Club", "Marchetti Sport",
		"Carver & Son", "Greco Gomme", "Holt Garage", "Neri Corse", "Doyle Motors"]
const GIVES_WAY := 9
const GRID_LUCK := 0.1 ## how far luck moves a rival on a first grid, as a share of the whole field's spread

const Bots := preload("res://scripts/sim/bots.gd")
const CarSpecs := preload("res://scripts/sim/car_specs.gd")
const Resolutions := preload("res://scripts/game/resolutions.gd")

const DEFAULT_SETTINGS := {
	"difficulty": "normal", ## Bots.DIFFICULTY
	"cars_open_all": false, ## every car open; off locks those the amethysts have not opened
	"world_open_all": false, ## World Tour: every country open; off gives back what was earned
	"master_volume": 1.0,
	"music_volume": 1.0,
	"sfx_volume": 1.0,
	"quality": "low", ## "low" | "medium" | "high"
	"transmission": "auto", ## "auto" | "manual"
	"units": "kmh", ## "kmh" | "mph"
	"car_color": 0,
	"car2_color": 0, ## player 2's colour
	"car3_color": 0,
	"car4_color": 0,
	"car_id": "fido_cupola",
	"car2_id": "elfa_gvt", ## player 2's car in split screen
	"online_name": "DRIVER",
	"online_rivals": 2, ## the bots of a room we open: Bots.LEVELS
	"car3_id": "lanza_cappa",
	"car4_id": "fido_bravata",
	"split_layout": "horizontal", ## "horizontal" | "vertical" | "optimized"
	"engine": "auto", ## "auto" | "i4" | "i5" | "v6" | "i6" | "v8" | "v10"
	"fullscreen": true,
	"resolution": "native", ## "native" or "WIDTHxHEIGHT" (scripts/game/resolutions.gd)
}

var state: int = State.BOOT
var mode: String = MODE_TIME_TRIAL
var map_id: String = ""
var paused: bool = false
var menu_view: String = "title"
var settings: Dictionary = DEFAULT_SETTINGS.duplicate(true)
## The saved resolution while a new one is being tried out; empty otherwise.
var _kept_resolution := ""
## map_id -> {"time": float, "splits": Array[float]}
var records: Dictionary = {}
## False for tool runs (`-s` scripts: the SceneTree has a script) and the UI preview:
## they start from defaults and never read or write the player's save file. Nor does anything before
## _enter_tree has read it: tests run that early, and a save then would replace it with defaults.
var persistent := false

## Set by the Main scene / race session while a map is loaded.
var player_car: Node = null ## RigidBody3D with scripts/vehicle/car.gd
var session: Node = null ## scripts/game/race_session.gd
## The race in progress (scripts/game/race_field.gd; Main, MODE_RACE only).
var race: Node = null
## True once the AI driver (scripts/ai/auto_drive.gd) has had the player's car in the run in
## progress; AutoDrive clears it at each countdown. Such a finish sets no record and no medal.
var ai_drove: bool = false
var _quitting := false

## True from request_championship() until the player leaves the championship.
var championship_active := false
## World Tour progress, and whether the race being run belongs to it.
var world_tour := WorldTour.new(WorldTour.load_countries())
var world_race := false
var new_car: Dictionary = {} ## the car that the amethyst of the last race opened
var world_news: Dictionary = {} ## what the last World Tour race changed, until the globe tells it
## Humans in the race: 1, or 2 to 4 in split screen.
var players := 1
## Saved progress of the championship: "round" = the next race, "points" = driver name -> points, "tracks" = the
## five of it ("" = not built yet), "styles" = theirs, "players" = how many play it, "roster" = its rivals,
## "last" = the finishing order of its last race.
var championship: Dictionary = NEW_CUP.duplicate(true)
var forge: TrackForge ## builds the generated tracks, also while one is being raced
## The next race was asked for before its track was built: the menu opens on the building screen.
var cup_waiting := false


func _enter_tree() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	persistent = get_tree().get_script() == null
	if not persistent:
		AlgoLib.dir = "user://algo_test" # tool runs never touch the player's tracks
	_setup_input_map()
	if persistent:
		_load()


func _ready() -> void:
	forge = TrackForge.new()
	forge.name = "Forge"
	forge.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(forge)
	_apply_window_settings()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_IN or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_focused = what == NOTIFICATION_APPLICATION_FOCUS_IN
		_pace_frames()
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		request_quit()


# ---------------------------------------------------------------- requests (UI)

func request_start(new_map_id: String, new_mode: String) -> void:
	championship_active = false
	world_race = false
	players = 1
	start_requested.emit(new_map_id, new_mode)


## A two-player split-screen race.
func request_split(new_map_id: String, count: int = 2) -> void:
	championship_active = false
	world_race = false
	players = clampi(count, 2, 4)
	start_requested.emit(new_map_id, MODE_RACE)


## A World Tour race, for one to four players.
func request_world_race(track_id: String, count: int) -> void:
	championship_active = false
	world_race = true
	players = clampi(count, 1, 4)
	world_tour.play(track_id)
	_save()
	start_requested.emit(track_id, MODE_RACE)


## Takes the best place any human reached: {"opened": countries, "all_gold": this race left all
## three of its country gold}.
func _score_world(rows: Array) -> Dictionary:
	var place := 1 + rows.find_custom(func(r: Dictionary) -> bool: return r.get("human", false) and r.get("finished", false))
	var code := WorldTour.country_of(map_id)
	var was_all_gold := world_tour.all_gold(code)
	var opened: Array = world_tour.record(map_id, place)
	_save()
	world_news = {"opened": opened, "all_gold": not was_all_gold and world_tour.all_gold(code)}
	return world_news


## Developer options: the World Tour as on a new save, or (`raced`) finished with random results.
func redo_world_tour(raced: bool) -> void:
	world_tour.from_dict({})
	if raced:
		world_tour.complete_all()
		for id: String in world_tour.best:
			if world_tour.medal(id) == "gold" and randf() < 0.5:
				world_tour.gems[id] = Amethyst.random()
	world_news = {}
	_swap_locked_cars()
	_save()


## The players win the track's amethyst (Amethyst.won) once every car is home (or they leave:
## `leaving`). It is never lost again.
func _take_gem(rows: Array, leaving := false) -> void:
	if not world_race or ai_drove or world_tour.gems.has(map_id):
		return
	var home := rows.all(func(row: Dictionary) -> bool: return row["finished"])
	if (home or leaving) and Amethyst.won(rows):
		world_tour.gems[map_id] = Amethyst.random()
		var opened := range(CARS.size()).find_custom(func(i: int) -> bool: return CarSpecs.gems_for(i) == world_tour.gems.size())
		new_car = CARS[opened] if opened >= 0 and not settings["cars_open_all"] else {}
		_save()


## Where each of `count` players' controls come from: a gamepad's device number, -1 (keyboard,
## WASD), ArcadeDriver.ARROWS or ArcadeDriver.NOBODY. With a pad for everyone each has their own;
## short of pads, player 1 takes the keyboard and whoever is left takes the arrow keys.
func player_sources(count: int) -> Array[int]:
	var pads := Input.get_connected_joypads()
	var out: Array[int] = []
	if pads.size() < count:
		out.append(-1)
	for pad: int in pads:
		if out.size() < count:
			out.append(pad)
	while out.size() < count:
		out.append(ArcadeDriver.NOBODY if ArcadeDriver.ARROWS in out else ArcadeDriver.ARROWS)
	return out


## The most players the controllers allow: the keyboard holds two beside the pads.
func max_players() -> int:
	return mini(4, maxi(2, Input.get_connected_joypads().size() + 2))


## Shares the controllers out for a race of `count`. In a split race player 1's driving answers only
## to player 1's pad, while anyone may pause; returns player_sources().
func share_pads(count: int) -> Array[int]:
	_setup_input_map()
	if count < 2:
		return []
	var sources := player_sources(count)
	var first := sources[0] if sources[0] >= 0 else 99
	for action in InputMap.get_actions():
		if str(action).begins_with("ui_") or action == &"pause":
			continue
		for ev in InputMap.action_get_events(action):
			if ev is InputEventJoypadButton or ev is InputEventJoypadMotion:
				ev.device = first
			elif ArcadeDriver.ARROWS in sources and ev is InputEventKey \
					and ev.physical_keycode in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]:
				InputMap.action_erase_event(action, ev)
	return sources


## The settings holding player `i`'s (0..3) car and paint.
static func car_key(i: int) -> String:
	return "car_id" if i == 0 else "car%d_id" % (i + 1)


static func color_key(i: int) -> String:
	return "car_color" if i == 0 else "car%d_color" % (i + 1)


## The championship's tracks, in order (map dictionaries). One still being built stands in as
## {"id": "", "pending", "style"}, one already raced as {"id": "", "raced", "style"}.
func cup_maps() -> Array[Dictionary]:
	ready_cup()
	var out: Array[Dictionary] = []
	for i in CUP_RACES:
		var m := get_map(championship["tracks"][i])
		if i < int(championship["round"]):
			m = {"id": "", "raced": true, "style": championship["styles"][i]}
		elif m.is_empty():
			m = {"id": "", "pending": true, "style": championship["styles"][i]}
		out.append(m)
	return out


## Draws a championship when there is none, and takes tracks off the shelf into its open slots.
func ready_cup() -> void:
	if (championship["tracks"] as Array).size() != CUP_RACES:
		new_cup()
	var tracks: Array = championship["tracks"]
	var changed := false
	var fresh := AlgoLib.unplayed()
	for i in range(int(championship["round"]), CUP_RACES):
		if str(tracks[i]) in fresh:
			continue
		var pool := fresh.filter(func(id: String) -> bool:
			return not id in tracks and AlgoLib.style(id) == str(championship["styles"][i]))
		var next := "" if pool.is_empty() else str(pool.pick_random())
		changed = changed or next != str(tracks[i])
		tracks[i] = next
	if changed:
		_save()


## A new championship from the first race: one track of each style, in a drawn order.
func new_cup(count: int = championship["players"]) -> void:
	championship = NEW_CUP.duplicate(true)
	championship["players"] = count
	championship["styles"] = AlgoLib.STYLES.duplicate()
	(championship["styles"] as Array).shuffle()
	(championship["tracks"] as Array).resize(CUP_RACES)
	(championship["tracks"] as Array).fill("")
	_save()


## "New tracks": the championship's tracks are given up and another set drawn.
func redraw_cup() -> void:
	for id: String in championship["tracks"]:
		if id != "":
			AlgoLib.mark_raced(id)
	new_cup()
	forge.wake()


## Deletes the generated tracks (saved ones stay) with their records and the championship on them,
## and has a new set built. From the menu only: a race may be on one of them.
func regenerate_tracks() -> void:
	forge.restart() # first: the old batch would write into the emptied folder
	AlgoLib.wipe()
	for id: String in records.keys():
		if id.begins_with(AlgoLib.PREFIX) and not AlgoLib.is_saved(id):
			records.erase(id)
	new_cup()


func _restart_cup() -> void:
	championship.merge({"round": 0, "points": {}, "roster": [], "last": []}, true)
	_save()


## A championship is all or nothing: left half way, it starts over.
func drop_cup_run() -> void:
	if int(championship["round"]) > 0:
		_restart_cup()


## The next race of the championship (`fresh`: from the first one, points cleared).
func request_championship(fresh: bool) -> void:
	world_race = false
	if int(championship["round"]) >= CUP_RACES:
		new_cup()
	elif fresh:
		_restart_cup()
	var next: Dictionary = cup_maps()[int(championship["round"])]
	if next.has("pending"):
		# not built yet: wait for it on the championship screen
		cup_waiting = true
		request_menu()
		return
	championship_active = true
	players = championship["players"]
	set_paused(false)
	start_requested.emit(str(next["id"]), MODE_RACE)


func championship_in_progress() -> bool:
	var r := int(championship["round"])
	return r > 0 and r < CUP_RACES


## What the race is part of and keeps its "roster" and "last" finish: the World Tour, a championship, or
## null for a single race.
func _series() -> Variant:
	if world_race:
		return world_tour
	return championship if championship_active else null


## The championship's or the World Tour's own fifteen, the same from the first race to the last.
func roster() -> Array:
	var series: Variant = world_tour if world_race else championship
	var names: Variant = series["roster"]
	if not names is Array or (names as Array).size() != RIVAL_TEAMS.size() \
			or not Bots.STARS.all(func(n: String) -> bool: return n in (names as Array).slice(0, Bots.STARS.size())):
		names = Bots.names(RandomNumberGenerator.new())
		series["roster"] = names
		_save()
	return names


## The rivals of the race about to start, strongest first: {"name", "team", "top", "car", "colors"}.
## In a championship and the World Tour a driver keeps team and car; the strongest have the fastest (CarSpecs.bot_grid).
## Each race deals the caps again: a little luck on each, so neighbours sometimes share one and
## fight for the place.
func rival_field() -> Array:
	var names: Array = roster() if _series() != null else Bots.names(RandomNumberGenerator.new())
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(names)
	var drives := CarSpecs.bot_grid(car_gems(), RIVAL_TEAMS.size(), dice)
	var taken := range(players).map(func(k: int) -> Array: return [get_setting(car_key(k)), int(get_setting(color_key(k)))])
	var out: Array[Dictionary] = []
	var level: String = get_setting("difficulty")
	var above := Bots.share(level, 0)
	for i in RIVAL_TEAMS.size():
		var share := Bots.share(level, i)
		if i > 0:
			share = clampf(snappedf(share + randf_range(-0.012, 0.012), 0.01), Bots.share(level, Bots.COUNT - 1), above)
		above = share
		var entry: Dictionary = CARS[drives[i]]
		var paint := 0
		while [entry["id"], paint] in taken:
			paint += 1 # nobody's twin
		taken.append([entry["id"], paint])
		out.append({"name": names[i], "team": RIVAL_TEAMS[i], "top": share, "car": entry["id"], "colors": paint_of(entry, paint).values()})
	return _make_room(out)


## Everyone's name from pole to last. In a championship and the World Tour the last race's finish turned
## round, the winner last; before there is one, the players behind the rivals (`rivals`: rival_field()),
## who stand slowest first, give or take some luck.
func starting_order(rivals: Array) -> Array:
	var humans := player_names(players)
	var series: Variant = _series()
	var last: Array = series["last"] if series != null else []
	var back := {} # name -> how far back
	if last.is_empty():
		var spread: float = rivals[0]["top"] - rivals[-1]["top"]
		for r: Dictionary in rivals:
			back[r["name"]] = r["top"] + randf_range(-GRID_LUCK, GRID_LUCK) * spread
		for k in humans.size():
			back[humans[k]] = 100.0 - k
	else: # who was not in it, the players having changed, starts in front
		for who: String in rivals.map(func(r: Dictionary) -> String: return r["name"]) + humans:
			var place := last.find(_seat(who))
			back[who] = -place if place >= 0 else -100
	var order: Array = back.keys()
	order.sort_custom(func(a: String, b: String) -> bool: return back[a] < back[b])
	return order


## Player 1 is "You" when alone: the same seat.
static func _seat(who: String) -> String:
	return "Player 1" if who == "You" else who


## The order to turn round for the next grid, as far as it is known: rivals may still be racing.
func _keep_order(rows: Array) -> void:
	var series: Variant = _series()
	if series == null:
		return
	series["last"] = rows.map(func(row: Dictionary) -> String: return _seat(row["name"]))
	if rows.all(func(row: Dictionary) -> bool: return row["finished"]):
		_save()


## Sixteen cars race: each player beside the first takes a rival's place, from the middle of the field.
func _make_room(rivals: Array) -> Array:
	var out := rivals.duplicate()
	for k in players - 1:
		out.remove_at(GIVES_WAY)
	return out


## What the players are called in a race of `count` of them.
static func player_names(count: int) -> Array:
	return ["You"] if count == 1 else range(1, count + 1).map(func(n: int) -> String: return "Player %d" % n)


## Championship points so far, best first: {"name", "points", "player"}.
func standings() -> Array[Dictionary]:
	var points: Dictionary = championship["points"]
	var humans := player_names(players)
	var rows: Array[Dictionary] = []
	for n: String in humans + _make_room(roster()):
		rows.append({"name": n, "points": int(points.get(n, 0)), "player": n in humans})
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return a["points"] > b["points"] if a["points"] != b["points"] else a["player"])
	return rows


## Scores the race just run and moves on to the next round.
func _score_race(result: Dictionary) -> void:
	var maps := cup_maps()
	var round_index := int(championship["round"])
	if round_index >= maps.size() or str(maps[round_index]["id"]) != map_id:
		return # a restarted race already counted
	var points: Dictionary = championship["points"]
	var rows: Array = result.get("classification", [])
	for i in mini(rows.size(), POINTS.size()):
		var who := str((rows[i] as Dictionary).get("name", ""))
		points[who] = int(points.get(who, 0)) + int(POINTS[i])
	championship["round"] = round_index + 1
	var table := standings()
	result["championship"] = {"round": round_index + 1, "rounds": maps.size(), "standings": table}
	_save()


func request_restart() -> void:
	set_paused(false)
	restart_requested.emit()


## The online session (net/online_session.gd), set by Main.
var online: Node


func request_online() -> void:
	championship_active = false
	world_race = false
	players = 1
	online_requested.emit()


## The track whose results are showing: it goes when they do, unless it is saved.
var _finished_track := ""


## A generated track is raced once: leaving its results deletes it with its record, unless the player saved it.
func _drop_finished() -> void:
	if AlgoLib.vanish(_finished_track):
		records.erase(_finished_track)
	_finished_track = ""


## "tracks": the menu opens back on the track grid (after a single race).
var menu_return := ""


func request_menu() -> void:
	if state == State.FINISHED and race != null:
		_take_gem(race.classification(), true)
	_drop_finished()
	set_paused(false)
	menu_requested.emit()


## Which part of the title hub is showing. "garage" parks the menu car on the start grid under a
## showroom orbit; the other views keep the flyover.
func set_menu_view(view: String) -> void:
	if view == menu_view:
		return
	menu_view = view
	menu_view_changed.emit(view)


## Every quit comes through here: the title's Quit button, closing the window, Cmd+Q, and the
## tools that run the game. A player still playing when the tree is torn down leaks its
## stream: the AudioServer releases a stopped playback only after its audio thread has mixed
## the fade-out. So stop them all and give that thread 100 ms of wall-clock time (frames run
## faster than real time under --fixed-fps), then quit.
func request_quit(exit_code: int = 0) -> void:
	if _quitting:
		return
	_quitting = true
	_drop_finished()
	_save()
	for node in get_tree().root.find_children("*", "", true, false):
		if node is AudioStreamPlayer or node is AudioStreamPlayer2D or node is AudioStreamPlayer3D:
			node.stop()
	var until := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < until:
		await get_tree().process_frame
	get_tree().quit(exit_code)


func set_paused(value: bool) -> void:
	if value == paused:
		return
	if value and not (state == State.RACING or state == State.COUNTDOWN \
			or state == State.LIAISON):
		return
	paused = value
	get_tree().paused = value
	paused_changed.emit(value)


func set_setting(key: String, value: Variant) -> void:
	if key == "world_open_all":
		world_tour.all_open = bool(value)
	if not DEFAULT_SETTINGS.has(key):
		push_warning("Unknown setting: %s" % key)
		return
	settings[key] = value
	if key == "cars_open_all":
		_swap_locked_cars()
	if key == "fullscreen" or key == "resolution":
		_apply_window_settings()
	_save()
	settings_changed.emit()


## Shows a resolution without saving it; keep_resolution() or revert_resolution() ends the trial.
func try_resolution(value: String) -> void:
	if _kept_resolution == "":
		_kept_resolution = str(get_setting("resolution"))
	settings["resolution"] = value
	_apply_window_settings()
	settings_changed.emit()


func keep_resolution() -> void:
	if _kept_resolution == "":
		return
	_kept_resolution = ""
	_save()


func revert_resolution() -> void:
	if _kept_resolution == "":
		return
	var old := _kept_resolution
	_kept_resolution = ""
	settings["resolution"] = old
	_apply_window_settings()
	settings_changed.emit()


func get_setting(key: String) -> Variant:
	return settings.get(key, DEFAULT_SETTINGS.get(key))


# ---------------------------------------------------------------- notifications (Main / session)

## Whether a race or run is under way, when nothing may make a frame late.
func driving() -> bool:
	return state in [State.INTRO, State.COUNTDOWN, State.RACING, State.LIAISON]


## Menus and a game left in the background draw no more than they need: less heat, less power.
## A race is never capped, so that an online one keeps up while the window is elsewhere.
func _pace_frames() -> void:
	if driving() or state == State.LOADING:
		Engine.max_fps = 0
	else:
		Engine.max_fps = MENU_FPS if _focused else BACKGROUND_FPS


func set_state(new_state: int) -> void:
	if new_state == state:
		return
	var old := state
	state = new_state
	_pace_frames()
	state_changed.emit(new_state, old)


func notify_session_started(new_map_id: String, new_mode: String) -> void:
	if new_map_id != map_id:
		_drop_finished()
	map_id = new_map_id
	mode = new_mode
	session_started.emit(new_map_id, new_mode)


func notify_countdown(value: int) -> void:
	countdown_tick.emit(value)


func notify_race_started() -> void:
	race_started.emit()


func notify_checkpoint(index: int, total: int, split_time: float) -> void:
	var delta := NAN
	var rec: Dictionary = records.get(map_id, {})
	var splits: Array = rec.get("splits", [])
	if splits.size() == total and index < total:
		delta = split_time - float(splits[index])
	checkpoint_passed.emit(index, total, split_time, delta)


## Race: the player's car passed checkpoint `index` of the lap (the last is the lap line) at race
## time `split_time`; `interval` as checkpoint_passed's delta_to_best.
func notify_race_checkpoint(index: int, total: int, split_time: float, interval: float) -> void:
	checkpoint_passed.emit(index, total, split_time, interval)


## Race: a rival finished after the player (the results card fills in its row).
func notify_race_classification(rows: Array) -> void:
	_take_gem(rows)
	_keep_order(rows)
	race_classification_changed.emit(rows)


## result must contain "time" (float) and "splits" (Array[float]); extra keys pass through.
## Adds "map_id" and "ai_drove" (the AI driver had the car).
## A race (MODE_RACE; RaceField's "position", "field", "laps", "best_lap", "classification" pass
## through) adds "race": true and sets no record and no medal: its laps are driven in traffic.
## A time trial adds "best_time", "previous_best", "is_record", "medal"
## ("gold"/"silver"/"bronze"/""); a run the AI driver had sets no record and no medal.
func notify_finished(result: Dictionary) -> void:
	new_car = {}
	result["map_id"] = map_id
	result["ai_drove"] = ai_drove
	_finished_track = map_id
	if mode == MODE_RACE:
		result["race"] = true
		_keep_order(result.get("classification", []))
		if championship_active:
			_score_race(result)
		elif world_race and not ai_drove:
			result["world"] = _score_world(result.get("classification", []))
			_take_gem(result.get("classification", []))
		AlgoLib.mark_raced(map_id) # once scored: a championship swaps raced tracks for new ones
		race_finished.emit(result)
		return
	AlgoLib.mark_raced(map_id)
	var t: float = result.get("time", 0.0)
	var rec: Dictionary = records.get(map_id, {})
	var previous: float = rec.get("time", INF)
	var is_record := t < previous and not ai_drove
	if is_record:
		records[map_id] = {"time": t, "splits": result.get("splits", [])}
	result["previous_best"] = previous
	result["best_time"] = previous if ai_drove else minf(t, previous)
	result["is_record"] = is_record
	result["medal"] = "" if ai_drove else medal_for(map_id, t)
	_save()
	race_finished.emit(result)


## Called by the race session when the liaison car reaches the next stage's grid.
func notify_arrived() -> void:
	arrived.emit()


func post_notice(text: String) -> void:
	notice.emit(text)



# ---------------------------------------------------------------- queries

func get_map(id: String) -> Dictionary:
	return AlgoLib.card(id)


## Laps of a race on map `id` (a point-to-point road is driven once).
func laps_of(id: String) -> int:
	return int(get_map(id).get("laps", RACE_LAPS))


## True for a road from a start to a finish.
func is_sprint(id: String) -> bool:
	return bool(get_map(id).get("open", false))


func best_time(id: String) -> float:
	var rec: Dictionary = records.get(id, {})
	return rec.get("time", INF)


func medal_for(id: String, t: float) -> String:
	var m := get_map(id)
	if m.is_empty() or not m.has("medals"):
		return ""
	var medals: Dictionary = m["medals"]
	if t <= medals["gold"]:
		return "gold"
	if t <= medals["silver"]:
		return "silver"
	if t <= medals["bronze"]:
		return "bronze"
	return ""


## {"primary", "secondary"}: colour `k` of a car of the catalogue, and its trim.
static func paint_of(entry: Dictionary, k: int = 0) -> Dictionary:
	return {"primary": entry["paints"][clampi(k, 0, entry["paints"].size() - 1)], "secondary": TRIM}


func car_colors() -> Dictionary:
	if showcase != "": # always red on the title screen
		return {"primary": Color("e0161c"), "secondary": Color("e0161c")}
	return player_paint(0)


## Player `i`'s paint: their own choice of their car's colours.
func player_paint(i: int) -> Dictionary:
	return paint_of(get_car(str(settings[car_key(i)])), int(settings[color_key(i)]))


## Position of the current car in the catalogue.
func current_index() -> int:
	for i in CARS.size():
		if CARS[i]["id"] == current_car()["id"]:
			return i
	return 0


## The engine note `entry` (one of CARS) plays: the one picked in Settings, or its own.
func engine_key(entry := current_car()) -> String:
	var pick := str(settings.get("engine", "auto"))
	return str(entry["engine"]) if pick == "auto" else pick


func get_car(id: String) -> Dictionary:
	for c in CARS:
		if c["id"] == id:
			return c
	return CARS[0]


## The amethysts that count for opening cars.
func car_gems() -> int:
	return CarSpecs.ALL_GEMS if settings["cars_open_all"] else world_tour.gems.size()


## How many more amethysts open `car` (one of CARS): 0 when it may be driven.
func gems_missing(car: Dictionary) -> int:
	return maxi(CarSpecs.gems_for(CARS.find(car)) - car_gems(), 0)


func is_locked(car: Dictionary) -> bool:
	return gems_missing(car) > 0


## The name of `car` as the garages show it: a locked one stays a surprise.
func shown_name(car: Dictionary) -> String:
	return "???" if is_locked(car) else str(car["name"])


## What a locked `car` says, "" for an open one.
func lock_text(car: Dictionary) -> String:
	var missing := gems_missing(car)
	return "" if missing == 0 else "Locked: %d more %s" % [missing, "amethyst" if missing == 1 else "amethysts"]


## A player's car that has locked makes way for the fastest open one.
func _swap_locked_cars() -> void:
	var open := CARS.filter(func(c: Dictionary) -> bool: return not is_locked(c))
	open.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["top"] > b["top"])
	for k in 4:
		if is_locked(get_car(str(settings[car_key(k)]))):
			settings[car_key(k)] = open[0]["id"]


## The title screen's own car (menu_stage.gd), shown instead of the player's pick while set.
var showcase := ""


func current_car() -> Dictionary:
	return get_car(showcase if showcase != "" else str(get_setting("car_id")))


static func format_time(t: float) -> String:
	if is_inf(t) or is_nan(t):
		return "--:--.---"
	var total_ms := int(round(t * 1000.0))
	var m := total_ms / 60000
	var s := (total_ms / 1000) % 60
	var ms := total_ms % 1000
	return "%d:%02d.%03d" % [m, s, ms]


static func format_delta(d: float) -> String:
	if is_nan(d):
		return ""
	var sign_str := "+" if d >= 0.0 else "−"
	return "%s%.2f" % [sign_str, absf(d)]


# ---------------------------------------------------------------- input map

const ANY_PAD := -1 ## as the device of an event


func _setup_input_map() -> void:
	_action("throttle", [KEY_W, KEY_UP], [JOY_BUTTON_A], [[JOY_AXIS_TRIGGER_RIGHT, 1.0]])
	_action("brake", [KEY_S, KEY_DOWN], [JOY_BUTTON_LEFT_SHOULDER], [])
	_action("steer_left", [KEY_A, KEY_LEFT], [JOY_BUTTON_DPAD_LEFT], [[JOY_AXIS_LEFT_X, -1.0]])
	_action("steer_right", [KEY_D, KEY_RIGHT], [JOY_BUTTON_DPAD_RIGHT], [[JOY_AXIS_LEFT_X, 1.0]])
	_action("handbrake", [KEY_SHIFT], [], [[JOY_AXIS_TRIGGER_LEFT, 1.0]])
	_action("shift_up", [], [], [])
	_action("nitro", [KEY_SPACE, KEY_N, KEY_E], [JOY_BUTTON_X, JOY_BUTTON_RIGHT_SHOULDER], [])
	_action("shift_down", [], [], [])
	_action("look_back", [KEY_B], [JOY_BUTTON_Y], [])
	_action("reset_car", [KEY_R], [JOY_BUTTON_BACK], [])
	_action("pause", [KEY_ESCAPE, KEY_P], [JOY_BUTTON_START], [])
	_action("horn", [KEY_H], [JOY_BUTTON_LEFT_STICK], [])
	# The engine's built-in ui_accept / ui_cancel are keyboard-only (Enter/Space, Escape):
	# without these a gamepad moves menu focus but cannot press a button or back out.
	for pair: Array in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		var jb := InputEventJoypadButton.new()
		jb.button_index = pair[1]
		if not InputMap.action_has_event(pair[0], jb):
			InputMap.action_add_event(pair[0], jb)
	for action in InputMap.get_actions():
		for ev in InputMap.action_get_events(action):
			if ev is InputEventJoypadButton or ev is InputEventJoypadMotion:
				ev.device = ANY_PAD


func _action(action_name: String, keys: Array, buttons: Array, axes: Array) -> void:
	if InputMap.has_action(action_name):
		InputMap.erase_action(action_name)
	InputMap.add_action(action_name, 0.15)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(action_name, ev)
	for b in buttons:
		var jb := InputEventJoypadButton.new()
		jb.button_index = b
		InputMap.action_add_event(action_name, jb)
	for a in axes:
		var jm := InputEventJoypadMotion.new()
		jm.axis = a[0]
		jm.axis_value = a[1]
		InputMap.action_add_event(action_name, jm)


# ---------------------------------------------------------------- persistence

func _load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) == OK:
		_read(cfg)


func _read(cfg: ConfigFile) -> void:
	for key in DEFAULT_SETTINGS.keys():
		settings[key] = cfg.get_value("settings", key, DEFAULT_SETTINGS[key])
	if cfg.get_value("save", "format", 1) == SAVE_FORMAT:
		for id in cfg.get_section_keys("records") if cfg.has_section("records") else PackedStringArray():
			records[id] = cfg.get_value("records", id)
		for key: String in NEW_CUP:
			championship[key] = cfg.get_value("championship", key, NEW_CUP[key])
		var tour := {}
		for key in cfg.get_section_keys("world_tour") if cfg.has_section("world_tour") else PackedStringArray():
			tour[key] = cfg.get_value("world_tour", key)
		world_tour.from_dict(tour)
	world_tour.all_open = bool(settings["world_open_all"])
	_swap_locked_cars()


func _save() -> void:
	if not persistent:
		return
	var cfg := ConfigFile.new()
	cfg.set_value("save", "format", SAVE_FORMAT)
	for key in settings.keys():
		var value: Variant = settings[key]
		if key == "resolution" and _kept_resolution != "":
			value = _kept_resolution
		cfg.set_value("settings", key, value)
	for id in records.keys():
		cfg.set_value("records", id, records[id])
	for key in championship.keys():
		cfg.set_value("championship", key, championship[key])
	var tour := world_tour.to_dict()
	for key: String in tour:
		cfg.set_value("world_tour", key, tour[key])
	cfg.save(SAVE_PATH)


## A player launch opens a 16:9 window on 80 % of the usable screen: the project's 1600x900
## window size is in pixels, which is a small window on a Retina display. Tool runs and the
## UI preview keep the sizes they set.
func _fit_window() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var area := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	var k := minf(area.size.x / 16.0, area.size.y / 9.0) * 0.8
	var win_size := Vector2i(roundi(16.0 * k), roundi(9.0 * k))
	DisplayServer.window_set_size(win_size)
	DisplayServer.window_set_position(area.position + (area.size - win_size) / 2)


func _apply_window_settings() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var fs: bool = settings.get("fullscreen", false)
	var want := DisplayServer.WINDOW_MODE_FULLSCREEN if fs else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.window_get_mode() != want:
		DisplayServer.window_set_mode(want)
	# tool runs keep the window size they set
	if not fs and persistent:
		_size_window()


## The window at the chosen resolution, centred; native keeps the fitted default.
func _size_window() -> void:
	var screen := DisplayServer.window_get_current_screen()
	var size := Resolutions.parse(str(get_setting("resolution")), Resolutions.screen_size())
	if size == Vector2i.ZERO:
		_fit_window()
		return
	var area := DisplayServer.screen_get_usable_rect(screen)
	DisplayServer.window_set_size(size)
	DisplayServer.window_set_position(area.position + ((area.size - size) / 2).max(Vector2i.ZERO))
