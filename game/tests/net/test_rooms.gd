extends RefCounted
const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Lobby := preload("res://server/lobby_server.gd")
const Config := preload("res://server/config.gd")
const Codes := preload("res://server/room_codes.gd")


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
		say(peer, P.Msg.HELLO, {"protocol": P.VERSION, "rules": 0, "name": "p%d" % peer})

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

	func host(peer: int, max_players := 4) -> String:
		enter(peer)
		say(peer, P.Msg.CREATE, {"max": max_players, "car": 0, "colour": 0, "flags": 0})
		return room(peer).get("code", "")

	func join(peer: int, code: String) -> void:
		enter(peer)
		say(peer, P.Msg.JOIN, {"code": code, "car": 1, "colour": 1})


func test_create_and_join(t) -> void:
	var r := Rig.new()
	var code := r.host(1)
	t.ok(Codes.clean(code) == code and code.begins_with("L0"), "code shape: %s" % code)
	r.join(2, code.to_lower())
	t.ok(r.room(1)["members"].size() == 2 and r.room(2)["members"].size() == 2, "both see two members")
	t.ok(r.room(2)["host_id"] == r.room(1)["host_id"], "one host")
	t.ok(r.room(1)["token"] != r.room(2)["token"], "tokens are private")
	t.ok(r.room(1)["members"][1]["name"] == "P2", "name cleaned")


func test_full_and_bad_code(t) -> void:
	var r := Rig.new()
	var code := r.host(1, 2)
	r.join(2, code)
	r.join(3, code)
	t.ok(r.error(3) == P.Err.ROOM_FULL, "third into a room of two")
	r.join(4, "L0ZZZZ")
	t.ok(r.error(4) == P.Err.BAD_CODE, "unknown code")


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
	r.say(1, P.Msg.HELLO, {"protocol": P.VERSION + 1, "rules": 0, "name": "x"})
	t.ok(r.error(1) == P.Err.VERSION and r.lobby.drops.has(1), "wrong version refused")
	r.lobby.connected(2, "b")
	r.say(2, P.Msg.HELLO, {"protocol": P.VERSION, "rules": 5, "name": "x"})
	t.ok(r.error(2) == P.Err.VERSION, "different rules refused")


func test_host_leaves_and_max(t) -> void:
	var r := Rig.new()
	var code := r.host(1, 4)
	r.join(2, code)
	r.join(3, code)
	r.say(2, P.Msg.SET, {"car": 2, "colour": 2, "max": 2, "flags": 1})
	t.ok(r.room(2)["max"] == 4, "a guest cannot change the maximum")
	r.say(1, P.Msg.SET, {"car": 2, "colour": 2, "max": 2, "flags": 1})
	t.ok(r.room(2)["max"] == 3, "maximum never below those present")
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
		r.say(2, P.Msg.JOIN, {"code": "L0ZZZZ", "car": 0, "colour": 0})
	t.ok(r.error(2) == P.Err.RATE_LIMITED, "guessing codes is stopped")
	for i in 30:
		r.lobby.received(2, PackedByteArray([99, 1, 2]))
	r.pump()
	t.ok(r.lobby.drops.count(2) == 1, "junk disconnects, once")
	var many := Rig.new()
	for i in 7:
		many.enter(10 + i, "same")
		many.say(10 + i, P.Msg.CREATE, {"max": 2, "car": 0, "colour": 0, "flags": 0})
	t.ok(many.lobby.rooms.size() == 5 and many.error(16) == P.Err.RATE_LIMITED, "rooms per minute")
	r.lobby.connected(50, "c")
	r.say(50, P.Msg.CREATE, {"max": 2, "car": 0, "colour": 0, "flags": 0})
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
	r.say(5, P.Msg.CREATE, {"max": 2, "car": 0, "colour": 0, "flags": 0})
	t.ok(r.error(5) == P.Err.SERVER_FULL, "no third room")
