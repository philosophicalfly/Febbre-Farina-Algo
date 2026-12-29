extends RefCounted
## A generated track goes when its results do, unless it is saved, and a championship still scores on it.

const UIApi := preload("res://scripts/ui/ui_api.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const DIR := "user://algo_vanish_test"

var _was := {}


static func _fake(n: int, style: String) -> String:
	var id := "algo_%d" % n
	for suffix: String in AlgoLib.SUFFIXES:
		FileAccess.open("%s/%s%s" % [DIR, id, suffix], FileAccess.WRITE).store_string(JSON.stringify(
				{"card": {"id": id, "name": id}, "algo": {"character": style, "vibe": "sakura", "version": AlgoLib.VERSION}}))
	return id


func _begin(game: Node) -> void:
	for key: String in ["map_id", "mode", "championship_active", "world_race", "championship", "players", "records", "state"]:
		_was[key] = game.get(key)
	_was["dir"] = AlgoLib.dir
	DirAccess.make_dir_recursive_absolute(DIR)
	AlgoLib.dir = DIR
	AlgoLib._cards.clear()
	game.records = {}
	game.championship_active = false
	game.world_race = false


func _end(game: Node) -> void:
	for file in DirAccess.get_files_at(DIR):
		DirAccess.remove_absolute(DIR + "/" + file)
	DirAccess.remove_absolute(DIR)
	AlgoLib.dir = _was["dir"]
	AlgoLib._cards.clear()
	_was.erase("dir")
	for key: String in _was:
		game.set(key, _was[key])


func test_leaving_the_results_deletes_the_track(t) -> void:
	var game: Node = UIApi.game()
	t.ok(not game.persistent, "the player's own save is out of reach")
	_begin(game)
	var ids: Array = range(1, 6).map(func(n: int) -> String: return _fake(n, AlgoLib.STYLES[n - 1]))
	# given up half way: it stays on offer
	game.notify_session_started(ids[0], game.MODE_RACE)
	game._drop_finished()
	t.ok(AlgoLib.shelf() == ids, "a race nobody finished leaves the track alone")
	# finished: off every list at once, on disk while its results show (Save, Retry)
	game.notify_finished({"time": 60.0, "classification": []})
	t.ok(AlgoLib.exists(ids[0]) and not ids[0] in AlgoLib.shelf(), "its results can still save it")
	game.notify_session_started(ids[0], game.MODE_RACE)
	t.ok(AlgoLib.exists(ids[0]), "Retry keeps it")
	game.notify_session_started(ids[1], game.MODE_TIME_TRIAL)
	t.ok(not AlgoLib.exists(ids[0]), "on to another race: gone")
	# a time trial goes with its record
	game.notify_finished({"time": 50.0, "splits": []})
	t.ok(game.records.has(ids[1]), "a record while it is there")
	game._drop_finished()
	t.ok(not AlgoLib.exists(ids[1]) and not game.records.has(ids[1]), "track and record are gone")
	# saved: stays, among the saved only
	game.notify_session_started(ids[2], game.MODE_TIME_TRIAL)
	game.notify_finished({"time": 50.0, "splits": []})
	AlgoLib.keep(ids[2], "Mine")
	game._drop_finished()
	t.ok(AlgoLib.is_saved(ids[2]) and game.records.has(ids[2]) and AlgoLib.shelf() == [ids[3], ids[4]], "a saved one is only among the saved")
	_end(game)


func test_championship_scores_then_drops(t) -> void:
	for count in range(1, 5):
		_championship_of(t, count)


func _championship_of(t, count: int) -> void:
	var game: Node = UIApi.game()
	_begin(game)
	for n in 10:
		_fake(n + 1, AlgoLib.STYLES[n % 5])
	game.new_cup(count)
	game.players = count
	game.championship_active = true
	var names: Array = game.player_names(count)
	for round_ in 5:
		var id := str(game.cup_maps()[round_]["id"])
		t.ok(id != "", "round %d has a track" % round_)
		game.notify_session_started(id, game.MODE_RACE)
		var result := {"time": 60.0, "classification": names.map(func(n: String) -> Dictionary: return {"name": n, "finished": true})}
		game.notify_finished(result)
		t.ok(result.has("championship") and int(game.championship["round"]) == round_ + 1, "round %d counts" % round_)
		t.ok(game.cup_maps()[round_].has("raced"), "the round shows as raced")
		game._drop_finished()
		t.ok(not AlgoLib.exists(id), "its track is gone")
	t.ok(AlgoLib.shelf().size() == 5, "the other five are still on offer")
	var table: Array = game.standings()
	t.ok(table.size() == 16, "%d players: sixteen in the table, not %d" % [count, table.size()])
	for k in count:
		t.ok(table[k]["name"] == names[k] and table[k]["points"] == 5 * game.POINTS[k], "%s scored every round" % names[k])
	t.ok(game.rival_field().size() == 16 - count, "the rivals fill the grid")
	_end(game)


func test_tracks_of_an_older_generator_are_replaced(t) -> void:
	var game: Node = UIApi.game()
	_begin(game)
	var made := FileAccess.get_file_as_string("res://tools/febbre/algo_tracks.py")
	t.ok(made.contains("\nVERSION = %d " % AlgoLib.VERSION), "the generator and the game agree on the version")
	var id := _fake(1, AlgoLib.STYLES[0])
	t.ok(AlgoLib.missing_styles().size() == AlgoLib.STYLES.size() * AlgoLib.PER_STYLE - 1, "one of today's fills a place")
	var path := AlgoLib.path(id, ".json")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	meta["algo"]["version"] = AlgoLib.VERSION - 1
	FileAccess.open(path, FileAccess.WRITE).store_string(JSON.stringify(meta))
	AlgoLib._cards.clear()
	t.ok(AlgoLib.missing_styles().size() == AlgoLib.STYLES.size() * AlgoLib.PER_STYLE, "an older one is to be replaced")
	t.ok(AlgoLib.shelf() == [id], "and is offered until then")
	_end(game)


func test_the_builder_gets_the_machine_when_nobody_drives(t) -> void:
	var game: Node = UIApi.game()
	_begin(game)
	var forge: Node = game.forge
	game.state = game.State.RACING
	forge.duty = 0.05 # where a race with dropped frames leaves it
	forge._starved = false
	forge._idle_wait = 4.0
	forge._pace(2.0)
	t.ok(forge.duty <= forge.MAX_DUTY, "a race keeps the builder small")
	game.set_state(game.State.FINISHED)
	t.ok(forge._idle_wait <= 0.0, "the flag has the shelf looked over at once")
	forge._pace(0.0)
	t.ok(forge.duty == float(AlgoLib.jobs()), "and the builder at full speed, whatever the frame rate")
	_end(game)


func test_pruning_leaves_no_file_behind(t) -> void:
	var game: Node = UIApi.game()
	_begin(game)
	var ids: Array = range(1, 4).map(func(n: int) -> String: return _fake(n, AlgoLib.STYLES[0]))
	for id: String in ids:
		for suffix: String in ["_shade.gz", ".view"]:
			FileAccess.open(AlgoLib.path(id, suffix), FileAccess.WRITE).store_string("x")
	AlgoLib.keep(ids[0], "Mine")
	AlgoLib.mark_raced(ids[0])
	AlgoLib.mark_raced(ids[1])
	FileAccess.open(DIR + "/algo_9.view", FileAccess.WRITE).store_string("x") # left by an older version
	AlgoLib.prune([])
	var left := Array(DirAccess.get_files_at(DIR)).filter(func(file: String) -> bool: return file.begins_with(AlgoLib.PREFIX))
	t.ok(left.all(func(file: String) -> bool: return AlgoLib._id_of(file) in [ids[0], ids[2]]), "nothing of a track that went")
	t.ok(left.size() == 12, "the saved one and the one on offer are whole")
	_end(game)
