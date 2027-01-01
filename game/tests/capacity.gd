extends SceneTree
## How many full rooms one core carries: races of 16 cars (half players, half bots) added one at
## a time until the 99th percentile of the time to step them all passes the limit.
##   godot --headless --path <tree> -s res://tests/capacity.gd -- [--limit-ms 8]

const Race := preload("res://server/race.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var at := args.find("--limit-ms")
	var limit := float(args[at + 1]) if at >= 0 else 8.0
	var data := TrackData.load_world("wt_br_1")
	var races: Array = []
	var sent := [0]
	var send := func(_id: int, bytes: PackedByteArray) -> void: sent[0] += bytes.size()
	for rooms in range(1, 65):
		var humans: Array = []
		for i in 8:
			humans.append({"id": i + 1, "name": "P%d" % i, "car": i, "colour": 0})
		var race := Race.new()
		race.setup(data, humans, "normal", 9, rooms, 0, 0)
		for h: Dictionary in humans:
			race.built(h["id"]) # else the cars are held for 20 s, which costs nothing
		races.append(race)
		var from: int = races[0].sim.tick
		var times := PackedInt32Array()
		# past the countdown, then one second of racing
		for r: Race in races:
			while r.sim.tick < from:
				r.advance(r.sim.tick + 1, send)
			if rooms == 1:
				while r.sim.tick < 700:
					r.advance(r.sim.tick + 1, send)
		var now: int = races[0].sim.tick
		while race.sim.tick < now:
			race.advance(race.sim.tick + 1, send)
		for step in 180:
			var started := Time.get_ticks_usec()
			for r: Race in races:
				r.advance(r.sim.tick + 1, send)
			times.append(Time.get_ticks_usec() - started)
		times.sort()
		var p99 := times[int(times.size() * 0.99)] / 1000.0
		var mean := 0.0
		for us in times:
			mean += us / 1000.0 / times.size()
		print("rooms %2d  tick mean %.2f ms  p99 %.2f ms" % [rooms, mean, p99])
		if p99 > limit:
			print("capacity: %d full rooms a core at p99 <= %.0f ms" % [rooms - 1, limit])
			break
	quit()
