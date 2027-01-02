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
const Brain := preload("res://scripts/ai/rival_brain.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")

const SEND_FRAMES := 12 ## each INPUT packet repeats the last so many ticks
const SEND_EVERY := 3 ## ticks between packets (30 Hz)
const LEAD := 4.0 ## ticks: inputs are to arrive this early, which outlasts the gap to the next packet
const STEPS_MAX := 45 ## catching up: at most so many ticks a frame
const REPLAY_MAX := 120 ## no longer replays than this; on a line of 400 ms they take some 50
const NEAR := 15.0 ## metres: cars this close to ours are replayed with it
const TOUCH := 7.0 ## ... and this close, a wrong car is worth a replay by itself
const ROAD_LEFT := 90.0 ## metres from the end of an open road at which a car starts over, see run_free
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
var margin := LEAD ## extra ticks of lead over half the round trip
var _early := LEAD ## how early our inputs arrive, smoothed
var _spread := 0.0 ## how much that wanders
var applied := -1 ## tick of the newest snapshot used
var input_source: Callable ## (sim, slot) -> packed controls for the coming tick
## Visual offset per car, added to the simulated position: [s, lat, yaw].
var offsets: Array = []
## What the newest ticks did (RaceSim.events), for the game to show; replays add nothing.
var events: Array = []
var stats := {"own_err": PackedFloat32Array(), "other_err": PackedFloat32Array(), "snaps": 0, "cancelled": 0,
		"replays": 0, "replay_ticks": 0, "replay_us": PackedInt32Array(), "snapshots": 0, "bytes": 0, "near_err": PackedFloat32Array()}
var _history := {} ## tick -> [every car's controls, PackedFloat32Array of s, lat, v, crashing per car]
var _remote := PackedInt32Array() ## the last controls the server reported for each car
var free := false ## see run_free
var _brains: Array = [] ## of the bots, by slot: they drive here as they do on the server, which puts them right now and then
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
	sim.every = Bots.THINK_EVERY
	_remote.resize(rows.size())
	_remote.fill(Frame.STILL)
	offsets.clear()
	var drivers := rows.filter(func(r: Dictionary) -> bool: return r["bot"] == Bots.NONE)
	var pace := Specs.rival_pace(drivers.map(func(r: Dictionary) -> int: return r["car"]))
	_brains.clear()
	for i in rows.size():
		offsets.append(Vector3.ZERO)
		_brains.append(null)
		if rows[i]["bot"] < Bots.COUNT:
			_brains[i] = Bots.brain(Brain, rows[i]["name"], Bots.LEVELS[grid["bots"]], rows[i]["bot"], sim.cars[i], grid["seed"] + i, Bots.lane(i), laps, pace)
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
	if slot >= 0 and not free and sim.tick >= _sent_at + SEND_EVERY:
		_send()


func _forward() -> void:
	var tick := sim.tick + 1
	var own := Frame.STILL
	if slot >= 0 and input_source.is_valid():
		own = sim.limit_reset(slot, input_source.call(sim, slot), tick)
	var frames := PackedInt32Array()
	frames.resize(rows.size())
	for i in rows.size():
		# (a bot's turbo is the server's to fire)
		frames[i] = own if i == _ours() else Frame.held(_remote[i] if _brains[i] == null else sim.think(i, _brains[i], tick))
	sim.step(frames)
	if free and not sim.data.track.closed: # a road with two ends: round it again from the start
		for st: CarState in sim.cars:
			if st.s >= sim.data.track.built_s - ROAD_LEFT:
				st.s = sim.data.track.start_s
	if events.size() > 200:
		events.clear()
	events.append_array(sim.events)
	_history[tick] = [frames, _row()]
	_history.erase(tick - HISTORY)


## The car we drive, -1 for none: once we are home the server drives it.
func _ours() -> int:
	return slot if slot >= 0 and finished & (1 << slot) == 0 else -1


## Everybody's controls for a tick driven again: of the others what the server has said since.
func _again(tick: int) -> PackedInt32Array:
	var frames: PackedInt32Array = _history[tick][0].duplicate()
	for i in rows.size():
		if i != _ours() and _brains[i] == null:
			frames[i] = Frame.held(_remote[i])
	return frames


## The race is over and the server says no more: from here every car is driven on by itself.
func run_free() -> void:
	finished = (1 << rows.size()) - 1
	free = true
	for i in rows.size():
		if _brains[i] == null:
			_brains[i] = Bots.brain(Brain, rows[i]["name"], "normal", 0, sim.cars[i], i, Bots.lane(i), laps)
			_brains[i].under_way((sim.tick - sim.go_tick) / float(P.TICK_RATE), sim.data.track)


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
			frames.append(_history[tick][0][slot])
	if not frames.is_empty():
		client.send(P.Msg.INPUT, {"tick": sim.tick, "frames": frames}, false)


func _wrap(ds: float) -> float:
	var length: float = sim.data.track.length
	return wrapf(ds, -length * 0.5, length * 0.5) if sim.data.track.closed else ds


## Learns from a snapshot; "cars" has null for those it says nothing about.
func snapshot(msg: Dictionary, size := 0) -> void:
	var tick: int = msg["tick"]
	if tick <= applied or msg["cars"].size() != sim.cars.size():
		return
	stats["snapshots"] += 1
	stats["bytes"] += size
	finished = msg["finished"]
	for i in rows.size():
		if msg["cars"][i] != null:
			_remote[i] = msg["frames"][i]
	if slot < 0:
		applied = tick
		_watch(msg)
		return
	_aim(msg["margin"], clampf(float(tick - applied) / P.SNAPSHOT_EVERY, 1.0, 3.0))
	applied = tick
	if tick >= sim.tick or not _history.has(tick):
		_jump(msg)
		return
	var predicted: PackedFloat32Array = _history[tick][1]
	var mine := predicted[slot * 4]
	var again := false # a full replay is dear: only for our own car, or one near enough to be touching it
	var wrong: Array = []
	for i in sim.cars.size():
		var theirs: CarState = msg["cars"][i]
		if theirs == null:
			continue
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
			if absf(_wrap(theirs.s - mine)) < ALONE:
				stats["near_err"].append(error)
		if absf(ds) > 0.05 or absf(dl) > 0.05 or absf(theirs.v - predicted[i * 4 + 2]) > 0.2 or crash_differs:
			wrong.append(i)
			again = again or i == slot or absf(_wrap(theirs.s - mine)) < TOUCH and (error > 0.3 or crash_differs)
	if wrong.is_empty():
		return
	var now := sim.tick
	var before := _poses()
	if again and now - tick > REPLAY_MAX: # too long ago: take the server's word for it
		_jump(msg)
	else:
		if again:
			var active := _near(msg["cars"], mine)
			_replay(msg, now, active)
			wrong = wrong.filter(func(i: int) -> bool: return active[i] == 0)
		for i: int in wrong:
			_put(i, msg["cars"][i])
			_alone(i, tick, now, absf(_wrap(msg["cars"][i].s - mine)) < ALONE)
	_ease(before)


## Aims for our inputs to arrive a few ticks before the server needs them: more when the link wobbles.
## `weight`: how many of the quickest snapshots this one stands for.
func _aim(early: int, weight: float) -> void:
	_early += (early - _early) * 0.1 * weight
	_spread += (absf(early - _early) - _spread) * (0.2 if absf(early - _early) > _spread else 0.01) * weight
	var goal := LEAD + minf(2.5 * _spread, 12.0)
	margin = clampf(margin + (goal - early) * (0.2 if early < 1 else 0.02) * weight, 0.0, 40.0)


## To the snapshot's tick at once; who is not in it is moved along the road.
func _jump(msg: Dictionary) -> void:
	for i in sim.cars.size():
		if msg["cars"][i] != null:
			_put(i, msg["cars"][i])
		else:
			_carry(i, msg["tick"] - sim.tick)
	_furniture(msg)
	sim.tick = msg["tick"]
	_history.clear()
	if sim.tick > sim.go_tick:
		for brain: RefCounted in _brains:
			if brain != null:
				brain.under_way((sim.tick - sim.go_tick) / float(P.TICK_RATE), sim.data.track)


## The `active` cars again from the snapshot to `now`; the others stay where they are.
func _replay(msg: Dictionary, now: int, active: PackedByteArray) -> void:
	var started := Time.get_ticks_usec()
	for i in active.size():
		if active[i] == 1:
			_put(i, msg["cars"][i])
	_furniture(msg)
	sim.tick = msg["tick"]
	while sim.tick < now:
		var next := sim.tick + 1
		var frames := _again(next)
		sim.step(frames, active)
		_history[next][0] = frames
		for i in active.size():
			if active[i] == 1:
				_note(i, next)
	stats["replays"] += 1
	stats["replay_ticks"] += now - int(msg["tick"])
	stats["replay_us"].append(Time.get_ticks_usec() - started)


## Only watching: from the server's state on to where the picture was.
func _watch(msg: Dictionary) -> void:
	var before := _poses()
	var now := sim.tick
	_jump(msg)
	while sim.tick < now and now - msg["tick"] <= REPLAY_MAX:
		_forward()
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
	for tick in range(from + 1, now + 1):
		var f: int = Frame.held(_remote[i]) if _brains[i] == null else _history[tick][0][i]
		if drive and not st.held:
			var free := st.crash_t < 0.0
			CarSim.drive(st, Frame.throttle(f) if free else 0.0, Frame.brake(f) if free else 0.0,
					Frame.turn(f) if free else 0.0, free and Frame.drift(f), false, free, sim.data.track, RaceSim.DT)
		else:
			_carry(i, 1)
		_note(i, tick)


## Where car `i` is now is where it was at `tick`.
func _note(i: int, tick: int) -> void:
	var st: CarState = sim.cars[i]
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


## Which of the cars we were told about matter to ours at `mine`: itself and those within NEAR.
func _near(cars: Array, mine: float) -> PackedByteArray:
	var near := PackedByteArray()
	near.resize(cars.size())
	for i in cars.size():
		near[i] = 1 if cars[i] != null and (i == slot or absf(_wrap(cars[i].s - mine)) < NEAR) else 0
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


## The roadside as it was at the snapshot's tick: what we knocked down since stands again, and what others
## did is down. And our own bottles.
func _furniture(msg: Dictionary) -> void:
	for o: Dictionary in sim.obstacles:
		if o["down_until"] - CarSim.DOWN_TICKS > msg["tick"]:
			o["down_until"] = 0
	for d: Array in msg["down"]:
		if d[0] < sim.obstacles.size():
			sim.obstacles[d[0]]["down_until"] = msg["tick"] + d[1]
	if slot >= 0:
		sim.cars[slot].bottles_away.assign(msg["bottles"])


## The controls car `i` is being predicted with.
func controls_of(i: int) -> int:
	if i == slot:
		return _history[sim.tick][0][i] if _history.has(sim.tick) else Frame.STILL
	return _remote[i] if _brains[i] == null else sim.last_frames[i]


## Lets the visual offsets fade; call with the frame's time.
func smooth(delta: float) -> void:
	var keep := exp(-delta / SMOOTH)
	for i in offsets.size():
		offsets[i] *= keep


## Where to draw car `i`: [s, lat, yaw].
func shown(i: int) -> Vector3:
	var st: CarState = sim.cars[i]
	return Vector3(sim.data.track.wrap_s(st.s + offsets[i].x), st.lat + offsets[i].y, st.yaw + offsets[i].z)
