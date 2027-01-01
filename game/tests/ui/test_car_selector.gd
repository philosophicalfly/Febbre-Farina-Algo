extends RefCounted
## The car carousel: one row per engine, up / down between rows, left / right round a row.

const CarSelector := preload("res://scripts/ui/widgets/car_selector.gd")
const Celebration := preload("res://scripts/ui/widgets/celebration.gd")

const CARS := [{"id": "a", "engine": "i5", "top": 1.0, "accel": 1.0}, {"id": "b", "engine": "v6", "top": 1.0, "accel": 1.0},
		{"id": "c", "engine": "i5", "top": 1.1, "accel": 1.0}, {"id": "d", "engine": "v6", "top": 1.1, "accel": 1.0},
		{"id": "e", "engine": "v6", "top": 1.2, "accel": 1.0}]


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


func test_the_nearest_cars_come_first(t: SceneTree) -> void:
	var s := CarSelector.new()
	s.setup(CARS, 3)
	t.ok(s.nearest() == [CARS[4], CARS[1], CARS[0], CARS[2]], "one step right, one left, then the other row")
	s.free()


## Walks each row once round, from its first car.
func test_rows_run_from_the_slowest_to_the_fastest(t: SceneTree) -> void:
	var game := t.root.get_node(^"Game")
	var s := CarSelector.new()
	s.setup(game.CARS, 0)
	var seen := 0
	for r in s._rows.size():
		var engine: String = game.CARS[s._rows[r][0]]["engine"]
		t.ok(CarSelector.ROW_NAMES.has(engine), "%s names its row" % engine)
		for k in s._rows[r].size():
			seen += 1
			if k > 0:
				var a: Dictionary = game.CARS[s._rows[r][k - 1]]
				var b: Dictionary = game.CARS[s._rows[r][k]]
				t.ok([a["top"], a["accel"]] <= [b["top"], b["accel"]], "%s stands before %s" % [a["id"], b["id"]])
	t.ok(s._rows.size() == 3 and seen == game.CARS.size(), "every car stands in one of three rows")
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
