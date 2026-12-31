extends RefCounted
## Binary messages (docs/multiplayer/03-protocol.md). `decode` returns {} for anything that is not
## exactly a well-formed message; it never trusts a length or a value it has not checked.

const P := preload("res://scripts/net/protocol.gd")
const Race := preload("res://scripts/net/race_wire.gd")

## Field types: u8 u16 u32 u64 str code.
const LAYOUT := {
	P.Msg.HELLO: [["protocol", "u16"], ["rules", "u32"], ["name", "str"]],
	P.Msg.WELCOME: [["player_id", "u32"], ["tick_rate", "u16"], ["snapshot_every", "u16"]],
	P.Msg.CREATE: [["max", "u8"], ["car", "u8"], ["colour", "u8"], ["flags", "u8"]],
	P.Msg.JOIN: [["code", "str"], ["car", "u8"], ["colour", "u8"]],
	P.Msg.REJOIN: [["code", "str"], ["token", "u64"]],
	P.Msg.SET: [["car", "u8"], ["colour", "u8"], ["max", "u8"], ["flags", "u8"], ["state", "u8"], ["loaded", "u8"]],
	P.Msg.PICK: [["cup", "u8"], ["track", "str"]],
	P.Msg.START: [],
	P.Msg.LEAVE: [],
	P.Msg.BUILT: [],
	P.Msg.GO: [["go", "u32"]],
	P.Msg.MOVE: [["shard", "u8"]],
	P.Msg.ERROR: [["code", "u8"], ["final", "u8"]],
	P.Msg.PING: [["client_ms", "u32"]],
	P.Msg.PONG: [["client_ms", "u32"], ["server_tick", "u32"], ["fraction", "u8"]],
}
const ROOM_HEAD := [["code", "str"], ["max", "u8"], ["flags", "u8"], ["phase", "u8"], ["host_id", "u32"], ["token", "u64"],
		["track", "str"], ["round", "u8"]]
const MEMBER := [["id", "u32"], ["name", "str"], ["car", "u8"], ["colour", "u8"], ["bits", "u8"], ["ping", "u16"],
		["state", "u8"], ["loaded", "u8"]]
const CUP_TRACK := [["id", "str"]]
const STANDING := [["id", "u32"], ["bot", "u8"], ["name", "str"], ["points", "u16"]]
const TRACK_ROW := [["id", "str"], ["name", "str"], ["chip", "str"], ["style", "str"], ["laps", "u8"], ["metres", "u16"],
		["top_sha", "str"], ["route_sha", "str"], ["offered", "u8"]]
## The messages with lists: [the fields before them, [name of the list, its fields, most rows]...].
const LISTS := {
	P.Msg.ROOM: [ROOM_HEAD, ["members", MEMBER, P.MAX_PLAYERS], ["cup", CUP_TRACK, P.CUP_RACES], ["table", STANDING, P.MAX_PLAYERS]],
	P.Msg.TRACKS: [[["url", "str"]], ["rows", TRACK_ROW, TRACKS_MAX]],
}
## What a client may send; anything else is refused before it is even decoded.
const FROM_CLIENT: Array[int] = [P.Msg.HELLO, P.Msg.CREATE, P.Msg.JOIN, P.Msg.REJOIN, P.Msg.SET, P.Msg.PICK, P.Msg.START, P.Msg.LEAVE,
		P.Msg.TRACK_READY, P.Msg.BUILT, P.Msg.INPUT, P.Msg.PING]
const TRACKS_MAX := 40
const SIZE := {"u8": 1, "u16": 2, "u32": 4, "u64": 8}
const STR_MAX_BYTES := 64


static func encode(type: int, msg: Dictionary = {}) -> PackedByteArray:
	var out := PackedByteArray([type])
	if Race.handles(type):
		Race.put(out, type, msg)
	elif LISTS.has(type):
		_put(out, LISTS[type][0], msg)
		for list: Array in LISTS[type].slice(1):
			var rows: Array = msg[list[0]]
			out.append(rows.size())
			for row: Dictionary in rows:
				_put(out, list[1], row)
	else:
		_put(out, LAYOUT[type], msg)
	return out


static func decode(data: PackedByteArray) -> Dictionary:
	if data.is_empty():
		return {}
	var type := data[0]
	var at := [1]
	var msg := {}
	if Race.handles(type):
		msg = Race.take(data, type)
		if not msg.is_empty():
			msg["type"] = type
		return msg
	if LISTS.has(type):
		if not _take(data, at, LISTS[type][0], msg):
			return {}
		for list: Array in LISTS[type].slice(1):
			if at[0] >= data.size() or data[at[0]] > list[2]:
				return {}
			var rows: Array = []
			var count := data[at[0]]
			at[0] += 1
			for i in count:
				var row := {}
				if not _take(data, at, list[1], row):
					return {}
				rows.append(row)
			msg[list[0]] = rows
	elif not LAYOUT.has(type) or not _take(data, at, LAYOUT[type], msg):
		return {}
	if at[0] != data.size():
		return {}
	msg["type"] = type
	return msg


static func _put(out: PackedByteArray, layout: Array, msg: Dictionary) -> void:
	for f: Array in layout:
		var kind: String = f[1]
		if kind == "str":
			var b := str(msg[f[0]]).to_utf8_buffer().slice(0, STR_MAX_BYTES)
			out.append(b.size())
			out.append_array(b)
			continue
		var o := out.size()
		out.resize(o + SIZE[kind])
		match kind:
			"u8": out.encode_u8(o, int(msg[f[0]]))
			"u16": out.encode_u16(o, int(msg[f[0]]))
			"u32": out.encode_u32(o, int(msg[f[0]]))
			"u64": out.encode_u64(o, int(msg[f[0]]))


static func _take(data: PackedByteArray, at: Array, layout: Array, msg: Dictionary) -> bool:
	for f: Array in layout:
		var kind: String = f[1]
		var o: int = at[0]
		if kind == "str":
			if o >= data.size() or data[o] > STR_MAX_BYTES or o + 1 + data[o] > data.size():
				return false
			var raw := data.slice(o + 1, o + 1 + data[o])
			if not _valid_utf8(raw):
				return false
			msg[f[0]] = raw.get_string_from_utf8()
			at[0] = o + 1 + data[o]
			continue
		if o + SIZE[kind] > data.size():
			return false
		match kind:
			"u8": msg[f[0]] = data.decode_u8(o)
			"u16": msg[f[0]] = data.decode_u16(o)
			"u32": msg[f[0]] = data.decode_u32(o)
			"u64": msg[f[0]] = data.decode_u64(o)
		at[0] = o + SIZE[kind]
	return true


## Checked by hand so that junk from the network does not fill the log with engine errors.
static func _valid_utf8(b: PackedByteArray) -> bool:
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
