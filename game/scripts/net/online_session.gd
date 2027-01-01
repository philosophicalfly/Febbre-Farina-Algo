extends Node
## The player's connection to the game server, kept across the online screens and the races: the
## lobby, the track download, the prediction and the controls. It draws nothing.

signal changed ## the room, the connection or the status line
signal race_ready(grid: Dictionary) ## the track is here and the grid is set: build the scene
signal countdown(value: int) ## 3, 2, 1, then 0: GO
signal results_in ## of the race: result()
signal race_over ## back to the lobby
signal closed(why: String) ## the connection is gone
signal outdated ## the server plays another version of the game
signal refused(why: String) ## the server said no to what we asked in the room
signal pictured(id: String) ## the picture of this track is here

const P := preload("res://scripts/net/protocol.gd")
const NetClient := preload("res://scripts/net/net_client.gd")
const Transport := preload("res://scripts/net/enet_transport.gd")
const RaceClient := preload("res://scripts/net/race_client.gd")
const TrackFetch := preload("res://scripts/net/track_fetch.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const ServerAddress := preload("res://scripts/net/server_address.gd")

const MESSAGES := {P.Err.BAD_CODE: "NO ROOM WITH THAT CODE",
		P.Err.ROOM_FULL: "THAT ROOM IS FULL", P.Err.NOT_HOST: "ONLY THE HOST CAN START",
		P.Err.NOT_ENOUGH: "WAITING FOR ONE MORE DRIVER", P.Err.SERVER_FULL: "THE SERVER IS FULL. TRY AGAIN IN A MINUTE",
		P.Err.RATE_LIMITED: "TOO MANY TRIES. WAIT A MINUTE", P.Err.NO_TRACK: "NO TRACK TO RACE",
		P.Err.BAD_MESSAGE: "THE SERVER REFUSED THAT", P.Err.BUSY: "ALL RACE PLACES ARE TAKEN. TRY AGAIN IN A MINUTE",
		P.Err.CLOSING: "THE SERVER IS BEING UPDATED. TRY AGAIN IN A FEW MINUTES", P.Err.IDLE: "THE ROOM WAS CLOSED: NOTHING HAPPENED FOR TOO LONG",
		P.Err.TRACK_GONE: "THAT TRACK HAS JUST LEFT THE SERVER. PICK ANOTHER"}
const UNREACHABLE := "CANNOT REACH THE SERVER"
const REJOIN_TRIES := 8
const REJOIN_GAP := 1.5 ## seconds between them
const REACH_TIME := 8.0 ## seconds to look up, connect and be welcomed
const TELL_GAP := 250 ## ms between two SET messages: the server takes five a second
const QUIET_MAX := 5.0 ## seconds without a word from the server: the link is dead, whatever ENet thinks

var server := ServerAddress.public() ## "host", "host:port" or "dtls://host"
var client: NetClient ## null while not connected, also between two tries to get back
var race: RaceClient ## null between races
var grid: Dictionary = {}
var track_id := ""
var track_data: RefCounted
var results: Array = []
var status := "" ## what to tell the player
var racing := false ## from the grid until the lobby again
var driving: bool: ## the scene is built and the link this race runs on is up: the prediction runs
	get: return _built and race != null and client != null and race.client == client
var muted := false ## a menu has the controls
var _built := false ## the scene of this race stands
var _fetch: TrackFetch
var _nitro := false
var _reset := false
var _beat := -1
var _waiting_grid: Dictionary = {} ## it came while the track was still loading
var _name := ""
var _gems := 0 ## the amethysts we came in with
var _entry: Array = [] ## the lobby message that gets us in: [type, body]
var _seat: Dictionary = {} ## {"code", "token"} once we have one
var tracks: Array = [] ## the rows of the last TRACKS: what may be raced, and what this room has chosen
var _mine := {"car": 0, "colour": 0, "bots": 0, "state": P.Seat.CHOOSING, "loaded": 0} ## our SET message
var _untold := false ## the server does not have it yet
var _told_at := 0
var _pictures: Array = [] ## the rows whose picture is still to come, the first one on its way
var _track_url := ""
var _tries := 0
var _attempt := 0 ## counts connections: what a timer of an earlier one says no longer matters
var _fresh: Array = [] ## the snapshots that came this frame: [message, bytes], oldest first


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func room() -> Dictionary:
	return client.room if client != null else {}


func hosting() -> bool:
	return not room().is_empty() and room()["host_id"] == client.player_id


## Our own row of the room; {} outside one.
func me() -> Dictionary:
	for m: Dictionary in room().get("members", []):
		if m["id"] == client.player_id:
			return m
	return {}


## The row of a track the server has told us about; {} when it is unknown.
func track_row(id: String) -> Dictionary:
	for row: Dictionary in tracks:
		if row["id"] == id:
			return row
	return {}


## Connects and then creates or joins: `message` is [type, body].
func open(driver_name: String, message: Array) -> void:
	leave()
	_name = driver_name
	_gems = message[1]["gems"]
	if server == "":
		_drop("THERE IS NO PUBLIC SERVER YET")
		return
	_connect(message)


## `shard`: which of the server's processes; a room's code names its own.
func _connect(message: Array, shard := 0) -> void:
	_entry = message
	client = NetClient.new()
	client.name = _name
	client.welcomed.connect(func() -> void: client.send(_entry[0], _entry[1]), CONNECT_ONE_SHOT)
	client.room_changed.connect(_on_room)
	client.failed.connect(_on_error)
	client.lost.connect(_on_lost)
	client.moved.connect(_on_moved)
	client.track_named.connect(_on_track)
	client.tracks_listed.connect(_on_tracks)
	client.gridded.connect(_on_grid)
	client.going.connect(_on_go)
	client.snapshot.connect(func(msg: Dictionary, size: int) -> void:
		_fresh.append([msg, size]))
	client.finished.connect(func(rows: Array) -> void:
		if racing:
			results = rows
			race.run_free()
			results_in.emit())
	status = "RECONNECTING" if _tries > 0 else "CONNECTING"
	if message[0] in [P.Msg.JOIN, P.Msg.REJOIN]:
		var code := str(message[1]["code"]).strip_edges()
		shard = code.left(1).to_int()
	client.connect_to(server, shard)
	_later(REACH_TIME, func() -> void:
		if client != null and client.player_id == 0:
			_on_lost())
	changed.emit()


## Calls `then` after a while, unless the connection has been replaced or left by then.
func _later(seconds: float, then: Callable) -> void:
	var attempt := _attempt
	get_tree().create_timer(seconds, true, false, true).timeout.connect(func() -> void:
		if attempt == _attempt:
			then.call())


func _on_moved(shard: int) -> void:
	var body: Dictionary = _entry[1].duplicate()
	body["flags"] |= P.FLAG_STAY
	_hang_up()
	_connect([_entry[0], body], shard)


## The link broke: our seat is held for a while, so knock again with the room's token.
func _on_lost() -> void:
	if client == null:
		return
	var welcomed := client.player_id != 0
	_hang_up()
	if _seat.is_empty() or _tries >= REJOIN_TRIES:
		_drop("CONNECTION LOST" if welcomed or _tries > 0 else UNREACHABLE)
		return
	_tries += 1
	status = "RECONNECTING"
	changed.emit()
	_later(REJOIN_GAP, func() -> void: _connect([P.Msg.REJOIN, _seat]))


func _hang_up() -> void:
	_attempt += 1
	if client != null:
		client.close()
		client = null


## For tests: cut the link as a bad network would.
func cut() -> void:
	client.close()
	client.lost.emit()


## The host starts the race, or over its results takes everybody back to the waiting room.
func start() -> void:
	if client != null:
		client.send(P.Msg.START)


## The results as the results card takes them (Game.notify_finished).
func result() -> Dictionary:
	var rows: Array = []
	for r: Dictionary in results:
		var who: Dictionary = grid["rows"][r["slot"]]
		rows.append({"name": who["name"], "player": r["slot"] == race.slot, "human": who["bot"] == Bots.NONE, "finished": true,
				"time": r["time_ms"] / 1000.0, "best_lap": r["best_ms"] / 1000.0 if r["best_ms"] > 0 else INF,
				"gap": (r["time_ms"] - results[0]["time_ms"]) / 1000.0, "purple": r["flags"] >> P.RESULT_PURPLES})
	var place := 1 + rows.find_custom(func(row: Dictionary) -> bool: return row["player"])
	var own: Dictionary = rows[maxi(place - 1, 0)] # who only watched sees the winner's
	var out := {"race": true, "map_id": track_id, "time": own["time"], "best_lap": own["best_lap"], "position": place,
			"field": rows.size(), "lap_count": race.laps, "classification": rows, "championship": {}}
	var table: Array = room().get("table", [])
	if not table.is_empty():
		out["championship"] = {"round": room()["round"], "rounds": P.CUP_RACES, "standings": table.map(func(row: Dictionary) -> Dictionary:
			return {"name": row["name"], "points": row["points"], "player": row["id"] == client.player_id})}
	return out


## The host, home already, ends the race for everybody.
func end_race() -> void:
	if client != null:
		client.send(P.Msg.END)


## Changes some of what the room knows of us ("car", "colour", "state"), or as its host "bots".
func tell(changes: Dictionary) -> void:
	_mine.merge(changes, true)
	_untold = true


## The host's choice of the next race: a championship, or one race on `track` ("": a surprise).
func pick(cup: bool, track := "") -> void:
	if client != null:
		client.send(P.Msg.PICK, {"cup": int(cup), "track": track})


## Brings the pictures of these tracks, the first one first. Each is announced by `pictured`.
func want_pictures(ids: Array) -> void:
	var busy := not _pictures.is_empty()
	var rest := _pictures.slice(1)
	_pictures.resize(mini(_pictures.size(), 1))
	for row: Dictionary in ids.map(track_row) + rest:
		if not row.is_empty() and not row in _pictures:
			_pictures.append(row)
	if not busy and not _pictures.is_empty():
		_next_picture()


func _next_picture() -> void:
	var row: Dictionary = _pictures[0]
	var fetch := TrackFetch.new()
	add_child(fetch)
	fetch.done.connect(func(ok: bool) -> void:
		fetch.queue_free()
		if ok:
			pictured.emit(row["id"])
		_pictures.pop_front()
		if not _pictures.is_empty():
			_next_picture())
	fetch.fetch.call_deferred(row.merged({"url": _track_url}), TrackFetch.PICTURE)


func leave() -> void:
	if client != null:
		client.send(P.Msg.LEAVE)
		_see_off(client.net, client.server)
		client = null
	_forget()
	status = ""


## Keeps a link that we are done with alive until our last message is across, then closes it.
func _see_off(net: Transport, server_peer: int) -> void:
	net.drop(server_peer)
	var end := Time.get_ticks_msec() + 2000
	while net.peers.has(server_peer) and Time.get_ticks_msec() < end:
		net.poll()
		await get_tree().process_frame
	net.close()


func _drop(why: String) -> void:
	_forget()
	status = why
	closed.emit(why)


func _forget() -> void:
	_hang_up()
	_end_race()
	_seat = {}
	_tries = 0
	_untold = false
	_waiting_grid = {}
	_stop_fetch()


func _end_race() -> void:
	racing = false
	muted = false
	_built = false
	race = null
	results = []
	grid = {}


func _on_error(code: int, final: bool) -> void:
	var why: String = MESSAGES.get(code, "SOMETHING WENT WRONG")
	if code == P.Err.BAD_CODE and _entry[0] == P.Msg.REJOIN:
		# our seat is no longer held: go back in as somebody new
		_entry = [P.Msg.JOIN, {"code": _seat["code"], "car": _mine["car"], "colour": _mine["colour"], "gems": _gems}]
		_seat = {}
		client.send(_entry[0], _entry[1])
	elif code == P.Err.VERSION:
		_drop("")
		outdated.emit()
	elif final or room().is_empty():
		_drop("THE ROOM IS GONE" if code == P.Err.BAD_CODE and _tries > 0 else why)
	else:
		refused.emit(why)


func _on_room(info: Dictionary) -> void:
	_seat = {"code": info["code"], "token": info["token"]}
	if not _untold:
		_mine["bots"] = info["bots"]
		for key: String in ["car", "colour", "state"]:
			_mine[key] = me()[key]
	if _tries > 0 or status == "CONNECTING":
		_tries = 0
		status = ""
	if info["phase"] == P.Phase.LOBBY and racing:
		_end_race()
		status = ""
		race_over.emit()
	changed.emit()


func _on_tracks(url: String, rows: Array) -> void:
	_track_url = url
	tracks = rows
	changed.emit()


func _on_track(msg: Dictionary) -> void:
	_mine["state"] = mini(_mine["state"], P.Seat.WAITING) # for another race one is asked again
	_waiting_grid = {}
	if msg["id"] == track_id and track_data != null:
		_say_ready()
		return
	if msg["id"] == track_id and _fetch != null: # back after a lost link: it is still coming
		return
	track_id = msg["id"]
	track_data = null
	_loading(0.0)
	_stop_fetch()
	_fetch = TrackFetch.new()
	add_child(_fetch)
	_fetch.progressed.connect(_loading)
	_fetch.done.connect(_on_fetched)
	_fetch.fetch.call_deferred(msg)


func _stop_fetch() -> void:
	if _fetch != null:
		_fetch.done.disconnect(_on_fetched) # it may have answered already, with the call still to come
		_fetch.queue_free()
		_fetch = null


func _loading(share: float) -> void:
	var percent := int(share * 20.0) * 5
	var text := "LOADING THE TRACK   %d %%" % percent
	if text != status:
		status = text
		tell({"loaded": percent})
		changed.emit()


func _on_fetched(ok: bool) -> void:
	_fetch.build_ahead(room().get("cup", []).map(func(row: Dictionary) -> String: return row["id"]).slice(room().get("round", 0)))
	_stop_fetch()
	if ok:
		track_data = TrackFetch.read(track_id)
	status = "COULD NOT LOAD THE TRACK. YOU ARE IN AGAIN FOR THE NEXT RACE" if track_data == null \
			else "WAITING FOR THE OTHERS" if room().get("phase", 0) == P.Phase.LOADING else ""
	changed.emit()
	if client == null: # away just now: the server names the track again when we are back
		return
	_say_ready()
	if track_data != null and not _waiting_grid.is_empty():
		_on_grid(_waiting_grid)


func _say_ready() -> void:
	tell({"loaded": 100 if track_data != null else 0})
	client.send(P.Msg.TRACK_READY, {"id": track_id, "ok": 1 if track_data != null else 0})


## Joining or rejoining mid-race, the grid arrives while the track still loads: it waits.
func _on_grid(msg: Dictionary) -> void:
	if track_data == null:
		_waiting_grid = msg
		return
	_waiting_grid = {}
	_fresh.clear()
	var next := RaceClient.new()
	next.client = client
	next.begin(msg, track_data, client.player_id)
	next.input_source = _controls
	# back in the race we were in: the scene stands, only the prediction starts afresh
	var same: bool = racing and msg["t0"] == grid.get("t0") and next.slot == race.slot
	grid = msg
	race = next
	racing = true
	status = ""
	if same:
		if _built:
			drive()
		return
	results = []
	_built = false
	_beat = -1
	race_ready.emit(msg)


## The server has settled when the race starts.
func _on_go(go: int) -> void:
	if not _waiting_grid.is_empty():
		_waiting_grid["go"] = go
	elif race != null:
		race.sim.go_tick = go - race.t0
		status = ""
		changed.emit()


## The scene is built: run.
func drive() -> void:
	_built = true
	if client != null: # else once we are back
		client.send(P.Msg.BUILT)


func controls_of(slot: int) -> int:
	return race.controls_of(slot)


func _controls(_sim: RefCounted, _slot: int) -> int:
	var fired := _nitro
	var reset := _reset
	_nitro = false
	_reset = false
	if muted:
		return Frame.STILL
	return Frame.pack(Input.get_action_strength(&"throttle"), Input.get_action_strength(&"brake"),
			Input.get_axis(&"steer_left", &"steer_right"), Input.is_action_pressed(&"handbrake"), fired, reset)


func _process(_delta: float) -> void:
	if client == null:
		return
	client.update()
	if _untold and not room().is_empty() and Time.get_ticks_msec() - _told_at >= TELL_GAP:
		_untold = false
		_told_at = Time.get_ticks_msec()
		client.send(P.Msg.SET, _mine)
	if race != null:
		_hear()
	_fresh.clear()
	if client != null and client.player_id != 0 and client.quiet > QUIET_MAX:
		_on_lost()


## What a newer snapshot says of a car stands for the older ones too.
func _hear() -> void:
	_fresh.sort_custom(func(a: Array, b: Array) -> bool: return a[0]["tick"] < b[0]["tick"])
	for k in _fresh.size() - 1:
		for newer: Array in _fresh.slice(k + 1):
			for i in mini(newer[0]["cars"].size(), _fresh[k][0]["cars"].size()):
				if newer[0]["cars"][i] != null:
					_fresh[k][0]["cars"][i] = null
	for one: Array in _fresh:
		race.snapshot(one[0], one[1])


func _physics_process(delta: float) -> void:
	if client == null or race == null or not driving:
		return
	# presses are kept until a simulation tick takes them
	_nitro = _nitro or Input.is_action_just_pressed(&"nitro")
	_reset = _reset or Input.is_action_just_pressed(&"reset_car")
	race.update()
	race.smooth(delta)
	var left: int = race.sim.go_tick - race.sim.tick
	var beat := clampi(int(ceilf(left / float(P.TICK_RATE))), 0, 4)
	if beat != _beat:
		_beat = beat
		if beat <= 3:
			countdown.emit(beat)
