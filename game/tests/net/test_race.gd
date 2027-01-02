extends RefCounted
## Race messages round-trip within their precision, junk is refused, and a whole race runs
## between the socketless server and two predicting clients over a perfect wire.

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Race := preload("res://server/race.gd")
const RaceWire := preload("res://scripts/net/race_wire.gd")
const RaceClient := preload("res://scripts/net/race_client.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")


func test_messages(t) -> void:
	var grid := {"t0": 100, "go": 460, "seed": 123456789, "laps": 2, "bots": 1,
			"rows": [{"id": 1, "car": 2, "colour": 3, "bot": 255, "name": "A B"}, {"id": 0, "car": 10, "colour": 15, "bot": 4, "name": "Nicolò Bardini"}]}
	var back := Codec.decode(Codec.encode(P.Msg.GRID, grid))
	t.ok(back.get("rows") == grid["rows"] and back.get("seed") == grid["seed"], "grid")
	var input := {"tick": 90000, "frames": PackedInt32Array([Frame.pack(1, 0, -1, true, true), Frame.pack(1, 0, -1, true, true), Frame.pack(0, 1, 1, false, false)])}
	back = Codec.decode(Codec.encode(P.Msg.INPUT, input))
	t.ok(back.get("tick") == 90000 and back.get("frames") == input["frames"], "input")
	var st := CarState.new()
	st.s = 3456.789
	st.lat = -7.123
	st.v = 61.987
	st.steer = -0.55
	st.yaw = -0.21
	st.shove = 8.5
	st.crash_t = 0.4
	st.rolling = true
	st.crash_side = -1.0
	st.nitro = 2
	st.nitro_left = 1.5
	st.safe_until = 5100
	st.launch_left = 800
	var rows := {"rows": [{"slot": 1, "time_ms": 123456, "best_ms": 60000, "laps": 2, "flags": 1}]}
	t.ok(Codec.decode(Codec.encode(P.Msg.RESULTS, rows)).get("rows") == rows["rows"], "results")
	var calm := CarState.new()
	calm.s = 99.5
	var cars: Array = []
	for i in 16:
		cars.append([RaceWire.pack_car(st, input["frames"][0], 5000), RaceWire.pack_car(calm, 0, 5000), null][i % 3])
	var snap := {"tick": 5000, "margin": -3, "cars": cars, "finished": 2, "bottles": [0.0, 540.0 / P.TICK_RATE], "down": [[3, 700]]}
	var data := Codec.encode(P.Msg.SNAPSHOT, snap)
	back = Codec.decode(data)
	t.ok(not back.is_empty() and data.size() < 300, "a snapshot of 11 is %d bytes" % data.size())
	t.ok(back["cars"][2] == null and absf(back["cars"][1].s - 99.5) < 0.01 and back["frames"][15] == input["frames"][0], "some cars, some not")
	var b: CarState = back["cars"][15]
	t.ok(absf(b.s - st.s) <= 0.01 and absf(b.lat - st.lat) <= 0.01 and absf(b.v - st.v) <= 0.01, "position")
	t.ok(absf(b.yaw - st.yaw) < 0.001 and absf(b.steer - st.steer) < 0.01 and absf(b.crash_t - st.crash_t) < 0.005, "pose")
	t.ok(b.rolling and b.crash_side == -1.0 and b.safe_until == 5100 and b.launch_left == 800 and b.nitro == 2, "flags")
	t.ok(back["down"] == snap["down"] and back["bottles"] == snap["bottles"] and back["finished"] == 2 and back["margin"] == -3, "rest")
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	var bad := 0
	for i in 20000:
		var junk := data.slice(0, rng.randi_range(1, data.size()))
		for k in rng.randi_range(1, 8):
			junk[rng.randi_range(0, junk.size() - 1)] = rng.randi_range(0, 255)
		junk[0] = [P.Msg.SNAPSHOT, P.Msg.INPUT, P.Msg.GRID, P.Msg.TRACK, P.Msg.RESULTS][i % 5]
		var out := Codec.decode(junk)
		if out.has("cars") and out["cars"].size() > 16:
			bad += 1
	t.ok(bad == 0, "junk accepted")


## Every car can be picked online, and one faster car among the drivers makes the server's rivals faster; the client guesses the same.
func test_rivals_know_the_faster_cars(t) -> void:
	t.ok(P.CARS == Specs.CARS.size(), "P.CARS is the number of cars")
	var data := TrackData.load_world("wt_it_1")
	var starts: Array = []
	for car: int in [0, Specs.V8_FROM, Specs.V12_FROM]:
		var humans := [{"id": 1, "name": "A", "car": 0, "colour": 0}, {"id": 2, "name": "B", "car": car, "colour": 0}]
		var race := Race.new()
		race.setup(data, humans, "normal", 2, 7, 0, 0)
		var mine := RaceClient.new()
		mine.begin(race.grid_message(), data, 1)
		for i in 16:
			if race.drivers[i].bot != Bots.NONE:
				t.ok(is_equal_approx(race.sim.cars[i].top_mult, mine.sim.cars[i].top_mult), "rival %d starts alike on both ends" % i)
		starts.append(race.sim.cars[0].top_mult)
		t.ok(race.drivers.slice(14).all(func(d: Race.Driver) -> bool: return d.bot == Bots.NONE), "the players start last")
		t.ok(range(1, 14).all(func(i: int) -> bool: return race.drivers[i].bot < race.drivers[i - 1].bot), "behind the bots, the slowest on pole")
	for i: int in [1, 2]:
		var car: int = [0, Specs.V8_FROM, Specs.V12_FROM][i]
		t.ok(is_equal_approx(starts[i] / starts[0], Specs.rival_pace([car]) / Specs.rival_pace([0])), "one %s raises the rivals" % Specs.CARS[car][0])
