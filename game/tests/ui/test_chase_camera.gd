extends RefCounted
## The race camera: a touch of the steering must not swing the horizon, a curve must.

const STEP := 1.0 / 60.0


## A road of 2 m samples whose heading at `s` metres is `heading` (radians).
func _road(heading: Callable) -> Track:
	var rows := PackedFloat32Array()
	var at := Vector3.ZERO
	for i in 600:
		var h: float = heading.call(i * 2.0)
		var way := Vector3(sin(h), 0.0, -cos(h))
		rows.append_array([at.x, 0.0, at.z, way.x, way.z, 9.0, 0.0, 0.0, i * 2.0, 0.0])
		at += way * 2.0
	var track := Track.new()
	track.setup(rows, {"length": 1198.0, "start_s": 0.0, "surfaces": ["tarmac"]}, false)
	return track


## The camera's heading minus the road's, frame by frame, for a car at `speed` that points `wobble`
## (radians, of the time) off the road.
func _follow(track: Track, speed: float, wobble: Callable, seconds: float) -> PackedFloat32Array:
	var camera := ChaseCamera.new()
	camera.road = track
	camera.look_back_held = func() -> bool: return false
	var car := RigidBody3D.new()
	var out := PackedFloat32Array()
	var s := 20.0
	for k in int(seconds / STEP):
		s += speed * STEP
		var here := track.position_at_abs(s)
		var way := (track.position_at_abs(s + 2.0) - here).normalized()
		var nose := way.rotated(Vector3.UP, wobble.call(k * STEP))
		var xf := Transform3D(Basis.looking_at(nose, Vector3.UP), here)
		var look := -camera._chase(car, xf, nose * speed, speed, STEP).basis.z
		camera._needs_snap = false
		out.append(Vector2(way.x, way.z).angle_to(Vector2(look.x, look.z)))
	camera.free()
	car.free()
	return out


func _widest(angles: PackedFloat32Array) -> float:
	var most := 0.0
	for a in angles.slice(30):
		most = maxf(most, absf(a))
	return rad_to_deg(most)


func test_a_touch_of_steering_leaves_the_horizon(t) -> void:
	var straight := _road(func(_s: float) -> float: return 0.0)
	var weave := func(time: float) -> float: return deg_to_rad(6.0) * sin(time * TAU * 0.8)
	var swing := _widest(_follow(straight, 45.0, weave, 6.0))
	t.ok(swing < 2.0, "a 6 degree weave turns the view %.1f degrees" % swing)


func test_the_view_goes_round_with_the_road(t) -> void:
	var curve := _road(func(s: float) -> float: return maxf(s - 100.0, 0.0) / 90.0) # radius 90 m
	var lag := _widest(_follow(curve, 30.0, func(_time: float) -> float: return 0.0, 14.0))
	t.ok(lag < 6.0, "through a curve the view stays %.1f degrees from the road" % lag)


func test_a_slide_is_still_followed(t) -> void:
	var straight := _road(func(_s: float) -> float: return 0.0)
	var spin := _follow(straight, 30.0, func(_time: float) -> float: return deg_to_rad(60.0), 3.0)
	t.ok(rad_to_deg(absf(spin[-1])) > 45.0, "a car across the road is followed, %.0f degrees" % rad_to_deg(absf(spin[-1])))
