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
	return ("Woman " if Pilot._model("Head_woman") == (_meshes(pilot)[1] as MeshInstance3D).mesh else "Man ") \
			+ str(pilot._skin.get_shader_parameter(&"palette")) + str(_meshes(pilot)[2].mesh.get_instance_id())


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
