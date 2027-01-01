extends RefCounted
const P := preload("res://scripts/net/protocol.gd")
const Codec := preload("res://scripts/net/codec.gd")


func _samples() -> Dictionary:
	return {
		P.Msg.HELLO: {"protocol": 1, "version": 1, "rules": 0xDEADBEEF, "name": "ANDRÉ"},
		P.Msg.WELCOME: {"player_id": 70000, "tick_rate": 90, "snapshot_every": 3},
		P.Msg.CREATE: {"bots": 0, "car": 10, "colour": 3, "flags": 1, "gems": 0},
		P.Msg.JOIN: {"code": "012345", "car": 0, "colour": 0, "gems": 0},
		P.Msg.REJOIN: {"code": "012345", "token": -81985529216486896},
		P.Msg.SET: {"car": 1, "colour": 2, "bots": 0, "state": 1, "loaded": 0},
		P.Msg.START: {},
		P.Msg.LEAVE: {},
		P.Msg.ERROR: {"code": 3, "final": 1},
		P.Msg.PING: {"client_ms": 4294967295},
		P.Msg.PONG: {"client_ms": 5, "server_tick": 123456, "fraction": 255},
		P.Msg.ROOM: {"code": "012345", "bots": 2, "phase": 0, "host_id": 1, "token": 99, "track": "algo_7", "round": 2,
				"members": [{"id": 1, "name": "A", "car": 1, "colour": 2, "bits": 0, "ping": 80, "state": 2, "loaded": 100},
						{"id": 2, "name": "B", "car": 3, "colour": 4, "bits": 1, "ping": 0, "state": 0, "loaded": 5}],
				"cup": [{"id": "algo_7"}, {"id": "algo_8"}], "table": [{"id": 1, "bot": 255, "name": "A", "points": 43}, {"id": 0, "bot": 3, "name": "Cole Turner", "points": 7}]},
		P.Msg.PICK: {"cup": 0, "track": "algo_7"},
		P.Msg.TRACKS: {"url": "https://x/", "rows": [{"id": "algo_7", "name": "Clog Loop", "chip": "TULIPS  ·  AFTERNOON", "style": "flowing",
				"laps": 2, "metres": 2700, "top_sha": "ab", "route_sha": "cd", "offered": 1}]},
	}


func test_round_trip(t) -> void:
	var samples := _samples()
	for type: int in samples:
		var got: Dictionary = Codec.decode(Codec.encode(type, samples[type]))
		var want: Dictionary = samples[type].duplicate()
		want["type"] = type
		t.ok(got == want, "round trip of type %d: %s" % [type, got])


func test_truncated_and_padded(t) -> void:
	var samples := _samples()
	for type: int in samples:
		var full := Codec.encode(type, samples[type])
		for n in full.size():
			t.ok(Codec.decode(full.slice(0, n)).is_empty(), "type %d cut to %d accepted" % [type, n])
		var long := full.duplicate()
		long.append(0)
		t.ok(Codec.decode(long).is_empty(), "type %d with a spare byte accepted" % type)


func test_junk(t) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var bad := 0
	for i in 100000:
		var b := PackedByteArray()
		b.resize(rng.randi_range(0, 40))
		for k in b.size():
			b[k] = rng.randi() & 0xFF
		if not b.is_empty():
			b[0] = rng.randi_range(0, 24)
		var got := Codec.decode(b)
		if not got.is_empty() and got["type"] != b[0]:
			bad += 1
	t.ok(bad == 0, "junk decoded as another type")
