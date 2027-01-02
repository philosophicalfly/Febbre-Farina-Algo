extends SceneTree
## How hard are the rivals, and do they race each other? Races of sixteen on each difficulty, the slowest rival on pole
## and the player last, driven by a stand-in: "gas" leaves the line on the limiter and never boosts, "good" leaves it on
## the right revs and boosts here and there, "ace" is the best there is: every bottle, every boost where it is worth most, no
## mistake; "gems" is the ace after the amethyst: once round, it saves its boosts for the sectors it does not hold; "crash" is
## the ace who leaves the road once at the start.
##   godot --headless --path game -s res://tests/bench_rivals.gd -- [--shard K/N] [--races N] [--cars ID,ID] [--levels easy,hard] [--drivers good,ace] [track ids ...]
## One line a race: the player's place, whether it has the amethyst, the sectors it holds, how many are behind it after ten
## seconds and after a lap, its share of the bottles, then what the rivals did among themselves (_field).
const TestSim := preload("res://tests/sim/test_sim.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const Bots := preload("res://scripts/sim/bots.gd")
## [skill, revs at GO]
const PLAYERS := {"gas": [0.7, 9000.0], "good": [0.85, 6500.0], "ace": [1.0, 6500.0], "gems": [1.0, 6500.0], "crash": [1.0, 6500.0]}
const RUNS := {"easy": ["gas", "good"], "normal": ["gas", "good", "ace"], "hard": ["good", "ace", "gems", "crash"]}


## A driver that boosts when it is told.
class Player extends Brain:
	var go := false
	var revs := 0.0 ## at GO

	func think(dt: float, t: Road, cars: Array) -> void:
		var at_go := _raced == 0.0
		super(dt, t, cars)
		if at_go and _raced > 0.0:
			st.rev = revs
		nitro = go and not st.held

	## No hard corner for `far` m.
	static func open_road(t: RefCounted, s: float, far := 360.0) -> bool:
		return range(15).all(func(k: int) -> bool: return absf(CarSim.bend_at(t, s + k * far / 15.0)) < 1.0 / CarSim.HARD_FROM)


## ... as well as a player can: it drifts by a player's rules, fetches the bottles and knows where a boost is worth most.
class Ace extends Player:
	var spots: Array = [] ## of the bottles
	var hunted := func() -> bool: return true ## whether a boost is of use in this sector

	func think(dt: float, t: Road, cars: Array) -> void:
		super(dt, t, cars)
		if st.held:
			return
		var here := CarSim.bend_at(t, st.s)
		for k in spots.size():
			var ahead := t.delta_s(st.s, spots[k]["s"])
			if ahead > 0.0 and ahead < 200.0 and st.bottles_away[k] <= ahead / 90.0 and not drift and not _in_the_way(t, cars, ahead):
				_steer_to(spots[k]["lat"], t, here)
		if drift: # the wheel only tightens or widens a player's drift
			var side := st.drift_dir if st.drift_dir != 0.0 else signf(steer)
			steer = side * clampf(inverse_lerp(CarSim.DRIFT_WIDEST, 1.0, steer * side) * 2.0 - 1.0, -1.0, 1.0)
			if st.drift_dir == 0.0:
				steer = side
		nitro = st.v > 0.8 * top * CarSim.TOP and st.nitro > 0 and st.nitro_left <= 0.0 and brake == 0.0 and not drift and open_road(t, st.s, st.v * CarSim.PACE * (3.0 if st.nitro < 3 else 2.0)) and hunted.call()

	func _in_the_way(t: Road, cars: Array, far: float) -> bool:
		return cars.any(func(o: RefCounted) -> bool:
			var ds := t.delta_s(st.s, o.s)
			return o != st and ds > -5.0 and ds < minf(far, 12.0) and absf(o.lat - st.lat) < 3.0)


func _initialize() -> void:
	var asked := {"--shard": "0/1", "--races": "3", "--cars": "mascherati_racer", "--levels": "easy,normal,hard", "--drivers": "gas,good,ace,gems,crash"}
	var tracks: Array = []
	var args := OS.get_cmdline_user_args()
	var at := 0
	while at < args.size():
		if asked.has(args[at]):
			asked[args[at]] = args[at + 1]
			at += 1
		else:
			tracks.append(args[at])
		at += 1
	if tracks.is_empty():
		for file in DirAccess.get_files_at("res://assets/world/tracks"):
			if file.ends_with(".road.gz"):
				tracks.append(file.trim_suffix(".road.gz"))
	var todo: Array = []
	for id: String in tracks:
		for level: String in asked["--levels"].split(","):
			for player: String in RUNS[level].filter(func(d: String) -> bool: return d in str(asked["--drivers"]).split(",")):
				for car: String in asked["--cars"].split(","):
					for k in int(asked["--races"]):
						todo.append([id, level, player, car, k])
	var shard := Array(str(asked["--shard"]).split("/")).map(func(t: String) -> int: return int(t))
	for i in range(shard[0], todo.size(), shard[1]):
		print("R %s %s %s %s %s" % [todo[i][0], todo[i][1], todo[i][2], todo[i][3], _race.callv(todo[i])])
	quit()


## Race `k` of its kind: the same every time it is run.
func _race(id: String, level: String, player: String, car_id: String, k: int) -> String:
	var card: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/tracks/%s.json" % id))["card"]
	var sim: RefCounted = TestSim.bot_race(id, 16, hash(id) + k, int(card.get("laps", 2)))
	var car: int = Specs.CARS.find(Specs.CARS.filter(func(c: Array) -> bool: return c[0] == car_id)[0])
	var how: Array = PLAYERS[player]
	var names := Bots.names(sim.brains[0].dice)
	for i in 15:
		_seat(sim, i, names[14 - i], level, 14 - i, car)
	var best := player in ["ace", "gems", "crash"]
	var me: Player = Ace.new() if best else Player.new()
	sim.brains[15] = me
	var st: RefCounted = sim.cars[15]
	var mine: RefCounted = sim.rules.entries[15]
	me.top = Specs.top(car)
	me.pull = Specs.accel(car)
	me.skill = how[0]
	me.revs = how[1]
	me.lane = 0.0
	me.laps = sim.rules.laps
	me.style.late = 1.0
	me.style.inside = how[0]
	me.style.slide = 0.33
	me.setup(st)
	me._wait = 0.0 if player != "gas" else 0.3
	me._refills = 1000 # no boosts for nothing, as the rivals have them
	if player == "gas":
		st.nitro = 0
	for i in 16:
		sim.cars[i].can_skid = best and i == 15
		sim.humans[i] = best and i == 15
	if best:
		(me as Ace).spots = sim.bottles
		if player == "gems":
			(me as Ace).hunted = func() -> bool: return mine.laps_done < 1 or sim.rules.purples(15) & (1 << mine.next_cp) == 0
		me.style.bold = 1.0
		me.style.reaction = 0.0
	var dice := RandomNumberGenerator.new()
	dice.seed = hash([id, k])
	var spots: Array = range(0 if best else st.nitro).map(func(_i: int) -> float: return dice.randf() * sim.rules.laps * sim.rules.length)
	spots.sort() # metres into the race at which the player boosts
	var none := PackedInt32Array()
	var lap := 0
	var seen: Array = [] # the rivals' distances, once a second
	var boosts: Array = [] # [tick, metres past the line] of every boost of a rival
	var crashes := 0
	var at_ten := 0
	var got := 0 # bottles
	var at_lap := 0
	for tick in 90 * 600:
		if player == "crash" and mine.dist > 300.0 and st.crashes + st.rolls == 0:
			CarSim.crash(st, true, 1.0, sim.tick, [])
		if sim.tick == sim.go_tick + 900:
			at_ten = 15 - sim.rules.order().find(15)
		me.go = not spots.is_empty() and mine.dist >= spots[0] and st.nitro_left <= 0.0 and me.open_road(sim.data.track, st.s)
		var was: float = st.nitro_left
		sim.step(none)
		for e: Array in sim.events:
			got += int(e[0] == "pickup")
			crashes += int(e[0] == "crash" and e[1] < 15)
			if e[0] == "nitro" and e[1] < 15 and not sim.rules.entries[e[1]].finished:
				boosts.append([tick, sim.rules.entries[e[1]].dist])
		if st.nitro_left > was:
			spots.pop_front()
		if mine.laps_done > lap:
			lap = mine.laps_done
			if lap == 1:
				at_lap = 15 - sim.rules.order().find(15)
		if tick % 90 == 0 and sim.rules.finishers == 0:
			seen.append(range(15).map(func(i: int) -> float: return sim.rules.entries[i].dist))
		if sim.rules.finishers == 16:
			break
	sim.brains[15] = null # it holds the race
	var sectors: int = sim.rules.purples(15)
	return "place %d gem %d sectors %d ten %d lap1 %d bottles %.2f %s" % [sim.rules.order().find(15) + 1, int(sectors == 7), sectors % 2 + sectors / 2 % 2 + sectors / 4, at_ten, at_lap, got / (2.0 * sim.rules.laps), _field(sim, seen, boosts, crashes)]


func _seat(sim: RefCounted, i: int, full_name: String, level: String, rank: int, players_car: int) -> void:
	sim.brains[i] = Bots.brain(Brain, full_name, level, rank, sim.cars[i], sim.race_seed + i, Bots.lane(i), sim.rules.laps, Specs.rival_pace([players_car]))


## order: how well the finish follows the rivals' strength, 1 when it does exactly. passes: a rival. clump: the most of
## them on 40 m of road, on average after the first third; early: in it, past the first tenth. spread: seconds from
## the first to the last. boosts: a rival. together: the share of them with three more within a second. line: the share
## within 300 m after the line, the start left out. crashes: a rival.
func _field(sim: RefCounted, seen: Array, boosts: Array, crashes: int) -> String:
	var ranks := sim.rules.order().filter(func(i: int) -> bool: return i < 15).map(func(i: int) -> int: return 14 - i) as Array
	var off := 0.0
	for place in 15:
		off += pow(place - ranks[place], 2)
	var passes := 0
	var clump := 0.0
	var early := 0.0
	var from := seen.size() / 3
	var start := seen.size() / 10
	for t in range(1, seen.size()):
		for a in 15:
			for b in a:
				passes += int((seen[t][a] > seen[t][b]) != (seen[t - 1][a] > seen[t - 1][b]))
		if t >= start:
			var most := TestSim.most_together(seen[t])
			if t >= from:
				clump += most
			else:
				early += most
	var times: Array = range(15).map(func(i: int) -> float: return sim.rules.entries[i].finish_time / 90.0)
	var length: float = sim.rules.length
	var later := boosts.filter(func(b: Array) -> bool: return b[1] > 400.0)
	var together := later.filter(func(b: Array) -> bool: return later.filter(func(o: Array) -> bool: return absi(o[0] - b[0]) <= 90).size() > 3).size()
	var lined := later.filter(func(b: Array) -> bool: return sim.rules.closed and fposmod(b[1], length) < 300.0).size()
	return "order %.2f passes %.1f clump %.1f spread %.1f early %.1f boosts %.1f together %.2f line %.2f crashes %.2f" % [1.0 - 6.0 * off / (15 * (15 * 15 - 1)), passes / 15.0, clump / (seen.size() - from), times.max() - times.min(),
			early / (from - start), boosts.size() / 15.0, together / maxf(later.size(), 1.0), lined / maxf(later.size(), 1.0), crashes / 15.0]
