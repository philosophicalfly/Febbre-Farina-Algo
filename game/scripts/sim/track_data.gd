extends RefCounted
## What the rules need of a track, read from its .json and .bin files without building any mesh:
## the road, the roadside things, the checkpoints and the starting grid.

const Road := preload("res://scripts/world/track.gd")
const GRID_GAP := 5.0 ## as Main.RACE_GRID_GAP and RACE_GRID_LAT
const GRID_LAT := 2.2

var track: Road
var obstacles: Array = [] ## [s, lat, kind]
var checkpoints := PackedFloat32Array() ## lap progress of each; the last is the lap line
var pole_s := 0.0 ## absolute distance of grid slot 0


## A track of the World Tour, from the files that ship with the game.
static func load_world(id: String) -> RefCounted:
	var base := "res://assets/world/tracks/" + id
	return load_files(base + ".json", base + ".road.gz")


## The big file of a track, unpacked.
static func read_packed(bin_path: String) -> PackedByteArray:
	var blob := FileAccess.get_file_as_bytes(bin_path)
	return blob if blob.is_empty() else blob.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)


## Returns null if the files are not a track.
static func load_files(json_path: String, bin_path: String) -> RefCounted:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(json_path))
	if not meta is Dictionary:
		return null
	var blob := read_packed(bin_path)
	if blob.is_empty():
		return null
	for key: String in ["track", "road", "obstacles", "checkpoints", "spawn"]:
		if not (meta as Dictionary).has(key):
			return null
	var data: RefCounted = new()
	var at := int(meta["track"]["offset"])
	var road := Road.new()
	road.setup(blob.slice(at, at + int(meta["track"]["bytes"])).to_float32_array(), meta["road"], bool(meta.get("closed", true)))
	data.track = road
	for o: Dictionary in meta["obstacles"]:
		data.obstacles.append([float(o["s"]), float(o["lat"]), int(o["kind"])])
	for c: Dictionary in meta["checkpoints"]:
		data.checkpoints.append(float(c["s"]))
	var p: Array = meta["spawn"]["pos"]
	var spawn := Vector3(p[0], p[1], p[2])
	data.pole_s = road.abs_s(road.nearest(spawn), spawn)
	return data


## [distance along the road, metres right of the middle] of grid slot `g` (0: pole).
func grid(g: int) -> Array:
	return [track.wrap_s(pole_s - GRID_GAP * g), -GRID_LAT if g % 2 == 0 else GRID_LAT]
