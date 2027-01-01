extends RefCounted
const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Lobby := preload("res://server/lobby_server.gd")
const Config := preload("res://server/config.gd")
const Codes := preload("res://server/room_codes.gd")
const Race := preload("res://server/race.gd")
const Specs := preload("res://scripts/sim/car_specs.gd")


## A lobby and what each peer has been sent.
class Rig:
	var lobby: Lobby
	var inbox := {}

	func _init(config: Config = null) -> void:
		lobby = Lobby.new(config if config != null else Config.new())

	func pump() -> void:
		lobby.tell_changes(true)
		for o: Array in lobby.outbox:
			if not inbox.has(o[0]):
				inbox[o[0]] = []
			inbox[o[0]].append(Codec.decode(o[1]))
		lobby.outbox.clear()

	func say(peer: int, type: int, msg: Dictionary = {}) -> void:
		lobby.received(peer, Codec.encode(type, msg))
		pump()

	func enter(peer: int, address := "") -> void:
		lobby.connected(peer, address if address != "" else "10.0.0.%d" % peer)
		say(peer, P.Msg.HELLO, {"protocol": P.VERSION, "version": P.release(), "rules": 0, "name": "p%d" % peer})

	## The peer has the track it was last named.
	func loaded(peer: int) -> void:
		say(peer, P.Msg.TRACK_READY, {"id": last(peer, P.Msg.TRACK).get("id", ""), "ok": 1})

	## A host, a guest, and both ready to race: the room's code.
	func start_two() -> String:
		var code := host(1)
		join(2, code)
		say(1, P.Msg.START)
		loaded(1)
		loaded(2)
		return code

	func drop(peer: int) -> void:
		lobby.disconnected(peer)
		pump()

	func wait(seconds: float) -> void:
		lobby.tick(lobby.now + seconds)
		pump()

	func last(peer: int, type: int) -> Dictionary:
		var list: Array = inbox.get(peer, [])
		for i in range(list.size() - 1, -1, -1):
			if list[i].get("type") == type:
				return list[i]
		return {}

	func error(peer: int) -> int:
		return last(peer, P.Msg.ERROR).get("code", 0)

	func room(peer: int) -> Dictionary:
		return last(peer, P.Msg.ROOM)

	func host(peer: int) -> String:
		enter(peer)
		say(peer, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
		return room(peer).get("code", "")

	func join(peer: int, code: String) -> void:
		enter(peer)
		say(peer, P.Msg.JOIN, {"code": code, "car": 1, "colour": 1, "gems": 0})


func test_create_and_join(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	t.ok(code.length() == 6 and code.is_valid_int() and code[0] == "0", "six digits, the shard first: %s" % code)
	r.join(2, " %s-%s " % [code.left(3), code.right(3)])
	t.ok(r.room(1)["members"].size() == 2 and r.room(2)["members"].size() == 2, "both see two members")
	t.ok(r.room(2)["host_id"] == r.room(1)["host_id"], "one host")
	t.ok(r.room(1)["token"] != r.room(2)["token"], "tokens are private")
	t.ok(r.room(1)["members"][1]["name"] == "P2", "name cleaned")


func test_full_and_bad_code(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	for peer in range(2, 18):
		r.join(peer, code)
	t.ok(r.room(16)["members"].size() == 16 and r.error(16) == 0, "sixteen fit without being asked for")
	t.ok(r.error(17) == P.Err.ROOM_FULL, "a seventeenth does not")
	r.join(18, "099999")
	t.ok(r.error(18) == P.Err.BAD_CODE, "unknown code")


func test_start_rules(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.say(1, P.Msg.START)
	t.ok(r.error(1) == P.Err.NOT_ENOUGH, "one player cannot start")
	r.join(2, code)
	r.say(2, P.Msg.START)
	t.ok(r.error(2) == P.Err.NOT_HOST, "only the host starts")
	r.say(1, P.Msg.START)
	t.ok(r.last(1, P.Msg.TRACK).get("id", "") != "" and r.lobby.rooms[code].phase == P.Phase.LOADING, "start names a track")


## Everyone ready: the grid goes out and the race runs; a driver who drops is taken over.
func test_race_starts(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.say(1, P.Msg.START)
	r.loaded(1)
	r.lobby.race_tick(10)
	r.pump()
	t.ok(r.last(1, P.Msg.GRID).is_empty(), "waits for the second")
	r.loaded(2)
	r.lobby.race_tick(20)
	r.pump()
	var grid: Dictionary = r.last(2, P.Msg.GRID)
	t.ok(grid.get("rows", []).size() == 2 and grid["go"] == grid["t0"] + 24 * 90, "grid")
	r.say(1, P.Msg.BUILT)
	r.say(2, P.Msg.BUILT)
	for tick in range(21, 600, 3):
		r.lobby.race_tick(tick)
	r.pump()
	t.ok(r.last(2, P.Msg.SNAPSHOT).get("cars", []).size() == 2, "snapshots")
	r.drop(2)
	var race: RefCounted = r.lobby.rooms[code].race
	t.ok(race.sim.brains[race.slot_of(r.last(2, P.Msg.WELCOME)["player_id"])] != null, "taken over")
	r.drop(1)
	r.wait(31.0) # both seats run out
	for tick in range(600, 90 * 1000, 30):
		r.lobby.race_tick(tick)
		if r.lobby.rooms[code].phase != P.Phase.RACING:
			break
	t.ok(r.lobby.rooms[code].phase == P.Phase.RESULTS, "an abandoned race ends")


func test_version(t) -> void:
	var r := Rig.new()
	r.lobby.connected(1, "a")
	r.say(1, P.Msg.HELLO, {"protocol": P.VERSION + 1, "version": P.release(), "rules": 0, "name": "x"})
	t.ok(r.error(1) == P.Err.VERSION and r.lobby.drops.has(1), "wrong version refused")
	r.lobby.connected(2, "b")
	r.say(2, P.Msg.HELLO, {"protocol": P.VERSION, "version": P.release(), "rules": 5, "name": "x"})
	t.ok(r.error(2) == P.Err.VERSION, "different rules refused")
	r.lobby.connected(3, "c")
	r.say(3, P.Msg.HELLO, {"protocol": P.VERSION, "version": P.release() + 1, "rules": 0, "name": "x"})
	t.ok(r.error(3) == P.Err.VERSION, "another version of the game refused")
	r.lobby.connected(4, "d")
	r.lobby.received(4, PackedByteArray([P.Msg.HELLO, 6, 0, 1, 2, 3, 4, 1, 65]))
	r.pump()
	t.ok(r.error(4) == P.Err.VERSION, "and one from before versions were told")


func test_host_leaves_and_bots(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.join(3, code)
	r.say(2, P.Msg.SET, {"car": 2, "colour": 2, "bots": 1, "state": 1, "loaded": 0})
	t.ok(r.room(2)["bots"] == 0, "a guest cannot bring bots")
	r.say(1, P.Msg.SET, {"car": 2, "colour": 2, "bots": 3, "state": 1, "loaded": 0})
	t.ok(r.room(2)["bots"] == 3, "the host can")
	r.say(1, P.Msg.SET, {"car": 2, "colour": 2, "bots": 4, "state": 1, "loaded": 0})
	t.ok(r.error(1) == P.Err.BAD_MESSAGE and r.room(2)["bots"] == 3, "there is no such difficulty")
	r.say(1, P.Msg.LEAVE)
	t.ok(r.room(2)["members"].size() == 2 and r.room(2)["host_id"] == r.room(2)["members"][0]["id"], "next one is host")


func test_drop_rejoin_expire(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	var token: int = r.room(2)["token"]
	var id: int = r.room(2)["members"][1]["id"]
	r.drop(2)
	t.ok(r.room(1)["members"][1]["bits"] & P.BIT_AWAY != 0, "shown as away")
	r.wait(10.0)
	r.enter(3)
	r.say(3, P.Msg.REJOIN, {"code": code, "token": token + 1})
	t.ok(r.error(3) == P.Err.BAD_CODE, "wrong token")
	r.say(3, P.Msg.REJOIN, {"code": code, "token": token})
	t.ok(r.room(3)["members"].size() == 2 and r.room(3)["members"][1]["id"] == id, "same seat back")
	r.drop(3)
	r.wait(31.0)
	t.ok(r.room(1)["members"].size() == 1, "seat freed after 30 s")
	r.drop(1)
	r.wait(31.0)
	r.wait(61.0)
	t.ok(r.lobby.rooms.is_empty(), "empty room closed")


func test_limits(t) -> void:
	var r := Rig.new()
	r.host(1)
	r.enter(2)
	for i in 12:
		r.say(2, P.Msg.JOIN, {"code": "099999", "car": 0, "colour": 0, "gems": 0})
	t.ok(r.error(2) == P.Err.RATE_LIMITED, "guessing codes is stopped")
	for i in 30:
		r.lobby.received(2, PackedByteArray([99, 1, 2]))
	r.pump()
	t.ok(r.lobby.drops.count(2) == 1, "junk disconnects, once")
	var many := Rig.new()
	for i in 7:
		many.enter(10 + i, "same")
		many.say(10 + i, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
	t.ok(many.lobby.rooms.size() == 5 and many.error(16) == P.Err.RATE_LIMITED, "rooms per minute")
	r.lobby.connected(50, "c")
	r.say(50, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
	t.ok(r.error(50) == P.Err.BAD_MESSAGE, "nothing before HELLO")


## A full server says so: no more races than one core carries, no rooms without end.
func test_server_full(t) -> void:
	var config := Config.new()
	config.max_racing = 1
	config.max_rooms = 2
	var r := Rig.new(config)
	var first := r.host(1)
	r.join(2, first)
	var second := r.host(3)
	r.join(4, second)
	r.say(1, P.Msg.START)
	r.say(3, P.Msg.START)
	t.ok(r.error(3) == P.Err.BUSY, "one race at a time")
	r.enter(5)
	r.say(5, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0})
	t.ok(r.error(5) == P.Err.SERVER_FULL, "no third room")


func test_codes(t) -> void:
	var crypto := Crypto.new()
	var taken := {}
	for i in 500:
		taken[Codes.make(7, taken, crypto)] = true
	t.ok(taken.size() == 500 and taken.keys().all(func(c: String) -> bool: return Codes.clean(c) == c and c[0] == "7"), "500 codes of shard 7")
	for junk: String in ["", "12345", "1234567", "12A456", "+12345", "１２３４５６"]:
		t.ok(Codes.clean(junk) == "", "'%s' is no code" % junk)


# ---------------------------------------------------------------- the choice of the race

func test_tracks_are_listed(t) -> void:
	var r := Rig.new()
	r.host(1)
	var rows: Array = r.last(1, P.Msg.TRACKS)["rows"]
	t.ok(rows.size() == 5 and rows.all(func(row: Dictionary) -> bool: return row["offered"] == 1 and row["name"] != "" and row["metres"] > 500), "five tracks with name and length")


func test_host_picks_the_track(t) -> void:
	var r := Rig.new()
	r.enter(1)
	r.say(1, P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": P.FLAG_PICKING, "gems": 0})
	t.ok(r.last(1, P.Msg.TRACK).is_empty() and r.room(1)["track"] == "", "no track while the host is choosing")
	r.join(2, r.room(1)["code"])
	r.say(2, P.Msg.SET, {"car": 1, "colour": 1, "bots": 0, "state": P.Seat.READY, "loaded": 40})
	t.ok(r.room(1)["members"][1]["state"] == P.Seat.READY and r.room(1)["members"][1]["loaded"] == 40, "a guest is ready")
	r.say(2, P.Msg.PICK, {"cup": 0, "track": "wt_it_1"})
	t.ok(r.error(2) == P.Err.NOT_HOST and r.room(2)["track"] == "", "a guest picks nothing")
	r.say(1, P.Msg.PICK, {"cup": 0, "track": "wt_it_1"})
	t.ok(r.last(2, P.Msg.TRACK)["id"] == "wt_it_1" and r.room(2)["track"] == "wt_it_1", "all are told the track")
	t.ok(r.room(1)["members"][1]["state"] == P.Seat.WAITING and r.room(1)["members"][1]["loaded"] == 0, "and are asked again whether they are ready")
	r.say(1, P.Msg.PICK, {"cup": 0, "track": "wt_xx_9"})
	t.ok(r.error(1) == P.Err.TRACK_GONE and r.room(1)["track"] == "wt_it_1", "a track that is gone changes nothing")
	r.say(1, P.Msg.PICK, {"cup": 0, "track": ""})
	t.ok(r.room(1)["track"] != "", "a surprise")
	r.say(1, P.Msg.START)
	var was: String = r.room(1)["track"]
	r.say(1, P.Msg.PICK, {"cup": 0, "track": "wt_br_1" if was != "wt_br_1" else "wt_it_1"})
	t.ok(r.room(1)["track"] == was and r.lobby.rejected == 0, "too late once it has started")


## The race of the room ends now, in the order of the grid.
func _end_race(r: Rig, code: String, tick: int) -> void:
	r.lobby.now += 60.0
	r.loaded(1)
	r.loaded(2)
	r.lobby.race_tick(tick)
	var race: RefCounted = r.lobby.rooms[code].race
	race.results = range(race.drivers.size()).map(func(i: int) -> Dictionary: return {"slot": i, "time_ms": i, "best_ms": 1, "laps": 1, "flags": 1})
	race.over = true
	r.lobby.race_tick(tick + 1)
	r.pump()


func test_championship(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.say(1, P.Msg.SET, {"car": 0, "colour": 0, "bots": 2, "state": 1, "loaded": 0})
	r.say(1, P.Msg.PICK, {"cup": 1, "track": ""})
	var five: Array = r.room(2)["cup"].map(func(c: Dictionary) -> String: return c["id"])
	t.ok(five.size() == 5 and five.all(func(id: String) -> bool: return five.count(id) == 1), "five different tracks")
	t.ok(r.room(2)["table"].size() == 16 and r.room(2)["table"].all(func(row: Dictionary) -> bool: return row["points"] == 0), "sixteen in the table")
	var names := {}
	var sum := {}
	for k in 5:
		t.ok(r.room(1)["track"] == five[k] and r.room(1)["round"] == k, "race %d is on its track" % (k + 1))
		r.say(1, P.Msg.START)
		_end_race(r, code, 10 + k * 100000)
		var rows: Array = r.last(1, P.Msg.GRID)["rows"]
		for i in rows.size():
			names[rows[i]["name"]] = true
			sum[rows[i]["name"]] = sum.get(rows[i]["name"], 0) + ([25, 18, 15, 12, 9, 7, 5, 2][i] if i < 8 else 0)
		t.ok(r.room(2)["table"].all(func(row: Dictionary) -> bool: return row["points"] == sum[row["name"]]), "points after race %d" % (k + 1))
		if k == 4:
			t.ok(r.room(2)["round"] == 5 and r.room(2)["cup"].size() == 5, "the last table is still told")
		r.lobby.race_tick(10 + k * 100000 + 121 * 90)
		r.pump()
	t.ok(names.size() == 16, "the same sixteen in every race")
	t.ok(r.room(1)["phase"] == P.Phase.LOBBY and r.room(1)["cup"].is_empty() and r.room(1)["track"] != "", "after it, a single race again")


func test_championship_comings_and_goings(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	r.say(1, P.Msg.PICK, {"cup": 1, "track": ""})
	r.say(1, P.Msg.START)
	_end_race(r, code, 10)
	r.lobby.race_tick(121 * 90)
	r.join(3, code)
	var points := func(name: String) -> int:
		for row: Dictionary in r.room(3)["table"]:
			if row["name"] == name:
				return row["points"]
		return -1
	t.ok(points.call("P3") == 0 and points.call("P1") + points.call("P2") == 43, "a late one starts from 0")
	var had: int = points.call("P2")
	var token: int = r.room(2)["token"]
	r.drop(2)
	r.enter(4)
	r.say(4, P.Msg.REJOIN, {"code": code, "token": token})
	t.ok(points.call("P2") == had, "one who comes back keeps the points")
	r.say(1, P.Msg.LEAVE)
	t.ok(points.call("P1") == -1 and r.room(3)["cup"].size() == 5 and r.room(3)["round"] == 1, "it goes on without its host")
	r.say(4, P.Msg.START)
	t.ok(r.room(3)["phase"] == P.Phase.LOADING and r.last(3, P.Msg.TRACK)["id"] == r.room(3)["cup"][1]["id"], "who is replaced")


func test_on_and_on(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	r.join(2, code)
	var tracks: Array = []
	for k in 8:
		tracks.append(r.room(1)["track"])
		r.say(1, P.Msg.START)
		_end_race(r, code, 10 + k * 100000)
		r.say(2, P.Msg.START)
		t.ok(r.room(1)["phase"] == P.Phase.RESULTS, "a guest cannot hurry the others")
		r.say(1, P.Msg.START)
		t.ok(r.room(2)["phase"] == P.Phase.LOBBY and r.room(2)["members"].size() == 2, "the host goes on to the next, race %d" % (k + 1))
	t.ok(range(1, 5).all(func(k: int) -> bool: return not tracks[k] in tracks.slice(0, k)), "five races, five tracks")
	r.say(1, P.Msg.PICK, {"cup": 0, "track": tracks[-1]})
	t.ok(r.room(2)["track"] == tracks[-1], "the same track once more")
	for k in 2:
		r.say(1, P.Msg.PICK, {"cup": 1, "track": ""})
		t.ok(r.room(2)["cup"].size() == 5 and r.room(2)["round"] == 0, "championship %d" % (k + 1))
		for race in 5:
			r.say(1, P.Msg.START)
			_end_race(r, code, 1000000 * (k + 1) + race * 100000)
			r.say(1, P.Msg.START)
		t.ok(r.room(2)["cup"].is_empty() and r.lobby.rejected == 0, "run to its end")


## The bots of a race and of a championship drive what the host's amethysts allow them.
func test_bots_drive_what_the_host_has_opened(t) -> void:
	for cup in [0, 1]:
		var r := Rig.new()
		r.enter(1)
		r.say(1, P.Msg.CREATE, {"bots": 2, "car": 0, "colour": 0, "flags": P.FLAG_PICKING, "gems": 4})
		r.enter(2)
		r.say(2, P.Msg.JOIN, {"code": r.room(1)["code"], "car": 1, "colour": 1, "gems": Specs.ALL_GEMS})
		var allowed := Specs.bot_cars(4)
		for k in 12:
			r.say(1, P.Msg.PICK, {"cup": cup, "track": ""})
			var room: RefCounted = r.lobby.rooms.values()[0]
			t.ok(room.host_gems() == 4, "the host's count, not the guest's")
			if cup:
				t.ok(room.cup.bots.all(func(b: Dictionary) -> bool: return b["car"] in allowed), "championship bots")
			else:
				var dice := RandomNumberGenerator.new()
				dice.seed = k
				t.ok(Race.draw_bots(dice, room.host_gems()).all(func(b: Dictionary) -> bool: return b["car"] in allowed), "bots of one race")
