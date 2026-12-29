extends RefCounted
## Estimates the server's tick from PING/PONG samples (docs/multiplayer/02-netcode.md): the samples
## with the shortest round trips are the least distorted by queueing, so only they are averaged.

const P := preload("res://scripts/net/protocol.gd")
const KEEP := 16

var _samples: Array = [] ## [rtt_ms, offset_ticks]
var rtt_ms := 0.0
var offset := 0.0 ## server tick = local_ms * rate + offset


func add(sent_ms: int, received_ms: int, server_tick: float) -> void:
	var rtt := maf(received_ms - sent_ms)
	var one_way_ticks := rtt * 0.5 * P.TICK_RATE / 1000.0
	_samples.append([rtt, server_tick + one_way_ticks - received_ms * P.TICK_RATE / 1000.0])
	if _samples.size() > KEEP:
		_samples.pop_front()
	var best := _samples.duplicate()
	best.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	best.resize(maxi(1, best.size() / 2))
	var r := 0.0
	var o := 0.0
	for s: Array in best:
		r += s[0]
		o += s[1]
	rtt_ms = r / best.size()
	offset = o / best.size()


static func maf(ms: int) -> float:
	return float(maxi(ms, 0))


func ready() -> bool:
	return _samples.size() >= 5


func server_tick(local_ms: int) -> float:
	return local_ms * P.TICK_RATE / 1000.0 + offset
