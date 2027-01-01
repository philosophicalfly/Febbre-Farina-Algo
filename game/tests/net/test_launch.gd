extends RefCounted
## The faults listed in docs/online-launch/01-issues.md, one test each (the number is in the name).

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Config := preload("res://server/config.gd")
const Rig := preload("res://tests/net/test_rooms.gd").Rig
const CarState := preload("res://scripts/sim/car_state.gd")
const Frame := preload("res://scripts/sim/input_frame.gd")
const Race := preload("res://server/race.gd")
const RaceWire := preload("res://scripts/net/race_wire.gd")

const FULL := 0x00F000 ## full throttle


## Two drivers racing past GO; the server's tick is in `r.at`.
class Racing extends Rig:
	var code := ""
	var at := 0

	func _init(config: Config = null) -> void:
		super(config)
		code = start_two()
		run(1)
		say(1, P.Msg.BUILT)
		say(2, P.Msg.BUILT)

	func race() -> Race:
		return lobby.rooms[code].race

	## Runs on, with full throttle from the peers in `driving`.
	func run(ticks: int, driving: Array = [1, 2]) -> void:
		for k in ticks:
			at += 1
			lobby.race_tick(at)
			if at % 90 == 0:
				lobby.tick(lobby.now + 1.0)
			if race() == null or at % 2 != 0:
				continue
			for peer: int in driving:
				if lobby.peers.has(peer):
					lobby.received(peer, Codec.encode(P.Msg.INPUT, {"tick": race().sim.tick + 4, "frames": PackedInt32Array([FULL, FULL, FULL, FULL])}))
		pump()

	## So many seconds in which no car moves.
	func stand(seconds: int) -> void:
		for k in seconds:
			at += 90
			race().sim.tick = at
			for peer in [1, 2]:
				lobby.received(peer, Codec.encode(P.Msg.PING, {"client_ms": 1}))
			lobby.tick(lobby.now + 1.0)
		pump()

	func id(peer: int) -> int:
		return last(peer, P.Msg.WELCOME)["player_id"]


# ---------------------------------------------------------------- A

func test_a1_newcomer_never_holds_up_the_loading(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.say(1, P.Msg.START)
	r.join(3, code)
	t.ok(not r.last(3, P.Msg.TRACK).is_empty(), "a newcomer is sent the track")
	r.loaded(1)
	r.loaded(2)
	r.lobby.race_tick(5)
	r.pump()
	t.ok(not r.last(1, P.Msg.GRID).is_empty(), "the two others race without waiting")
	t.ok(not r.last(3, P.Msg.GRID).is_empty(), "the newcomer watches")


## The next track is fetched in the lobby: a start with everybody ready does not wait.
func test_track_is_named_in_the_lobby(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	t.ok(not r.last(1, P.Msg.TRACK).is_empty() and r.last(2, P.Msg.TRACK) == r.last(1, P.Msg.TRACK), "both know the track before the start")
	r.loaded(1)
	r.loaded(2)
	r.say(1, P.Msg.START)
	r.lobby.race_tick(1)
	r.pump()
	t.ok(not r.last(2, P.Msg.GRID).is_empty(), "the grid comes at once")


func test_a1_rejoin_while_loading(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	var token: int = r.room(2)["token"]
	r.say(1, P.Msg.START)
	r.loaded(1)
	r.drop(2)
	r.enter(3)
	r.say(3, P.Msg.REJOIN, {"code": code, "token": token})
	t.ok(not r.last(3, P.Msg.TRACK).is_empty(), "one who comes back is sent the track again")


func test_a2_token_takes_the_seat_back(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	var token: int = r.room(2)["token"]
	r.enter(3) # the server has not noticed that peer 2 is gone
	r.say(3, P.Msg.REJOIN, {"code": code, "token": token})
	t.ok(r.error(3) == 0 and r.room(3).get("members", []).size() == 2, "seat taken back at once")
	t.ok(r.lobby.drops.has(2), "the old link is closed")
	r.drop(2)
	t.ok(r.room(1)["members"][1]["bits"] & P.BIT_AWAY == 0, "the old link's end does not unseat them")


func test_a4_go_waits_until_all_have_built(t) -> void:
	var r := Rig.new()
	var code := r.start_two()
	r.lobby.race_tick(1)
	r.say(1, P.Msg.BUILT)
	for tick in range(2, 10 * 90):
		r.lobby.race_tick(tick)
	r.pump()
	t.ok(r.last(1, P.Msg.GO).is_empty() and r.lobby.rooms[code].race.sim.cars[0].held, "held while one still builds")
	r.say(2, P.Msg.BUILT)
	r.lobby.race_tick(10 * 90)
	r.pump()
	t.ok(r.last(1, P.Msg.GO).get("go", 0) == 10 * 90 + 360 and r.last(2, P.Msg.GO) == r.last(1, P.Msg.GO), "GO four seconds later, for all")
	var slow := Rig.new()
	code = slow.start_two()
	for tick in range(1, 21 * 90 + 400):
		slow.lobby.race_tick(tick)
	slow.pump()
	t.ok(not slow.lobby.rooms[code].race.sim.cars[0].held, "nobody waits longer than 20 s")


func test_a8_distances_behind_the_line_survive(t) -> void:
	var st := CarState.new()
	st.s = -72.5
	var back := Codec.decode(Codec.encode(P.Msg.SNAPSHOT, {"tick": 9, "margin": 0, "cars": [RaceWire.pack_car(st, 0, 9)],
			"finished": 0, "bottles": [0.0, 0.0], "down": []}))
	t.ok(absf(back["cars"][0].s + 72.5) < 0.01, "s is %.2f" % back["cars"][0].s)


func test_a9_race_waits_for_dropped_drivers(t) -> void:
	var r := Racing.new()
	r.run(600)
	var tokens := [r.room(1)["token"], r.room(2)["token"]]
	r.drop(1)
	r.drop(2)
	r.run(10 * 90, [])
	t.ok(r.lobby.rooms[r.code].phase == P.Phase.RACING, "still racing 10 s after all dropped")
	r.enter(5)
	r.say(5, P.Msg.REJOIN, {"code": r.code, "token": tokens[0]})
	t.ok(not r.last(5, P.Msg.GRID).is_empty(), "and one can come back into it")
	r.drop(5)
	r.run(32 * 90, [])
	t.ok(r.lobby.rooms.get(r.code) == null or r.lobby.rooms[r.code].phase != P.Phase.RACING, "it ends once the seats have run out")


## Nobody's race is cut short: it ends when the last player is home, or when the host, home already, says so.
func test_everybody_is_waited_for(t) -> void:
	for ended in [false, true]:
		var r := Racing.new()
		r.run(600)
		var race := r.race()
		var first: RefCounted = race.sim.rules.entries[race.slot_of(r.id(1))]
		r.say(1, P.Msg.END)
		t.ok(not race.over, "the host cannot end it from the road")
		first.finished = true
		first.finish_time = 500
		r.stand(100)
		t.ok(r.lobby.rooms[r.code].phase == P.Phase.RACING, "a minute and a half later it still waits")
		t.ok(r.room(1)["members"][1]["bits"] & P.BIT_IDLE != 0 and r.room(1)["members"][0]["bits"] & P.BIT_IDLE == 0, "who stands still is named")
		r.say(2, P.Msg.END)
		t.ok(r.error(2) == P.Err.NOT_HOST and not race.over, "a guest cannot end it")
		if ended:
			r.say(1, P.Msg.END)
		else:
			race.sim.rules.entries[race.slot_of(r.id(2))].finished = true
			race.sim.rules.entries[race.slot_of(r.id(2))].finish_time = 9000
		r.run(3, [])
		t.ok(r.lobby.rooms[r.code].phase == P.Phase.RESULTS, "over: %s" % ("the host's word" if ended else "the last one is home"))
		var rows: Array = r.last(1, P.Msg.RESULTS)["rows"]
		t.ok(rows[0]["slot"] == race.slot_of(r.id(1)) and (rows[1]["flags"] & P.RESULT_HOME != 0) != ended, "and its order")


## A host who has gone to sleep on the road does not hold the others: somebody who is home takes over.
func test_a_sleeping_host_makes_way(t) -> void:
	var r := Racing.new()
	r.run(600)
	var race := r.race()
	race.sim.rules.entries[race.slot_of(r.id(2))].finished = true
	r.stand(12)
	t.ok(r.room(2)["host_id"] == r.id(2), "the one at home is host")
	r.say(2, P.Msg.END)
	r.run(3, [])
	t.ok(r.lobby.rooms[r.code].phase == P.Phase.RESULTS, "and ends it")


func test_a10_silent_driver_is_driven(t) -> void:
	var r := Racing.new()
	r.run(600)
	var slot := r.race().slot_of(r.id(2))
	r.run(90, [1])
	t.ok(r.race().sim.brains[slot] == null, "one second of silence changes nothing")
	r.run(120, [1])
	t.ok(r.race().sim.brains[slot] != null, "after two the AI drives")
	r.run(8)
	t.ok(r.race().sim.brains[slot] == null, "handed back at the first input")


func test_a11_joining_during_the_results(t) -> void:
	var r := Racing.new()
	r.run(600)
	r.race().over = true
	r.race().results = [{"slot": 0, "time_ms": 1, "best_ms": 1, "laps": 1, "flags": 1}]
	r.run(2)
	t.ok(r.lobby.rooms[r.code].phase == P.Phase.RESULTS, "results")
	r.join(3, r.code)
	t.ok(r.last(3, P.Msg.TRACK).is_empty() and r.last(3, P.Msg.GRID).is_empty(), "a newcomer is not sent a finished race")
	var token: int = r.room(2)["token"]
	r.drop(2)
	r.enter(4)
	r.say(4, P.Msg.REJOIN, {"code": r.code, "token": token})
	t.ok(r.last(4, P.Msg.RESULTS).get("rows", []).size() == 1, "one who comes back gets the results")


# ---------------------------------------------------------------- C

func test_c1_idle_connections_are_closed(t) -> void:
	var r := Rig.new()
	r.lobby.connected(1, "a")
	r.enter(2)
	r.host(3)
	r.wait(6.0)
	t.ok(r.lobby.drops.has(1) and not r.lobby.drops.has(2), "no HELLO within 5 s")
	r.wait(60.0)
	t.ok(r.lobby.drops.has(2) and not r.lobby.drops.has(3), "no room within 60 s")


func test_c2_floods(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.inbox.clear()
	for i in 300:
		r.lobby.received(1, Codec.encode(P.Msg.SET, {"car": i % 5, "colour": 0, "bots": 0, "state": 1, "loaded": 0}))
	r.pump()
	t.ok(r.inbox.get(2, []).size() <= 2, "300 changes reach the others as %d messages" % r.inbox.get(2, []).size())
	for i in 3000:
		r.lobby.received(1, Codec.encode(P.Msg.SET, {"car": 1, "colour": 0, "bots": 0, "state": 1, "loaded": 0}))
	t.ok(r.lobby.drops.has(1), "a flood of good messages disconnects")


func test_c3_races_per_address(t) -> void:
	var config := Config.new()
	config.max_racing = 10
	var r := Rig.new(config)
	var going := 0
	for k in 4:
		r.enter(10 + k, "same")
		r.say(10 + k, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
		r.enter(20 + k, "same")
		r.say(20 + k, P.Msg.JOIN, {"code": r.room(10 + k)["code"], "car": 0, "colour": 0, "gems": 0})
		r.say(10 + k, P.Msg.START)
		going += 1 if r.lobby.rooms[r.room(10 + k)["code"]].phase == P.Phase.LOADING else 0
	t.ok(going == 2, "%d races from one address" % going)
	for k in 4:
		r.drop(10 + k)
		r.drop(20 + k)
	r.enter(30, "same")
	r.say(30, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
	r.enter(31, "same")
	r.say(31, P.Msg.JOIN, {"code": r.room(30)["code"], "car": 0, "colour": 0, "gems": 0})
	r.say(30, P.Msg.START)
	t.ok(r.error(30) == P.Err.BUSY, "races they left still count")


func test_an_answer_about_another_track_does_not_count(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.say(1, P.Msg.TRACK_READY, {"id": "algo_1", "ok": 1})
	t.ok(r.lobby.rooms[code].ready.is_empty(), "a late answer for the track before")
	r.loaded(1)
	t.ok(r.lobby.rooms[code].ready.size() == 1, "the right one")


## Without a pool the World Tour tracks are all raced, not only the one that was read first.
func test_tracks_change_without_a_pool(t) -> void:
	var r := Rig.new()
	var seen := {}
	var raced: Array[String] = []
	for k in 3:
		raced.append(r.lobby.tracks.pick(raced)["id"])
		seen[raced[-1]] = true
	t.ok(seen.size() == 3, "%d different tracks in 3 races" % seen.size())


func test_c4_refused_peers_are_ignored(t) -> void:
	var r := Rig.new()
	r.lobby.connected(1, "a")
	r.say(1, P.Msg.HELLO, {"protocol": 1, "version": 1, "rules": 0, "name": "x"})
	r.say(1, P.Msg.HELLO, {"protocol": P.VERSION, "version": P.release(), "rules": 0, "name": "x"})
	t.ok(r.last(1, P.Msg.WELCOME).is_empty(), "no second chance after a refusal")


func test_c5_a_full_server_says_so(t) -> void:
	var config := Config.new()
	config.max_peers = 2
	var r := Rig.new(config)
	r.enter(1)
	r.enter(2)
	r.lobby.connected(3, "c")
	r.pump()
	t.ok(r.error(3) == P.Err.SERVER_FULL and r.lobby.drops.has(3), "told, then closed")


func test_c6_ipv6_counts_by_network(t) -> void:
	var r := Rig.new()
	for i in 25:
		r.lobby.connected(i + 1, "2001:db8:1:2:%x::1" % i)
	r.lobby.connected(90, "2001:db8:1:3::1")
	t.ok(r.lobby.drops.size() == 5 and not r.lobby.drops.has(90), "%d of 25 refused" % r.lobby.drops.size())


func test_c7_late_packets_do_not_count(t) -> void:
	var r := Racing.new()
	r.run(600)
	var race := r.race()
	var d: Race.Driver = race.drivers[race.slot_of(r.id(1))]
	race.input(d.id, {"tick": race.sim.tick + 5, "frames": PackedInt32Array([FULL])})
	race.input(d.id, {"tick": race.sim.tick - 3, "frames": PackedInt32Array([FULL])})
	t.ok(d.early == 5, "%d early after a late packet" % d.early)


# ---------------------------------------------------------------- D, F

func test_d1_nothing_grows_for_ever(t) -> void:
	var r := Rig.new()
	for i in 500:
		r.enter(1, "10.1.%d.%d" % [i / 250, i % 250])
		r.say(1, P.Msg.JOIN, {"code": "099999", "car": 0, "colour": 0, "gems": 0})
		r.drop(1)
	r.wait(61.0)
	r.wait(61.0)
	t.ok(r.lobby._recent.size() == 0, "%d records left of 500 addresses" % r.lobby._recent.size())


func test_f1_pings_reach_the_lobby(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.lobby.rooms[code].by_peer(2).ping = 77
	r.wait(2.5)
	t.ok(r.room(1)["members"][1]["ping"] == 77, "ping refreshed")


func test_f3_a_second_start_is_harmless(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.say(1, P.Msg.START)
	r.say(1, P.Msg.START)
	r.say(1, P.Msg.SET, {"car": 3, "colour": 0, "bots": 0, "state": 1, "loaded": 0})
	t.ok(r.error(1) == 0 and r.lobby.rejected == 0, "no error, no strike")


class Wire:
	var clock := preload("res://scripts/net/clock_sync.gd").new()

	func send(_type: int, _msg: Dictionary = {}, _reliable := true) -> void:
		pass


## A client's race on a real track, its own car in slot 0 at full throttle.
func _client() -> RefCounted:
	var c: RefCounted = preload("res://scripts/net/race_client.gd").new()
	c.client = Wire.new()
	c.begin({"t0": 0, "go": 0, "seed": 1, "laps": 1, "bots": 0, "rows": [{"id": 7, "car": 0, "colour": 0, "bot": 255, "name": "A"},
			{"id": 8, "car": 0, "colour": 0, "bot": 255, "name": "B"}]}, preload("res://scripts/sim/track_data.gd").load_world("wt_br_1"), 7)
	return c


func test_a7_a_finished_car_follows_the_server(t) -> void:
	var c := _client()
	c._remote = PackedInt32Array([0x000F00, FULL])
	c.input_source = func(_sim: RefCounted, _slot: int) -> int: return FULL
	c._forward()
	t.ok(c.controls_of(0) == FULL, "ours until the finish")
	c.finished = 1
	c._forward()
	t.ok(c.controls_of(0) == 0x000F00, "then the server's")


func test_f7_resets_are_predicted_as_the_server_grants_them(t) -> void:
	var c := _client()
	c.input_source = func(_sim: RefCounted, _slot: int) -> int: return Frame.RESET << 16
	var granted := 0
	for i in 600:
		c._forward()
		granted += 1 if Frame.reset(c._history[c.sim.tick][0][0]) else 0
	t.ok(granted == 2, "%d resets in 6.7 s" % granted)
