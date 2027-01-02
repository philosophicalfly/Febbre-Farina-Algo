extends RefCounted
## The shared simulation: same numbers as the offline game, repeatable, and restorable.

const RaceSim := preload("res://scripts/sim/race_sim.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const Style := preload("res://scripts/ai/driver_style.gd")


static func track(id: String) -> RefCounted:
	return TrackData.load_world(id)


static func bot_race(id: String, n: int, seed_value: int, laps := 1) -> RaceSim:
	var sim := RaceSim.new()
	var entries: Array = []
	for i in n:
		entries.append({"car": i % Specs.CARS.size(), "human": i == 0})
	sim.setup(track(id), entries, seed_value, 30)
	for i in n:
		var brain := Brain.new()
		brain.skill = 0.3 + 0.7 * float(i) / maxf(n - 1, 1)
		brain.top = 0.92
		brain.pull = 1.12
		brain.lane = (i % 3 - 1) * 4.5
		brain.dice.seed = seed_value + i
		brain.setup(sim.cars[i])
		sim.brains[i] = brain
	sim.judge(laps)
	return sim


static func state_text(sim: RaceSim) -> String:
	var out := ""
	for c in sim.cars:
		out += "%.6f %.6f %.6f %.6f %.3f %d|" % [c.s, c.lat, c.v, c.yaw, c.crash_t, c.nitro]
	return out


func test_tables_match_the_game(t) -> void:
	# the server project carries neither: only the full game can compare them
	if not ResourceLoader.exists("res://scripts/world/theme_world.gd"):
		t.ok(true, "not the full game")
		return
	var cars: Array = load("res://scripts/autoload/game.gd").get_script_constant_map()["CARS"]
	t.ok(cars.size() == Specs.CARS.size(), "car count")
	for i in mini(cars.size(), Specs.CARS.size()):
		t.ok(Specs.CARS[i] == [cars[i]["id"], cars[i]["top"], cars[i]["accel"]], "car %d is %s" % [i, cars[i]["id"]])
		t.ok((cars[i]["engine"] == "v12") == (i >= Specs.V12_FROM), "%s is among the big engines or not" % cars[i]["id"])
		t.ok((cars[i]["engine"] == "v8") == (i >= Specs.V8_FROM and i < Specs.V12_FROM), "%s is among the V8s or not" % cars[i]["id"])
	t.ok(load("res://scripts/world/theme_world.gd").get_script_constant_map()["POLE_KIND"] == CarSim.POLE_KIND, "pole kind")


## Whatever car the players bring there is the same race to be had.
func test_rivals_follow_the_players_car(t) -> void:
	var edge := func(i: int) -> float: return Specs.top(i) / Specs.rival_pace([i])["top"]
	for i in Specs.CARS.size():
		t.ok(absf(edge.call(i) - 1.0) < 0.01, "%s is %.3f of its rivals" % [Specs.CARS[i][0], edge.call(i)])
		for j in Specs.CARS.size():
			t.ok(Specs.rival_pace([i, j])["top"] == maxf(Specs.rival_pace([i])["top"], Specs.rival_pace([j])["top"]), "the fastest car counts")
	var tops := range(Specs.V8_FROM).map(func(i: int) -> float: return Specs.top(i))
	tops.sort()
	t.ok(tops[-1] / tops[-2] < 1.02, "no older car runs away from the others")
	t.ok(range(Specs.V12_FROM).all(func(i: int) -> bool: return Specs.top(i) < Specs.top(Specs.V12_FROM)), "the big engines are the fastest class")


func test_stronger_bots_have_faster_cars(t) -> void:
	var dice := RandomNumberGenerator.new()
	var drawn := {}
	for k in 30:
		dice.seed = k
		for gems: int in [0, 6, Specs.ALL_GEMS]:
			var cars: Array = Specs.bot_grid(gems, Bots.COUNT, dice)
			var allowed: Array = Specs.bot_cars(gems)
			t.ok(cars.size() == Bots.COUNT and cars.all(func(i: int) -> bool: return i in allowed), "fifteen of the open cars")
			var mean := func(some: Array) -> float: return some.map(Specs.top).reduce(func(a: float, b: float) -> float: return a + b) / some.size()
			t.ok(mean.call(cars.slice(0, 5)) > mean.call(cars.slice(5, 10)) and mean.call(cars.slice(5, 10)) > mean.call(cars.slice(10)), "the faster the stronger")
			drawn[cars] = true
	t.ok(drawn.size() > 60, "not the same field every time")


## The slowest start in front and the fastest at the back: they pass each other until the finish follows their strength,
## and they come home one after another, not in a heap.
func test_rivals_sort_themselves_out(t) -> void:
	for level: String in ["normal", "hard"]:
		var sim: RaceSim = watched("wt_it_1", level, 3, 3)["sim"]
		var came: Array = sim.rules.order().map(func(i: int) -> int: return 14 - i) # ranks, in the order of the finish
		var first: Array = came.slice(0, 5)
		t.ok(first.filter(func(rank: int) -> bool: return rank < 6).size() >= 4, "%s: the strongest come first: %s" % [level, came])
		t.ok(came.slice(10).filter(func(rank: int) -> bool: return rank > 7).size() >= 4, "%s: the weakest come last: %s" % [level, came])
		var times: Array = range(15).map(func(i: int) -> float: return sim.rules.entries[i].finish_time / 90.0)
		t.ok(times.max() - times.min() > {"normal": 9.0, "hard": 5.0}[level], "%s: %.1f s from first to last" % [level, times.max() - times.min()])


## Every third amethyst opens the next locked car, and the bots are one car ahead.
func test_amethysts_open_cars(t) -> void:
	var open := func(gems: int) -> int: return range(Specs.CARS.size()).filter(func(i: int) -> bool: return Specs.gems_for(i) <= gems).size()
	var free := Specs.CARS.size() - Specs.LOCKED.size()
	for row: Array in [[0, 0], [2, 0], [3, 1], [14, 4], [15, 5], [17, 5], [18, 6], [29, 9], [30, 10], [63, 10], [Specs.ALL_GEMS, 10]]:
		t.ok(open.call(row[0]) == free + row[1], "%d amethysts open %d cars" % row)
		t.ok(Specs.bot_cars(row[0]).size() == free + mini(row[1] + 1, Specs.LOCKED.size()), "the bots are one ahead of %d amethysts" % row[0])
	t.ok(Specs.LOCKED.map(func(i: int) -> String: return Specs.CARS[i][0]) == ["mascherati_nordi", "tomatti_tiger", "cavallari_f535", "bizarro_2000", "cavallari_f04",
			"lataura_devil", "dermoro_16", "zago_rexo", "pago_vento", "buggio_100"], "in this order")


## Two bottles in the same places for all: what one player takes is still there for the next, also after
## a prediction is taken back.
func test_bottles_are_for_everyone(t) -> void:
	var sim := RaceSim.new()
	var player := {"car": 0, "human": true}
	sim.setup(track("wt_bo_2"), [player, player, {"car": 0, "human": false}], 5)
	t.ok(sim.bottles.size() == 2, "two bottles")
	var road: RefCounted = sim.data.track
	t.ok(absf(road.delta_s(sim.bottles[0]["s"], sim.bottles[1]["s"])) > road.length * 0.15, "well apart")
	for bottle: Dictionary in sim.bottles:
		for i in 3: # one behind the other, so that they do not touch
			var car: CarState = sim.cars[i]
			car.s = bottle["s"] - 6.0 * i
			car.lat = bottle["lat"]
			car.v = 40.0
		for k in 45:
			sim.step(PackedInt32Array([Frame.STILL, Frame.STILL, Frame.STILL]))
	t.ok(sim.cars.map(func(c: CarState) -> int: return c.nitro) == [5, 5, 3], "both players took both, the rival none")
	var saved := sim.save()
	var away: Array = sim.cars[1].bottles_away.duplicate()
	t.ok(away[1] > 5.0 and away[1] < CarSim.BOTTLE_AWAY, "the last is away for a while: %s" % [away])
	sim.step(PackedInt32Array([Frame.STILL, Frame.STILL, Frame.STILL]))
	sim.restore(saved)
	t.ok(sim.cars[1].bottles_away == away, "taken back")


func test_input_packing(t) -> void:
	for turn in [-1.0, -0.5, 0.0, 0.25, 1.0]:
		var f := Frame.pack(1.0, 0.4, turn, true, true)
		t.ok(absf(Frame.turn(f) - turn) <= 1.0 / 127.0, "turn %s" % turn)
		t.ok(Frame.throttle(f) == 1.0 and absf(Frame.brake(f) - 0.4) <= 1.0 / 15.0, "pedals")
		t.ok(Frame.drift(f) and Frame.nitro(f) and not Frame.reset(f) and not Frame.nitro(Frame.held(f)), "buttons")


func test_same_race_twice(t) -> void:
	var a := bot_race("wt_br_1", 8, 11)
	var b := bot_race("wt_br_1", 8, 11)
	var none := PackedInt32Array()
	for i in 1800:
		a.step(none)
		b.step(none)
	t.ok(state_text(a) == state_text(b), "two runs differ")
	t.ok(a.cars[0].v > 20.0, "nobody moved")


## Restore a saved moment and step on with the same controls: the same state comes out.
func test_restore_and_replay(t) -> void:
	var sim := bot_race("wt_it_1", 8, 5)
	var none := PackedInt32Array()
	for i in 450: # no rival has come to its first bottle yet: its driver gives it, not the controls
		sim.step(none)
	var saved := sim.save()
	var frames: Array = []
	for i in 200:
		sim.step(none)
		frames.append(sim.last_frames.duplicate())
	var want := state_text(sim)
	sim.restore(saved)
	var brains := sim.brains.duplicate()
	sim.brains.fill(null)
	sim.rules = null
	for f: PackedInt32Array in frames:
		sim.step(f)
	sim.brains = brains
	t.ok(state_text(sim) == want, "replay differs")


## Sixteen bots run a whole lap race, crashing and bumping, and everyone is classified.
func test_full_race(t) -> void:
	var sim := bot_race("wt_br_1", 16, 3)
	var none := PackedInt32Array()
	var seen := {}
	var ticks := 0
	while sim.rules.finishers < 16 and ticks < 90 * 300:
		sim.step(none)
		ticks += 1
		for e: Array in sim.events:
			seen[e[0]] = seen.get(e[0], 0) + 1
	t.ok(sim.rules.finishers == 16, "%d finished after %d s" % [sim.rules.finishers, ticks / 90])
	t.ok(seen.has("bump") and seen.has("crash") and seen.has("lap"), "events %s" % seen)
	var order := sim.rules.order()
	var rules := sim.rules
	for slot in 16:
		rules.entries[slot].best_sectors = {0: 100, 1: 100 + slot, 2: 100}
	t.ok(rules.purples(0) == 0b111 and rules.purples(1) == 0b101, "the best in every sector, a shared best time included")
	rules.entries[5].best_sectors[2] = 99
	t.ok(rules.purples(0) == 0b011 and rules.purples(5) == 0b101, "two of them hold the three together")
	for k in range(1, order.size()):
		t.ok(sim.rules.entries[order[k - 1]].finish_time <= sim.rules.entries[order[k]].finish_time, "order")


## The back of the grid has further to the first checkpoint: the sector starts at the line.
func test_first_sector_from_the_line(t) -> void:
	var sim := bot_race("wt_br_1", 2, 1)
	var rules := sim.rules
	var e = rules.entries[1]
	t.ok(e.dist < 0.0, "on the grid behind the line")
	var st: CarState = sim.cars[1]
	st.s = sim.data.track.start_s + 1.0
	rules.advance(sim.cars, 500, [])
	st.s = sim.data.track.start_s + rules.checkpoints[0] + 1.0
	rules.advance(sim.cars, 900, [])
	t.ok(e.best_sectors[0] == 400, "%s ticks" % e.best_sectors.get(0))


## A race of the fifteen, and what each did: {"sim", "boosts": [[tick, slot, metres from the line]], "metres": once a second}.
static func watched(id: String, level: String, seed_value: int, laps: int) -> Dictionary:
	var sim := bot_race(id, 15, seed_value, laps)
	var dice := RandomNumberGenerator.new()
	dice.seed = seed_value
	var names := Bots.names(dice)
	names.reverse() # the weakest on pole
	for i in 15:
		sim.brains[i] = Bots.brain(Brain, names[i], level, 14 - i, sim.cars[i], seed_value + i, Bots.lane(i), laps)
	var boosts: Array = []
	var metres: Array = []
	var none := PackedInt32Array()
	while sim.rules.finishers < 15 and sim.tick < 90 * 300:
		sim.step(none)
		for e: Array in sim.events:
			if e[0] == "nitro":
				boosts.append([sim.tick, e[1], sim.rules.entries[e[1]].dist])
		if sim.tick % 90 == 0 and sim.rules.finishers == 0:
			metres.append(sim.rules.entries.map(func(e: Object) -> float: return e.dist))
	return {"sim": sim, "boosts": boosts, "metres": metres, "length": sim.data.track.length, "laps": laps}


const CLUMP := 40.0 ## metres of road


## The most cars found on CLUMP of road at once. `metres`: how far each has come.
static func most_together(metres: Array) -> int:
	return metres.map(func(d: float) -> int: return metres.filter(func(o: float) -> bool: return o >= d and o < d + CLUMP).size()).max()


## ... on average over this part of the race.
static func crowd(race: Dictionary, from: float, to: float) -> float:
	var seen: Array = race["metres"].slice(int(from * race["metres"].size()), int(to * race["metres"].size()))
	return seen.map(most_together).reduce(func(a: int, b: int) -> int: return a + b) / float(seen.size())


## They leave together, and the crowd comes apart bit by bit; nobody boosts because of the line, nor all at once.
func test_the_field_comes_apart(t) -> void:
	for level: String in ["normal", "hard"]:
		var race := watched("wt_us_2", level, 5, 3)
		var third := crowd(race, 0.1, 0.33)
		t.ok(third < 9.0, "%s: %.1f on 40 m in the first third" % [level, third])
		t.ok(crowd(race, 0.67, 1.0) < third - 0.5, "%s: and fewer at the end" % level)
		var later: Array = race["boosts"].filter(func(b: Array) -> bool: return b[2] > 400.0)
		var lined := later.filter(func(b: Array) -> bool: return fposmod(b[2], race["length"]) < 300.0).size()
		t.ok(lined <= later.size() * 0.15, "%s: %d of %d boosts on the line" % [level, lined, later.size()])
		var together: int = later.map(func(b: Array) -> int: return later.filter(func(o: Array) -> bool: return absi(o[0] - b[0]) < 45).size()).max()
		t.ok(together <= 6, "%s: %d boosts within a second" % [level, together])


## All start at the pace of the strongest and drop off it slowly, the weakest first; over the race it is their own.
func test_pace_of_a_race(t) -> void:
	var paces: Array = []
	for rank: int in Bots.COUNT:
		var brain: Brain = Bots.driver(Brain, "Nobody", "hard", Bots.share("hard", rank), 0.0, 3, Bots.ORDINARY)
		brain.setup(CarState.new())
		paces.append(range(101).map(func(k: int) -> float: return brain._pace(k / 100.0)))
	for rank: int in Bots.COUNT:
		t.ok(absf(paces[rank][0] - paces[0][0]) < 0.001, "%d starts with the others" % rank)
		t.ok(range(100).all(func(k: int) -> bool: return absf(paces[rank][k + 1] - paces[rank][k]) < 0.012), "%d changes slowly" % rank)
		var mean: float = paces[rank].reduce(func(a: float, b: float) -> float: return a + b) / 101.0
		t.ok(absf(mean - Bots.share("hard", rank)) < 0.02, "%d: %.3f on average for %.3f" % [rank, mean, Bots.share("hard", rank)])
	t.ok(paces[14][35] < paces[11][35] - 0.01 and paces[11][50] < paces[8][50] - 0.01, "the weakest fade first")
	t.ok(absf(paces[0][90] - paces[0][50]) < 0.02, "the strongest keep it up")


## A name is a way of driving: the same in every race, and not like the others'.
func test_everyone_has_a_style(t) -> void:
	var seen := {}
	var dice := RandomNumberGenerator.new()
	for k in 20:
		dice.seed = k
		for full_name: String in Bots.names(dice):
			var s: Style = Style.of(full_name)
			var all := Style.TRAITS.map(func(name: StringName) -> Variant: return s.get(name))
			t.ok(seen.get(full_name, all) == all and s.habits[0] != s.habits[1], "%s stays the same" % full_name)
			seen[full_name] = all
	t.ok(Bots.STARS.all(func(star: String) -> bool: return Style.KNOWN.has(star)), "the regulars are known")
	for habit: Style.Boost in Style.Boost.values():
		t.ok(seen.values().filter(func(all: Array) -> bool: return habit in all[-1]).size() > seen.size() / 5, "habit %d is about" % habit)


## ... which is seen on the road: where two of them drive.
func test_styles_show(t) -> void:
	var at := {}
	for full_name: String in ["Tony Zanella", "Judith Rosetta"]:
		var sim := bot_race("wt_us_2", 1, 1)
		sim.brains[0] = Bots.brain(Brain, full_name, "hard", 0, sim.cars[0], 5, 0.0, 1)
		var none := PackedInt32Array()
		var brakes := 0
		var wide := 0.0
		for i in 90 * 40:
			sim.step(none)
			brakes += int(sim.brains[0].brake > 0.0)
			wide += sim.cars[0].lat / (90.0 * 40.0)
		at[full_name] = [brakes, wide]
	t.ok(at["Judith Rosetta"][0] > at["Tony Zanella"][0], "one brakes more than the other: %s" % [at])
	t.ok(at["Judith Rosetta"][1] < at["Tony Zanella"][1] - 1.0, "one keeps left: %s" % [at])


## A boost makes a fast car faster, but a slow one has little more than its engine.
func test_a_boost_needs_speed(t) -> void:
	var engine := CarSim.pull_at(0.0, CarSim.TOP)
	t.ok(CarSim.boost_at(0.0, CarSim.TOP, engine) == engine, "nothing from a standstill")
	t.ok(CarSim.boost_at(CarSim.TOP * 0.5, CarSim.TOP, 10.0) == 10.0, "nothing at half speed")
	t.ok(CarSim.boost_at(CarSim.TOP, CarSim.TOP, 2.0) == CarSim.NITRO_PUSH, "all of it at full speed")


## Everybody has the good start, rivals and player, and keeps their place. Who crashes at once is last.
func test_everybody_boosts_at_the_start(t) -> void:
	for crash: bool in [false, true]:
		var sim := bot_race("wt_us_2", 16, 5, 3)
		var names := Bots.names(sim.brains[0].dice)
		for i in 15:
			sim.brains[i] = Bots.brain(Brain, names[14 - i], "hard", 14 - i, sim.cars[i], i, Bots.lane(i), 3)
		sim.brains[15] = null
		sim.humans[15] = true
		var gas := PackedInt32Array()
		gas.resize(16)
		gas.fill(Frame.pack(1.0, 0.0, 0.0, false, false))
		while sim.tick < sim.go_tick + CarSim.RATE / 2:
			if sim.tick == sim.go_tick:
				sim.cars[15].rev = CarSim.GOOD_FROM
			sim.step(gas)
		t.ok(sim.cars.all(func(st: CarState) -> bool: return st.nitro_left > 0.0 and st.launch_left > 0), "all boost")
		if crash:
			CarSim.crash(sim.cars[15], true, 1.0, sim.tick, [])
		while sim.tick < sim.go_tick + 8 * CarSim.RATE:
			var st: CarState = sim.cars[15]
			gas[15] = Frame.pack(1.0, 0.0, 0.0, false, st.v > 24.0 and st.nitro_left <= 0.0)
			sim.step(gas)
		var place := sim.rules.order().find(15) + 1
		t.ok(place == 16 if crash else place >= 13, "%d. after 8 s" % place)


## Who takes the wheel of a moving car is not at the start.
func test_a_driver_under_way_does_not_start(t) -> void:
	for v: float in [0.0, 60.0]:
		var st := CarState.new()
		st.v = v
		var brain: Brain = Brain.new()
		brain.setup(st)
		t.ok(brain._starting == (v == 0.0), "at %.0f m/s" % v)


## Somebody who joins late works out how far everybody has come.
func test_a_late_brain_knows_the_lap(t) -> void:
	var sim := bot_race("wt_us_2", 15, 3, 3)
	var none := PackedInt32Array()
	while sim.rules.entries[7].laps_done < 2:
		sim.step(none)
	for i in 15:
		var brain: Brain = Brain.new()
		brain.top = 0.92
		brain.setup(sim.cars[i])
		brain.under_way(sim.since_go(), sim.data.track)
		t.ok(absf(brain._gone - sim.rules.entries[i].dist) < 5.0, "%.0f m for %.0f" % [brain._gone, sim.rules.entries[i].dist])


## Drift held with the wheel straight skids a player's car and leaves a rival's alone.
func test_skid(t) -> void:
	var sim := bot_race("wt_br_1", 2, 1)
	sim.brains.fill(null)
	sim.rules = null
	var go := Frame.pack(1.0, 0.0, 0.0, false, false)
	var held := Frame.pack(1.0, 0.0, 0.0, true, false)
	for i in 400:
		sim.step(PackedInt32Array([go, go]))
	for i in 45:
		sim.step(PackedInt32Array([held, held]))
	t.ok(sim.cars[0].slip == 1.0 and sim.cars[0].slip_side == 0.0, "the player's car slides")
	t.ok(sim.cars[1].slip == 0.0 and sim.cars[1].v > sim.cars[0].v, "the other does not")


## A drift, turning or straight, never costs more than DRIFT_LOSS of the speed it started at, and
## the wheel does GRIP_STEER of its old work with grip.
func test_drift_and_steering(t) -> void:
	for turn in [0.0, 1.0]:
		var sim := bot_race("wt_br_1", 2, 1)
		sim.brains.fill(null)
		sim.rules = null
		var go := Frame.pack(1.0, 0.0, 0.0, false, false)
		var held := Frame.pack(1.0, 0.0, turn, true, false)
		for i in 400:
			sim.step(PackedInt32Array([go, go]))
		var from: float = sim.cars[0].v
		var low := from
		for i in 270:
			sim.cars[0].lat = 0.0
			sim.step(PackedInt32Array([held, go]))
			low = minf(low, sim.cars[0].v)
		t.ok(low >= from * (1.0 - CarSim.DRIFT_LOSS) - 0.01, "drift %s: %.1f from %.1f" % [turn, low, from])
		t.ok(low < from * 0.9, "the drift bleeds speed: %.1f from %.1f" % [low, from])
	t.ok(is_equal_approx(CarSim.side_speed(false, 0.0), CarSim.SIDE * 0.85), "grip steering 15% weaker")
	t.ok(is_equal_approx(CarSim.side_speed(true, CarSim.DRIFT_IN), CarSim.SIDE * CarSim.DRIFT_BITE), "drift steering unchanged once it is out")


## The tail takes about half a second to come all the way out, and the steering comes with it.
func test_a_drift_builds_up(t) -> void:
	var sim := bot_race("wt_br_1", 2, 1)
	sim.brains.fill(null)
	sim.rules = null
	var go := Frame.pack(1.0, 0.0, 0.0, false, false)
	var held := Frame.pack(1.0, 0.0, 1.0, true, false)
	for i in 400:
		sim.step(PackedInt32Array([go, go]))
	var yaws := PackedFloat32Array()
	for i in 90:
		sim.cars[0].lat = 0.0
		sim.step(PackedInt32Array([held, go]))
		yaws.append(rad_to_deg(absf(sim.cars[0].yaw)))
	t.ok(yaws[89] > 41.0 and yaws[89] <= rad_to_deg(CarSim.MAX_YAW) + 0.01, "all the way out at %.1f degrees" % yaws[89])
	t.ok(yaws[20] < yaws[89] * 0.75 and yaws[54] > yaws[89] * 0.93, "%.1f after 0.2 s, %.1f after 0.6" % [yaws[20], yaws[54]])
	t.ok(CarSim.drift_out(0.1) < 0.4 and CarSim.drift_out(CarSim.DRIFT_IN) == 1.0, "the steering builds up too")


## Rivals fire their boosts off the line into the first corner: they can still brake, so they get
## round it instead of leaving the road in a pack (both roads are two narrow lanes at the start, so a few
## of the sixteen do get squeezed onto the posts).
func test_boosted_rivals_get_round_the_first_corner(t) -> void:
	for id in ["wt_jp_1", "wt_is_2"]:
		var sim := bot_race(id, 16, 4)
		for brain: Brain in sim.brains:
			brain.skill = 0.95
		var none := PackedInt32Array()
		var crashed := {}
		for i in 90 * 30:
			sim.step(none)
			for e: Array in sim.events:
				if e[0] == "crash":
					crashed[e[1]] = true
		t.ok(crashed.size() <= 5, "%s: %d of 16 crashed" % [id, crashed.size()])


## Every rival has an Italian name of their own, the six regulars first; strong ones first, too.
func test_rivals(t) -> void:
	var lists: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Bots.NAMES_PATH))
	for k in 50:
		var dice := RandomNumberGenerator.new()
		dice.seed = k
		var names := Bots.names(dice)
		t.ok(names.size() == Bots.COUNT and names.slice(0, 6).all(func(n: String) -> bool: return n in Bots.STARS), "the regulars")
		t.ok(names.slice(6).all(func(n: String) -> bool:
			return names.count(n) == 1 and lists["surnames"].any(func(s: String) -> bool:
				return n.ends_with(" " + s) and n.trim_suffix(" " + s) in lists["male"] + lists["female"])), "nine from the list: %s" % [names])
	for level: String in Bots.DIFFICULTY:
		t.ok(range(1, Bots.COUNT).all(func(i: int) -> bool: return Bots.share(level, i) < Bots.share(level, i - 1)), level)


## Holds the throttle on the grid for `seconds` (and the third of one before GO), leaves the line and drives two seconds: metres covered.
func _start_from_revs(seconds: float) -> float:
	var sim := bot_race("wt_br_1", 1, 1)
	var st: CarState = sim.cars[0]
	sim.brains[0] = null
	var gas := PackedInt32Array([Frame.pack(1.0, 0.0, 0.0, false, false)])
	for i in int(seconds * CarSim.RATE):
		CarSim.rev(st, 1.0, 1.0 / CarSim.RATE)
	var from: float = st.s
	for i in 2 * CarSim.RATE:
		sim.step(gas)
	return sim.data.track.delta_s(from, st.s)


func test_start_revs(t) -> void:
	var st := CarState.new()
	for i in 3 * CarSim.RATE:
		CarSim.rev(st, 1.0, 1.0 / CarSim.RATE)
		t.ok(st.rev < CarSim.LIMITER_RPM, "limiter")
	t.ok(st.rev >= CarSim.LIMITER_CUT, "held on the limiter")
	var low := _start_from_revs(0.1)
	var good := _start_from_revs(0.7)
	var over := _start_from_revs(1.3)
	t.ok(good > low + 4.0, "the good start gains: %.1f m against %.1f" % [good, low])
	t.ok(over < low - 3.0, "spinning tyres lose: %.1f m against %.1f" % [over, low])
