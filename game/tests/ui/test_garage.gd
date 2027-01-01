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


## Nobody sits in the cars that are being mended.
func test_parked_cars_are_empty(t) -> void:
	var game: Node = t.root.get_node("Game")
	var shop: Control = GarageView.new(0)
	t.root.add_child(shop)
	shop.show_car(game.CARS[0], game.paint_of(game.CARS[0]).values())
	t.ok(shop.view.find_children("*", "Pilot", true, false).size() == 1, "one driver, in the car on the rollers")
	shop.free()
