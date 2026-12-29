extends RefCounted
## Rain on a car bursts on its outside: nothing of the car is above the places it lands on.

const RainFx := preload("res://scripts/world/rain_fx.gd")


func test_no_rain_inside_the_cars(t) -> void:
	for entry: Dictionary in t.root.get_node("Game").CARS:
		var car := (load(str(entry["scene"])) as PackedScene).instantiate() as Car
		car.freeze = true
		t.root.add_child(car)
		var faces := PackedVector3Array()
		for part: MeshInstance3D in car.find_children("*", "MeshInstance3D", true, false):
			if part.mesh is ArrayMesh:
				faces.append_array(car.global_transform.affine_inverse() * part.global_transform * part.mesh.get_faces())
		var whole := TriangleMesh.new()
		whole.create_from_faces(faces)
		var places := RainFx.tops(car)
		t.ok(places.size() > 0, "%s gets wet" % entry["id"])
		var inside := 0
		for at in places:
			if not whole.intersect_ray(at + Vector3.UP * 0.03, Vector3.UP).is_empty():
				inside += 1
		t.ok(inside == 0, "%s: %d of %d places are under cover" % [entry["id"], inside, places.size()])
		car.free()
