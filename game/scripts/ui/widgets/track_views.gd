extends RefCounted
## The made previews of the tracks (tools/febbre/preview.py), shared by every menu. A file is read
## on a worker thread, its cells are uploaded a few a frame, and it then stays loaded, so going back
## to a track, or on to one fetched ahead, takes no time at all. Call pump() once a frame.

const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const RoadMesh := preload("res://scripts/world/road_mesh.gd")
const PER_FRAME := 10 ## cells uploaded a frame
const KEEP := 6 ## each is some 16 MB

static var _views: Dictionary = {} ## id -> {"head", "floats", "meshes", "skins" (the material of a road piece, else -1), "centres", "radii", "water" (the numbers of the falls)}
static var _order: Array = [] ## of _views, the oldest first
static var _wanted: Array = [] ## what was asked for last, the most wanted first: never let go
static var _asked: Array = [] ## those of them still to load
static var _id := "" ## the one being loaded
static var _thread: Thread
static var _data: Dictionary = {}
static var _cells: Array = []
static var _maker := -1 ## preview.py writing a missing file
static var _failed: Dictionary = {}


static func ready(id: String) -> bool:
	return _views.has(id)


## The view of a ready track, marked as just used.
static func view(id: String) -> Dictionary:
	_order.erase(id)
	_order.append(id)
	return _views[id]


## Load these, the first one before anything else, and hold on to them; no more than KEEP.
static func want(ids: Array) -> void:
	_wanted = ids.slice(0, KEEP)
	_asked = _wanted.filter(func(i: String) -> bool: return i != "" and i != _id and not _views.has(i) and not _failed.has(i))


## Lets the loaded previews go: nobody looks at them during a race.
static func clear() -> void:
	_views.clear()
	_order.clear()
	_asked.clear()


static func pump() -> void:
	if _thread != null:
		if _thread.is_alive():
			return
		_data = _thread.wait_to_finish()
		_thread = null
		if _data.is_empty():
			_failed[_id] = true
			_id = ""
			return
		_cells = _data["cells"]
		_data.erase("cells")
	if not _data.is_empty():
		_upload()
		return
	if _maker > 0:
		if OS.is_process_running(_maker):
			return
		_maker = -1
		if not FileAccess.file_exists(AlgoLib.path(_id, ".view")):
			_failed[_id] = true
			_id = ""
			return
		_start()
		return
	if _asked.is_empty():
		return
	_id = _asked.pop_front()
	if FileAccess.file_exists(AlgoLib.path(_id, ".view")):
		_start()
	else: # a track from before previews, or one fetched: make it now
		var base := AlgoLib.path(_id, ".json").trim_suffix(".json")
		_maker = OS.create_process(AlgoLib.python(), [AlgoLib.tool_path("preview.py"), ProjectSettings.globalize_path(base)])
		if _maker <= 0:
			_failed[_id] = true
			_id = ""


static func _start() -> void:
	_thread = Thread.new()
	_thread.start(_load.bind(AlgoLib.path(_id, ".view")))


## Worker thread: the file is read and cut up; no vertex is touched one by one.
static func _load(path: String) -> Dictionary:
	var blob := FileAccess.get_file_as_bytes(path).decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
	if blob.size() < 8:
		return {}
	var head: Variant = JSON.parse_string(blob.slice(4, 4 + blob.decode_u32(0)).get_string_from_utf8())
	if not head is Dictionary:
		return {}
	var body := 4 + blob.decode_u32(0)
	var cells: Array = []
	for c: Array in head["cells"]:
		var n := int(c[4])
		var at := body + int(c[5])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = blob.slice(at, at + n * 12).to_vector3_array()
		arrays[Mesh.ARRAY_CUSTOM0] = blob.slice(at + n * 12, at + n * 16)
		cells.append([arrays, Vector3(c[0], c[1], c[2]), float(c[3]), -1])
	for r: Dictionary in head.get("roads", []):
		cells.append([RoadMesh.arrays(blob, r, body + int(r["offset"])), Vector3(r["c"][0], r["c"][1], r["c"][2]), float(r["r"]), int(r["skin"])])
	var falls: Array = head.get("falls", []) # last in the file
	var water := PackedByteArray() if falls.is_empty() else blob.slice(body + int(falls[0]["offset"]))
	return {"head": head, "water": water, "floats": blob.slice(body, body + int(head["floats"])).to_float32_array(), "cells": cells,
			"meshes": [], "skins": PackedInt32Array(), "centres": PackedVector3Array(), "radii": PackedFloat32Array()}


static func _upload() -> void:
	for k in mini(PER_FRAME, _cells.size()):
		var c: Array = _cells.pop_back()
		(_data["meshes"] as Array).append(RoadMesh.mesh(c[0]))
		# (packed arrays are copied out of a dictionary: put them back)
		var centres: PackedVector3Array = _data["centres"]
		var radii: PackedFloat32Array = _data["radii"]
		var skins: PackedInt32Array = _data["skins"]
		centres.append(c[1])
		radii.append(c[2])
		skins.append(c[3])
		_data["centres"] = centres
		_data["radii"] = radii
		_data["skins"] = skins
	if not _cells.is_empty():
		return
	_store(_id, _data)
	_data = {}
	_id = ""


## Keeps a loaded view, and lets go of the oldest that nobody asks for.
static func _store(id: String, data: Dictionary) -> void:
	_views[id] = data
	_order.erase(id)
	_order.append(id)
	for old: String in _order.duplicate():
		if _order.size() <= KEEP:
			return
		if not old in _wanted:
			_order.erase(old)
			_views.erase(old)
