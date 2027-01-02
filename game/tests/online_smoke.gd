extends SceneTree
## The game's own online path, end to end: the title's Online screen creates a room, a netbot
## joins by the code, the host starts, the cars are built and race, the results come up and the
## room is a lobby again. Needs a game server, and a netbot run with --code-file.
## Our car is driven by a rival's brain up to the flag.
##   godot --headless --path game -s res://tests/online_smoke.gd -- --server 127.0.0.1:7455 --code-file f
## --cut breaks the link in the race, --cut-early while the cars are being built; with --watch the game joins
## the netbots' race and can only look on.
## With --shots DIR (on a real display) a picture of each screen is saved.

const P := preload("res://scripts/net/protocol.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")
const Bots := preload("res://scripts/sim/bots.gd")

var code_file := ""
var shots := ""
var server := "127.0.0.1:7400"
var game: Node
var main: Node
var step := 0
var t := 0.0
var failures := 0
var _raced := 0.0
var _best := 0.0
var _home := 0.0 ## when our car took the flag
var _cut := 0 ## with --cut: 1 once the link was cut, 2 once checked


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	for i in args.size() - 1:
		match args[i]:
			"--code-file": code_file = args[i + 1]
			"--shots": shots = args[i + 1]
			"--server": server = args[i + 1]
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)


func _ok(cond: bool, what: String) -> void:
	print("%s %s" % ["ok  " if cond else "FAIL", what])
	failures += 0 if cond else 1


func _shot(name: String) -> void:
	if shots != "":
		root.get_texture().get_image().save_png("%s/%s.png" % [shots, name])


func _has(option: String) -> bool:
	return OS.get_cmdline_user_args().has(option)


func _drive(online: Node) -> void:
	var race: RefCounted = online.race
	var brain := Bots.brain(Brain, "Tony Zanella", "normal", 0, race.sim.cars[race.slot], 7, 0.0, race.laps)
	if race.sim.tick > race.sim.go_tick:
		brain.under_way((race.sim.tick - race.sim.go_tick) / float(P.TICK_RATE), race.sim.data.track)
	race.input_source = func(sim: RefCounted, slot: int) -> int: return sim.think(slot, brain, sim.tick + 1)


func _next() -> void:
	step += 1
	t = 0.0


func _process(delta: float) -> bool:
	t += delta
	game = root.get_node(^"Game")
	var online: Node = game.online
	if t > (240.0 if step == 5 else 120.0): # the race itself runs past two minutes
		_ok(false, "step %d took too long: %s / state %d" % [step, online.status, game.state])
		return _end()
	match step:
		0:
			if game.state == game.State.MENU and t > 2.0:
				game.online.server = server
				game.persistent = false
				game.request_online()
				_next()
		1:
			if t > 0.8:
				_shot("1-menu")
				_ok(main.ui.online.page == "home", "online opens")
				if not _has("--watch"):
					online.open("TESTER", [3, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0}])
				_next()
		2:
			if _has("--watch"):
				if FileAccess.file_exists(code_file) and t > 12.0: # their race is on by now
					online.open("TESTER", [4, {"code": FileAccess.get_file_as_string(code_file), "car": 0, "colour": 0, "gems": 0}])
					step = 3
					_next()
			elif not online.room().is_empty():
				var f := FileAccess.open(code_file + ".tmp", FileAccess.WRITE)
				f.store_string(online.room()["code"])
				f.close()
				DirAccess.rename_absolute(code_file + ".tmp", code_file)
				_next()
		3:
			if online.room().get("members", []).size() >= 2 and t > 1.0:
				_ok(main.ui.online.page == "car", "in the room, choosing a car")
				_shot("2-lobby")
				online.start()
				_next()
		4:
			if _has("--cut-early") and _cut == 0 and game.state == game.State.LOADING:
				_cut = 1
				online.cut()
			if game.state == game.State.RACING and _has("--watch"):
				_ok(online.race.slot < 0 and main._online_drivers.size() == 2, "looking on, %d cars built" % main._online_drivers.size())
				step = 5
				_next()
			elif game.state == game.State.RACING:
				_ok(online.racing and main._online_drivers.size() == 2, "countdown ran, %d cars built" % main._online_drivers.size())
				_drive(online)
				_next()
		5:
			if main.car != null and not main._online_drivers.is_empty():
				var mine: Node = main.car.get_node(^"ArcadeDriver")
				_best = maxf(_best, mine.state.v)
				_raced += delta
			if _has("--cut"):
				if _cut == 0 and t > 4.0:
					_cut = 1
					online.cut()
				elif _cut == 1 and t > 12.0:
					_cut = 2
					_ok(online.client != null and online.racing and online.driving and online.race.applied > 0, "back in the race after a cut: %s" % online.status)
					_drive(online) # the prediction started afresh, and nobody pressed anything since
				elif _cut == 2 and t > 18.0:
					_cut = 3
					var mine: Node = main.car.get_node(^"ArcadeDriver")
					_ok(mine.state.v > 10.0, "and driving again: %.0f km/h" % (mine.state.v * 3.6))
			if t > 3.0 and t - delta <= 3.0:
				_shot("3-race")
				_ok(_best > 15.0, "our car drives: %.0f km/h" % (_best * 3.6))
			if _home == 0.0 and main.race != null and main.race.player.finished and not _has("--watch"):
				_home = t
				_ok(not main.chase.is_processing() and main.ui.celebration.visible and not main.ui.hud.shown, "home: the camera stays, the place slams in")
				_ok(not main.post._blur_rect.visible and not main.ui.results.shown, "nothing is blurred")
			if _home > 0.0 and t > _home + 2.5 and t - delta <= _home + 2.5:
				_shot("4-finish")
				_ok(online.race.finished & (1 << online.race.slot) != 0 and not main.post._blur_rect.visible, "the server has us home")
				_ok(main.ui.online._waiting.visible == online.results.is_empty(), "the others are waited for")
			if not online.results.is_empty():
				_ok(online.results.size() == 2 and online.results.all(func(r: Dictionary) -> bool: return r["flags"] & 1 != 0), "both are home")
				_next()
		6:
			if _has("--watch") and online.results.is_empty():
				if t > 4.0 and t - delta <= 4.0:
					_shot("3-watching")
				return false
			elif _has("--watch") and _raced == 0.0:
				_raced = 1.0
				t = 0.0
			if t > 6.0:
				_ok(game.state == game.State.FINISHED and main.ui.results.shown and main.ui.results.result["classification"].size() == 2, "the results card")
				_ok(not main.ui.online._waiting.visible and not main.ui.celebration.visible, "and nothing else")
				_ok(main.car.linear_velocity.length() > 5.0, "the car drives on behind it: %.0f km/h" % main.car.speed_kmh)
				_shot("5-results")
				if not _has("--watch"):
					main.ui.results._on_continue()
				_next()
		7:
			if game.state == game.State.MENU and main.ui.online.page in ["lobby", "next"] and t > 3.0:
				_ok(main._online_drivers.is_empty() and not online.racing, "back in the room, cars cleared")
				_shot("6-after")
				online.leave()
				_next()
		8:
			return _end()
	return false


func _end() -> bool:
	print("online smoke: %d failures" % failures)
	quit(1 if failures > 0 else 0)
	return true
