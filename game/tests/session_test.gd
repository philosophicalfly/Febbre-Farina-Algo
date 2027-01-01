extends SceneTree
## The game's connection against real servers in this same process, through everything that can go wrong
## with a link. About a minute.   godot --headless --path game -s res://tests/session_test.gd

const P := preload("res://scripts/net/protocol.gd")
const Session := preload("res://scripts/net/online_session.gd")
const NetClient := preload("res://scripts/net/net_client.gd")
const RaceClient := preload("res://scripts/net/race_client.gd")
const Transport := preload("res://scripts/net/enet_transport.gd")
const Lobby := preload("res://server/lobby_server.gd")
const Config := preload("res://server/config.gd")

const PORT := 7560
const HOST := [P.Msg.CREATE, {"bots": 0, "car": 0, "colour": 0, "flags": 0, "gems": 0}]


## One server process's worth of server. `frozen`: it hears and says nothing.
class Server:
	var lobby: Lobby
	var net := Transport.new()
	var frozen := false

	func _init(config: Config) -> void:
		lobby = Lobby.new(config)
		lobby.rules = P.RULES
		assert(net.listen(config.port + config.shard, 32) == OK)

	func turn(now: float) -> void:
		if frozen:
			return
		lobby.now = now
		lobby.take(net)
		lobby.tick(now)
		lobby.race_tick(int(now * P.TICK_RATE))
		lobby.deliver(net)


class Elsewhere extends "res://server/shards.gd":
	func _init() -> void:
		super("", 0)

	func quieter_than(_load: int) -> int:
		return 1


var servers: Array[Server] = []
var guests: Array = []
var session: Session
var told: Array[String] = []
var failures := 0


func _initialize() -> void:
	_run.call_deferred()


func _process(_delta: float) -> bool:
	for s in servers:
		s.turn(Time.get_ticks_msec() / 1000.0)
	for g: NetClient in guests:
		g.update()
	return false


func _ok(cond: bool, what: String) -> void:
	print("%s %s%s" % ["ok  " if cond else "FAIL", what, "" if cond else "   [%s]" % session.status])
	failures += 0 if cond else 1


## Waits until `done` holds, at most `seconds`; whether it does.
func _until(done: Callable, seconds := 10.0) -> bool:
	var end := Time.get_ticks_msec() + seconds * 1000.0
	while not done.call() and Time.get_ticks_msec() < end:
		await process_frame
	return done.call()


func _serve(shard := 0, port := PORT) -> Server:
	var config := Config.new()
	config.port = port
	config.shard = shard
	config.away_seconds = 6.0
	var s := Server.new(config)
	servers.append(s)
	return s


func _in_room() -> bool:
	return not session.room().is_empty()


func _host(server: String) -> bool:
	session.server = server
	session.open("TESTER", HOST)
	return await _until(_in_room)


func _guest(code: String) -> void:
	var g := NetClient.new()
	g.name = "GUEST"
	g.welcomed.connect(func() -> void: g.send(P.Msg.JOIN, {"code": code, "car": 1, "colour": 1, "gems": 0}))
	g.track_named.connect(func(t: Dictionary) -> void: g.send(P.Msg.TRACK_READY, {"id": t["id"], "ok": 1}))
	g.gridded.connect(func(_g: Dictionary) -> void: g.send(P.Msg.BUILT))
	g.connect_to("127.0.0.1:%d" % PORT)
	guests.append(g)


func _run() -> void:
	session = Session.new()
	root.add_child(session)
	session.closed.connect(func(why: String) -> void: told.append(why))
	var main := _serve()
	var here := "127.0.0.1:%d" % PORT

	_ok(await _host("localhost:%d" % PORT), "a room, by the server's name")
	var code: String = session.room()["code"]
	_guest(code)
	_ok(await _until(func() -> bool: return session.room()["members"].size() == 2), "a guest joins")

	# the choice of the race, and what the room knows of us
	_ok(await _until(func() -> bool: return session.tracks.size() == 5) and session.track_row("wt_jp_1").get("name", "") != "", "the tracks are listed")
	session.pick(false, "wt_jp_1")
	_ok(await _until(func() -> bool: return session.room()["track"] == "wt_jp_1" and session.track_id == "wt_jp_1"), "the host picks one")
	for k in 30: # as fast as a carousel turns
		session.tell({"car": k % P.CARS, "state": P.Seat.READY})
		await process_frame
	_ok(await _until(func() -> bool: return session.me()["car"] == 29 % P.CARS and session.me()["state"] == P.Seat.READY) and main.lobby.peers.values().all(
			func(p: Lobby.Peer) -> bool: return p.over == 0), "a flood of changes arrives as its last one")
	var seen: Array = []
	session.pictured.connect(func(id: String) -> void: seen.append(id))
	session.want_pictures(["wt_br_1", "nothing", "wt_it_1"])
	_ok(await _until(func() -> bool: return seen == ["wt_br_1", "wt_it_1"]), "pictures come in turn")

	# a race, and a link that dies in it without a word
	session.race_ready.connect(func(_grid: Dictionary) -> void: session.drive())
	session.start()
	_ok(await _until(func() -> bool: return session.driving), "driving")
	var slot: int = session.race.slot
	await _until(func() -> bool: return session.race.sim.tick > session.race.sim.go_tick + 90, 12.0)
	var before := session.client
	main.frozen = true
	_ok(await _until(func() -> bool: return session.client != before and session.status == "RECONNECTING", 7.0), "five silent seconds: reconnecting")
	_ok(session.racing and not session.driving, "still in the race meanwhile")
	main.frozen = false
	_ok(await _until(func() -> bool: return session.driving, 12.0) and session.race.slot == slot, "back at the wheel of the same car")

	# leaving while not connected
	session.cut()
	_ok(session.client == null and session.racing, "cut")
	session.leave()
	_ok(not session.racing and session.status == "", "leaving ends the race")
	await create_timer(2.0).timeout
	_ok(session.client == null, "and no old timer dials again")

	# the seat ran out: in again as somebody new
	main.lobby.rooms.clear()
	guests.clear()
	_ok(await _host(here), "another room")
	code = session.room()["code"]
	_guest(code)
	await _until(func() -> bool: return session.room()["members"].size() == 2)
	main.lobby.rooms[code].members[0].token = 1 # as if it had been given away
	session.cut()
	_ok(await _until(func() -> bool: return _in_room() and session.room()["members"].size() >= 2), "a lost seat: in again with the code")
	_ok(told.is_empty(), "nothing of it closed the session")

	# what the player reads
	main.lobby.draining = true
	_ok(await _until(func() -> bool: return not told.is_empty()) and told[-1] == session.status and told[-1].begins_with("THE SERVER IS BEING UPDATED"), "an update says so")
	session.open("TESTER", HOST)
	_ok(await _until(func() -> bool: return told.size() == 2) and told[-1].begins_with("THE SERVER IS BEING UPDATED"), "also at the door")
	main.lobby.draining = false
	session.open("TESTER", [P.Msg.JOIN, {"code": "099999", "car": 0, "colour": 0, "gems": 0}])
	_ok(await _until(func() -> bool: return told.size() == 3) and told[-1] == "NO ROOM WITH THAT CODE", "a wrong code")
	main.lobby.config.max_peers = 0
	session.open("TESTER", HOST)
	_ok(await _until(func() -> bool: return told.size() == 4) and told[-1].begins_with("THE SERVER IS FULL"), "a full server")
	main.lobby.config.max_peers = 256
	main.lobby.rules = 1
	var outdated := [false]
	session.outdated.connect(func() -> void: outdated[0] = true)
	session.open("TESTER", HOST)
	_ok(await _until(func() -> bool: return told.size() == 5) and await _until(func() -> bool: return outdated[0]), "another version")
	main.lobby.rules = P.RULES

	# thrown out for what it did: no knocking again
	_ok(await _host(here), "in once more")
	main.lobby._refuse(main.lobby.rooms[session.room()["code"]].members[0].peer, P.Err.BAD_MESSAGE)
	_ok(await _until(func() -> bool: return told.size() == 6) and session.client == null, "thrown out for good")

	# sent on to the other shard
	var second := _serve(1)
	main.lobby.shards = Elsewhere.new()
	_ok(await _host(here) and second.lobby.rooms.size() == 1 and session.room()["code"][0] == "1", "a new room goes to the quieter shard")
	session.cut()
	_ok(await _until(_in_room) and session.room()["code"][0] == "1", "and coming back finds it there")
	session.leave()
	_ok(await _until(func() -> bool: return second.lobby.rooms.values()[0].members.is_empty(), 3.0), "leaving gives the seat up at once")

	session.server = "127.0.0.1:7999"
	session.open("TESTER", HOST)
	_ok(await _until(func() -> bool: return told.size() == 7, 12.0) and told[-1] == Session.UNREACHABLE, "nobody there")
	session.server = "no-such-host.invalid"
	var asked := Time.get_ticks_msec()
	session.open("TESTER", HOST)
	_ok(Time.get_ticks_msec() - asked < 50, "looking up a name does not hold up the game")
	_ok(await _until(func() -> bool: return told.size() == 8, 12.0) and told[-1] == Session.UNREACHABLE, "no such name")
	print("session: %d failures" % failures)
	for s in servers:
		s.net.close()
	quit(1 if failures > 0 else 0)
