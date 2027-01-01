extends RefCounted
## Everything the server decides about connections and rooms. Fed with events, it fills `outbox`
## ([peer, bytes, reliable]) and `drops` (peers to disconnect), so tests run it without a socket.

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Room := preload("res://server/room.gd")
const Codes := preload("res://server/room_codes.gd")
const Config := preload("res://server/config.gd")
const Race := preload("res://server/race.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const Tracks := preload("res://server/tracks.gd")
const Cup := preload("res://server/cup.gd")
const Shards := preload("res://server/shards.gd")

const LOAD_TICKS := 120 * P.TICK_RATE ## time for a slow machine to build the track
const RESULTS_TICKS := 120 * P.TICK_RATE ## for the host to lead on...
const RESULTS_LAST := 15 * P.TICK_RATE ## ... and when the server is to stop
const RACED_MAX := 30 ## tracks a room remembers
const TELL_GAP := 0.1 ## seconds between two ROOM messages about one room
const PING_GAP := 2.0 ## how often the lobby hears of new pings
const OVER_MAX := 500 ## messages beyond the budget before a peer is dropped

## Messages a second and at once: [the driving (INPUT, PING), everything else].
const BUDGET := [[120.0, 300.0], [5.0, 25.0]]


class Peer:
	var network := "" ## the address, as far as limits go
	var name := ""
	var id := 0 ## 0 until HELLO
	var room: Room
	var bad := 0
	var refused := false ## on the way out: nothing more is heard
	var since := 0.0 ## connected, or last in a room
	var heard := 0.0
	var budget: Array[float] = [BUDGET[0][1], BUDGET[1][1]]
	var budget_at: Array[float] = [0.0, 0.0]
	var over := 0

	## Whether one more message of this kind (0: driving, 1: else) is within the budget.
	func afford(kind: int, now: float) -> bool:
		budget[kind] = minf(budget[kind] + (now - budget_at[kind]) * BUDGET[kind][0], BUDGET[kind][1])
		budget_at[kind] = now
		if budget[kind] < 1.0:
			over += 1
			return false
		budget[kind] -= 1.0
		return true


var config: Config
var rules := 0 ## what a client's HELLO must name
var release := P.release() ## and the version of the game
var clock := Callable() ## the server's tick as a float, for PONG
var tracks: Tracks
var shards: Shards ## null for a server on its own
var draining := false ## no new races; stop when the running ones are over
var peers := {} ## transport peer -> Peer
var rooms := {} ## code -> Room
var outbox: Array = []
var drops: Array = []
var events: Array = [] ## log lines, taken by the caller
var rejected := 0
var tick_count := 0 ## the server's tick, set by race_tick
var missed_inputs := 0.0 ## share, of the last race that ended
var _next_id := 1
var _crypto := Crypto.new()
var _told_tracks := 0 ## the `edition` of the track list the rooms have
var _recent := {} ## "kind|network" -> [times]
var now := 0.0


func _init(settings: Config) -> void:
	config = settings
	tracks = Tracks.new(settings)


# ---------------------------------------------------------------- connections

func connected(peer: int, address: String) -> void:
	var p := Peer.new()
	p.network = network_of(address)
	p.since = now
	p.heard = now
	peers[peer] = p
	if peers.size() > config.max_peers:
		_refuse(peer, P.Err.SERVER_FULL)
	elif peers.values().filter(func(o: Peer) -> bool: return o.network == p.network).size() > config.per_address:
		_refuse(peer, P.Err.RATE_LIMITED)


## An IPv4 address as it is; of an IPv6 one the first 64 bits, all of which one customer has.
static func network_of(address: String) -> String:
	if not ":" in address:
		return address
	var halves := address.to_lower().split("::")
	var groups := Array(halves[0].split(":", false))
	if halves.size() > 1:
		var tail := Array(halves[1].split(":", false))
		while groups.size() + tail.size() < 8:
			groups.append("0")
		groups.append_array(tail)
	return ":".join(PackedStringArray(groups.slice(0, 4).map(func(g: String) -> String: return "%x" % g.hex_to_int())))


## Hears what came in over `net` (enet_transport.gd).
func take(net: RefCounted) -> void:
	for ev: Array in net.poll():
		match ev[0]:
			"connect": connected(ev[1], net.address_of(ev[1]))
			"disconnect": disconnected(ev[1])
			"data": received(ev[1], ev[2])


## Sends what there is to say, and closes the links that are done with.
func deliver(net: RefCounted) -> void:
	tell_changes()
	for out: Array in outbox:
		net.send(out[0], out[1], out[2])
	outbox.clear()
	for peer: int in drops:
		net.drop(peer)
	drops.clear()
	net.flush()


func disconnected(peer: int) -> void:
	_unseat(peer)
	peers.erase(peer)


## The peer's member, if any, is away; their seat is held for a while.
func _unseat(peer: int) -> void:
	var p: Peer = peers.get(peer)
	if p == null or p.room == null:
		return
	var room := p.room
	p.room = null
	var m := room.by_peer(peer)
	m.peer = 0
	m.away_since = now
	if room.race != null:
		room.race.set_away(m.id, true)
	room.elect_host()
	_log("away", {"room": room.code, "player": m.id})
	_tell(room)


func received(peer: int, data: PackedByteArray) -> void:
	var p: Peer = peers.get(peer)
	if p == null or p.refused:
		return
	p.heard = now
	var type := data[0] if not data.is_empty() else 0
	if not p.afford(0 if type in [P.Msg.INPUT, P.Msg.PING] else 1, now):
		if p.over > OVER_MAX:
			_log("dropped", {"why": "flood"})
			_refuse(peer, P.Err.RATE_LIMITED)
		return
	if not type in Codec.FROM_CLIENT or (p.id == 0) != (type == P.Msg.HELLO):
		_bad(peer, p)
		return
	var msg := Codec.decode(data)
	if msg.is_empty() and type != P.Msg.HELLO: # a HELLO we cannot read is that of another version
		_bad(peer, p)
		return
	match type:
		P.Msg.HELLO: _hello(peer, p, msg)
		P.Msg.CREATE: _create(peer, p, msg)
		P.Msg.JOIN: _join(peer, p, msg)
		P.Msg.REJOIN: _rejoin(peer, p, msg)
		P.Msg.SET: _apply_settings(peer, p, msg)
		P.Msg.PICK: _pick(peer, p, msg)
		P.Msg.START: _start(peer, p)
		P.Msg.END: _end(peer, p)
		P.Msg.LEAVE: _leave(peer, p)
		P.Msg.PING: _pong(peer, msg)
		P.Msg.TRACK_READY:
			if p.room != null and p.room.phase in [P.Phase.LOBBY, P.Phase.LOADING] and msg["id"] == p.room.track.get("id"):
				p.room.ready[p.id] = msg["ok"] == 1 # one who could not load it watches
		P.Msg.BUILT:
			if p.room != null and p.room.race != null:
				p.room.race.built(p.id)
		P.Msg.INPUT:
			if p.room != null and p.room.race != null:
				p.room.race.input(p.id, msg)


func _pong(peer: int, msg: Dictionary) -> void:
	var t: float = clock.call() if clock.is_valid() else float(tick_count)
	outbox.append([peer, Codec.encode(P.Msg.PONG, {"client_ms": msg["client_ms"], "server_tick": int(t),
			"fraction": int(fposmod(t, 1.0) * 256.0)}), false])


func _hello(peer: int, p: Peer, msg: Dictionary) -> void:
	if msg.is_empty() or msg["protocol"] != P.VERSION or msg["version"] != release or msg["rules"] != rules:
		_refuse(peer, P.Err.VERSION)
		return
	p.id = _next_id
	_next_id += 1
	p.name = clean_name(msg["name"])
	_welcome(peer, p.id)


func _welcome(peer: int, id: int) -> void:
	_send(peer, P.Msg.WELCOME, {"player_id": id, "tick_rate": P.TICK_RATE, "snapshot_every": P.SNAPSHOT_EVERY})


static func clean_name(text: String) -> String:
	var out := ""
	for c in text.to_upper():
		if (c >= "A" and c <= "Z") or (c >= "0" and c <= "9") or c in " -'.!":
			out += c
	out = out.strip_edges().left(P.NAME_MAX)
	return out if out != "" else "DRIVER"


# ---------------------------------------------------------------- rooms

func _create(peer: int, p: Peer, msg: Dictionary) -> void:
	if p.room != null or msg["bots"] >= Bots.LEVELS.size() or msg["car"] >= P.CARS or msg["colour"] >= P.COLOURS:
		_bad(peer, p)
		return
	var full := draining or rooms.size() >= config.max_rooms
	if shards != null and not msg["flags"] & P.FLAG_STAY:
		var better := shards.quieter_than(-1 if full else busy())
		if better >= 0:
			_send(peer, P.Msg.MOVE, {"shard": better})
			return
	if full:
		_error(peer, P.Err.CLOSING if draining else P.Err.SERVER_FULL)
		return
	if _used_up("create", p.network, config.rooms_per_minute):
		_error(peer, P.Err.RATE_LIMITED)
		return
	_note("create", p.network)
	var room := Room.new()
	room.code = Codes.make(config.shard, rooms, _crypto)
	room.bots = msg["bots"]
	rooms[room.code] = room
	_log("room", {"room": room.code})
	if not msg["flags"] & P.FLAG_PICKING:
		_name_track(room)
	_seat(peer, p, room, msg)
	_catch_up(peer, room)


## How much this shard has to do: a race weighs far more than a lobby.
func busy() -> int:
	return rooms.size() + 10 * _racing().size()


func is_racing() -> bool:
	return rooms.values().any(func(r: Room) -> bool: return r.race != null)


func _racing() -> Array:
	return rooms.values().filter(func(r: Room) -> bool: return r.phase in [P.Phase.LOADING, P.Phase.RACING])


func _join(peer: int, p: Peer, msg: Dictionary) -> void:
	if p.room != null or msg["car"] >= P.CARS or msg["colour"] >= P.COLOURS:
		_bad(peer, p)
		return
	var room := _find(peer, p, msg["code"])
	if room == null:
		return
	if room.full():
		_error(peer, P.Err.ROOM_FULL)
		return
	_seat(peer, p, room, msg)
	_catch_up(peer, room)


## The track of the room's next race: the championship's, `wish`, or else one it has not raced yet.
## Its members fetch it while they wait for each other.
func _name_track(room: Room, wish := "") -> void:
	room.ready.clear()
	for m in room.members:
		m.loaded = 0
	if room.cup != null:
		wish = room.cup.track()
	room.track = tracks.message(wish) if wish != "" else tracks.pick(room.raced)
	if not room.track.is_empty():
		_send_all(room, P.Msg.TRACK, room.track)


## The host chooses the next race: a championship of tracks drawn here, or one race on `track` ("": any).
func _pick(peer: int, p: Peer, msg: Dictionary) -> void:
	var room := p.room
	if room == null:
		_bad(peer, p)
		return
	if room.phase != P.Phase.LOBBY: # the race has just started
		return
	if room.by_peer(peer).id != room.host_id:
		_error(peer, P.Err.NOT_HOST)
		return
	var cup: Cup
	if msg["cup"]:
		var five := tracks.deal(room.raced)
		if five.size() < P.CUP_RACES:
			_error(peer, P.Err.NO_TRACK)
			return
		var dice := RandomNumberGenerator.new()
		dice.seed = _crypto.generate_random_bytes(4).decode_u32(0)
		cup = Cup.new(five, dice, room.host_gems())
	elif msg["track"] != "" and not tracks.offers(msg["track"]):
		_error(peer, P.Err.TRACK_GONE)
		return
	room.cup = cup
	room.unready()
	room.touched = now
	_name_track(room, msg["track"])
	_tell(room)


## Someone who comes in: the track to load, the race to watch or to drive on in.
func _catch_up(peer: int, room: Room) -> void:
	_send_tracks(peer, room)
	if room.phase != P.Phase.RESULTS and not room.track.is_empty():
		_send(peer, P.Msg.TRACK, room.track)
	if room.phase == P.Phase.RACING:
		_send(peer, P.Msg.GRID, room.race.grid_message())


func _send_tracks(peer: int, room: Room) -> void:
	_send(peer, P.Msg.TRACKS, {"url": config.track_url, "rows": tracks.list(room.track_ids(), config.laps)})


## The token is the seat's key: it is taken back even from a link that has not been missed yet.
func _rejoin(peer: int, p: Peer, msg: Dictionary) -> void:
	if p.room != null:
		_bad(peer, p)
		return
	var room := _find(peer, p, msg["code"])
	if room == null:
		return
	var m := room.by_token(msg["token"])
	if m == null:
		_note("join", p.network)
		_error(peer, P.Err.BAD_CODE)
		return
	var old := m.peer
	m.peer = peer
	if old != 0:
		peers[old].room = null # the seat is no longer theirs to lose
		_cut_off(old)
	p.id = m.id
	p.room = room
	room.empty_since = -1.0
	room.elect_host()
	# they are who they were: the grid names drivers by this id
	_welcome(peer, m.id)
	_log("back", {"room": room.code, "player": m.id})
	_send(peer, P.Msg.ROOM, room.snapshot_for(m))
	_tell(room)
	room.ready.erase(m.id)
	if room.phase == P.Phase.RACING:
		room.race.set_away(m.id, false)
	elif room.phase == P.Phase.RESULTS:
		_send(peer, P.Msg.RESULTS, {"rows": room.race.results})
	_catch_up(peer, room)


func _find(peer: int, p: Peer, text: String) -> Room:
	if _used_up("join", p.network, config.bad_joins_per_minute):
		_error(peer, P.Err.RATE_LIMITED)
		return null
	var room: Room = rooms.get(Codes.clean(text))
	if room == null:
		_note("join", p.network)
		_error(peer, P.Err.BAD_CODE)
	return room


func _seat(peer: int, p: Peer, room: Room, msg: Dictionary) -> void:
	var m := Room.Member.new()
	m.id = p.id
	m.peer = peer
	m.token = _crypto.generate_random_bytes(8).decode_u64(0)
	m.name = p.name
	m.car = msg["car"]
	m.colour = msg["colour"]
	m.gems = msg["gems"]
	room.members.append(m)
	room.empty_since = -1.0
	room.touched = now
	room.elect_host()
	p.room = room
	_send(peer, P.Msg.ROOM, room.snapshot_for(m))
	_tell(room)


## A new car or colour counts from the next race; the room itself changes only in the lobby.
func _apply_settings(peer: int, p: Peer, msg: Dictionary) -> void:
	var room := p.room
	if room == null or msg["car"] >= P.CARS or msg["colour"] >= P.COLOURS or msg["bots"] >= Bots.LEVELS.size() or msg["state"] > P.Seat.READY or msg["loaded"] > 100:
		_bad(peer, p)
		return
	var m := room.by_peer(peer)
	m.car = msg["car"]
	m.colour = msg["colour"]
	m.state = msg["state"]
	m.loaded = msg["loaded"]
	if m.id == room.host_id and room.phase == P.Phase.LOBBY:
		room.bots = msg["bots"]
	room.touched = now
	_tell(room)


func _start(peer: int, p: Peer) -> void:
	var room := p.room
	if room == null:
		_bad(peer, p)
		return
	if room.phase == P.Phase.RESULTS and room.by_peer(peer).id == room.host_id: # on with it
		_to_lobby(room)
		return
	if room.phase != P.Phase.LOBBY: # pressed twice
		return
	var why := _why_not(peer, p, room)
	if why != 0:
		_error(peer, why)
		return
	if room.track.is_empty():
		_name_track(room)
	if room.track.is_empty():
		_error(peer, P.Err.NO_TRACK)
		return
	room.started_by = p.network
	room.raced.append(room.track["id"])
	if room.raced.size() > RACED_MAX:
		room.raced.pop_front()
	room.phase = P.Phase.LOADING
	room.phase_until = tick_count + LOAD_TICKS
	room.awaited.clear()
	for m in room.members:
		if m.peer != 0:
			room.awaited[m.id] = true
	_tell(room)


## The host, home already, waits for nobody any more.
func _end(peer: int, p: Peer) -> void:
	var room := p.room
	if room == null:
		_bad(peer, p)
		return
	var host := room.by_peer(peer).id
	if room.phase != P.Phase.RACING: # it has just ended
		return
	if host != room.host_id:
		_error(peer, P.Err.NOT_HOST)
	elif room.race.home(host) or room.race.slot_of(host) < 0:
		room.race.end()


## Notes whose car stands still. A host who is one of them makes way for somebody who is home.
func _watch_idle(room: Room) -> void:
	var idle: Array = room.race.idle()
	for m in room.members:
		if m.idle != (m.id in idle):
			m.idle = not m.idle
			_tell(room)
	if room.host_id in idle:
		for m in room.members:
			if m.peer != 0 and room.race.home(m.id):
				room.host_id = m.id
				_tell(room)
				return


## What keeps this member from starting the room's race: a P.Err, or 0.
func _why_not(peer: int, p: Peer, room: Room) -> int:
	if room.by_peer(peer).id != room.host_id:
		return P.Err.NOT_HOST
	if room.connected() < P.MIN_PLAYERS:
		return P.Err.NOT_ENOUGH
	if draining:
		return P.Err.CLOSING
	var racing := _racing()
	var theirs := racing.filter(func(r: Room) -> bool: return r.started_by == p.network)
	return P.Err.BUSY if racing.size() >= config.max_racing or theirs.size() >= config.races_per_address else 0


func _begin(room: Room) -> void:
	var humans: Array = []
	for m in room.members:
		if m.peer != 0 and room.ready.get(m.id, false):
			humans.append({"id": m.id, "name": m.name, "car": m.car, "colour": m.colour})
	if humans.is_empty():
		_to_lobby(room)
		return
	var race := Race.new()
	race.setup(tracks.data(room.track["id"]), humans, Bots.LEVELS[room.bots], config.laps,
			_crypto.generate_random_bytes(4).decode_u32(0), tick_count, room.host_gems(), room.cup.bots if room.cup != null else [])
	room.race = race
	tracks.raced(room.track["id"])
	room.phase = P.Phase.RACING
	_send_all(room, P.Msg.GRID, race.grid_message())
	_log("race", {"room": room.code, "track": room.track["id"], "humans": humans.size(), "cars": race.drivers.size()})
	_tell(room)


func _to_lobby(room: Room) -> void:
	room.race = null
	room.phase = P.Phase.LOBBY
	room.touched = now
	room.unready()
	if room.cup != null and room.cup.over():
		room.cup = null
	_name_track(room)
	_tell(room)


func _leave(peer: int, p: Peer) -> void:
	var room := p.room
	if room == null:
		return
	p.room = null
	p.since = now
	_remove(room, room.by_peer(peer))


## A member's seat is given up for good.
func _remove(room: Room, m: Room.Member) -> void:
	room.members.erase(m)
	if room.race != null:
		room.race.give_up(m.id)
	room.elect_host()
	_tell(room)


func _close(room: Room, why: int) -> void:
	for m in room.members:
		if m.peer != 0:
			peers[m.peer].room = null
			_refuse(m.peer, why)
	rooms.erase(room.code)
	_log("closed", {"room": room.code})


# ---------------------------------------------------------------- time

## Every frame: races move on, loading rooms start, results end. Returns nothing to wait for.
func race_tick(server_tick: int) -> void:
	tick_count = server_tick
	for room: Room in rooms.values():
		match room.phase:
			P.Phase.LOADING:
				var waiting := room.members.any(func(m: Room.Member) -> bool:
					return m.peer != 0 and room.awaited.has(m.id) and not room.ready.has(m.id))
				if not waiting or tick_count >= room.phase_until:
					_begin(room)
			P.Phase.RACING:
				_run_race(room)
			P.Phase.RESULTS:
				if tick_count >= room.phase_until:
					_to_lobby(room)


func _run_race(room: Room) -> void:
	var by_id := {}
	var watching: Array = []
	for m in room.members:
		if m.peer != 0:
			by_id[m.id] = m.peer
			if room.race.slot_of(m.id) < 0:
				watching.append(m.peer)
	var settled: bool = room.race.going
	room.race.advance(tick_count, func(id: int, data: PackedByteArray) -> void:
		if id == 0:
			for w: int in watching:
				outbox.append([w, data, false])
		elif by_id.has(id):
			outbox.append([by_id[id], data, false]))
	if room.race.going and not settled:
		_send_all(room, P.Msg.GO, {"go": room.race.t0 + room.race.sim.go_tick})
	if room.race.over:
		missed_inputs = room.race.missed_share()
		if room.cup != null:
			room.cup.score(room.race)
		_send_all(room, P.Msg.RESULTS, {"rows": room.race.results})
		_log("finish", {"room": room.code, "seconds": room.race.sim.tick / P.TICK_RATE, "missed_inputs": snappedf(missed_inputs, 0.0001)})
		room.phase = P.Phase.RESULTS
		for m in room.members:
			m.idle = false
		room.phase_until = tick_count + RESULTS_TICKS
		_tell(room)


## Seats held for the missing run out; empty and forgotten rooms and idle connections close.
## Call about once a second.
func tick(time: float) -> void:
	now = time
	tracks.stock(rooms)
	if tracks.edition != _told_tracks:
		_told_tracks = tracks.edition
		for room: Room in rooms.values():
			for m in room.members:
				if m.peer != 0:
					_send_tracks(m.peer, room)
	for key: String in _recent.keys():
		_trim(key)
	for peer: int in peers.keys():
		_check_peer(peer, peers[peer])
	for room: Room in rooms.values():
		if room.phase == P.Phase.RACING:
			_watch_idle(room)
		elif room.phase == P.Phase.RESULTS and draining:
			room.phase_until = mini(room.phase_until, tick_count + RESULTS_LAST)
		for m: Room.Member in room.members.filter(func(m: Room.Member) -> bool: return m.peer == 0 and now - m.away_since >= config.away_seconds):
			_remove(room, m)
		if room.members.is_empty() and room.empty_since < 0.0:
			room.empty_since = now
		if room.phase == P.Phase.LOBBY and draining:
			_close(room, P.Err.CLOSING)
		elif room.phase == P.Phase.LOBBY and now - room.touched >= config.idle_seconds:
			_close(room, P.Err.IDLE)
		elif room.empty_since >= 0.0 and now - room.empty_since >= config.empty_seconds:
			_close(room, P.Err.IDLE)
		elif room.phase == P.Phase.LOBBY and now - room.told_at >= PING_GAP:
			_tell(room)


func _check_peer(peer: int, p: Peer) -> void:
	p.over /= 2
	if p.refused:
		return
	if p.id == 0 and now - p.since >= config.hello_seconds:
		_refuse(peer, P.Err.IDLE)
	elif p.room == null and now - p.since >= config.roomless_seconds:
		_refuse(peer, P.Err.IDLE)
	elif p.room != null and p.room.race != null and p.room.race.going and now - p.heard >= config.quiet_seconds:
		_cut_off(peer)


## Tells the members of changed rooms, a few times a second at most: a flood of changes stays with who makes it.
func tell_changes(all := false) -> void:
	for room: Room in rooms.values():
		if room.changed and (all or now - room.told_at >= TELL_GAP):
			room.changed = false
			room.told_at = now
			for m in room.members:
				if m.peer != 0:
					_send(m.peer, P.Msg.ROOM, room.snapshot_for(m))


func _tell(room: Room) -> void:
	room.changed = true


# ---------------------------------------------------------------- answers

func _send(peer: int, type: int, msg: Dictionary) -> void:
	outbox.append([peer, Codec.encode(type, msg), true])


func _send_all(room: Room, type: int, msg: Dictionary) -> void:
	for m in room.members:
		if m.peer != 0:
			_send(m.peer, type, msg)


func _error(peer: int, code: int) -> void:
	_send(peer, P.Msg.ERROR, {"code": code, "final": 0})


## Tells the peer why and closes the link.
func _refuse(peer: int, code: int) -> void:
	_send(peer, P.Msg.ERROR, {"code": code, "final": 1})
	_cut_off(peer)


## Closes the link and hears nothing more from it.
func _cut_off(peer: int) -> void:
	_unseat(peer)
	peers[peer].refused = true
	drops.append(peer)


func _bad(peer: int, p: Peer) -> void:
	rejected += 1
	p.bad += 1
	if p.bad >= config.max_bad_messages:
		_log("dropped", {"why": "bad messages"})
		_refuse(peer, P.Err.BAD_MESSAGE)
	else:
		_error(peer, P.Err.BAD_MESSAGE)


func _trim(key: String) -> void:
	if _recent.has(key):
		_recent[key] = _recent[key].filter(func(t: float) -> bool: return now - t < 60.0)
		if _recent[key].is_empty():
			_recent.erase(key)


## Whether this network has done it `limit` times within the last minute.
func _used_up(kind: String, network: String, limit: int) -> bool:
	var key := kind + "|" + network
	_trim(key)
	return _recent.get(key, []).size() >= limit


func _note(kind: String, network: String) -> void:
	_recent.get_or_add(kind + "|" + network, []).append(now)


func _log(what: String, fields: Dictionary) -> void:
	fields["event"] = what
	events.append(fields)
