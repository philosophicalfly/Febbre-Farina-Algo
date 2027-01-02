extends RefCounted
## The World Tour's scenery is built here, in the order the player can reach it.

const WorldForge := preload("res://scripts/world/world_forge.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")


func test_the_queue_runs_ahead_of_the_player(t) -> void:
	var tour := WorldTour.new(WorldTour.load_countries())
	var ids: Array = WorldForge.wanted(tour)
	t.ok(ids.slice(0, 3) == tour.race_ids("br"), "the first three first")
	t.ok(ids.slice(3) == tour.race_ids(tour.next_to_open()), "then the next country's")
	tour.all_open = true
	ids = WorldForge.wanted(tour)
	t.ok(ids.size() == 63 and ids.slice(0, 6) == WorldForge.wanted(tour).slice(0, 6), "all of them, the same ones first")


func test_a_built_track_drives_on_the_shipped_road(t) -> void:
	var id := "wt_br_1"
	t.ok(AlgoLib.exists(id) and not AlgoLib.card(id).is_empty(), "its card ships")
	t.ok(AlgoLib.built(id) or AlgoLib.build_now(id), "it builds here")
	if not AlgoLib.built(id):
		return
	var world := ThemeWorld.new()
	world.map_id = id
	world.build()
	var shipped := TrackData.load_world(id)
	t.ok(world.track.built_s == shipped.track.built_s and world.obstacles.size() == shipped.obstacles.size(), "road and roadside as shipped")
	world.free()


func test_scenery_of_another_road_is_never_shown(t) -> void:
	var own := AlgoLib.built_dir
	AlgoLib.built_dir = "user://test_world"
	DirAccess.make_dir_recursive_absolute(AlgoLib.built_dir)
	for name: String in ["wt_br_2.scene.json", "wt_br_2-00000000.scene.json"]:
		FileAccess.open(AlgoLib.built_dir.path_join(name), FileAccess.WRITE).store_string("{}")
	t.ok(not AlgoLib.built("wt_br_2"), "built for another road")
	FileAccess.open(AlgoLib.path("wt_br_2", ".scene.json"), FileAccess.WRITE).store_string("{}")
	t.ok(AlgoLib.built("wt_br_2"), "built for this one")
	AlgoLib.empty_folder(AlgoLib.built_dir)
	AlgoLib.built_dir = own


func test_a_new_game_brings_its_own_generator(t) -> void:
	var home := "user://test_generator"
	DirAccess.make_dir_recursive_absolute(home + "/old")
	for old: String in ["/version", "/build.py", "/old/gone.py"]: # left by the game before, which had the same version number
		FileAccess.open(home + old, FileAccess.WRITE).store_string("1")
	for made: String in ["one", "two"]:
		var zip := ZIPPacker.new()
		zip.open("user://test.zip")
		zip.start_file("build.py")
		zip.write_file(made.to_utf8_buffer())
		zip.close_file()
		zip.close()
		AlgoLib._unpack("user://test.zip", home)
		t.ok(FileAccess.get_file_as_string(home + "/build.py") == made, "the generator of game " + made)
		t.ok(not FileAccess.file_exists(home + "/old/gone.py"), "nothing of the old one")
	DirAccess.remove_absolute(home + "/build.py")
	AlgoLib._unpack("user://test.zip", home)
	t.ok(not FileAccess.file_exists(home + "/build.py"), "the same game does not unpack it again")
	AlgoLib.empty_folder(home)
	DirAccess.remove_absolute("user://test.zip")
