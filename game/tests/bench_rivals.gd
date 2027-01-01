extends SceneTree
## Can the game be won? Races against the fifteen rivals of a difficulty, the slowest on pole and the
## player last, in the best car of the older rows (or the one named with --car), driven by a stand-in: "gas" leaves the line on the limiter and never boosts, "good" leaves it on
## the right revs and boosts, "pro" also drives the cleaner line and gets the bottle every lap. A player
## tries again, so "good" and "pro" race each PLAN of spending their boosts and the best one counts.
##   godot --headless --path game -s res://tests/bench_rivals.gd -- [--shard K/N] [--car ID] [track ids ...]
## One line a track, level and player: place, sectors held (the best of the race) of the track's.
const TestSim := preload("res://tests/sim/test_sim.gd")
const Brain := preload("res://scripts/ai/rival_brain.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const Bots := preload("res://scripts/sim/bots.gd")
var car: Array ## the player's entry of Specs.CARS

## [skill, revs at GO, bottles a lap]
const PLAYERS := {"gas": [0.7, 9000.0, 0], "good": [0.85, 6500.0, 0], "pro": [0.92, 6500.0, 1]}
const RUNS := {"normal": ["gas", "good"], "hard": ["good", "pro"]}
## [s between boosts, laps driven before the first, one a sector]
const PLANS := [[0.2, 0, false], [2.0, 0, false], [6.0, 0, false], [0.2, 1, false], [2.0, 1, false], [0.2, 0, true], [0.2, 1, true]]
## ... and then places picked at random: what a player finds who keeps trying on one track.
const TRIES := 30


func _initialize() -> void:
	var args := Array(OS.get_cmdline_user_args())
	var shard := [0, 1]
	if args.has("--shard"):
		var at := args.find("--shard")
		shard = Array(str(args[at + 1]).split("/")).map(func(t: String) -> int: return int(t))
		args = args.slice(0, at) + args.slice(at + 2)
	car = _best_car()
	if args.has("--car"):
		var at := args.find("--car")
		car = Specs.CARS.filter(func(c: Array) -> bool: return c[0] == args[at + 1])[0]
		args = args.slice(0, at) + args.slice(at + 2)
	if args.is_empty():
		for file in DirAccess.get_files_at("res://assets/world/tracks"):
			if file.begins_with("wt_") and file.ends_with(".json") and not file.ends_with("_route.json"):
				args.append(file.get_basename())
		args.sort()
	for i in range(shard[0], args.size(), shard[1]):
		for level: String in RUNS:
			for player: String in RUNS[level]:
				var best := [99, -1, 0] # place, sectors held, of (the first race beats it)
				var tries: Array = [PLANS[0]] if player == "gas" else PLANS + range(TRIES)
				for plan: Variant in tries:
					var got := _race(str(args[i]), level, player, plan)
					# winning comes first, then the sectors
					if int(got[0] == 1) * 10 + got[1] > int(best[0] == 1) * 10 + best[1]:
						best = got
					if best[0] == 1 and best[1] == best[2]:
						break
				print("R %s %s %s place %d sectors %d/%d" % [args[i], level, player, best[0], best[1], best[2]])
	quit()


func _best_car() -> Array:
	var best: Array = Specs.CARS[0]
	for c: Array in Specs.CARS.slice(0, Specs.V8_FROM):
		if float(c[1]) * float(c[2]) > float(best[1]) * float(best[2]):
			best = c
	return best


## No hard corner for the length of a boost.
func _open_road(t: RefCounted, s: float) -> bool:
	for k in 12:
		var at := s + k * 24.0
		if absf(t.forward_at_abs(at).signed_angle_to(t.forward_at_abs(at + 24.0), Vector3.UP)) / 24.0 > 1.0 / CarSim.HARD_FROM:
			return false
	return true


## `plan`: one of PLANS, or a number that draws the places of a random one.
func _race(id: String, level: String, player: String, plan: Variant) -> Array:
	var card: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/tracks/%s.json" % id))["card"]
	# (another try is another race: the rivals roll new dice)
	var sim: RefCounted = TestSim.bot_race(id, 16, hash(id) + (plan if plan is int else 0), int(card.get("laps", 2)))
	var span: Array = Bots.DIFFICULTY[level]
	var how: Array = PLAYERS[player]
	var pace := Specs.rival_pace([Specs.CARS.find(car)])
	for i in 16:
		var brain: Brain = sim.brains[i]
		sim.cars[i].can_skid = false
		sim.humans[i] = false # the bottle is counted below
		if i == 15:
			brain.top = car[1]
			brain.pull = car[2]
			brain.skill = how[0]
			brain.burst = 0
			brain.start_top = 0.0
			brain.lane = 0.0
		else:
			var rank := 14 - i # the strongest rival is the last of them
			var cap := lerpf(span[0], span[1], rank / 14.0)
			brain.top = cap * pace
			brain.start_top = span[0] * pace
			brain.skill = Brain.skill_for(cap)
			brain.burst = 2 if rank < Bots.FIGHTERS else 1
			brain.lane = (rank % 3 - 1) * 4.5
			brain.pull = Brain.PULL
		brain.laps = sim.rules.laps
		brain.setup(sim.cars[i])
	var me: Brain = sim.brains[15]
	var st: RefCounted = sim.cars[15]
	me._wait = 0.0 if player != "gas" else 0.3
	# (none of a rival's own habits)
	me._saver = false
	st.nitro = 0 if player == "gas" else 3
	st.rev = how[1]
	var none := PackedInt32Array()
	var lap := 0
	var boosted := {} # sectors a boost has been spent in
	var was := 0.0
	var mine: RefCounted = sim.rules.entries[15]
	var spots: Array = [] # metres into the race at which a random plan boosts
	if plan is int:
		var dice := RandomNumberGenerator.new()
		dice.seed = plan
		for i in 3 + how[2] * sim.rules.laps:
			spots.append(dice.randf() * sim.rules.laps * sim.rules.length)
		spots.sort()
	for tick in 90 * 600:
		# a player does not throw a boost away into a hairpin
		if plan is int:
			var due: bool = not spots.is_empty() and mine.dist >= spots[0] and st.nitro_left <= 0.0
			me._cool = 0.0 if due else 1.0
		else:
			var now: bool = _open_road(sim.data.track, st.s) and mine.laps_done >= mini(plan[1], sim.rules.laps - 1) \
					and not (plan[2] and boosted.has(mine.next_cp))
			me._cool = minf(me._cool, plan[0]) if now else maxf(me._cool, 0.2)
		sim.step(none)
		if st.nitro_left > was:
			boosted[mine.next_cp] = true
			spots.pop_front()
		was = st.nitro_left
		if mine.laps_done > lap:
			lap = mine.laps_done
			st.nitro += how[2]
		if mine.finished:
			break
	var held := 0
	for k in sim.rules.checkpoints.size():
		var took: int = mine.best_sectors.get(k, 1 << 30)
		held += int(sim.rules.entries.all(func(e: RefCounted) -> bool: return e.best_sectors.get(k, took) >= took))
	return [sim.rules.order().find(15) + 1, held, sim.rules.checkpoints.size()]
