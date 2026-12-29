extends RefCounted
## The tracks this server can race: the pool trackpool.py fills, or else some of the World Tour.
## They are read ahead of time on a thread, so that a start never makes the running races wait.

const Config := preload("res://server/config.gd")
const Room := preload("res://server/room.gd")
const Wire := preload("res://scripts/net/race_wire.gd")
const TrackFetch := preload("res://scripts/net/track_fetch.gd")

var _config: Config
var _ready := {} ## id -> TrackData
var _unreadable := {} ## ids not worth another try
var _thread: Thread
var _reading := ""
var _crypto := Crypto.new()


func _init(config: Config) -> void:
	_config = config


## The TRACK message of a track not among `raced`, if there is one; {} when none can be read.
func pick(raced: Array[String]) -> Dictionary:
	var able := _rows()
	if _config.pool != "":
		able = _loaded(able)
	var fresh := able.filter(func(r: Dictionary) -> bool: return not r["id"] in raced)
	var choice := fresh if not fresh.is_empty() else able
	if choice.is_empty():
		return {}
	var row: Dictionary = choice[_crypto.generate_random_bytes(2).decode_u16(0) % choice.size()]
	if data(row["id"]) == null:
		return {}
	var track := {"id": row["id"], "url": _config.track_url if row.has("bin_sha") else ""}
	for key: String in Wire.TRACK_FILES.values():
		track[key] = str(row.get(key, ""))
	track["bytes"] = int(row.get("bytes", 0))
	return track


## Those already read. Just after the start there are none: then one is read now.
func _loaded(rows: Array) -> Array:
	var able := rows.filter(func(r: Dictionary) -> bool: return _ready.has(r["id"]))
	if able.is_empty():
		for r: Dictionary in rows:
			if data(r["id"]) != null:
				return [r]
	return able


func data(id: String) -> RefCounted:
	if not _ready.has(id) and not _unreadable.has(id):
		_keep(id, TrackFetch.read(id, _config.pool))
	return _ready.get(id)


## Reads what is missing, one track a call, and forgets what left the pool and is raced by none of `rooms`.
func stock(rooms: Dictionary) -> void:
	if _thread != null:
		if _thread.is_alive():
			return
		_keep(_reading, _thread.wait_to_finish())
		_thread = null
	if _config.pool == "":
		return
	var ids := _rows().map(func(r: Dictionary) -> String: return r["id"])
	var racing := rooms.values().map(func(r: Room) -> String: return r.track.get("id", ""))
	for id: String in _ready.keys():
		if not id in ids and not id in racing:
			_ready.erase(id)
	for id: String in ids:
		if not _ready.has(id) and not _unreadable.has(id):
			_reading = id
			_thread = Thread.new()
			_thread.start(TrackFetch.read.bind(id, _config.pool), Thread.PRIORITY_LOW)
			return


func close() -> void:
	if _thread != null:
		_thread.wait_to_finish()


func _keep(id: String, track: RefCounted) -> void:
	if track != null:
		_ready[id] = track
	else:
		_unreadable[id] = true


## The pool's list as trackpool.py wrote it, or while that is empty the World Tour tracks set for this.
func _rows() -> Array:
	var path := _config.pool + "/pool.json"
	var list: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if _config.pool != "" and FileAccess.file_exists(path) else null
	if list is Array and not list.is_empty():
		return list
	return Array(_config.tracks.split(",", false)).map(func(id: String) -> Dictionary: return {"id": id})
