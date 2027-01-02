extends RefCounted
## One race on the server: the authoritative simulation, each driver's inputs, the bots, the
## judge and the snapshots. No sockets: it fills the lobby's outbox.

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Wire := preload("res://scripts/net/race_wire.gd")
const RaceSim := preload("res://scripts/sim/race_sim.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")

const COUNTDOWN := 4 * P.TICK_RATE ## from the moment every driver's scene stands
const HOLD := 20 * P.TICK_RATE ## and nobody waits longer than this for that moment
const LIMIT := 15 * 60 * P.TICK_RATE ## the race ends after this long, whoever is still out
const AHEAD_MAX := 90 ## inputs further ahead than this are thrown away
const SILENT := 2 * P.TICK_RATE ## without inputs for this long, the AI drives until they come again
const IDLE := 10 * P.TICK_RATE ## a player whose car has not gone IDLE_GAIN metres in this long is idle
const IDLE_GAIN := 5.0
## What a player is told of: the cars within NEAR metres in each snapshot, a player's within VIEW ten times a second,
## anybody's within VIEW at once when something happens to it, and all the others in turns. Everybody's game drives
## the bots itself (RaceClient), so this only puts right what drifted apart.
const NEAR := 30.0
const COMPANY := 40.0 ## with another player this near, snapshots come every P.SNAPSHOT_EVERY ticks
const VIEW := 150.0
const TURNS := 10 ## of P.SNAPSHOT_ALONE ticks until each bot has been told
const TURNS_PLAYER := 3 ## ... and each player
const NEWS: Array[String] = ["bump", "crash", "recovered", "nitro", "pole", "finish"]
const DOWN_NEWS := 45 ## ticks a knocked-down thing is told for

class Driver:
	var id := 0 ## player id, 0 for a bot
	var bot := Bots.NONE ## or its rank, 0 the strongest
	var car := 0
	var colour := 0
	var name := ""
	var inputs := {} ## race tick -> packed controls
	var last := 0
	var newest := 0 ## tick of the newest input
	var margin := 0 ## how many ticks early the latest of them came since the last snapshot
	var early := 0 ## ... and the newest one
	var caught_up := false ## they have been told where every car is
	var gained_at := 0 ## tick at which the car had last gone IDLE_GAIN metres...
	var gained := 0.0 ## ... and its distance then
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
var level := "" ## the bots' difficulty, "": none
var _news := 0 ## bit per slot: something has happened to this car since the last snapshots


## Fifteen bots, strongest first and in the fastest cars that the host's amethysts allow them:
## [{"bot", "name", "car", "colour"}].
static func draw_bots(dice: RandomNumberGenerator, gems: int) -> Array:
	var names := Bots.names(dice)
	var cars := Specs.bot_grid(gems, Bots.COUNT, dice)
	return range(Bots.COUNT).map(func(rank: int) -> Dictionary: return {"bot": rank, "name": names[rank],
			"car": cars[rank], "colour": dice.randi_range(0, P.COLOURS - 1)})


## `humans`: [{"id", "name", "car", "colour"}] in the order they joined. `bots`: their difficulty, "" for none;
## the strongest of `regulars` (as draw_bots), or else of any that `gems` allow, fill the grid: the slowest on pole,
## the players behind them all.
func setup(data: RefCounted, humans: Array, bots: String, lap_count: int, race_seed: int, now_tick: int, gems: int, regulars: Array = []) -> void:
	seed_value = race_seed
	laps = lap_count if data.track.closed else 1
	t0 = now_tick
	var dice := RandomNumberGenerator.new()
	dice.seed = race_seed
	level = bots
	drivers.clear()
	var bench := regulars if not regulars.is_empty() else draw_bots(dice, gems)
	bench = bench.slice(0, P.MAX_PLAYERS - humans.size()) if level != "" else []
	bench.reverse()
	for b: Dictionary in bench:
		var d := Driver.new()
		d.bot = b["bot"]
		d.name = b["name"]
		d.car = b["car"]
		d.colour = b["colour"]
		drivers.append(d)
	for h: Dictionary in Bots.shuffled(humans, dice):
		var d := Driver.new()
		d.id = h["id"]
		d.name = h["name"]
		d.car = h["car"]
		d.colour = h["colour"]
		drivers.append(d)
	sim.setup(data, drivers.map(func(d: Driver) -> Dictionary: return {"car": d.car, "human": d.id != 0}), race_seed, HOLD + COUNTDOWN)
	var pace := Specs.rival_pace(humans.map(func(h: Dictionary) -> int: return h["car"]))
	for i in drivers.size():
		if drivers[i].bot != Bots.NONE:
			sim.brains[i] = Bots.brain(Brain, drivers[i].name, level, drivers[i].bot, sim.cars[i], race_seed + i, Bots.lane(i), laps, pace)
	sim.every = Bots.THINK_EVERY
	sim.judge(laps)


func grid_message() -> Dictionary:
	return {"t0": t0, "go": t0 + sim.go_tick, "seed": seed_value, "laps": laps, "bots": Bots.LEVELS.find(level),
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
		d.early = newest - sim.tick
		d.margin = mini(d.margin, d.early)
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
		drivers[i].caught_up = false


## A driver's link is gone (an AI takes the wheel) or back (it lets go at their first input).
func set_away(player_id: int, away: bool) -> void:
	var i := slot_of(player_id)
	if i < 0:
		return
	var d: Driver = drivers[i]
	d.away = away
	d.inputs.clear()
	d.newest = sim.tick
	d.caught_up = false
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
	if sim.tick > sim.go_tick:
		b.under_way((sim.tick - sim.go_tick) / float(P.TICK_RATE), sim.data.track)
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
			_snapshots(send)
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
		if e[0] in NEWS:
			_news |= 1 << e[1]
			if e[0] == "bump":
				_news |= 1 << e[2]
			elif e[0] == "finish":
				_take_over(e[1])


func _snapshots(send: Callable) -> void:
	var finished := 0
	for i in drivers.size():
		if sim.rules.entries[i].finished:
			finished |= 1 << i
	var down: Array = []
	for o: Dictionary in sim.obstacles:
		var left: int = o["down_until"] - sim.tick
		if left > RaceSim.CarSim.DOWN_TICKS - DOWN_NEWS:
			down.append([o["i"], left])
	var packed: Array = [] # each car as the wire has it, once somebody is told of it
	packed.resize(drivers.size())
	var calm := sim.tick % P.SNAPSHOT_ALONE == 0
	for slot in drivers.size():
		var d: Driver = drivers[slot]
		if d.id == 0 or d.away:
			continue
		var told := _told(slot, calm)
		if told == 0:
			continue
		send.call(d.id, _snapshot(told, packed, finished, down, d.margin, sim.cars[slot].bottles_away))
		d.caught_up = true
		d.margin = d.early
	if calm: # for who watches
		send.call(0, _snapshot((1 << drivers.size()) - 1, packed, finished, down, 0, [0.0, 0.0]))
	_news = 0


## Which cars the driver in `slot` is told of now: a bit each, 0 for no snapshot at all.
func _told(slot: int, calm: bool) -> int:
	if not drivers[slot].caught_up:
		return (1 << drivers.size()) - 1
	var turn := sim.tick / P.SNAPSHOT_ALONE
	var due := calm or _news & (1 << slot) != 0
	var told := 1 << slot
	for i in drivers.size():
		if i == slot:
			continue
		var gap := absf(sim.data.track.delta_s(sim.cars[slot].s, sim.cars[i].s))
		var player: bool = drivers[i].id != 0
		due = due or player and gap < COMPANY or gap < VIEW and _news & (1 << i) != 0
		if gap < NEAR or gap < VIEW and (_news & (1 << i) != 0 or player and calm) \
				or calm and (turn + i) % (TURNS_PLAYER if player else TURNS) == 0:
			told |= 1 << i
	return told if due else 0


func _snapshot(told: int, packed: Array, finished: int, down: Array, margin: int, bottles: Array) -> PackedByteArray:
	var cars: Array = []
	cars.resize(drivers.size())
	for i in drivers.size():
		if told & (1 << i):
			if packed[i] == null:
				packed[i] = Wire.pack_car(sim.cars[i], sim.last_frames[i], sim.tick)
			cars[i] = packed[i]
	return Codec.encode(P.Msg.SNAPSHOT, {"tick": sim.tick, "margin": margin, "finished": finished, "cars": cars, "bottles": bottles, "down": down})


## Over when every player is home or has given up their seat, or at the limit.
func _check_end() -> void:
	if sim.tick >= LIMIT or range(drivers.size()).all(func(i: int) -> bool:
			return drivers[i].id == 0 or drivers[i].gone or sim.rules.entries[i].finished):
		end()


## The race is over as it stands: who is still out gets the time their pace so far promises.
func end() -> void:
	over = true
	_classify()


func home(player_id: int) -> bool:
	var i := slot_of(player_id)
	return i >= 0 and sim.rules.entries[i].finished


## The players still out whose cars stand still. Call about once a second.
func idle() -> Array:
	var out: Array = []
	for i in drivers.size():
		var d: Driver = drivers[i]
		var e: RefCounted = sim.rules.entries[i]
		if d.id == 0 or d.gone or e.finished:
			continue
		if sim.tick <= sim.go_tick or e.dist - d.gained >= IDLE_GAIN:
			d.gained = e.dist
			d.gained_at = sim.tick
		elif sim.tick - d.gained_at >= IDLE:
			out.append(d.id)
	return out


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
				"best_ms": int(e.best_lap * 1000.0 / P.TICK_RATE), "laps": e.laps_done, "flags": (P.RESULT_HOME if e.finished else 0) | rules.purples(i) << P.RESULT_PURPLES})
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
