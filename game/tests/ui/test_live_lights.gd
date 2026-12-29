extends RefCounted
## The lamps the road mirrors are the nearest ones.

const LiveLights := preload("res://scripts/world/live_lights.gd")


func test_nearest_lamps_first(t: Object) -> void:
	var lamps := PackedFloat32Array()
	for x: float in [50.0, 3.0, 200.0, 10.0]:
		lamps.append_array([x, 5.0, 0.0, 1.0, 0.6, 0.1])
	t.ok(LiveLights.nearest_lamps(lamps, Vector3.ZERO, 3) == [1, 3, 0], "the three nearest, nearest first")
	t.ok(LiveLights.nearest_lamps(PackedFloat32Array(), Vector3.ZERO, 3).is_empty(), "none by day")
