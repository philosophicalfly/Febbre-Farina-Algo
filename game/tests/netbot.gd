extends SceneTree
## Headless players for the lab, many in one process: the game's own OnlineSession with a RivalBrain
## at the wheel. Options after `--`:
##   --server host:port  --count N  --name BOT  --seconds S (give up after)  --report file.json
##   --create --bots --code-file f   the first one creates the room and writes its code
##   --code-file f       the others read it and join
##   --expect K          the host starts when K are in the room
##   --races N           race N times in a row, back to the lobby in between
##   --ram               drive into the nearest car
##   --cut S             the last one's link ends S seconds into the race
##   --vanish S          ...ends without a goodbye, and it comes back from another port
##   --leave S           the first one leaves for good S seconds into the race
##   --late S            one more joins S seconds into the race and watches
##   --slow S            the machine takes S seconds to build the scene
##   --stay              stay after the race, until the server ends the session
## Exit 0 when all still in the room have raced to the same results and nobody was thrown out.

const P := preload("res://scripts/net/protocol.gd")
const Session := preload("res://scripts/net/online_session.gd")
const RaceClient := preload("res://scripts/net/race_client.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")


const LATE := 99 ## the number of the one who joins for --late


class Bot:
	var session := Session.new()
	var index := 0
	var ram := false
	var slow := 0.0
	var finals: Array = [] ## the results of each race, as this one saw them
	var tracks: Array = []
	var closed := "" ## why the session ended, when it was not us
	var left := false
	var back := 0 ## times it came back after losing the link
	var watched := false
	var total := no_stats()
	var margin := 0.0
	var driven := 0.0
	var _race: RaceClient
	var _was_away := false
	var _brain: Brain
	var _shadow := CarState.new()

	func _init(number: int) -> void:
		index = number
		session.race_ready.connect(func(_grid: Dictionary) -> void:
			if slow > 0.0:
				OS.delay_msec(int(slow * 1000.0))
			session.drive())
		session.results_in.connect(func() -> void:
			finals.append(session.results)
			tracks.append(session.track_id))
		session.closed.connect(func(why: String) -> void: closed = why)

	## What is added up of RaceClient.stats.
	static func no_stats() -> Dictionary:
		return {"own_err": [], "other_err": [], "near_err": [], "replay_us": [], "snaps": 0, "cancelled": 0, "replays": 0, "bytes": 0}

	func update(delta: float) -> void:
		var away := session.status == "RECONNECTING"
		back += 1 if _was_away and not away else 0
		_was_away = away
		if session.race != _race:
			_bank()
			_race = session.race
			if _race != null:
				_take_wheel()
		if _race != null and session.driving and session.results.is_empty():
			driven += delta
			margin = _race.margin

	## A race, or its prediction after a reconnect, is over: its numbers join the others.
	func _bank() -> void:
		if _race == null:
			return
		for key: String in total:
			if total[key] is Array:
				total[key].append_array(Array(_race.stats[key]))
			else:
				total[key] += _race.stats[key]

	func _take_wheel() -> void:
		watched = _race.slot < 0
		_brain = Brain.new()
		_brain.skill = 0.6 + 0.05 * (index % 8)
		_brain.top = 1.0
		_brain.pull = 1.0
		_brain.lane = (index % 3 - 1) * 4.5
		_brain.dice.seed = 100 + index
		_brain.setup(_shadow)
		_race.input_source = _controls

	## The brain works on a copy of our car, so it cannot touch the prediction.
	func _controls(sim: RefCounted, slot: int) -> int:
		_shadow.copy_from(sim.cars[slot])
		var cars: Array = sim.cars.duplicate()
		cars[slot] = _shadow
		_brain.think(1.0 / P.TICK_RATE, sim.data.track, cars)
		var turn: float = _brain.steer
		if ram:
			var best := 60.0
			for i in cars.size():
				var ds: float = sim.data.track.delta_s(_shadow.s, cars[i].s)
				if i != slot and absf(ds) < best:
					best = absf(ds)
					turn = clampf((cars[i].lat - _shadow.lat) * 0.5, -1.0, 1.0)
		return Frame.pack(_brain.throttle, _brain.brake, turn, _brain.drift, _brain.nitro)


var args := {}
var bots: Array[Bot] = []
var samples: Array = []
var code := ""
var _start := 0.0
var _next_sample := 0.0
var _race_began := -1.0
var _done_at := INF
var _opened := false
var _started := 0 ## races
var _done := {} ## the interruptions that have happened


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		if a[i].begins_with("--"):
			args[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else ""
	Engine.max_fps = 180
	for action: String in ["throttle", "brake", "steer_left", "steer_right", "handbrake", "nitro", "reset_car"]:
		if not InputMap.has_action(action):
			InputMap.add_action(action) # a server tree has none
	_start = _now()
	for i in int(args.get("count", "1")):
		_add(i)


func _now() -> float:
	return Time.get_ticks_usec() / 1e6


func _add(i: int) -> Bot:
	var b := Bot.new(i)
	b.session.server = str(args.get("server", "127.0.0.1:7400"))
	b.ram = args.has("ram")
	b.slow = float(args.get("slow", "0"))
	root.add_child.call_deferred(b.session)
	bots.append(b)
	return b


func _process(delta: float) -> bool:
	var t := _now() - _start
	if t > 0.2 and not _opened:
		_opened = true
		if args.has("create"):
			_enter(bots[0], [P.Msg.CREATE, {"bots": 2 if args.has("bots") else 0, "car": 0, "colour": 0, "flags": 0, "gems": 0}])
	_share_code()
	for b in bots:
		b.update(delta)
	_start_race()
	if _race_began < 0.0 and bots.all(func(b: Bot) -> bool: return b.session.driving):
		_race_began = t
	if _race_began >= 0.0:
		_interrupt(t - _race_began)
	if t >= _next_sample:
		_next_sample = t + 0.5
		for b in bots:
			if b.session.client != null and b.session.client.clock.ready():
				# containers share the host's clock, so the estimate can be checked against the server's
				samples.append([Time.get_unix_time_from_system(), b.session.client.clock.server_tick(Time.get_ticks_msec())])
	var hopeless := _race_began < 0.0 and bots.any(func(b: Bot) -> bool: return b.closed != "")
	if _done_at == INF and (hopeless or _race_began >= 0.0 and bots.all(_finished)):
		_done_at = t + 1.0
	if t >= minf(_done_at, float(args.get("seconds", "150"))):
		_finish()
		return true
	return false


## The host starts each race once, when everybody is in the room.
func _start_race() -> void:
	var host := bots[0].session
	if not args.has("create") or not host.hosting() or host.room()["phase"] != P.Phase.LOBBY:
		return
	if _started < _races() and _started == bots[0].finals.size() and host.room()["members"].size() >= int(args.get("expect", "1")):
		_started += 1
		host.start()


func _races() -> int:
	return int(args.get("races", "1"))


func _finished(b: Bot) -> bool:
	if args.has("stay"): # until the server ends it
		return b.closed != ""
	return b.left or b.closed != "" or b.finals.size() >= (1 if b.index == LATE else _races())


func _enter(b: Bot, message: Array) -> void:
	b.session.open("%s%d" % [args.get("name", "BOT"), b.index], message)


## Whether it is time for the interruption `what`, which happens once.
func _due(what: String, racing_for: float) -> bool:
	if not args.has(what) or _done.has(what) or racing_for < float(args[what]):
		return false
	_done[what] = true
	return true


func _interrupt(racing_for: float) -> void:
	var last := bots[bots.size() - 1].session
	if _due("cut", racing_for):
		last.cut()
	if _due("vanish", racing_for):
		last.client.net = preload("res://scripts/net/enet_transport.gd").new() # the old socket says nothing more
		last.client.lost.emit()
	if _due("leave", racing_for):
		bots[0].left = true
		bots[0].session.leave()
	if _due("late", racing_for):
		_add(LATE)
		_enter.call_deferred(bots[bots.size() - 1], [P.Msg.JOIN, {"code": code, "car": 1, "colour": 1, "gems": 0}])


## The host's process writes the room code; the others wait for the file.
func _share_code() -> void:
	if code != "":
		return
	var path := str(args.get("code-file", ""))
	if args.has("create"):
		code = bots[0].session.room().get("code", "")
		if code != "" and path != "":
			var f := FileAccess.open(path + ".tmp", FileAccess.WRITE)
			f.store_string(code)
			f.close()
			DirAccess.rename_absolute(path + ".tmp", path)
	elif FileAccess.file_exists(path):
		code = FileAccess.get_file_as_string(path).strip_edges()
	if code != "":
		for b in bots:
			if b.session.client == null:
				_enter(b, [P.Msg.JOIN, {"code": code, "car": b.index % P.CARS, "colour": 0, "gems": 0}])


static func _share(values: Array, share: float) -> float:
	if values.is_empty():
		return 0.0
	values.sort()
	return values[mini(int(values.size() * share), values.size() - 1)]


func _finish() -> void:
	var stay := bots.filter(func(b: Bot) -> bool: return not b.left)
	for b: Bot in bots:
		b.update(0.0)
		b._bank()
	var all := Bot.no_stats()
	var driven := 0.0
	for b: Bot in bots:
		driven += b.driven
		for key: String in all:
			all[key] += b.total[key]
	var minutes := maxf(driven / 60.0, 0.001)
	var last_race: Array = stay[0].finals[-1] if not stay[0].finals.is_empty() else []
	var closed := bots.filter(func(b: Bot) -> bool: return b.closed != "").map(func(b: Bot) -> String: return b.closed)
	var good: bool = closed.is_empty() and not last_race.is_empty() \
			and stay.all(func(b: Bot) -> bool: return not b.finals.is_empty() and b.finals[-1] == last_race)
	var report := {"ok": good, "code": code, "players": bots.size(), "closed": closed, "back": bots.map(func(b: Bot) -> int: return b.back),
			"watched": bots.filter(func(b: Bot) -> bool: return b.watched).size(), "results": last_race, "tracks": stay[0].tracks, "races": stay[0].finals.size(),
			"status": bots.map(func(b: Bot) -> String: return b.session.status),
			"rtt_ms": bots.map(func(b: Bot) -> float: return snappedf(b.session.client.clock.rtt_ms, 0.1) if b.session.client != null else 0.0),
			"own_p95_m": snappedf(_share(all["own_err"], 0.95), 0.001), "other_p95_m": snappedf(_share(all["other_err"], 0.95), 0.001),
			"near_p95_m": snappedf(_share(all["near_err"], 0.95), 0.001), "snaps_per_min": snappedf(all["snaps"] / minutes, 0.01), "cancelled_crashes": float(all["cancelled"]) / bots.size(),
			"replays_per_s": snappedf(all["replays"] / minutes / 60.0, 0.1), "replay_ms_p99": snappedf(_share(all["replay_us"], 0.99) / 1000.0, 0.01),
			"down_kb_s": snappedf(all["bytes"] / 1000.0 / maxf(driven, 0.001), 0.1), "margin_ticks": snappedf(bots[0].margin, 0.1)}
	print(JSON.stringify(report))
	report["samples"] = samples
	if args.has("report"):
		var f := FileAccess.open(args["report"], FileAccess.WRITE)
		f.store_string(JSON.stringify(report))
		f.close()
	for b in bots:
		b.session.leave()
	quit(0 if good else 1)
