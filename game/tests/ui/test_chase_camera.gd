extends RefCounted
## The race camera: a touch of the steering must not swing the horizon, a curve must.

const STEP := 1.0 / 60.0


class Steered extends RigidBody3D:
	var input_steer := 0.0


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
	var car := Steered.new()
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


## The camera's roll (degrees, + anticlockwise), frame by frame, `back` looking behind, on a road that turns by `bend`
## (1/m) from 100 m on, with the wheel held at `steer` (+ right) all the way.
func _rolls(bend: float, steer: float, back := false, crash := false) -> PackedFloat32Array:
	var track := _road(func(s: float) -> float: return maxf(s - 100.0, 0.0) * bend)
	var camera := ChaseCamera.new()
	camera.road = track
	camera.look_back_held = func() -> bool: return back
	var car := Steered.new()
	car.input_steer = steer
	var out := PackedFloat32Array()
	var s := 20.0
	for k in int(8.0 / STEP):
		s += 50.0 * STEP
		var here := track.position_at_abs(s)
		var nose := (track.position_at_abs(s + 2.0) - here).normalized()
		if crash:
			car.set_meta(&"cam_dir", nose)
		var view := camera._chase(car, Transform3D(Basis.looking_at(nose, Vector3.UP), here), nose * 50.0, 50.0, STEP).basis
		camera._needs_snap = false
		out.append(rad_to_deg(view.x.y))
	camera.free()
	car.free()
	return out


## Into a hard left corner the camera leans left, so that the world tips clockwise, and into a right one the other way.
func test_it_leans_into_the_hard_corners(t) -> void:
	var left := _rolls(-1.0 / 60.0, -1.0)
	var right := _rolls(1.0 / 60.0, 1.0)
	t.ok(left[-1] > 2.0 and left[-1] < 4.5, "left corner: %.1f degrees" % left[-1])
	t.ok(absf(right[-1] + left[-1]) < 0.1, "right corner: %.1f" % right[-1])
	t.ok(absf(left[60]) < 0.05, "a straight, with the wheel held: %.2f" % left[60])
	var jump := 0.0
	for k in range(1, left.size()):
		jump = maxf(jump, absf(left[k] - left[k - 1]))
	t.ok(jump < 0.25, "smoothly: %.2f degrees a frame at most" % jump)
	t.ok(absf(_rolls(-1.0 / 60.0, -1.0, true)[-1] + left[-1]) < 0.2, "looking back the same lean is seen the other way round")


func test_it_stays_level_otherwise(t) -> void:
	for how: Array in [["a hard corner nobody steers into", -1.0 / 60.0, 0.0, false], ["steering out of one", -1.0 / 60.0, 1.0, false],
			["a gentle bend", -1.0 / 110.0, -1.0, false], ["a crash", -1.0 / 60.0, -1.0, true]]:
		var most := Array(_rolls(how[1], how[2], false, how[3])).reduce(func(a: float, b: float) -> float: return maxf(a, absf(b)), 0.0) as float
		t.ok(most < 0.05, "%s: %.2f degrees" % [how[0], most])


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
