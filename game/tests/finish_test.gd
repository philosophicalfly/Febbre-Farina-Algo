extends SceneTree
## The finish offline, alone and with two to four players: the speed blur and the speed lines end at the flag, and the
## results come up with the amethyst
## the players won together. Every car is set down just before the line of the last lap.
##   godot --headless --path game -s res://tests/finish_test.gd [-- --shots DIR] (pictures: without --headless)

const RUNS := [1, 2, 3, 4]
const FAST := 70.0 ## m/s

var main: Node
var game: Node
var at := -1
var t := 0.0
var step := 0
var failures := 0
var shots := ""


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	shots = args[args.find("--shots") + 1] if "--shots" in args else ""
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)


func _ok(cond: bool, what: String) -> void:
	print("%s %s" % ["ok  " if cond else "FAIL", what])
	failures += 0 if cond else 1


func _shot(name: String) -> void:
	if shots != "":
		root.get_texture().get_image().save_png("%s/finish-%d-%s.png" % [shots, RUNS[at], name])


func _next() -> void:
	step += 1
	t = 0.0


func _players() -> Array:
	return [main.car] + main.mates


## Whether any view is blurred or streaked with speed lines.
func _blurred() -> bool:
	if main._split == null:
		return main.post._blur_rect.visible or main.post._speed > 0.01
	return range(RUNS[at]).any(func(i: int) -> bool: return main._split._cameras[i].is_processing() and main._split._lines[i].visible)


func _process(delta: float) -> bool:
	game = root.get_node(^"Game")
	t += delta
	match step:
		0:
			if game.state == game.State.MENU:
				at += 1
				if at >= RUNS.size():
					print("finish: %d failures" % failures)
					quit(1 if failures > 0 else 0)
					return true
				if RUNS[at] == 1:
					game.request_start("wt_jp_1", "race")
				else:
					game.request_split("wt_jp_1", RUNS[at])
				_next()
		1:
			if game.state == game.State.RACING and t > 1.0:
				for i in main.race.entrants.size():
					_set_down(main.race.entrants[i].car, 260.0 + 12.0 * i if main.race.entrants[i].car in _players() else 320.0 + 10.0 * i)
				_share_purples()
				_next()
		2:
			if t > 1.0 and t - delta <= 1.0:
				_ok(shots == "" or _blurred(), "%d at speed: the view streaks" % RUNS[at])
				_shot("speed")
			if _players().all(func(c: Node) -> bool: return main.race.entrant_of(c).finished):
				_next()
			elif t > 30.0:
				_ok(false, "%d reach the flag" % RUNS[at])
				_next()
		3:
			if t > 0.7:
				_ok(not _blurred(), "%d home: sharp again" % RUNS[at])
				_shot("flag")
				_next()
		4:
			if t > 9.0:
				_ok(game.state == game.State.FINISHED and main.ui.results.visible and not _blurred(), "%d: results" % RUNS[at])
				_ok(main.ui.results._gem_line.visible, "%d: %s" % [RUNS[at], main.ui.results._gem_line.text])
				_shot("results")
				game.request_menu()
				step = 0
	return false


## Before the line of the last lap, at full speed.
func _set_down(car: Node, before: float) -> void:
	var race: Node = main.race
	var track: RefCounted = race.track
	var e: RefCounted = race.entrant_of(car)
	var state: RefCounted = car.get_node(^"ArcadeDriver").state
	state.s = track.wrap_s(track.start_s + track.length - before)
	state.v = FAST
	e.laps_done = race.laps - 1
	e.next_cp = race.checkpoints.size() - 1
	e.dist = race.laps * track.length - before
	e.idx = track.index_at_abs(state.s)
	e.last_p = track.length - before
	e.last_pos = track.position_at_abs(state.s)


## The purple sectors, shared out among the players: the first to one, the rest to the last.
func _share_purples() -> void:
	main.race.best_sectors.assign([1.0, 1.0, 1.0])
	for i in 3:
		main.race.entrant_of(_players()[0 if i == 0 else -1]).best_sectors[i] = 1.0
