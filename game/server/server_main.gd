extends SceneTree
## Headless game server, one shard: godot --headless --path <server tree> -s res://server/server_main.gd -- --port 7400
## The tick counter comes from the monotonic clock, so it never falls behind when a frame is late.

const P := preload("res://scripts/net/protocol.gd")
const Transport := preload("res://scripts/net/enet_transport.gd")
const Config := preload("res://server/config.gd")
const Lobby := preload("res://server/lobby_server.gd")
const Shards := preload("res://server/shards.gd")

const SPARE_PEERS := 16 ## beyond max_peers: enough to tell them that the server is full
const GOODBYE := 3.0 ## seconds for the last messages to reach the players
const DRAIN_MAX := 600.0 ## seconds the running races get when the server is to stop
const CERT_GRACE := 3 * 86400.0 ## a new certificate waits this long for an empty server
## Loop turns a second: racing, with players about, alone. Without a limit a whole core would spin.
const LOOP_RACING := 500
const LOOP_OPEN := 120
const LOOP_IDLE := 20

var config := Config.new()
var lobby: Lobby
var net := Transport.new()
var _start_us := 0
var _next_second := 0.0
var _next_stats := 0.0
var _drain_until := 0.0
var _cert_time := 0
var _step_us := PackedInt32Array()


func _initialize() -> void:
	config.load_from(OS.get_cmdline_user_args())
	lobby = Lobby.new(config)
	lobby.rules = P.RULES
	lobby.clock = tick_now
	if config.run_dir != "":
		lobby.shards = Shards.new(config.run_dir, config.shard)
	var port := config.port + config.shard
	if net.listen(port, config.max_peers + SPARE_PEERS, config.tls_key, config.tls_cert) != OK:
		push_error("cannot listen on UDP %d" % port)
		quit(1)
		return
	_cert_time = _cert_written()
	_start_us = Time.get_ticks_usec()
	print(JSON.stringify({"event": "listening", "port": port, "secure": config.tls_cert != "", "rules": P.RULES}))


func tick_now() -> float:
	return (Time.get_ticks_usec() - _start_us) * P.TICK_RATE / 1e6


func _process(_delta: float) -> bool:
	var now := (Time.get_ticks_usec() - _start_us) / 1e6
	lobby.now = now
	lobby.take(net)
	if now >= _next_second:
		_next_second = now + 1.0
		_every_second(now)
	var tick := int(tick_now())
	if tick > lobby.tick_count:
		lobby.race_tick(tick)
		for room: RefCounted in lobby.rooms.values():
			if room.race != null:
				_step_us.append_array(room.race.step_us)
				room.race.step_us.clear()
	lobby.deliver(net)
	for line: Dictionary in lobby.events:
		print(JSON.stringify(line))
	lobby.events.clear()
	if now >= _next_stats:
		_next_stats = now + config.stats_seconds
		_print_stats()
	if lobby.draining:
		if lobby.rooms.is_empty():
			_drain_until = minf(_drain_until, now + GOODBYE)
		if now >= _drain_until or lobby.rooms.is_empty() and net.peers.is_empty():
			_stop()
			return true
	return false


func _every_second(now: float) -> void:
	for peer: int in lobby.peers:
		var p: Lobby.Peer = lobby.peers[peer]
		if p.room != null:
			p.room.by_peer(peer).ping = mini(net.rtt_ms(peer), 65535)
	if not lobby.draining and (lobby.shards != null and lobby.shards.draining() or _cert_is_old()):
		lobby.draining = true
		_drain_until = now + DRAIN_MAX
		print(JSON.stringify({"event": "draining", "rooms": lobby.rooms.size()}))
	lobby.tick(now)
	if lobby.shards != null:
		lobby.shards.publish(lobby.busy(), not lobby.draining and lobby.rooms.size() < config.max_rooms)
	Engine.max_fps = LOOP_RACING if lobby.is_racing() else LOOP_OPEN if not lobby.peers.is_empty() else LOOP_IDLE


func _cert_written() -> int:
	return FileAccess.get_modified_time(config.tls_cert) if config.tls_cert != "" else 0


## A renewed certificate is only read at the start: stop for it when nobody is here, or after a while in any case.
func _cert_is_old() -> bool:
	var written := _cert_written()
	return written != _cert_time and (lobby.rooms.is_empty() or Time.get_unix_time_from_system() - written > CERT_GRACE)


func _print_stats() -> void:
	_step_us.sort()
	var n := _step_us.size()
	var mean := 0
	for us in _step_us:
		mean += us
	print(JSON.stringify({"event": "stats", "unix": Time.get_unix_time_from_system(), "tick": snappedf(tick_now(), 0.01), "rooms": lobby.rooms.size(), "peers": lobby.peers.size(),
			"rejected": lobby.rejected, "ticks": n, "tick_ms_mean": snappedf(mean / 1000.0 / maxi(n, 1), 0.01),
			"tick_ms_p99": snappedf(_step_us[int(n * 0.99)] / 1000.0, 0.01) if n > 0 else 0.0,
			"memory_mb": snappedf(OS.get_static_memory_usage() / 1048576.0, 0.1),
			"bytes_in": net.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA),
			"bytes_out": net.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)}))
	_step_us.clear()


func _stop() -> void:
	print(JSON.stringify({"event": "stopped"}))
	net.close()
	lobby.tracks.close()
	quit(0)
