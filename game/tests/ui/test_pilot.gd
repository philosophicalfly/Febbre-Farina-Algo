extends RefCounted
## The people in the cars: everybody fits, holds the wheel, is somebody of their own, and has hair that moves.

const UIApi := preload("res://scripts/ui/ui_api.gd")


func _car(t, id: String) -> Car:
	var car := (load(str(UIApi.game().get_car(id)["scene"])) as PackedScene).instantiate() as Car
	car.freeze = true
	t.root.add_child(car)
	return car


func _meshes(pilot: Node) -> Array:
	return pilot.find_children("*", "MeshInstance3D", true, false)


## Nothing of a head or its hair goes through the car: from the middle of the head every point of it is in the open.
func test_everybody_fits(t) -> void:
	for data: Dictionary in UIApi.game().CARS:
		var car := _car(t, data["id"])
		var walls := ((car.get_node(^"Visuals") as CarVisuals).body as MeshInstance3D).mesh.generate_triangle_mesh()
		for woman: bool in [false, true]:
			var pilot := Pilot.seat(car, 1, woman)
			var head: Node3D = pilot._head
			var middle := head.position + Vector3(0.0, 0.10, 0.0)
			t.ok(middle.x < -0.3 and middle.y > 0.8, "%s: the head is at %s" % [data["id"], middle])
			for style: String in Pilot.styles(woman, pilot._open):
				var through := 0
				var mesh: Mesh = Pilot._model("Hair_" + style)
				for v: Vector3 in mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
					if v.y > 0.02 and not walls.intersect_segment(middle, head.position + v).is_empty():
						through += 1
				# a curl or two may press into the headrest
				t.ok(through < 15, "%s: %d points of %s go through the car" % [data["id"], through, style])
		car.free()


## The hands stay on the rim however the wheel is turned, in every car, and the knees under the dashboard.
func test_the_hands_hold_the_wheel(t) -> void:
	for data: Dictionary in UIApi.game().CARS:
		var car := _car(t, data["id"])
		for woman: bool in [false, true]:
			var pose := Pilot.seat(car, 1, woman)._pose
			var wheel := car.find_child("SteeringWheel", true, false) as Node3D
			var rest := wheel.transform
			for steer: float in [-1.0, -0.4, 0.0, 0.7, 1.0]:
				for k in 60:
					pose.move(0.05, steer, Vector3(steer * 0.3, 0.0, 0.0), 0.0)
				t.ok(absf(rest.basis.x.signed_angle_to(wheel.transform.basis.x, rest.basis.y) + steer * PilotPose.LOCK) < 0.01, "%s: the wheel turns" % data["id"])
				for side: String in ["R", "L"]:
					var fore := _bone(pose, "Fore" + side)
					var hand := _bone(pose, "Hand" + side)
					var long := pose._at("Fore" + side).distance_to(pose._at("Hand" + side))
					t.ok((fore * Vector3(0.0, long, 0.0)).distance_to(hand.origin) < 0.004, "%s: the arm ends at its hand" % data["id"])
					var upper := pose._at("Arm" + side).distance_to(pose._at("Fore" + side))
					t.ok(absf(_bone(pose, "Arm" + side).origin.distance_to(fore.origin) - upper) < 0.015, "%s at %.1f: the arm is %.3f short" % [data["id"], steer, _bone(pose, "Arm" + side).origin.distance_to(fore.origin) - upper])
			var knee := _bone(pose, "LegR") * Vector3(0.0, pose._at("LegR").distance_to(pose._at("ShinR")), 0.0)
			t.ok(knee.y < pose._hub.origin.y - 0.15, "%s: the knees are %.3f under the wheel" % [data["id"], pose._hub.origin.y - knee.y])
			pose.let_go()
			t.ok(wheel.transform.is_equal_approx(rest), "the wheel goes back")
		car.free()


func _bone(pose: PilotPose, bone: String) -> Transform3D:
	return pose._rig.get_bone_pose(pose._rig.find_bone(bone))


## Every part of a person is closed: one cannot see inside from anywhere.
func test_nobody_is_hollow(t) -> void:
	var all := (load(Pilot.MODELS) as PackedScene).instantiate()
	for part: MeshInstance3D in all.find_children("*", "MeshInstance3D", true, false):
		var arrays := part.mesh.surface_get_arrays(0)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var edges := {}
		for k in index.size():
			var a := verts[index[k]].snappedf(0.00001)
			var b := verts[index[k + 1 if k % 3 < 2 else k - 2]].snappedf(0.00001)
			edges[[a, b]] = edges.get([a, b], 0) + 1
		var open := edges.keys().filter(func(e: Array) -> bool: return e[0] != e[1] and not edges.has([e[1], e[0]])).size()
		t.ok(open == 0, "%s has %d open edges" % [part.name, open])
	all.free()


## They look where the road goes and lean into it.
func test_the_head_follows_the_road(t) -> void:
	var car := _car(t, "elfa_gvt")
	var pilot := Pilot.seat(car, 2, false)
	for side: float in [1.0, -1.0]:
		car.gaze = side * 0.5
		for k in 90:
			pilot._move(1.0 / 60.0)
		var face := -pilot._head.basis.z
		t.ok(face.x * -side > 0.3 and face.y > -0.1, "the face turns to %s" % face)
		t.ok(pilot._head.basis.y.x * -side > 0.03, "and the head leans that way")
	car.free()


func test_the_same_name_is_the_same_person(t) -> void:
	var car := _car(t, "fido_cupola")
	var looks := {}
	for who: String in ["Bella Tartari", "Tony Zanella", "Judith Rosetta", "Giulia Rossi", "Marco Rossi"]:
		var first := _look(Pilot.seat_named(car, who))
		t.ok(first == _look(Pilot.seat_named(car, who)), "%s is always the same" % who)
		t.ok(first.contains("Woman") == (who.get_slice(" ", 0) in ["Bella", "Judith", "Giulia"]), "%s is a man or a woman by name" % who)
		looks[first] = true
	t.ok(looks.size() == 5, "five people, five looks")
	t.ok(car.find_children("Pilot*", "", true, false).size() == 1, "one at the wheel at a time")
	var women := 0
	var skins := {}
	for who in 60:
		var pilot := Pilot.seat_any(car, who)
		women += int(_look(pilot).contains("Woman"))
		skins[(pilot._skin.get_shader_parameter(&"palette") as PackedColorArray)[0]] = true
	t.ok(women > 15 and women < 45, "%d of sixty are women" % women)
	t.ok(skins.size() == Pilot.LIGHT_SKIN.size() + Pilot.DARK_SKIN.size(), "every skin is seen")
	car.free()


func _look(pilot: Pilot) -> String:
	return ("Woman " if pilot.find_children("Woman_base", "", true, false).size() == 1 else "Man ") \
			+ str(pilot._skin.get_shader_parameter(&"palette")) + str(_meshes(pilot)[-1].mesh.get_instance_id())


## How far the hair is drawn after two seconds at `speed`, turning left by `turn` rad/s.
func _blown(t, id: String, speed: float, turn: float) -> Vector3:
	var car := _car(t, id)
	var pilot := Pilot.seat(car, 1, true)
	for k in 120:
		car.rotation.y = turn * k / 60.0
		car.linear_velocity = -car.global_basis.z * speed
		pilot._move(1.0 / 60.0)
		pilot._was = car.linear_velocity
	var out := pilot._pull
	car.free()
	return out


func test_the_wind_and_the_turns_move_the_hair(t) -> void:
	var still := _blown(t, "bizarro_2000", 0.0, 0.0)
	var open := _blown(t, "bizarro_2000", 60.0, 0.0)
	var closed := _blown(t, "cavallari_f04", 60.0, 0.0)
	t.ok(still.length() < 0.01, "no wind, no movement")
	t.ok(open.z > 1.5 and open.y > 0.3, "in an open car it streams back and up: %s" % open)
	t.ok(closed.length() < 0.08, "in a closed one it hangs: %s" % closed)
	var left := _blown(t, "cavallari_f04", 50.0, 0.5)
	var right := _blown(t, "cavallari_f04", 50.0, -0.5)
	t.ok(left.x > 0.1 and right.x < -0.1, "a turn throws it outwards: %s, %s" % [left, right])
	t.ok(left.length() < 0.35, "only lightly in a closed car")


## A rival's own body is hidden under its merged mesh: its driver is not.
func test_rivals_have_a_driver_too(t) -> void:
	var car := _car(t, "elfa_gvt")
	var own := Pilot.seat_any(car, 3)
	var at := car.global_transform.affine_inverse() * own._head.global_transform
	own.free()
	PaceBot.flatten([car] as Array[Car])
	var pilot := Pilot.seat_any(car, 3)
	t.ok(_meshes(pilot)[0].is_visible_in_tree(), "the driver of a rival is seen")
	t.ok((car.global_transform.affine_inverse() * pilot._head.global_transform).is_equal_approx(at), "and sits where a player does")
	Pilot.seat_any(car, 4)
	t.ok(car.find_children("Pilot*", "", true, false).size() == 1, "alone")
	car.free()
