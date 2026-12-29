extends RefCounted
## RaceSim against the golden runs of the offline driver (tests/golden/): the server drives
## exactly like the game.

const RaceSim := preload("res://scripts/sim/race_sim.gd")
const Script_ := preload("res://tests/golden/script_brain.gd")
const Sim := preload("res://tests/sim/test_sim.gd")
const GRID := [[0.9, 0.0, -1.2], [1.0, 9.0, -0.2], [1.1, 18.0, -1.0]] # as tests/golden/record.gd


func test_golden(t) -> void:
	# the scripted driver extends the game's RivalBrain class: the full game only
	if not FileAccess.file_exists("res://tests/golden/runs/wt_br_1.bin"):
		t.ok(true, "no golden runs here")
		return
	for id: String in ["wt_br_1", "wt_bo_2", "wt_us_2", "wt_it_1", "wt_no_1", "wt_is_2", "wt_ma_1", "wt_jp_1", "wt_au_3", "wt_aq_3"]:
		var data := Sim.track(id)
		var road = data.track
		var sim := RaceSim.new()
		sim.setup(data, GRID.map(func(_g: Array) -> Dictionary: return {"car": 0, "human": false}), 7)
		var start: float = data.pole_s
		for k in GRID.size():
			var pos: Vector3 = road.transform_at_abs(road.wrap_s(start - GRID[k][1]), GRID[k][2]).origin
			var i: int = road.nearest(pos)
			sim.cars[k].s = road.abs_s(i, pos)
			sim.cars[k].lat = road.lateral(i, pos)
			var brain := Script_.new()
			brain.pace = GRID[k][0]
			brain.phase = k * 2.1
			brain.setup(sim.cars[k])
			sim.brains[k] = brain
		var want := FileAccess.get_file_as_bytes("res://tests/golden/runs/%s.bin" % id).to_float32_array()
		var worst := 0.0
		var first := -1
		var at := 0
		for tick in want.size() / (8 * GRID.size()):
			sim.step(PackedInt32Array())
			for st in sim.cars:
				var off := maxf(absf(road.delta_s(st.s, want[at])), maxf(absf(want[at + 1] - st.lat), absf(want[at + 2] - st.v)))
				worst = maxf(worst, off)
				if off > 0.5 and first < 0:
					first = tick
				at += 8
		t.ok(first < 0, "%s leaves the golden run at tick %d (worst %.3f)" % [id, first, worst])
		print("parity %-8s worst %.4f" % [id, worst])
