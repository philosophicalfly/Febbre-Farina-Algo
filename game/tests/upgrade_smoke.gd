extends SceneTree
## The game over the folder that an older release left (net-lab/check-upgrade.sh): a World Tour track gets scenery that
## stands beside its road, the older tracks go, and the builder fills the shelf and comes to rest.

const TRACK := "wt_it_1"
const PATIENCE := 420.0 ## seconds
const REST := 12.0 ## ... without work are a rest


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var game: Node = root.get_node("Game")
	var lib: GDScript = load("res://scripts/world/algo_lib.gd")
	var forge: Node = game.forge
	game.persistent = true # the folder is made for this (check-upgrade.sh), so it may be used as a player's
	game.state = game.State.MENU
	lib.dir = "user://algo"
	lib.built_dir = "user://world/v%d" % lib.WORLD_BUILD
	var before: Array = game_tracks(lib)
	print("before: %d tracks, generator %s" % [before.size(), FileAccess.get_file_as_string("user://generator/version")])
	forge.world.want([TRACK])
	var batches := {}
	var rest := 0.0
	var waited := 0.0
	while rest < REST and waited < PATIENCE and batches.size() < 4:
		await create_timer(0.5).timeout
		waited += 0.5
		if forge.running():
			batches[forge.seed_value] = true
		rest = 0.0 if forge.running() or forge.world.busy() or not lib.built(TRACK) else rest + 0.5
	var after: Array = game_tracks(lib)
	var faults := {
		"no scenery for %s: %s" % [TRACK, forge.world.failed]: not lib.built(TRACK),
		"the builder does not come to rest after %d batches: %s" % [batches.size(), forge.failed]: rest < REST or forge.failed != "",
		"older tracks are still there": after.any(func(id: String) -> bool: return not lib.up_to_date(id)),
		"the shelf is not full": not lib.missing_styles().is_empty(),
	}
	for fault: String in faults:
		if faults[fault]:
			print("FAIL ", fault)
	print("after %d s: %d tracks in %d batches, %d faults" % [waited, after.size(), batches.size(), faults.values().count(true)])
	quit(mini(faults.values().count(true), 1))


static func game_tracks(lib: GDScript) -> Array:
	return Array(DirAccess.get_files_at(lib.dir)).filter(func(f: String) -> bool: return f.ends_with(".bin.gz")).map(
			func(f: String) -> String: return f.trim_suffix(".bin.gz"))
