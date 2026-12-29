extends RefCounted
## The opening ends on the loading picture, and any button skips it.

const Splash := preload("res://scripts/ui/screens/splash.gd")


func test_every_layer_is_played(t) -> void:
	var places: Dictionary = (load(Splash.DIR + "layers.json") as JSON).data
	for part: String in places:
		t.ok(part == "logo" or Splash.SCENERY.has(part) or Splash.GRID.has(part), "%s is played" % part)
	var splash := Splash.new()
	for rows: Dictionary in [Splash.SCENERY, Splash.GRID]:
		for part: String in rows:
			splash._time = Splash.LENGTH
			t.ok(splash._arrive(rows[part]) == 1.0, "%s has arrived at the end" % part)
	splash.free()


func test_a_button_skips_it(t) -> void:
	var splash := Splash.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(splash)
	var ends := [0]
	splash.finished.connect(func() -> void: ends[0] += 1)
	var key := InputEventKey.new()
	splash._input(key)
	t.ok(ends[0] == 0, "letting go of a key does nothing")
	key.pressed = true
	splash._input(key)
	t.ok(ends[0] == 1, "a pressed key ends it")
	splash.free()
