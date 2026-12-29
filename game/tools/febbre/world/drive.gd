extends SceneTree
## Races every World Tour track with the AI at the player's wheel and reports each finish:
##   godot --headless --path game --fixed-fps 60 -s res://tools/febbre/world/drive.gd -- [ids ...]

const LIMIT := 400.0 ## s of racing before a track is given up

var ids: Array = []
var game: Node
var at := -1
var racing := 0.0
var driven := false
var result: Dictionary = {}
var failures := 0


func _initialize() -> void:
	ids = OS.get_cmdline_user_args()
	if ids.is_empty():
		for f in DirAccess.get_files_at("res://assets/world/tracks"):
			if f.ends_with(".road.gz"):
				ids.append(f.trim_suffix(".road.gz"))
		ids.sort()
	root.add_child((load("res://scenes/main.tscn") as PackedScene).instantiate())


func _process(delta: float) -> bool:
	if game == null:
		game = root.get_node(^"Game")
		game.race_finished.connect(func(r: Dictionary) -> void: result = r)
	if at < 0:
		if game.state == game.State.MENU:
			_next()
		return false
	var drivers := get_nodes_in_group(&"arcade_drivers")
	if not driven and game.state == game.State.COUNTDOWN and game.player_car != null:
		var d: Node = game.player_car.get_node(^"ArcadeDriver")
		var brain := RivalBrain.new()
		brain.setup(d.state)
		d.brain = brain
		driven = true
	if game.state == game.State.RACING:
		racing += delta
	if not result.is_empty() or racing > LIMIT:
		_report(drivers)
		if at + 1 >= ids.size():
			print("drive: %d tracks, %d failures" % [ids.size(), failures])
			game.request_quit(1 if failures > 0 else 0)
			return true
		_next()
	return false


func _next() -> void:
	at += 1
	racing = 0.0
	driven = false
	result = {}
	game.request_world_race(ids[at], 1)


func _report(drivers: Array) -> void:
	var card: Dictionary = game.get_map(ids[at])
	var time := float(result.get("time", 0.0))
	var stuck := drivers.filter(func(d: Node) -> bool: return d.state.v < 5.0).size()
	var good := not result.is_empty() and stuck <= 2
	failures += 0 if good else 1
	var winner := 0.0
	var rows: Array = result.get("classification", [])
	if not rows.is_empty():
		winner = float(rows[0]["time"])
	print("%s %s time %.1f P%d winner %.1f gold %.1f stuck %d" % ["OK" if good else "FAIL", ids[at], time,
			int(result.get("position", 0)), winner, float(card.get("medals", {}).get("gold", 0.0)), stuck])
