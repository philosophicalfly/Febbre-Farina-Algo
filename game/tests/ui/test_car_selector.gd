extends RefCounted
## The car carousel: one row per engine, up / down between rows, left / right round a row.

const CarSelector := preload("res://scripts/ui/widgets/car_selector.gd")
const Celebration := preload("res://scripts/ui/widgets/celebration.gd")

const CARS := [{"id": "a", "engine": "i5"}, {"id": "b", "engine": "v6"}, {"id": "c", "engine": "i5"},
		{"id": "d", "engine": "v6"}, {"id": "e", "engine": "v6"}]


func test_every_car_has_its_silhouettes(t: SceneTree) -> void:
	for car: Dictionary in t.root.get_node(^"Game").CARS:
		for view: String in ["side", "top"]:
			t.ok(ResourceLoader.exists(Celebration.SHAPES % [car["id"], view]), "%s has no %s silhouette" % [car["id"], view])


func test_rows(t: SceneTree) -> void:
	var sound := t.root.get_node_or_null(^"Sound")
	if sound != null:
		sound.free() # its players are not built this early: the clicks stay silent
	var s := CarSelector.new()
	s.setup(CARS, 0)
	s.step(1)
	t.ok(s.selected == 2, "right goes to the next five-cylinder")
	s.step(1)
	t.ok(s.selected == 0, "a row wraps on itself")
	t.ok(not s.change_row(-1), "nothing above the first row")
	t.ok(s.change_row(1) and s.selected == 1, "down reaches the six-cylinders")
	s.step(-1)
	t.ok(s.selected == 4, "left wraps within the six-cylinders")
	t.ok(not s.change_row(1), "nothing below the last row")
	s.change_row(-1)
	t.ok(s.selected == 0, "the first row keeps its car")
	s.set_selected(3)
	t.ok(s.selected == 3, "a car chosen elsewhere is shown")
	s.step(1)
	t.ok(s.selected == 4, "and its row turns from there")
	s.free()


func test_every_car_has_six_colours_of_its_own(t) -> void:
	var Game := (Engine.get_main_loop() as SceneTree).root.get_node(^"Game")
	var sets: Array = []
	for car: Dictionary in Game.CARS:
		var paints: Array = car["paints"]
		t.ok(paints.size() == 6, "%s has six colours" % car["id"])
		for i in paints.size():
			for k in i:
				var a: Color = paints[i]
				var b: Color = paints[k]
				t.ok(Vector3(a.r, a.g, a.b).distance_to(Vector3(b.r, b.g, b.b)) > 0.12, "%s: colours %d and %d differ" % [car["id"], k, i])
		t.ok(not sets.has(paints), "%s shares its colours with no other car" % car["id"])
		sets.append(paints)
