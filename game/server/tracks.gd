extends RefCounted
## The tracks this server can race: the pool trackpool.py fills, or else some of the World Tour.
## They are read ahead of time on a thread, so that a start never makes the running races wait.

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Config := preload("res://server/config.gd")
const Room := preload("res://server/room.gd")
const Wire := preload("res://scripts/net/race_wire.gd")
const TrackFetch := preload("res://scripts/net/track_fetch.gd")

## A track that can be raced, with what the players are told about it.
class Entry:
	var track: RefCounted ## TrackData
	var card: Dictionary ## its name, chip and style
	var row: Dictionary ## of the pool's list: its files' hashes


var edition := 0 ## goes up when what is on offer changes
var _config: Config
var _ready := {} ## id -> Entry
var _offered: Array = [] ## the ids on offer now; more are kept ready for the rooms that chose them
var _unreadable := {} ## ids not worth another try
var _thread: Thread
var _reading: Dictionary = {}
var _crypto := Crypto.new()


func _init(config: Config) -> void:
	_config = config


## The TRACK message of a track not among `raced`, if there is one; {} when none can be read.
func pick(raced: Array[String]) -> Dictionary:
	var ids := _drawn(raced)
	return message(ids[0]) if not ids.is_empty() else {}


## Five tracks for a championship, of as many styles as there are.
func deal(raced: Array[String]) -> Array[String]:
	var five: Array[String] = []
	var styles := {}
	var rest: Array = []
	for id: String in _drawn(raced):
		var style: String = _ready[id].card["style"]
		if style != "" and styles.has(style):
			rest.append(id)
		else:
			styles[style] = true
			five.append(id)
	five.assign((five + rest).slice(0, P.CUP_RACES))
	return five


## Every track on offer in a drawn order, those not among `raced` first.
func _drawn(raced: Array[String]) -> Array:
	var luck := {}
	for id: String in _able():
		luck[id] = _crypto.generate_random_bytes(2).decode_u16(0) + (1 << 16 if id in raced else 0)
	var ids := luck.keys()
	ids.sort_custom(func(a: String, b: String) -> bool: return luck[a] < luck[b])
	return ids


func offers(id: String) -> bool:
	return id in _able()


## The TRACK message of a track that is ready.
func message(id: String) -> Dictionary:
	var row: Dictionary = _ready[id].row
	var track := {"id": id, "url": _config.track_url if row.has("bin_sha") else "", "bytes": int(row.get("bytes", 0))}
	for key: String in Wire.TRACK_FILES.values():
		track[key] = str(row.get(key, ""))
	return track


## The rows of a TRACKS message: what is on offer, and of the others those in `ids`.
func list(ids: Array, laps: int) -> Array:
	var rows: Array = []
	for id: String in _able() + ids.filter(func(i: String) -> bool: return _ready.has(i) and not i in _offered):
		var e: Entry = _ready[id]
		rows.append({"id": id, "name": e.card["name"], "chip": e.card["chip"], "style": e.card["style"],
				"laps": laps if e.track.track.closed else 1, "metres": int(e.track.track.length),
				"top_sha": str(e.row.get("top_sha", "")), "route_sha": str(e.row.get("route_sha", "")), "offered": int(id in _offered)})
	return rows.slice(0, Codec.TRACKS_MAX)


## The ids on offer. Just after the start none is read yet: then one is read now.
func _able() -> Array:
	if _config.pool == "" and _offered.is_empty():
		for r: Dictionary in _rows():
			_keep(r, _load(r["id"], ""))
	elif _offered.is_empty():
		for r: Dictionary in _rows():
			if not _unreadable.has(r["id"]):
				_keep(r, _load(r["id"], _config.pool))
			if not _offered.is_empty():
				break
	return _offered


func data(id: String) -> RefCounted:
	return _ready[id].track if _ready.has(id) else null


## Reads what is missing, one track a call, and forgets what left the pool and is wanted by none of `rooms`.
func stock(rooms: Dictionary) -> void:
	if _thread != null:
		if _thread.is_alive():
			return
		_keep(_reading, _thread.wait_to_finish())
		_thread = null
	if _config.pool == "":
		return
	var rows := _rows()
	var ids := rows.map(func(r: Dictionary) -> String: return r["id"])
	var kept := _offered.filter(func(id: String) -> bool: return id in ids)
	if kept.size() < _offered.size():
		_offered = kept
		edition += 1
	var wanted := {}
	for r: Room in rooms.values():
		for id: String in r.track_ids():
			wanted[id] = true
	for id: String in _ready.keys():
		if not id in ids and not wanted.has(id):
			_ready.erase(id)
	for r: Dictionary in rows:
		if not _ready.has(r["id"]) and not _unreadable.has(r["id"]):
			_reading = r
			_thread = Thread.new()
			_thread.start(_load.bind(r["id"], _config.pool), Thread.PRIORITY_LOW)
			return


func close() -> void:
	if _thread != null:
		_thread.wait_to_finish()


## The pool gives this track up for a new one.
func raced(id: String) -> void:
	if _config.raced_dir != "" and TrackFetch.safe_id(id):
		FileAccess.open("%s/%s" % [_config.raced_dir, id], FileAccess.WRITE)


## null when the files are not a track. Runs on the thread.
static func _load(id: String, pool: String) -> Entry:
	var track := TrackFetch.read(id, pool)
	if track == null:
		return null
	var e := Entry.new()
	e.track = track
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TrackFetch.json_of(id, pool)))
	var card: Dictionary = meta.get("card", {})
	e.card = {"name": str(card.get("name", id)), "chip": str(card.get("chip", "")), "style": str(meta.get("algo", {}).get("character", ""))}
	return e


func _keep(row: Dictionary, e: Entry) -> void:
	if e == null:
		_unreadable[row["id"]] = true
		return
	e.row = row
	_ready[row["id"]] = e
	_offered.append(row["id"])
	edition += 1


## The pool's list as trackpool.py wrote it, or while that is empty the World Tour tracks set for this.
func _rows() -> Array:
	var path := _config.pool + "/pool.json"
	var list: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if _config.pool != "" and FileAccess.file_exists(path) else null
	if list is Array and not list.is_empty():
		return list
	return Array(_config.tracks.split(",", false)).map(func(id: String) -> Dictionary: return {"id": id})
