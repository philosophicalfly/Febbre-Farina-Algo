extends RefCounted
## A player's side of one race (docs/multiplayer/02-netcode.md). It runs the same simulation ahead
## of the server, predicts every car, and when a snapshot disagrees, goes back to the server's
## state and replays its own inputs. No nodes: the game draws `sim`, the test bots only read it.

const P := preload("res://scripts/net/protocol.gd")
const RaceSim := preload("res://scripts/sim/race_sim.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Bots := preload("res://scripts/sim/bots.gd")

const SEND_FRAMES := 8 ## each INPUT packet repeats the last so many ticks
const SEND_EVERY := 2 ## ticks between packets (45 Hz)
const STEPS_MAX := 45 ## catching up: at most so many ticks a frame
const REPLAY_MAX := 120 ## no longer replays than this; on a line of 400 ms they take some 50
const NEAR := 15.0 ## metres: cars this close to ours are replayed with it
const TOUCH := 7.0 ## ... and this close, a wrong car is worth a replay by itself
const ALONE := 80.0 ## a wrong car within this is driven again on its own; further, just moved on
const SNAP := 6.0 ## a correction bigger than this is not smoothed
const SMOOTH := 0.08 ## seconds the picture takes to close about two thirds of a correction
const HISTORY := 180

var client: RefCounted ## NetClient
var sim := RaceSim.new()
var rows: Array = []
var slot := -1 ## -1: watching
var t0 := 0
var laps := 2
var finished := 0 ## bit per slot, from the server
var margin := 3.0 ## extra ticks of lead over half the round trip
var _early := 3.0 ## how early our inputs arrive, smoothed
var _spread := 0.0 ## how much that wanders
var applied := -1 ## tick of the newest snapshot used
var input_source: Callable ## (sim, slot) -> packed controls for the coming tick
var replay_radius := NEAR
## Visual offset per car, added to the simulated position: [s, lat, yaw].
var offsets: Array = []
## What the newest ticks did (RaceSim.events), for the game to show; replays add nothing.
var events: Array = []
var stats := {"own_err": PackedFloat32Array(), "other_err": PackedFloat32Array(), "snaps": 0, "cancelled": 0,
		"replays": 0, "replay_ticks": 0, "replay_us": PackedInt32Array(), "snapshots": 0, "bytes": 0}
var _history := {} ## tick -> [own controls, PackedFloat32Array of s, lat, v, crashing per car]
var _remote := PackedInt32Array() ## the last controls the server reported for each car
var _sent_at := 0


func begin(grid: Dictionary, data: RefCounted, player_id: int) -> void:
	rows = grid["rows"]
	t0 = grid["t0"]
	laps = grid["laps"]
	slot = -1
	var entries: Array = []
	for i in rows.size():
		entries.append({"car": rows[i]["car"], "human": rows[i]["id"] != 0})
		if rows[i]["id"] == player_id:
			slot = i
	sim.setup(data, entries, grid["seed"], grid["go"] - grid["t0"])
	_remote.resize(rows.size())
	_remote.fill(Frame.STILL)
	offsets.clear()
	for i in rows.size():
		offsets.append(Vector3.ZERO)
		var bot: int = rows[i]["bot"]
		if bot != Bots.NONE and bot < Bots.ROSTER.size():
			sim.cars[i].top_mult = Bots.START_TOP
			sim.cars[i].accel_mult = Bots.PULL
	_history.clear()
	applied = -1


## Steps the prediction up to where it should be and sends the controls. Call every frame.
func update() -> void:
	if not client.clock.ready():
		return
	var now := Time.get_ticks_msec() & 0xFFFFFFFF
	var server: float = client.clock.server_tick(now) - t0
	var trip: float = client.clock.rtt_ms * 0.5 * P.TICK_RATE / 1000.0
	# who only watches has nothing to foresee: they see the race as the snapshots arrive
	var target := int(server + (trip + margin if slot >= 0 else -trip))
	var steps := 0
	while sim.tick < target and steps < STEPS_MAX:
		_forward()
		steps += 1
	if slot >= 0 and sim.tick >= _sent_at + SEND_EVERY:
		_send()


func _forward() -> void:
	var tick := sim.tick + 1
	var own := Frame.STILL
	if slot >= 0 and input_source.is_valid():
		own = sim.limit_reset(slot, input_source.call(sim, slot), tick)
	sim.step(_frames(own))
	if events.size() > 200:
		events.clear()
	events.append_array(sim.events)
	_history[tick] = [own, _row()]
	_history.erase(tick - HISTORY)


## Everybody's controls for a tick. Once we are home the server drives our car too.
func _frames(own: int) -> PackedInt32Array:
	var ours := slot if slot >= 0 and finished & (1 << slot) == 0 else -1
	var frames := PackedInt32Array()
	frames.resize(_remote.size())
	for i in _remote.size():
		frames[i] = own if i == ours else Frame.held(_remote[i])
	return frames


func _row() -> PackedFloat32Array:
	var row := PackedFloat32Array()
	row.resize(sim.cars.size() * 4)
	for i in sim.cars.size():
		var st: CarState = sim.cars[i]
		row[i * 4] = st.s
		row[i * 4 + 1] = st.lat
		row[i * 4 + 2] = st.v
		row[i * 4 + 3] = 1.0 if st.crash_t >= 0.0 else 0.0
	return row


func _send() -> void:
	_sent_at = sim.tick
	var frames := PackedInt32Array()
	for tick in range(sim.tick - SEND_FRAMES + 1, sim.tick + 1):
		if _history.has(tick):
			frames.append(_history[tick][0])
	if not frames.is_empty():
		client.send(P.Msg.INPUT, {"tick": sim.tick, "frames": frames}, false)


func _wrap(ds: float) -> float:
	var length: float = sim.data.track.length
	return wrapf(ds, -length * 0.5, length * 0.5) if sim.data.track.closed else ds


func snapshot(msg: Dictionary, size := 0) -> void:
	var tick: int = msg["tick"]
	if tick <= applied or msg["cars"].size() != sim.cars.size():
		return
	applied = tick
	stats["snapshots"] += 1
	stats["bytes"] += size
	finished = msg["finished"]
	_remote = msg["frames"]
	if slot >= 0:
		# aim for inputs to arrive a few ticks before the server needs them: more when the link wobbles
		var early: int = msg["margin"]
		_early += (early - _early) * 0.1
		_spread += (absf(early - _early) - _spread) * (0.2 if absf(early - _early) > _spread else 0.01)
		var goal := 3.0 + minf(2.5 * _spread, 12.0)
		margin = clampf(margin + (goal - early) * (0.2 if early < 1 else 0.02), 0.0, 40.0)
	if slot < 0:
		_watch(msg)
		return
	if tick >= sim.tick or not _history.has(tick):
		_take(msg)
		sim.tick = tick
		_history.clear()
		return
	var predicted: PackedFloat32Array = _history[tick][1]
	var near := _near(msg["cars"])
	var near_off := false
	var far_off: Array = []
	for i in sim.cars.size():
		var theirs: CarState = msg["cars"][i]
		var ds := _wrap(theirs.s - predicted[i * 4])
		var dl := theirs.lat - predicted[i * 4 + 1]
		var crash_differs := (theirs.crash_t >= 0.0) != (predicted[i * 4 + 3] > 0.5)
		var error := sqrt(ds * ds + dl * dl)
		if i == slot:
			stats["own_err"].append(error)
			if crash_differs and theirs.crash_t < 0.0:
				stats["cancelled"] += 1
		else:
			stats["other_err"].append(error)
		if absf(ds) > 0.05 or absf(dl) > 0.05 or absf(theirs.v - predicted[i * 4 + 2]) > 0.2 or crash_differs:
			# a full replay is dear: only for our own car, or one near enough to be touching it
			var touching: bool = i != slot and absf(_wrap(theirs.s - msg["cars"][slot].s)) < TOUCH \
					and (error > 0.3 or crash_differs)
			if i == slot or touching or replay_radius < 0.0:
				near_off = true
			else:
				far_off.append(i)
	if not near_off and far_off.is_empty():
		return
	var now := sim.tick
	var before := _poses()
	var mine: float = msg["cars"][slot].s
	var started := Time.get_ticks_usec()
	if near_off and now - tick <= REPLAY_MAX:
		_take(msg)
		sim.tick = tick
		var active := PackedByteArray()
		if replay_radius >= 0.0:
			active = near
		while sim.tick < now:
			var next := sim.tick + 1
			var own: int = _history[next][0] if _history.has(next) else Frame.STILL
			sim.step(_frames(own), active)
			for i in sim.cars.size():
				if not active.is_empty() and active[i] == 0:
					_carry(i, 1)
			_history[next] = [own, _row()]
		stats["replays"] += 1
		stats["replay_ticks"] += now - tick
		stats["replay_us"].append(Time.get_ticks_usec() - started)
	elif near_off:
		# too long ago to replay: take the server's word for it
		_take(msg)
		sim.tick = tick
		_history.clear()
		now = tick
	else:
		for i: int in far_off:
			_put(i, msg["cars"][i])
			_alone(i, tick, now, absf(_wrap(msg["cars"][i].s - mine)) < ALONE)
	_ease(before)


## Only watching: from the server's state on to where the picture was.
func _watch(msg: Dictionary) -> void:
	var before := _poses()
	var now := sim.tick
	_take(msg)
	sim.tick = msg["tick"]
	while sim.tick < now and now - msg["tick"] <= REPLAY_MAX:
		sim.step(_frames(Frame.STILL))
	_ease(before)


## The cars have been put elsewhere: the picture gets there smoothly.
func _ease(before: Array) -> void:
	var after := _poses()
	for i in sim.cars.size():
		var jump := Vector3(_wrap(before[i].x - after[i].x), before[i].y - after[i].y, angle_difference(after[i].z, before[i].z))
		if i == slot and Vector2(jump.x, jump.y).length() > 2.0:
			stats["snaps"] += 1
		var offset: Vector3 = offsets[i] + jump
		offsets[i] = Vector3.ZERO if Vector2(offset.x, offset.y).length() > SNAP else offset


## Brings one car from the snapshot to now without the others: driven with its held controls, or
## only moved along the road. Its history is rewritten, so the next snapshot is compared fairly.
func _alone(i: int, from: int, now: int, drive: bool) -> void:
	var st: CarState = sim.cars[i]
	var f := Frame.held(_remote[i])
	for tick in range(from + 1, now + 1):
		if drive and not st.held:
			var free := st.crash_t < 0.0
			CarSim.drive(st, Frame.throttle(f) if free else 0.0, Frame.brake(f) if free else 0.0,
					Frame.turn(f) if free else 0.0, free and Frame.drift(f), false, free, sim.data.track, RaceSim.DT)
		else:
			_carry(i, 1)
		if _history.has(tick):
			var row: PackedFloat32Array = _history[tick][1]
			row[i * 4] = st.s
			row[i * 4 + 1] = st.lat
			row[i * 4 + 2] = st.v
			row[i * 4 + 3] = 1.0 if st.crash_t >= 0.0 else 0.0
			_history[tick][1] = row


## A car we did not replay goes straight on along the road for the ticks since the snapshot.
func _carry(i: int, ticks: int) -> void:
	var st: CarState = sim.cars[i]
	if not st.held:
		st.s = sim.data.track.wrap_s(st.s + st.v * CarSim.PACE * ticks / P.TICK_RATE)


## Which cars matter to ours: itself and those within `replay_radius`.
func _near(cars: Array) -> PackedByteArray:
	var near := PackedByteArray()
	near.resize(cars.size())
	for i in cars.size():
		near[i] = 1 if replay_radius < 0.0 or slot < 0 or i == slot or absf(_wrap(cars[i].s - cars[slot].s)) < replay_radius else 0
	return near


func _poses() -> Array:
	return sim.cars.map(func(st: CarState) -> Vector3: return Vector3(st.s, st.lat, st.yaw))


func _put(i: int, theirs: CarState) -> void:
	var st: CarState = sim.cars[i]
	theirs.accel_mult = st.accel_mult # not sent: the grid settles these
	theirs.can_skid = st.can_skid
	theirs.crashes = st.crashes
	theirs.rolls = st.rolls
	st.copy_from(theirs)


func _take(msg: Dictionary) -> void:
	for i in sim.cars.size():
		_put(i, msg["cars"][i])
	var down := {}
	for d: Array in msg["down"]:
		down[d[0]] = msg["tick"] + d[1]
	for o: Dictionary in sim.obstacles:
		o["down_until"] = down.get(o["i"], 0)


## The controls car `i` is being predicted with.
func controls_of(i: int) -> int:
	if i == slot:
		return _history[sim.tick][0] if _history.has(sim.tick) else Frame.STILL
	return _remote[i]


## Lets the visual offsets fade; call with the frame's time.
func smooth(delta: float) -> void:
	var keep := exp(-delta / SMOOTH)
	for i in offsets.size():
		offsets[i] *= keep


## Where to draw car `i`: [s, lat, yaw].
func shown(i: int) -> Vector3:
	var st: CarState = sim.cars[i]
	return Vector3(sim.data.track.wrap_s(st.s + offsets[i].x), st.lat + offsets[i].y, st.yaw + offsets[i].z)
