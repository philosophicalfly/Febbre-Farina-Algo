extends RefCounted
## The car workshop: what hangs on the far wall keeps clear of its windows, and the fan before the car turns, in both shops.

const GarageView := preload("res://scripts/ui/widgets/garage_view.gd")
const FROM_WALL := Vector2(0.235, 1.35) ## metres before the far wall in which things hang or lean on it
const WINDOW := Vector2(2.3, 1.5)


func test_nothing_hangs_before_the_windows(t) -> void:
	for variant in 2:
		var shop: Control = GarageView.new(variant)
		t.root.add_child(shop)
		shop.furnish()
		var windows: Array[Rect2] = []
		for x: float in shop._windows():
			windows.append(Rect2(Vector2(x, 3.3) - WINDOW * 0.5, WINDOW).grow(-0.02))
		var hanging := 0
		var before := {}
		for part: MeshInstance3D in shop.view.find_children("*", "MeshInstance3D", true, false):
			if part.material_override != shop._skin:
				continue
			var at := part.mesh.get_faces()
			for k in range(0, at.size(), 3):
				var box := AABB(part.global_transform * at[k], Vector3.ZERO).expand(part.global_transform * at[k + 1]).expand(part.global_transform * at[k + 2])
				if box.end.z < GarageView.BACK + FROM_WALL.x or box.end.z > GarageView.BACK + FROM_WALL.y:
					continue
				hanging += 1
				for w in windows:
					if w.intersects(Rect2(box.position.x, box.position.y, box.size.x, box.size.y)):
						before[box.get_center().snapped(Vector3.ONE * 0.5)] = true
		t.ok(hanging > 100, "shop %d has things on its wall" % variant)
		t.ok(before.is_empty(), "shop %d: before a window at %s" % [variant, before.keys()])
		shop.free()


func test_the_fan_turns(t) -> void:
	var game: Node = t.root.get_node("Game")
	for variant in 2:
		var shop: Control = GarageView.new(variant)
		t.root.add_child(shop)
		shop.show_car(game.CARS[0], game.paint_of(game.CARS[0]).values())
		var blades: MeshInstance3D = shop._fan.get_child(-1)
		t.ok(blades.mesh.get_faces().size() > 0, "shop %d has a fan" % variant)
		var was := blades.global_basis
		shop._process(0.05)
		t.ok(not blades.global_basis.is_equal_approx(was), "shop %d: it turns" % variant)
		shop.free()


## People are seen in races only.
func test_parked_cars_are_empty(t) -> void:
	var game: Node = t.root.get_node("Game")
	var shop: Control = GarageView.new(0)
	t.root.add_child(shop)
	shop.show_car(game.CARS[0], game.paint_of(game.CARS[0]).values())
	t.ok(shop.view.find_children("*", "Pilot", true, false).is_empty(), "nobody at the wheel in the garage")
	shop.free()


## The camera first stands towards the nose, and the ramp leads from the floor up to the deck behind the tail.
func test_the_car_is_seen_from_its_front_corner_and_has_a_ramp(t) -> void:
	for variant in 2:
		var shop: Control = GarageView.new(variant)
		t.root.add_child(shop)
		shop.furnish()
		shop.face()
		var nose: float = shop._nose()
		t.ok(shop.camera.position.x * nose > 1.0 and shop.camera.position.z > 1.0, "shop %d: seen from the front corner" % variant)
		t.ok(shop.view.find_children("*", "Label3D", true, false).is_empty(), "shop %d: no writing" % variant)
		var heights: Array = [2.75, 3.25, 3.7].map(func(back: float) -> float: return _height(shop, -nose * back))
		t.ok(absf(heights[0] - GarageView.DYNO_H) < 0.04, "shop %d: the ramp starts at the deck (%.2f)" % [variant, heights[0]])
		t.ok(heights[1] > 0.08 and heights[1] < heights[0], "shop %d: it comes down (%.2f)" % [variant, heights[1]])
		t.ok(heights[2] < 0.04, "shop %d: it ends on the floor (%.2f)" % [variant, heights[2]])
		shop.free()


## How high the room stands at `x` in the middle of the car's bay, up to the car's roof.
func _height(shop: Control, x: float) -> float:
	var top := 0.0
	for part: MeshInstance3D in shop.view.find_children("*", "MeshInstance3D", true, false):
		if part.material_override == shop._skin:
			var hit: Variant = part.mesh.generate_triangle_mesh().intersect_segment(part.to_local(Vector3(x, 1.5, 0.3)), part.to_local(Vector3(x, 0.0, 0.3)))
			if hit:
				top = maxf(top, part.to_global(hit["position"]).y)
	return top
