extends SceneTree
## Offline still works through the game's own screens: a race against the rivals, a time trial and
## a split screen race, each driven for a few seconds with the throttle down.
##   godot --headless --path game -s res://tests/offline_smoke.gd

const RUNS := [["race", "wt_br_1"], ["time_trial", "wt_it_1"], ["split", "wt_jp_1"], ["time_trial", "wt_no_3"],
		["race", "wt_bo_2"], ["race", "wt_is_2"], ["race", "wt_aq_3"], ["time_trial", "wt_us_2"]]
var game: Node
var at := -1
var frames := 0
var waited := 0
var failures := 0


func _initialize() -> void:
	root.add_child((load("res://scenes/main.tscn") as PackedScene).instantiate())


func _process(_delta: float) -> bool:
	game = root.get_node(^"Game")
	# the game ignores a request while it is still booting
	if at < 0 and game.state != game.State.MENU:
		return false
	if at < 0 or frames >= 90 * 12:
		if at >= 0:
			_report()
		at += 1
		if at >= RUNS.size():
			print("offline smoke: %d failures" % failures)
			quit(1 if failures > 0 else 0)
			return true
		frames = 0
		waited = 0
		Input.action_press(&"throttle")
		if RUNS[at][0] == "split":
			game.request_split(RUNS[at][1])
		else:
			game.request_start(RUNS[at][1], RUNS[at][0])
	return false


func _physics_process(_delta: float) -> bool:
	# loading takes as long as it takes: the clock starts when there are cars
	if at >= 0:
		waited += 1
		if waited > 90 * 90:
			frames = 90 * 12
		elif not get_nodes_in_group(&"arcade_drivers").is_empty():
			frames += 1
	return false


func _report() -> void:
	var drivers := get_nodes_in_group(&"arcade_drivers")
	var moving := drivers.filter(func(d: Node) -> bool: return d.state.v > 15.0).size()
	var best := 0.0
	for d: Node in drivers:
		best = maxf(best, d.state.v)
	var good := drivers.size() >= 1 and moving >= maxi(1, drivers.size() - 2)
	failures += 0 if good else 1
	print("%-10s %-7s %d cars, %d moving, best %.0f km/h %s" % [RUNS[at][0], RUNS[at][1], drivers.size(), moving, best * 3.6, "ok" if good else "FAIL"])
