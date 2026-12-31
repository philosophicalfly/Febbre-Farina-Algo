extends RefCounted
## One race on the server: the authoritative simulation, each driver's inputs, the bots, the
## judge and the snapshots. No sockets: it fills the lobby's outbox.

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const RaceSim := preload("res://scripts/sim/race_sim.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")

const COUNTDOWN := 4 * P.TICK_RATE ## from the moment every driver's scene stands
const HOLD := 20 * P.TICK_RATE ## and nobody waits longer than this for that moment
const CUT := 30 * P.TICK_RATE ## the race ends this long after the first car is home
const LIMIT := 15 * 60 * P.TICK_RATE ## and in any case after this long
const AHEAD_MAX := 90 ## inputs further ahead than this are thrown away
const SILENT := 2 * P.TICK_RATE ## without inputs for this long, the AI drives until they come again
const ASLEEP_MAX := 60 * P.TICK_RATE ## and after this long the race no longer waits for them

class Driver:
	var id := 0 ## player id, 0 for a bot
	var bot := Bots.NONE
	var car := 0
	var colour := 0
	var name := ""
	var inputs := {} ## race tick -> packed controls
	var last := 0
	var newest := 0 ## tick of the newest input
	var margin := 0 ## how many ticks early it came
	var silent := 0 ## ticks in a row without an input
	var built := false ## their scene stands
	var away := false
	var gone := false ## their seat is given up: the race does not wait for them
	var missed := 0
	var used := 0

var sim := RaceSim.new()
var drivers: Array = []
var t0 := 0 ## server tick of race tick 0
var laps := 2
var seed_value := 0
var over := false
var going := false ## the start tick is settled
var results: Array = []
var step_us := PackedInt32Array() ## for the stats
var _first_home := -1


## Every bot of the roster in a drawn order, each with a car: [{"bot", "car", "colour"}].
static func draw_bots(dice: RandomNumberGenerator) -> Array:
	var out: Array = []
	var roster := range(Bots.ROSTER.size())
	while not roster.is_empty():
		out.append({"bot": roster.pop_at(dice.randi_range(0, roster.size() - 1)),
				"car": dice.randi_range(0, P.CARS - 1), "colour": dice.randi_range(0, P.COLOURS - 1)})
	return out


## `humans`: [{"id", "name", "car", "colour"}] in the order they joined. `regulars`: the bots, as draw_bots; else any.
func setup(data: RefCounted, humans: Array, fill_to: int, lap_count: int, race_seed: int, now_tick: int, regulars: Array = []) -> void:
	seed_value = race_seed
	laps = lap_count if data.track.closed else 1
	t0 = now_tick
	var dice := RandomNumberGenerator.new()
	dice.seed = race_seed
	var order := humans.duplicate()
	for i in range(order.size() - 1, 0, -1):
		var j := dice.randi_range(0, i)
		var tmp: Dictionary = order[i]
		order[i] = order[j]
		order[j] = tmp
	drivers.clear()
	for h: Dictionary in order:
		var d := Driver.new()
		d.id = h["id"]
		d.name = h["name"]
		d.car = h["car"]
		d.colour = h["colour"]
		drivers.append(d)
	var bench := regulars if not regulars.is_empty() else draw_bots(dice)
	for b: Dictionary in bench.slice(0, maxi(fill_to - drivers.size(), 0)):
		var d := Driver.new()
		d.bot = b["bot"]
		d.name = Bots.name_of(d.bot)
		d.car = b["car"]
		d.colour = b["colour"]
		drivers.append(d)
	sim.setup(data, drivers.map(func(d: Driver) -> Dictionary: return {"car": d.car, "human": d.id != 0}), race_seed, HOLD + COUNTDOWN)
	for i in drivers.size():
		if drivers[i].bot != Bots.NONE:
			sim.brains[i] = Bots.brain(Brain, drivers[i].bot, sim.cars[i], race_seed + i, (i % 3 - 1) * 4.5, laps if data.track.closed else 1)
	sim.judge(laps)


func grid_message() -> Dictionary:
	return {"t0": t0, "go": t0 + sim.go_tick, "seed": seed_value, "laps": laps,
			"rows": drivers.map(func(d: Driver) -> Dictionary: return {"id": d.id, "car": d.car, "colour": d.colour, "bot": d.bot, "name": d.name})}


func slot_of(player_id: int) -> int:
	for i in drivers.size():
		if drivers[i].id == player_id:
			return i
	return -1


func input(player_id: int, msg: Dictionary) -> void:
	var i := slot_of(player_id)
	if i < 0 or over or drivers[i].away:
		return
	var d: Driver = drivers[i]
	var newest: int = msg["tick"]
	if newest > sim.tick + AHEAD_MAX:
		return
	if newest > d.newest: # one overtaken on the way may still fill a gap, but says nothing of the lead
		d.newest = newest
		d.margin = newest - sim.tick
	var frames: PackedInt32Array = msg["frames"]
	for k in frames.size():
		var tick := newest - (frames.size() - 1 - k)
		if tick > sim.tick:
			d.inputs[tick] = frames[k]
	if d.silent >= SILENT:
		d.last = frames[frames.size() - 1]
		if not sim.rules.entries[i].finished:
			sim.brains[i] = null
	d.silent = 0


func built(player_id: int) -> void:
	var i := slot_of(player_id)
	if i >= 0:
		drivers[i].built = true


## A driver's link is gone (an AI takes the wheel) or back (it lets go at their first input).
func set_away(player_id: int, away: bool) -> void:
	var i := slot_of(player_id)
	if i < 0:
		return
	var d: Driver = drivers[i]
	d.away = away
	d.inputs.clear()
	d.newest = sim.tick
	d.silent = SILENT
	_take_over(i)


## They will not be back: the seat is given up.
func give_up(player_id: int) -> void:
	var i := slot_of(player_id)
	if i >= 0:
		set_away(player_id, true)
		drivers[i].gone = true


func _take_over(i: int) -> void:
	if sim.brains[i] != null:
		return
	var st: RefCounted = sim.cars[i]
	var keep := [st.top_mult, st.accel_mult, st.nitro]
	var b := Brain.new()
	b.skill = 0.7
	b.top = keep[0]
	b.pull = keep[1]
	b.dice.seed = seed_value + i
	b.setup(st)
	st.nitro = keep[2]
	sim.brains[i] = b


## Steps the race up to the server's tick. `send` is called with (player_id, snapshot bytes).
func advance(now_tick: int, send: Callable) -> void:
	if not going and (sim.tick >= HOLD or drivers.all(func(d: Driver) -> bool: return d.id == 0 or d.built or d.away)):
		going = true
		sim.go_tick = now_tick - t0 + COUNTDOWN
	var target := mini(now_tick - t0, sim.tick + 30)
	while sim.tick < target and not over:
		var started := Time.get_ticks_usec()
		_step()
		step_us.append(Time.get_ticks_usec() - started)
		if sim.tick % P.SNAPSHOT_EVERY == 0:
			_snapshot(send)
		_check_end()


func _step() -> void:
	var tick := sim.tick + 1
	var frames := PackedInt32Array()
	frames.resize(drivers.size())
	for i in drivers.size():
		var d: Driver = drivers[i]
		if d.id == 0 or d.away:
			continue
		var f: int
		if d.inputs.has(tick):
			f = d.inputs[tick]
			d.inputs.erase(tick)
		else:
			f = Frame.held(d.last)
			if tick > sim.go_tick:
				d.missed += 1
				d.silent += 1
				if d.silent == SILENT:
					_take_over(i)
		d.used += 1
		d.last = f
		frames[i] = sim.limit_reset(i, f, tick)
	sim.step(frames)
	for e: Array in sim.events:
		if e[0] == "finish":
			if _first_home < 0:
				_first_home = sim.tick
			_take_over(e[1])


func _snapshot(send: Callable) -> void:
	var finished := 0
	for i in drivers.size():
		if sim.rules.entries[i].finished:
			finished |= 1 << i
	var down: Array = []
	for o: Dictionary in sim.obstacles:
		if o["down_until"] > sim.tick:
			down.append([o["i"], o["down_until"] - sim.tick])
	var msg := {"tick": sim.tick, "margin": 0, "cars": sim.cars, "frames": sim.last_frames, "finished": finished, "down": down}
	var data := Codec.encode(P.Msg.SNAPSHOT, msg)
	for d: Driver in drivers:
		if d.id != 0 and not d.away:
			var mine := data.duplicate()
			mine.encode_s8(5, clampi(d.margin, -127, 127)) # type, u32 tick, then the margin
			send.call(d.id, mine)
	send.call(0, data) # for spectators


## Over when every driver is home or given up, some time after the first is home, or at the limit.
func _check_end() -> void:
	if sim.tick < LIMIT and (_first_home < 0 or sim.tick < _first_home + CUT):
		for i in drivers.size():
			var d: Driver = drivers[i]
			if d.id != 0 and not d.gone and d.silent < ASLEEP_MAX and not sim.rules.entries[i].finished:
				return
	over = true
	_classify()


func _classify() -> void:
	var rules: RefCounted = sim.rules
	var since: int = sim.tick - sim.go_tick
	var rows: Array = []
	for i in drivers.size():
		var e: RefCounted = rules.entries[i]
		var time: float = e.finish_time
		if not e.finished:
			# projected from the pace so far
			var total: float = rules.laps * rules.length
			var covered := maxf(e.dist, 1.0)
			time = since + (total - covered) * since / covered
		rows.append({"slot": i, "time_ms": int(minf(time * 1000.0 / P.TICK_RATE, 4.0e9)),
				"best_ms": int(e.best_lap * 1000.0 / P.TICK_RATE), "laps": e.laps_done, "flags": (P.RESULT_HOME if e.finished else 0) | (P.RESULT_PURPLE if drivers[i].id != 0 and rules.all_purple(i) else 0)})
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if (a["flags"] ^ b["flags"]) & P.RESULT_HOME:
			return a["flags"] & P.RESULT_HOME != 0
		return a["time_ms"] < b["time_ms"] if a["time_ms"] != b["time_ms"] else a["slot"] < b["slot"])
	results = rows


func missed_share() -> float:
	var missed := 0
	var used := 0
	for d: Driver in drivers:
		missed += d.missed
		used += d.used
	return float(missed) / maxf(used, 1.0)
