extends RefCounted
## A whole race as data: every car, the roadside things knocked down and the nitro bottles, stepped
## one tick at a time in the order the offline game uses (each car: controls, move, roadside,
## bumps against the cars after it, bottles). The server runs it with bots and rules; a client
## runs it without them to predict.

const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Rules := preload("res://scripts/sim/race_rules.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const DT := 1.0 / CarSim.RATE
const BUCKET := 8.0
const RESET_GAP := 5 * CarSim.RATE ## a driver may reset this often

var data: RefCounted ## TrackData
var cars: Array = [] ## CarState per slot
var humans: Array = [] ## bool per slot: may take bottles
var brains: Array = [] ## a RivalBrain where the server drives the car, else null
var every := 1 ## ticks between two thoughts of a brain
var last_frames := PackedInt32Array() ## the controls each car was last stepped with
var rules: Rules ## null on a client
var tick := 0
var go_tick := 0
var race_seed := 0
var obstacles: Array = [] ## {s, lat, kind, down_until, i}
var bottles: Array = [] ## {s, lat}, for every player alike
var events: Array = [] ## of the last step: [kind, slot, ...]
var _buckets: Array = []
var _next_reset := PackedInt32Array() ## the tick from which each driver may reset again


## `entries` in slot order: {"car": index in Specs.CARS, "human": bool}.
func setup(track_data: RefCounted, entries: Array, seed_value: int, go_at := 0) -> void:
	data = track_data
	race_seed = seed_value
	go_tick = go_at
	tick = 0
	var t: RefCounted = data.track
	obstacles.clear()
	for o: Array in data.obstacles:
		obstacles.append({"s": o[0], "lat": o[1], "kind": o[2], "down_until": 0, "i": obstacles.size()})
	_buckets.clear()
	_buckets.resize(int(ceilf(t.length / BUCKET)))
	for i in _buckets.size():
		_buckets[i] = []
	for o: Dictionary in obstacles:
		var at := int(fposmod(o["s"], t.length) / BUCKET)
		for k in [-1, 0, 1]:
			_buckets[wrapi(at + k, 0, _buckets.size())].append(o)
	var dice := RandomNumberGenerator.new()
	dice.seed = seed_value
	cars.clear()
	humans.clear()
	brains.clear()
	bottles = CarSim.bottle_spots(t, dice)
	last_frames.resize(entries.size())
	last_frames.fill(Frame.STILL)
	_next_reset.resize(entries.size())
	_next_reset.fill(0)
	for g in entries.size():
		var st := CarState.new()
		var at: Array = data.grid(g)
		st.s = at[0]
		st.lat = at[1]
		st.held = tick < go_tick
		st.can_skid = bool(entries[g]["human"])
		st.top_mult = Specs.top(entries[g]["car"])
		st.accel_mult = Specs.accel(entries[g]["car"])
		cars.append(st)
		humans.append(bool(entries[g]["human"]))
		brains.append(null)


func judge(lap_count: int) -> void:
	rules = Rules.new()
	rules.setup(data, lap_count, cars)


## A driver's controls for a tick, without a reset that comes too soon after the last.
func limit_reset(slot: int, frame: int, at_tick: int) -> int:
	if not Frame.reset(frame):
		return frame
	if at_tick < _next_reset[slot]:
		return frame & ~(Frame.RESET << 16)
	_next_reset[slot] = at_tick + RESET_GAP
	return frame


## The controls of the car in `slot`, driven by `brain`, for `at_tick`.
func think(slot: int, brain: RefCounted, at_tick: int) -> int:
	if every > 1 and at_tick > go_tick + Bots.WIDE_AWAKE:
		if (at_tick + slot) % every != 0:
			return Frame.held(last_frames[slot])
		brain.think(DT * every, data.track, cars)
	else:
		brain.think(DT, data.track, cars)
	return Frame.pack(brain.throttle, brain.brake, brain.steer, brain.drift, brain.nitro)


## One tick. `frames` holds the packed controls of each slot; slots with a brain ignore theirs.
## `active` (a replay only) marks the cars to step; the others are left where they are.
func step(frames: PackedInt32Array, active := PackedByteArray()) -> void:
	tick += 1
	events.clear()
	var held := tick <= go_tick
	for i in cars.size():
		if not active.is_empty() and active[i] == 0:
			continue
		var st: CarState = cars[i]
		st.held = held
		if held:
			last_frames[i] = frames[i] if i < frames.size() else Frame.STILL
			if humans[i]:
				CarSim.rev(st, Frame.throttle(last_frames[i]), DT)
			continue
		var f := frames[i] if i < frames.size() else Frame.STILL
		var brain: RefCounted = brains[i]
		if brain != null:
			f = think(i, brain, tick)
		last_frames[i] = f
		if Frame.reset(f):
			CarSim.unstick(st)
		var free := st.crash_t < 0.0
		var did := CarSim.drive(st, Frame.throttle(f) if free else 0.0, Frame.brake(f) if free else 0.0,
				Frame.turn(f) if free else 0.0, free and Frame.drift(f), free and Frame.nitro(f), free, data.track, DT)
		if did["fired"]:
			events.append(["nitro", i])
		if did["recovered"]:
			events.append(["recovered", i])
		_roadside(i, st)
		var length: float = data.track.length
		for j in range(i + 1, cars.size()):
			if not active.is_empty() and active[j] == 0:
				continue
			var other: CarState = cars[j]
			# most pairs are nowhere near each other
			if absf(other.lat - st.lat) < CarSim.CAR_WIDE:
				var ds := absf(other.s - st.s)
				if ds < CarSim.CAR_LEN or ds > length - CarSim.CAR_LEN:
					_bump(i, j)
		if humans[i]:
			for k in CarSim.pick_up(st, did["from_s"], bottles, data.track, DT):
				events.append(["pickup", i])
	if rules != null and not held:
		var from := events.size()
		rules.advance(cars, tick - go_tick, events)
		for k in range(from, events.size()):
			if events[k][0] == "lap" and brains[events[k][1]] != null:
				brains[events[k][1]].lap()


func _roadside(i: int, st: CarState) -> void:
	var hits: Array = []
	var near: Array = _buckets[mini(int(fposmod(st.s, data.track.length) / BUCKET), _buckets.size() - 1)]
	CarSim.obstacles(st, near, data.track, tick, hits)
	for e: Array in hits:
		match e[0]:
			"knock": events.append(["knock", i, e[1]["i"]])
			"pole": events.append(["pole", i])
			"crash": events.append(["crash", i, e[1], e[2]])


func _bump(i: int, j: int) -> void:
	# a dead-centre rear hit goes one way or the other, the same on every machine
	var hit := CarSim.bump(cars[i], cars[j], data.track, func() -> bool: return hash([race_seed, tick, i, j]) & 1 == 0)
	if not hit.is_empty() and hit["knock"] > 0.0:
		events.append(["bump", i, j, hit["to"], hit["jolt_a"], hit["jolt_b"], hit["knock"]])


## Everything a step changes that a snapshot can overwrite.
func save() -> Dictionary:
	var copies: Array = []
	for st: CarState in cars:
		var c := CarState.new()
		c.copy_from(st)
		copies.append(c)
	var down := {}
	for o: Dictionary in obstacles:
		if o["down_until"] > tick:
			down[o["i"]] = o["down_until"]
	return {"tick": tick, "cars": copies, "down": down, "frames": last_frames.duplicate()}


func restore(saved: Dictionary) -> void:
	tick = saved["tick"]
	for i in cars.size():
		cars[i].copy_from(saved["cars"][i])
	for o: Dictionary in obstacles:
		o["down_until"] = saved["down"].get(o["i"], 0)
	last_frames = saved["frames"].duplicate()
