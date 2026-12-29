extends SceneTree
## What the simulation costs here: microseconds per car step with bots (server) and replaying
## packed controls with a save and restore (client prediction).

const S := preload("res://tests/sim/test_sim.gd")


func _initialize() -> void:
	var none := PackedInt32Array()
	var sim: RefCounted = S.bot_race("wt_br_1", 16, 3, 9)
	for i in 900:
		sim.step(none)
	var ticks := 3000
	var t0 := Time.get_ticks_usec()
	for i in ticks:
		sim.step(none)
	var server := (Time.get_ticks_usec() - t0) / float(ticks)
	var frames: PackedInt32Array = sim.last_frames.duplicate()
	sim.brains.fill(null)
	sim.rules = null
	var saved: Dictionary = sim.save()
	var rounds := 200
	t0 = Time.get_ticks_usec()
	for k in rounds:
		sim.restore(saved)
		for i in 22:
			sim.step(frames)
	var replay := (Time.get_ticks_usec() - t0) / float(rounds)
	t0 = Time.get_ticks_usec()
	for k in rounds:
		sim.save()
	var save := (Time.get_ticks_usec() - t0) / float(rounds)
	print("server: %.0f us a tick for 16 bot cars (%.1f us a car)" % [server, server / 16.0])
	print("client: %.0f us to restore and replay 22 ticks of 16 cars (%.1f us a car step); save %.0f us" % [replay, replay / 352.0, save])
	quit()
