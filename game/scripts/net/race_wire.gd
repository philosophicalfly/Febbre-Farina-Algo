extends RefCounted
## The race messages (docs/multiplayer/03-protocol.md): TRACK, TRACK_READY, GRID, RESULTS, INPUT
## and SNAPSHOT. `take` returns {} for anything that is not exactly well formed.

const P := preload("res://scripts/net/protocol.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Bots := preload("res://scripts/sim/bots.gd")

const INPUT_MAX := 12
const DOWN_MAX := 120
const BOTTLES := 2 ## on every road (CarSim.BOTTLES_AT)
const CAR_BYTES := 17
const BUSY_BYTES := 13 ## more for a car that is boosting, drifting, crashing, pushed or leaving the line
const BEHIND := 1000.0 ## metres added to a distance: an open road starts below 0
const TRACK_FILES := {".json": "json_sha", ".bin.gz": "bin_sha", "_top.png": "top_sha", "_route.json": "route_sha"} ## and the field of TRACK with its hash
const F_ROLLING := 1
const F_RIGHT := 2 ## crash side
const F_CRASHING := 4
const F_DRIFTING := 8
const F_HELD := 16
const F_BUSY := 32 ## the second part follows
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
			b.put_u8(msg["bots"])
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
			var runs: Array = [] ## [how many ticks in a row, the controls]
			for f in frames:
				if not runs.is_empty() and runs[-1][1] == f:
					runs[-1][0] += 1
				else:
					runs.append([1, f])
			b.put_u8(runs.size())
			for run: Array in runs:
				b.put_u8(run[0])
				_put_u24(b, run[1])
		P.Msg.SNAPSHOT:
			_put_snapshot(b, msg)
	out.append_array(b.data_array)


## One car as a snapshot carries it.
static func pack_car(st: CarState, frame: int, tick: int) -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	var nitro := clampi(int(roundf(st.nitro_left * P.TICK_RATE)), 0, 65535)
	var busy := st.crash_t >= 0.0 or nitro > 0 or st.launch_left > 0 or st.safe_until > tick or st.slip > 0.0 or st.drift_t > 0.0 \
			or st.drift_from > 0.0 or absf(st.shove) > 0.005 or st.rev > 0.0 or st.spin_left > 0.0
	_put_u24(b, clampi(int(roundf((st.s + BEHIND) * 100.0)), 0, 0xFFFFFF))
	b.put_16(clampi(int(roundf(st.lat * 100.0)), -32768, 32767))
	b.put_u16(clampi(int(roundf(st.v * 100.0)), 0, 65535))
	b.put_8(int(roundf(clampf(st.steer, -1.0, 1.0) * 127.0)))
	b.put_16(clampi(int(roundf(rad_to_deg(st.yaw) * 100.0)), -32768, 32767))
	b.put_u8((F_ROLLING if st.rolling else 0) | (F_RIGHT if st.crash_side > 0.0 else 0) \
			| (F_CRASHING if st.crash_t >= 0.0 else 0) | (F_DRIFTING if st.drifting else 0) \
			| (F_HELD if st.held else 0) | (F_BUSY if busy else 0) \
			| (F_SLIP_LEFT if st.slip_side < 0.0 else 0) | (F_SLIP_RIGHT if st.slip_side > 0.0 else 0))
	b.put_u8(clampi(st.nitro, 0, 255))
	b.put_u16(clampi(int(roundf(st.top_mult * 10000.0)), 0, 65535)) # a rival's cap moves
	_put_u24(b, frame)
	if busy:
		b.put_16(clampi(int(roundf(st.shove * 100.0)), -32768, 32767))
		b.put_u8(clampi(int(roundf(maxf(st.crash_t, 0.0) * 255.0)), 0, 255))
		b.put_u16(nitro)
		b.put_u8(clampi(st.safe_until - tick, 0, 255))
		b.put_u16(clampi(st.launch_left, 0, 65535))
		b.put_u8(clampi(int(roundf(st.drift_t * P.TICK_RATE)), 0, 255))
		b.put_u8(clampi(int(roundf(st.slip * 255.0)), 0, 255))
		b.put_u8(clampi(int(roundf(st.drift_from * 2.0)), 0, 255)) # to 0.5 m/s
		b.put_u8(clampi(int(roundf(st.rev / 40.0)), 0, 255)) # to 40 rpm
		b.put_u8(clampi(int(roundf(st.spin_left * P.TICK_RATE)), 0, 255))
	return b.data_array


## "cars": by slot, each as pack_car gives it, or null for one this player is not told about now.
static func _put_snapshot(b: StreamPeerBuffer, msg: Dictionary) -> void:
	b.put_u32(msg["tick"])
	b.put_8(clampi(msg["margin"], -127, 127))
	b.put_u16(msg["finished"])
	var cars: Array = msg["cars"]
	var told := 0
	for i in cars.size():
		told |= 1 << i if cars[i] != null else 0
	b.put_u8(cars.size())
	b.put_u16(told)
	for car: Variant in cars:
		if car != null:
			b.put_data(car)
	for away: float in msg["bottles"]: # s until each is back for this player
		b.put_u16(clampi(int(roundf(away * P.TICK_RATE)), 0, 65535))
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
			ok = _left(b, 19)
			if ok:
				msg["t0"] = b.get_u32()
				msg["go"] = b.get_u32()
				msg["seed"] = b.get_u64()
				msg["laps"] = b.get_u8()
				msg["bots"] = b.get_u8()
				var n := b.get_u8()
				ok = n >= 1 and n <= P.MAX_PLAYERS and msg["bots"] < Bots.LEVELS.size()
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
					if r["car"] >= P.CARS or not _take_str(b, r, "name", false):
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
				ok = n >= 1 and n <= INPUT_MAX and _left(b, n * 4)
				var frames := PackedInt32Array()
				for i in (n if ok else 0):
					var many := b.get_u8()
					var f := _take_u24(b)
					ok = ok and many >= 1 and frames.size() + many <= INPUT_MAX
					for k in (many if ok else 0):
						frames.append(f)
				msg["frames"] = frames
		P.Msg.SNAPSHOT:
			ok = _take_snapshot(b, msg)
	if not ok or b.get_position() != data.size():
		return {}
	return msg


static func _take_snapshot(b: StreamPeerBuffer, msg: Dictionary) -> bool:
	if not _left(b, 10):
		return false
	msg["tick"] = b.get_u32()
	msg["margin"] = b.get_8()
	msg["finished"] = b.get_u16()
	var n := b.get_u8()
	var told := b.get_u16()
	if n < 1 or n > P.MAX_PLAYERS or told >> n != 0:
		return false
	var cars: Array = []
	var frames := PackedInt32Array()
	frames.resize(n)
	for i in n:
		cars.append(null)
		if told & (1 << i):
			if not _left(b, CAR_BYTES):
				return false
			cars[i] = _take_car(b, msg["tick"], i, frames)
			if cars[i] == null:
				return false
	msg["cars"] = cars
	msg["frames"] = frames
	if not _left(b, BOTTLES * 2 + 1):
		return false
	msg["bottles"] = []
	for k in BOTTLES:
		msg["bottles"].append(b.get_u16() / float(P.TICK_RATE))
	var down_count := b.get_u8()
	if down_count > DOWN_MAX or not _left(b, down_count * 4):
		return false
	var down: Array = []
	for i in down_count:
		down.append([b.get_u16(), b.get_u16()])
	msg["down"] = down
	return true


## What pack_car wrote, its controls into `frames`; null when it is cut short.
static func _take_car(b: StreamPeerBuffer, tick: int, slot: int, frames: PackedInt32Array) -> CarState:
	var st := CarState.new()
	st.s = _take_u24(b) / 100.0 - BEHIND
	st.lat = b.get_16() / 100.0
	st.v = b.get_u16() / 100.0
	st.steer = clampf(b.get_8() / 127.0, -1.0, 1.0)
	st.yaw = deg_to_rad(b.get_16() / 100.0)
	var flags := b.get_u8()
	st.rolling = flags & F_ROLLING != 0
	st.crash_side = 1.0 if flags & F_RIGHT else -1.0
	st.drifting = flags & F_DRIFTING != 0
	st.held = flags & F_HELD != 0
	st.slip_side = -1.0 if flags & F_SLIP_LEFT else (1.0 if flags & F_SLIP_RIGHT else 0.0)
	# while drifting the slide is on the side the drift is locked to
	st.drift_dir = st.slip_side if st.drifting else 0.0
	st.nitro = b.get_u8()
	st.top_mult = b.get_u16() / 10000.0
	frames[slot] = _take_u24(b)
	if not flags & F_BUSY:
		return st
	if not _left(b, BUSY_BYTES):
		return null
	st.shove = b.get_16() / 100.0
	var crash := b.get_u8() / 255.0
	st.crash_t = crash if flags & F_CRASHING else -1.0
	st.nitro_left = b.get_u16() / float(P.TICK_RATE)
	var safe := b.get_u8()
	st.safe_until = tick + safe if safe > 0 else 0
	st.launch_left = b.get_u16()
	st.drift_t = b.get_u8() / float(P.TICK_RATE)
	st.slip = b.get_u8() / 255.0
	st.drift_from = b.get_u8() / 2.0
	st.rev = b.get_u8() * 40.0
	st.spin_left = b.get_u8() / float(P.TICK_RATE)
	return st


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


## Ids, addresses and hashes are plain ASCII, anything else is refused; only names have accents.
static func _take_str(b: StreamPeerBuffer, msg: Dictionary, key: String, plain := true) -> bool:
	if not _left(b, 1):
		return false
	var n := b.get_u8()
	if n > 200 or not _left(b, n):
		return false
	var raw: PackedByteArray = b.get_data(n)[1] if n > 0 else PackedByteArray()
	for c in raw:
		if c < 32 or plain and c > 126:
			return false
	if not valid_utf8(raw):
		return false
	msg[key] = raw.get_string_from_utf8()
	return true


## Checked by hand so that junk from the network does not fill the log with engine errors.
static func valid_utf8(b: PackedByteArray) -> bool:
	var i := 0
	while i < b.size():
		var c := b[i]
		var more := 0 if c > 0 and c < 0x80 else (1 if c >= 0xC2 and c < 0xE0 else (2 if c >= 0xE0 and c < 0xF0 else (3 if c >= 0xF0 and c < 0xF5 else -1)))
		if more < 0 or i + more >= b.size():
			return false
		for k in more:
			if b[i + 1 + k] & 0xC0 != 0x80:
				return false
		if (c == 0xE0 and b[i + 1] < 0xA0) or (c == 0xED and b[i + 1] > 0x9F) or (c == 0xF0 and b[i + 1] < 0x90) or (c == 0xF4 and b[i + 1] > 0x8F):
			return false
		i += more + 1
	return true
