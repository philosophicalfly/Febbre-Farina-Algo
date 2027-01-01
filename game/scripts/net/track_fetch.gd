extends Node
## Gets a generated track into user://net_tracks: built here from its seed (track_twin.gd) and checked against the
## SHA-256 the game server named. Only a file that differs, or a game without the generator, downloads from the server's
## web address. Ids and sizes are checked before anything touches the disk. World Tour tracks are built here (world_forge.gd).

const Wire := preload("res://scripts/net/race_wire.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")

signal done(ok: bool)
signal progressed(share: float)

const DIR := "user://net_tracks"
const FILES := Wire.TRACK_FILES
const PICTURE := ["_top.png", "_route.json"] ## what a card shows of a track
const SIZE_MAX := 40 * 1024 * 1024 ## one file
const CACHE_MAX := 300 * 1024 * 1024
const TRIES := 3 ## a file

var fetched_bytes := 0
var _track := {}
var _left: Array = []
var _tries := 0
var _http: HTTPRequest
var _forge: Node ## what builds World Tour scenery; none on the server and in the test players
var _building := "" ## the World Tour track waited for
var _twin: Node ## what builds the track here, while it does


static func safe_id(id: String) -> bool:
	var re := RegEx.create_from_string("^algo_[0-9]{1,12}$")
	return re.search(id) != null


## The .json and .bin.gz of a generated track in `dir`.
static func files(id: String, dir := DIR) -> Array:
	return ["%s/%s.json" % [dir, id], "%s/%s.bin.gz" % [dir, id]]


static func json_of(id: String, dir := DIR) -> String:
	return files(id, dir)[0] if safe_id(id) else "res://assets/world/tracks/%s.json" % id


## The track, generated or of the World Tour; null when it is not here.
static func read(id: String, dir := DIR) -> RefCounted:
	return TrackData.load_files(files(id, dir)[0], files(id, dir)[1]) if safe_id(id) else TrackData.load_world(id)


func _ready() -> void:
	_http = HTTPRequest.new()
	_http.body_size_limit = SIZE_MAX
	_http.timeout = 600.0 # a slow line gets there while the lobby fills
	var ca := OS.get_environment("FF_CA") # for tests: an authority of our own
	if ca != "":
		var chain := X509Certificate.new()
		chain.load(ca)
		_http.set_tls_options(TLSOptions.client(chain))
	_http.request_completed.connect(_on_done)
	add_child(_http)


## `track` is the TRACK message, or for its PICTURE alone a row of TRACKS with the "url". Answers with `done`.
func fetch(track: Dictionary, parts: Array = FILES.keys()) -> void:
	_track = track
	var id := str(track["id"])
	var game := get_node_or_null(^"/root/Game")
	if not safe_id(id) and parts == PICTURE:
		done.emit(true) # it ships with the game
		return
	if not safe_id(id):
		var here := id.is_valid_filename() and FileAccess.file_exists("res://assets/world/tracks/%s.json" % id)
		_forge = game.forge.world if here and game != null else null
		if _forge == null or _forge.share([id]) >= 1.0:
			done.emit(here)
		else:
			_building = id
			_forge.want([id])
		return
	DirAccess.make_dir_recursive_absolute(DIR)
	_left = parts.filter(func(suffix: String) -> bool: return not _matches(id, suffix))
	_tries = 0
	if parts != PICTURE and not _left.is_empty() and game != null:
		for suffix: String in _left:
			DirAccess.remove_absolute("%s/%s%s" % [DIR, id, suffix])
		_twin = game.forge.twin
		_twin.want([id])
		return
	_next()


## Whether this file is here, and the same as the server's. The server's picture is a smaller one: any will do.
func _matches(id: String, suffix: String) -> bool:
	var path := "%s/%s%s" % [DIR, id, suffix]
	return FileAccess.file_exists(path) and (suffix in PICTURE or FileAccess.get_sha256(path) == _track[FILES[suffix]])


## Builds the next tracks of a championship while nobody waits for them.
func build_ahead(ids: Array) -> void:
	var game := get_node_or_null(^"/root/Game")
	if game != null:
		game.forge.twin.want(ids)


func _process(_delta: float) -> void:
	if _building != "":
		var share: float = _forge.share([_building])
		progressed.emit(share)
		if share >= 1.0 or _forge.failed != "":
			_building = ""
			done.emit(share >= 1.0)
		return
	if _twin != null:
		progressed.emit(_twin.share)
		if not _twin.busy(_track["id"]):
			_twin = null
			_left = _left.filter(func(suffix: String) -> bool: return not _matches(_track["id"], suffix))
			_next()
		return
	var total: int = _track.get("bytes", 0)
	if not _left.is_empty() and total > 0:
		progressed.emit(clampf(float(fetched_bytes + _http.get_downloaded_bytes()) / total, 0.0, 1.0))


## Its own for each running game: two on one machine may fetch the same track.
func _part(name: String) -> String:
	return "%s/%s.%d-%d.part" % [DIR, name, OS.get_process_id(), get_instance_id()]


func _next() -> void:
	if _left.is_empty():
		_trim(str(_track["id"]))
		done.emit(true)
		return
	var name: String = str(_track["id"]) + _left[0]
	_http.download_file = _part(name)
	if _http.request(str(_track["url"]).trim_suffix("/") + "/" + name) != OK:
		done.emit.call_deferred(false)


func _on_done(result: int, code: int, _headers: PackedStringArray, _body: PackedByteArray) -> void:
	var suffix: String = _left[0]
	var path := "%s/%s%s" % [DIR, _track["id"], suffix]
	var part := _part(path.get_file())
	if result == HTTPRequest.RESULT_SUCCESS and code == 200 and FileAccess.get_sha256(part) == _track[FILES[suffix]]:
		fetched_bytes += _http.get_downloaded_bytes()
		DirAccess.rename_absolute(part, path)
		_left.pop_front()
		_tries = 0
		_next()
		return
	DirAccess.remove_absolute(part)
	_tries += 1
	if _tries >= TRIES:
		done.emit(false)
	else:
		get_tree().create_timer(_tries, true, false, true).timeout.connect(_next)


## Oldest files out when the cache outgrows its room.
func _trim(keep: String) -> void:
	var all: Array = []
	var total := 0
	for name: String in DirAccess.get_files_at(DIR):
		var path := "%s/%s" % [DIR, name]
		var file := FileAccess.open(path, FileAccess.READ)
		if file == null:
			continue
		if name.ends_with(".part") and Time.get_unix_time_from_system() - FileAccess.get_modified_time(path) > 3600.0:
			DirAccess.remove_absolute(path) # left by a game that was closed
			continue
		var size := file.get_length()
		total += size
		if not name.begins_with(keep):
			all.append([FileAccess.get_modified_time(path), path, size])
	all.sort()
	while total > CACHE_MAX and not all.is_empty():
		var old: Array = all.pop_front()
		DirAccess.remove_absolute(old[1])
		total -= old[2]
