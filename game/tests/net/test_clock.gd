extends RefCounted
const ClockSync := preload("res://scripts/net/clock_sync.gd")


## A server 5000 ticks ahead, 80 ms round trip, random queueing on either leg.
func test_estimate_under_jitter(t) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var sync := ClockSync.new()
	var local := 1000
	for i in 40:
		var up := 40 + rng.randi_range(0, 30)
		var down := 40 + rng.randi_range(0, 30)
		sync.add(local, local + up + down, 5000.0 + (local + up) * 0.09)
		local += 100
	var error := absf(sync.server_tick(local) - (5000.0 + local * 0.09))
	t.ok(sync.ready(), "ready")
	t.ok(error < 1.0, "tick error %.2f" % error)
	t.ok(sync.rtt_ms > 80.0 and sync.rtt_ms < 120.0, "rtt %.1f" % sync.rtt_ms)
