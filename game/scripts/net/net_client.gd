extends RefCounted
## One player's connection: handshake, lobby messages and clock sync. No UI and no scene tree, so
## the game and the test bots use the same code. Call `update()` every frame.

const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")
const Transport := preload("res://scripts/net/enet_transport.gd")
const ClockSync := preload("res://scripts/net/clock_sync.gd")
const SECURE := "dtls://"
## The public server's own certificate, which net-lab/deploy.sh makes. A usual one brings its authorities along: 3.7 KB
## in one packet, which travels in pieces, and many networks lose those. This one fits.
const CERT := "res://server.crt"

signal welcomed
signal room_changed(room: Dictionary)
signal failed(error: int, final: bool) ## final: the server closes the link
signal lost ## the link is gone, or never came about
signal moved(shard: int) ## that server process has more room for us
signal track_named(track: Dictionary)
signal tracks_listed(url: String, rows: Array)
signal gridded(grid: Dictionary)
signal going(go: int) ## the server tick of GO is settled
signal snapshot(msg: Dictionary, size: int)
signal finished(results: Array)

var net := Transport.new()
var clock := ClockSync.new()
var server := -1
var player_id := 0
var room: Dictionary = {}
var name := "DRIVER"
var quiet := 0.0 ## seconds since the server was last heard, not counting our own long frames
var _closed := false
var _host := ""
var _port := 0
var _secure := false
var _lookup := IP.RESOLVER_INVALID_ID
var _family := IP.TYPE_IPV4
var _updated := 0
var _ping_at := 0
var _pings := 0


## `address`: "host" or "host:port", after "dtls://" to reach it over DTLS. `shard`: which of the server's processes.
func connect_to(address: String, shard := 0) -> void:
	_secure = address.begins_with(SECURE)
	_host = address.trim_prefix(SECURE)
	_port = P.BASE_PORT
	if _host.count(":") == 1: # (an IPv6 address has more)
		_port = _host.get_slice(":", 1).to_int()
		_host = _host.get_slice(":", 0)
	_port += shard
	if _host.is_valid_ip_address():
		_dial(_host)
	else:
		_lookup = IP.resolve_hostname_queue_item(_host, _family) # not waiting for it: the game goes on drawing


func _dial(ip: String) -> void:
	server = net.dial(ip, _port, _host if _secure else "", CERT)
	if server < 0:
		_fail.call_deferred()


func _fail() -> void:
	if not _closed:
		lost.emit()


func _look_up() -> void:
	var status := IP.get_resolve_item_status(_lookup)
	if status == IP.RESOLVER_STATUS_WAITING:
		return
	var ip := IP.get_resolve_item_address(_lookup) if status == IP.RESOLVER_STATUS_DONE else ""
	IP.erase_resolve_item(_lookup)
	_lookup = IP.RESOLVER_INVALID_ID
	if ip != "":
		_dial(ip)
	elif _family == IP.TYPE_IPV4:
		_family = IP.TYPE_IPV6
		_lookup = IP.resolve_hostname_queue_item(_host, _family)
	else:
		_fail()


func send(type: int, msg: Dictionary = {}, reliable := true) -> void:
	net.send(server, Codec.encode(type, msg), reliable)


func update() -> void:
	if _lookup != IP.RESOLVER_INVALID_ID:
		_look_up()
	var now := Time.get_ticks_msec()
	quiet += minf((now - _updated) / 1000.0, 0.25)
	_updated = now
	for ev: Array in net.poll():
		match ev[0]:
			"connect":
				send(P.Msg.HELLO, {"protocol": P.VERSION, "version": P.release(), "rules": P.RULES, "name": name})
			"disconnect":
				server = -1
				lost.emit()
			"data":
				quiet = 0.0
				_receive(Codec.decode(ev[2]), ev[2].size())
		if _closed: # by whoever heard one of these
			return
	# quick samples at first, then one a second
	if player_id != 0 and now >= _ping_at:
		_ping_at = now + (100 if _pings < 10 else 1000)
		_pings += 1
		send(P.Msg.PING, {"client_ms": now & 0xFFFFFFFF}, false)
	if server >= 0:
		net.flush()


func _receive(msg: Dictionary, size := 0) -> void:
	match msg.get("type", 0):
		P.Msg.WELCOME:
			player_id = msg["player_id"]
			welcomed.emit()
		P.Msg.ROOM:
			room = msg
			room_changed.emit(msg)
		P.Msg.MOVE:
			moved.emit(int(msg["shard"]))
		P.Msg.TRACK:
			track_named.emit(msg)
		P.Msg.TRACKS:
			tracks_listed.emit(msg["url"], msg["rows"])
		P.Msg.GRID:
			gridded.emit(msg)
		P.Msg.GO:
			going.emit(int(msg["go"]))
		P.Msg.SNAPSHOT:
			snapshot.emit(msg, size)
		P.Msg.RESULTS:
			finished.emit(msg["rows"])
		P.Msg.ERROR:
			failed.emit(int(msg["code"]), msg["final"] == 1)
		P.Msg.PONG:
			clock.add(msg["client_ms"], Time.get_ticks_msec() & 0xFFFFFFFF, msg["server_tick"] + msg["fraction"] / 256.0)


func close() -> void:
	_closed = true
	if _lookup != IP.RESOLVER_INVALID_ID:
		IP.erase_resolve_item(_lookup)
		_lookup = IP.RESOLVER_INVALID_ID
	net.close()
	server = -1
