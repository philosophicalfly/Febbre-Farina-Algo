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
