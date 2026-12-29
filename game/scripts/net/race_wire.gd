extends RefCounted
## The race messages (docs/multiplayer/03-protocol.md): TRACK, TRACK_READY, GRID, RESULTS, INPUT
## and SNAPSHOT. `take` returns {} for anything that is not exactly well formed.

const P := preload("res://scripts/net/protocol.gd")
const CarState := preload("res://scripts/sim/car_state.gd")

const INPUT_MAX := 12
const DOWN_MAX := 120
const BOTTLES := 2 ## on every road (CarSim.BOTTLES_AT)
const CAR_BYTES := 30
const BEHIND := 1000.0 ## metres added to a distance: an open road starts below 0
const TRACK_FILES := {".json": "json_sha", ".bin.gz": "bin_sha", "_top.png": "top_sha", "_route.json": "route_sha"} ## and the field of TRACK with its hash
const F_ROLLING := 1
const F_RIGHT := 2 ## crash side
const F_CRASHING := 4
const F_DRIFTING := 8
const F_HELD := 16
const F_FINISHED := 32
const F_SLIP_LEFT := 64 ## which side the car is sliding towards
const F_SLIP_RIGHT := 128


static func handles(type: int) -> bool:
	return type in [P.Msg.TRACK, P.Msg.TRACK_READY, P.Msg.GRID, P.Msg.RESULTS, P.Msg.INPUT, P.Msg.SNAPSHOT]


static func put(out: PackedByteArray, type: int, msg: Dictionary) -> void:
	var b := StreamPeerBuffer.new()
	match type:
		P.Msg.TRACK:
			for key: String in ["id", "url"] + TRACK_FILES.values():
				_put_str(b, msg.get(key, ""))
			b.put_u32(msg.get("bytes", 0))
		P.Msg.TRACK_READY:
			_put_str(b, msg["id"])
			b.put_u8(msg["ok"])
		P.Msg.GRID:
			b.put_u32(msg["t0"])
			b.put_u32(msg["go"])
			b.put_u64(msg["seed"])
			b.put_u8(msg["laps"])
			b.put_u8(msg["rows"].size())
			for r: Dictionary in msg["rows"]:
				b.put_u32(r["id"])
				b.put_u8(r["car"])
				b.put_u8(r["colour"])
				b.put_u8(r["bot"])
				_put_str(b, r["name"])
		P.Msg.RESULTS:
			b.put_u8(msg["rows"].size())
			for r: Dictionary in msg["rows"]:
				b.put_u8(r["slot"])
				b.put_u32(r["time_ms"])
				b.put_u32(r["best_ms"])
				b.put_u8(r["laps"])
				b.put_u8(r["flags"])
		P.Msg.INPUT:
			b.put_u32(msg["tick"])
			var frames: PackedInt32Array = msg["frames"]
			b.put_u8(frames.size())
			for f in frames:
				_put_u24(b, f)
		P.Msg.SNAPSHOT:
			_put_snapshot(b, msg)
	out.append_array(b.data_array)


static func _put_snapshot(b: StreamPeerBuffer, msg: Dictionary) -> void:
	var tick: int = msg["tick"]
	b.put_u32(tick)
	b.put_8(clampi(msg["margin"], -127, 127))
	var cars: Array = msg["cars"]
	b.put_u8(cars.size())
	for i in cars.size():
		var st: CarState = cars[i]
		_put_u24(b, clampi(int(roundf((st.s + BEHIND) * 100.0)), 0, 0xFFFFFF))
		b.put_16(clampi(int(roundf(st.lat * 100.0)), -32768, 32767))
		b.put_u16(clampi(int(roundf(st.v * 100.0)), 0, 65535))
		b.put_8(int(roundf(clampf(st.steer, -1.0, 1.0) * 127.0)))
		b.put_16(clampi(int(roundf(rad_to_deg(st.yaw) * 100.0)), -32768, 32767))
		b.put_16(clampi(int(roundf(st.shove * 100.0)), -32768, 32767))
		var flags := (F_ROLLING if st.rolling else 0) | (F_RIGHT if st.crash_side > 0.0 else 0) \
				| (F_CRASHING if st.crash_t >= 0.0 else 0) | (F_DRIFTING if st.drifting else 0) \
				| (F_HELD if st.held else 0) | (F_FINISHED if msg["finished"] & (1 << i) else 0) \
				| (F_SLIP_LEFT if st.slip_side < 0.0 else 0) | (F_SLIP_RIGHT if st.slip_side > 0.0 else 0)
		b.put_u8(flags)
		b.put_u8(clampi(int(roundf(maxf(st.crash_t, 0.0) * 255.0)), 0, 255))
		b.put_u8(clampi(st.nitro, 0, 255))
		b.put_u16(clampi(int(roundf(st.nitro_left * P.TICK_RATE)), 0, 65535))
		b.put_u8(clampi(st.safe_until - tick, 0, 255))
		b.put_u16(clampi(st.launch_left, 0, 65535))
		b.put_u8(clampi(int(roundf(st.drift_t * P.TICK_RATE)), 0, 255))
		b.put_u8(clampi(int(roundf(st.slip * 255.0)), 0, 255))
		b.put_u16(clampi(int(roundf(st.top_mult * 10000.0)), 0, 65535)) # a rival's cap moves
		b.put_u8(clampi(int(roundf(st.drift_from * 2.0)), 0, 255)) # to 0.5 m/s
		b.put_u8(clampi(int(roundf(st.rev / 40.0)), 0, 255)) # to 40 rpm
		b.put_u8(clampi(int(roundf(st.spin_left * P.TICK_RATE)), 0, 255))
		_put_u24(b, msg["frames"][i])
	var taken: Array = [] ## [slot * BOTTLES + bottle, ticks until it is back for that driver]
	for i in cars.size():
		for k in BOTTLES:
			var away: float = (cars[i] as CarState).bottles_away[k]
			if away > 0.0:
				taken.append([i * BOTTLES + k, int(roundf(away * P.TICK_RATE))])
	b.put_u8(taken.size())
	for one: Array in taken:
		b.put_u8(one[0])
		b.put_u16(clampi(one[1], 0, 65535))
	var down: Array = msg["down"] ## [obstacle, ticks left]
	var n := mini(down.size(), DOWN_MAX)
	b.put_u8(n)
	for k in n:
		b.put_u16(down[k][0])
		b.put_u16(clampi(down[k][1], 0, 65535))


static func take(data: PackedByteArray, type: int) -> Dictionary:
	var b := StreamPeerBuffer.new()
	b.data_array = data
	b.seek(1)
	var msg := {}
	var ok := true
	match type:
		P.Msg.TRACK:
			for key: String in ["id", "url"] + TRACK_FILES.values():
				ok = ok and _take_str(b, msg, key)
			ok = ok and _left(b, 4)
			if ok:
				msg["bytes"] = b.get_u32()
		P.Msg.TRACK_READY:
			ok = _take_str(b, msg, "id") and _left(b, 1)
			if ok:
				msg["ok"] = b.get_u8()
		P.Msg.GRID:
			ok = _left(b, 18)
			if ok:
				msg["t0"] = b.get_u32()
				msg["go"] = b.get_u32()
				msg["seed"] = b.get_u64()
				msg["laps"] = b.get_u8()
				var n := b.get_u8()
				ok = n >= 1 and n <= P.MAX_PLAYERS
				var rows: Array = []
				for i in (n if ok else 0):
					var r := {}
					if not _left(b, 7):
						ok = false
						break
					r["id"] = b.get_u32()
					r["car"] = b.get_u8()
					r["colour"] = b.get_u8()
					r["bot"] = b.get_u8()
					if r["car"] >= P.CARS or not _take_str(b, r, "name"):
						ok = false
						break
					rows.append(r)
				msg["rows"] = rows
		P.Msg.RESULTS:
			ok = _left(b, 1)
			if ok:
				var n := b.get_u8()
				ok = n <= P.MAX_PLAYERS and _left(b, n * 11)
				var rows: Array = []
				for i in (n if ok else 0):
					rows.append({"slot": b.get_u8(), "time_ms": b.get_u32(), "best_ms": b.get_u32(), "laps": b.get_u8(), "flags": b.get_u8()})
				msg["rows"] = rows
		P.Msg.INPUT:
			ok = _left(b, 5)
			if ok:
				msg["tick"] = b.get_u32()
				var n := b.get_u8()
				ok = n >= 1 and n <= INPUT_MAX and _left(b, n * 3)
				var frames := PackedInt32Array()
				for i in (n if ok else 0):
					frames.append(_take_u24(b))
				msg["frames"] = frames
		P.Msg.SNAPSHOT:
			ok = _take_snapshot(b, msg)
	if not ok or b.get_position() != data.size():
		return {}
	return msg


static func _take_snapshot(b: StreamPeerBuffer, msg: Dictionary) -> bool:
	if not _left(b, 6):
		return false
	var tick := b.get_u32()
	msg["tick"] = tick
	msg["margin"] = b.get_8()
	var n := b.get_u8()
	if n < 1 or n > P.MAX_PLAYERS or not _left(b, n * CAR_BYTES):
		return false
	var cars: Array = []
	var frames := PackedInt32Array()
	var finished := 0
	for i in n:
		var st := CarState.new()
		st.s = _take_u24(b) / 100.0 - BEHIND
		st.lat = b.get_16() / 100.0
		st.v = b.get_u16() / 100.0
		st.steer = clampf(b.get_8() / 127.0, -1.0, 1.0)
		st.yaw = deg_to_rad(b.get_16() / 100.0)
		st.shove = b.get_16() / 100.0
		var flags := b.get_u8()
		st.rolling = flags & F_ROLLING != 0
		st.crash_side = 1.0 if flags & F_RIGHT else -1.0
		st.drifting = flags & F_DRIFTING != 0
		st.held = flags & F_HELD != 0
		if flags & F_FINISHED:
			finished |= 1 << i
		var crash := b.get_u8() / 255.0
		st.crash_t = crash if flags & F_CRASHING else -1.0
		st.nitro = b.get_u8()
		st.nitro_left = b.get_u16() / float(P.TICK_RATE)
		var safe := b.get_u8()
		st.safe_until = tick + safe if safe > 0 else 0
		st.launch_left = b.get_u16()
		st.drift_t = b.get_u8() / float(P.TICK_RATE)
		st.slip = b.get_u8() / 255.0
		st.slip_side = -1.0 if flags & F_SLIP_LEFT else (1.0 if flags & F_SLIP_RIGHT else 0.0)
		# while drifting the slide is on the side the drift is locked to
		st.drift_dir = st.slip_side if st.drifting else 0.0
		st.top_mult = b.get_u16() / 10000.0
		st.drift_from = b.get_u8() / 2.0
		st.rev = b.get_u8() * 40.0
		st.spin_left = b.get_u8() / float(P.TICK_RATE)
		frames.append(_take_u24(b))
		cars.append(st)
	msg["cars"] = cars
	msg["frames"] = frames
	msg["finished"] = finished
	if not _left(b, 1):
		return false
	var taken := b.get_u8()
	if taken > n * BOTTLES or not _left(b, taken * 3 + 1):
		return false
	for i in taken:
		var which := b.get_u8()
		if which >= n * BOTTLES:
			return false
		(cars[which / BOTTLES] as CarState).bottles_away[which % BOTTLES] = b.get_u16() / float(P.TICK_RATE)
	var down_count := b.get_u8()
	if down_count > DOWN_MAX or not _left(b, down_count * 4):
		return false
	var down: Array = []
	for i in down_count:
		down.append([b.get_u16(), b.get_u16()])
	msg["down"] = down
	return true


static func _left(b: StreamPeerBuffer, n: int) -> bool:
	return b.get_position() + n <= b.get_size()


static func _put_u24(b: StreamPeerBuffer, v: int) -> void:
	b.put_u16(v & 0xFFFF)
	b.put_u8((v >> 16) & 0xFF)


static func _take_u24(b: StreamPeerBuffer) -> int:
	var low := b.get_u16()
	return low | (b.get_u8() << 16)


static func _put_str(b: StreamPeerBuffer, text: String) -> void:
	var raw := text.to_utf8_buffer().slice(0, 200)
	b.put_u8(raw.size())
	if not raw.is_empty():
		b.put_data(raw)


## Names, ids, addresses and hashes are plain ASCII here; anything else is refused.
static func _take_str(b: StreamPeerBuffer, msg: Dictionary, key: String) -> bool:
	if not _left(b, 1):
		return false
	var n := b.get_u8()
	if n > 200 or not _left(b, n):
		return false
	var raw: PackedByteArray = b.get_data(n)[1] if n > 0 else PackedByteArray()
	for c in raw:
		if c < 32 or c > 126:
			return false
	msg[key] = raw.get_string_from_ascii()
	return true
