extends RefCounted
## Laps, checkpoints, finish and running order from the cars' distance along the road, with no
## nodes: the server's judge (offline, RaceField does the same from the cars on screen).

class Entry:
	var dist := 0.0 ## metres from the start line, unwrapped over the laps (negative on the grid)
	var last_p := 0.0
	var next_cp := 0
	var laps_done := 0
	var lap_start := 0 ## tick
	var best_lap := 0 ## ticks
	var sector_start := 0 ## tick
	var best_sectors := {} ## sector -> ticks
	var finished := false
	var finish_time := 0 ## ticks after GO

var length := 1.0
var start_s := 0.0
var checkpoints := PackedFloat32Array()
var laps := 2
var closed := true ## a loop; else a road from a start to a finish, driven once
var entries: Array = []
var finishers := 0


func setup(data: RefCounted, lap_count: int, cars: Array) -> void:
	length = data.track.length
	start_s = data.track.start_s
	checkpoints = data.checkpoints
	closed = data.track.closed
	laps = lap_count if closed else 1
	entries.clear()
	finishers = 0
	for st: RefCounted in cars:
		var e := Entry.new()
		e.last_p = _run(st.s)
		e.dist = e.last_p - length if closed and e.last_p > length * 0.5 else e.last_p
		entries.append(e)


## Metres from the start line: wraps each lap on a loop, negative behind the line on an open road.
func _run(s: float) -> float:
	return fposmod(s - start_s, length) if closed else s - start_s


## After the cars have moved; `since_go` is in ticks. Appends ["lap", slot, laps] and
## ["finish", slot, ticks] to `events`.
func advance(cars: Array, since_go: int, events: Array) -> void:
	for i in cars.size():
		var e: Entry = entries[i]
		var p := _run(cars[i].s)
		var before := e.dist
		e.dist += wrapf(p - e.last_p, -length * 0.5, length * 0.5) if closed else p - e.last_p
		e.last_p = p
		if e.finished or e.dist <= before:
			continue
		# the race's first sector is timed from the start line: the back of the grid has further to go
		if before < 0.0 and e.dist >= 0.0 and e.laps_done == 0 and e.next_cp == 0:
			e.sector_start = since_go
		while not e.finished and e.dist >= e.laps_done * length + checkpoints[e.next_cp]:
			var took := since_go - e.sector_start
			e.sector_start = since_go
			e.best_sectors[e.next_cp] = mini(e.best_sectors.get(e.next_cp, took), took)
			e.next_cp += 1
			if e.next_cp < checkpoints.size():
				continue
			e.next_cp = 0
			e.laps_done += 1
			var lap := since_go - e.lap_start
			e.lap_start = since_go
			if e.best_lap == 0 or lap < e.best_lap:
				e.best_lap = lap
			events.append(["lap", i, e.laps_done])
			if e.laps_done >= laps:
				e.finished = true
				e.finish_time = since_go
				finishers += 1
				events.append(["finish", i, since_go])


## The sectors in which the car in `slot` holds the best time of the race: a bit each.
func purples(slot: int) -> int:
	var mine: Dictionary = entries[slot].best_sectors
	var held := 0
	for k: int in mine:
		if entries.all(func(e: Entry) -> bool: return e.best_sectors.get(k, mine[k]) >= mine[k]):
			held |= 1 << k
	return held


## Slots in running order: the finished by time, the others by distance.
func order() -> Array:
	var slots := range(entries.size())
	slots.sort_custom(func(a: int, b: int) -> bool:
		var x: Entry = entries[a]
		var y: Entry = entries[b]
		if x.finished != y.finished:
			return x.finished
		if x.finished and x.finish_time != y.finish_time:
			return x.finish_time < y.finish_time
		if not x.finished and x.dist != y.dist:
			return x.dist > y.dist
		return a < b)
	return slots
