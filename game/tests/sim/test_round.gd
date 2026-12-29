extends RefCounted
## Five styles: the shelf of generated tracks and the podium's places.

const TrackData := preload("res://scripts/sim/track_data.gd")
const SimTest := preload("res://tests/sim/test_sim.gd")
const LIB := "res://scripts/world/algo_lib.gd"
const DIR := "user://algo_test"


## Sixteen bots get round loops and point-to-point roads.
func test_new_tracks_are_driven(t) -> void:
	for id in ["wt_bo_2", "wt_is_2", "wt_vn_2", "wt_aq_3"]:
		var sim = SimTest.bot_race(id, 16, 3)
		var none := PackedInt32Array()
		var ticks := 0
		while sim.rules.finishers < 16 and ticks < 90 * 300:
			sim.step(none)
			ticks += 1
		t.ok(sim.rules.finishers == 16, "%s: %d finished" % [id, sim.rules.finishers])


## A generated track with a made up style, on disk in the test's own folder.
static func _fake(lib: GDScript, n: int, style: String, mood := "sunny") -> String:
	var id := "algo_%d" % n
	for suffix: String in lib.SUFFIXES:
		var f := FileAccess.open("%s/%s%s" % [DIR, id, suffix], FileAccess.WRITE)
		f.store_string(JSON.stringify({"card": {"id": id, "name": id}, "algo": {"character": style, "vibe": mood, "version": load("res://scripts/world/algo_lib.gd").VERSION if mood != "" else 0}}))
	return id


func test_shelf_keeps_two_of_each(t) -> void:
	if not ResourceLoader.exists(LIB):
		t.ok(true, "not the full game")
		return
	var lib: GDScript = load(LIB)
	var was: String = lib.dir
	DirAccess.make_dir_recursive_absolute(DIR)
	for file in DirAccess.get_files_at(DIR):
		DirAccess.remove_absolute(DIR + "/" + file)
	lib.dir = DIR
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var n := 1000
	for style: String in lib.STYLES:
		for k in 2:
			n += 1
			_fake(lib, n, style)
	t.ok(lib.shelf().size() == 10 and lib.missing_styles().is_empty(), "a full shelf")
	for round_ in 25:
		var raced: String = lib.shelf()[rng.randi_range(0, 9)]
		var style: String = lib.style(raced)
		lib.mark_raced(raced)
		t.ok(lib.missing_styles() == [style], "finishing a %s track asks for a %s one: %s" % [style, style, lib.missing_styles()])
		t.ok(lib.shelf().size() == 9 and not raced in lib.shelf(), "a finished track is off the shelf at once")
		n += 1
		var fresh := _fake(lib, n, style)
		lib.prune([])
		var shelf: Array = lib.shelf()
		t.ok(shelf.size() == 10 and fresh in shelf and not raced in shelf, "the new one takes its place")
		for s: String in lib.STYLES:
			t.ok(shelf.filter(func(id: String) -> bool: return lib.style(id) == s).size() == 2, "two of %s" % s)
	# a track from before moods is offered only until a new one is built
	lib.mark_raced(lib.shelf().filter(func(id: String) -> bool: return lib.style(id) == lib.STYLES[0])[0])
	var old := _fake(lib, n + 1, lib.STYLES[0], "")
	t.ok(lib.missing_styles() == [lib.STYLES[0]] and old in lib.shelf(), "an old track is on offer and due for replacement")
	_fake(lib, n + 2, lib.STYLES[0])
	t.ok(lib.missing_styles().is_empty() and not old in lib.shelf(), "the new one takes the old one's place")
	# REGEN: all go but the saved one, half built ones too
	var mine: String = lib.shelf()[0]
	lib.keep(mine, "Mine")
	FileAccess.open(DIR + "/algo_77.bin.gz", FileAccess.WRITE).store_string("half")
	lib.wipe()
	t.ok(lib.shelf().is_empty() and lib.missing_styles().size() == 10 and lib.raced().is_empty(), "an empty shelf, ten to build")
	t.ok(lib.is_saved(mine) and lib.exists(mine) and not FileAccess.file_exists(DIR + "/algo_77.bin.gz"), "only the saved track is left")
	for file in DirAccess.get_files_at(DIR):
		DirAccess.remove_absolute(DIR + "/" + file)
	DirAccess.remove_absolute(DIR)
	lib.dir = was


## A finished track vanishes unless it is saved; every list runs from the oldest to the latest.
func test_finished_tracks_vanish(t) -> void:
	if not ResourceLoader.exists(LIB):
		t.ok(true, "not the full game")
		return
	var lib: GDScript = load(LIB)
	var was: String = lib.dir
	DirAccess.make_dir_recursive_absolute(DIR)
	lib.dir = DIR
	var ids: Array = []
	for n in [9, 10, 101, 102, 2003]: # as text "10" would come before "9"
		ids.append(_fake(lib, n, lib.STYLES[ids.size()]))
	t.ok(lib.shelf() == ids and lib.unplayed() == ids, "oldest first, latest last: %s" % [lib.shelf()])
	FileAccess.open(DIR + "/algo_101.view", FileAccess.WRITE).store_string("preview")
	FileAccess.open(DIR + "/algo_1010.json", FileAccess.WRITE).store_string("another track")
	lib.mark_raced("algo_101")
	t.ok(lib.vanish("algo_101"), "finished and not saved: gone")
	t.ok(Array(DirAccess.get_files_at(DIR)).filter(func(f: String) -> bool: return f.begins_with("algo_101.") or f.begins_with("algo_101_")).is_empty(), "no file of it is left")
	t.ok(FileAccess.file_exists(DIR + "/algo_1010.json"), "a track with a longer number stays")
	t.ok(lib.card("algo_101").is_empty() and not "algo_101" in lib.shelf(), "no menu can show it")
	for id: String in ["algo_2003", "algo_9"]:
		lib.keep(id, "Mine " + id)
		lib.mark_raced(id)
		t.ok(not lib.vanish(id) and lib.exists(id), "a saved track stays")
	t.ok(lib.shelf() == ["algo_10", "algo_102"], "a saved track shows only among the saved")
	t.ok(lib.saved().map(func(e: Dictionary) -> String: return e["id"]) == ["algo_9", "algo_2003"], "saved: oldest first too")
	t.ok(not lib.vanish("wt_br_1") and not lib.vanish(""), "shipped tracks never go")
	for file in DirAccess.get_files_at(DIR):
		DirAccess.remove_absolute(DIR + "/" + file)
	DirAccess.remove_absolute(DIR)
	lib.dir = was


func test_podium_places(t) -> void:
	var path := "res://scripts/ui/widgets/podium.gd"
	if not ResourceLoader.exists(path):
		t.ok(true, "not the full game")
		return
	var podium: GDScript = load(path)
	var rows := func(points: Array) -> Array: return points.map(func(p: int) -> Dictionary: return {"points": p})
	t.ok(podium.places(rows.call([101, 101, 91])) == [1, 1, 3], "two golds and a bronze")
	t.ok(podium.places(rows.call([101, 91, 91])) == [1, 2, 2], "two silvers")
	t.ok(podium.places(rows.call([9, 8, 7])) == [1, 2, 3], "no tie")
