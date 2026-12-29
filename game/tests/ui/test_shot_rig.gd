extends RefCounted
## The menus' film camera: eight shots, every move under two seconds, and no jump however fast the
## selection changes.

const ShotRig := preload("res://scripts/camera/shot_rig.gd")
const FRAME := 1.0 / 60.0


func _eye(rig: ShotRig, cam: Camera3D) -> Vector3:
	rig.place(cam, Vector3.ZERO, Vector3.FORWARD, func(_on: float) -> float: return 0.0)
	return cam.position


func test_every_shot_is_reached_in_two_seconds(t) -> void:
	var rig := ShotRig.new()
	var cam := Camera3D.new()
	var seen: Array[Vector3] = []
	for shot in 8:
		rig.next()
		for i in 120:
			rig.advance(FRAME)
		var there := _eye(rig, cam)
		for i in 120:
			rig.advance(FRAME)
		t.ok(_eye(rig, cam).distance_to(there) < 1.6, "shot %d has arrived" % shot)
		t.ok(seen.all(func(p: Vector3) -> bool: return p.distance_to(there) > 1.5), "shot %d is one of its own" % shot)
		seen.append(there)
	t.ok(ShotRig.SHOTS.size() == 8, "eight shots")
	cam.free()


func test_changing_fast_never_jumps(t) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var rig := ShotRig.new()
	var cam := Camera3D.new()
	var was := _eye(rig, cam)
	var facing := cam.basis
	var step := 0.0
	var turn := 0.0
	var close := INF
	var low := INF
	for i in 6000:
		if rng.randf() < 0.12: # about seven changes a second
			rig.next()
		rig.advance(FRAME)
		var eye := _eye(rig, cam)
		step = maxf(step, eye.distance_to(was))
		turn = maxf(turn, facing.get_rotation_quaternion().angle_to(cam.basis.get_rotation_quaternion()))
		close = minf(close, Vector2(eye.x, eye.z).length())
		low = minf(low, eye.y)
		was = eye
		facing = cam.basis
	t.ok(step < 1.2, "the camera moves %.2f m in a frame at most" % step)
	t.ok(turn < 0.12, "and turns %.3f rad" % turn)
	t.ok(close > 3.0 and low > 0.3, "it stays out of the car (%.1f m) and off the road (%.2f m)" % [close, low])
	cam.free()
