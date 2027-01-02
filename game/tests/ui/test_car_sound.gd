extends RefCounted
## The cars are heard in the race and nowhere else.


func test_cars_are_heard_in_the_race_only(t) -> void:
	var game: Node = t.root.get_node(^"Game")
	var sound: Node = load("res://scripts/autoload/sound.gd").new()
	t.root.add_child(sound)
	var before: int = game.state
	var race := [game.State.COUNTDOWN, game.State.RACING, game.State.LIAISON]
	for key: String in game.State:
		game.state = game.State[key]
		for second in 3:
			sound._process(1.0)
		for bus: String in ["Engine", "World"]:
			t.ok(AudioServer.is_bus_mute(AudioServer.get_bus_index(bus)) == (not game.state in race), "%s in %s" % [bus, key])
	game.state = game.State.RACING
	sound._process(1.0)
	game.set_state(game.State.LOADING)
	t.ok(AudioServer.is_bus_mute(AudioServer.get_bus_index("Engine")), "leaving a race cuts the cars off at once")
	game.state = before
	sound.free()


func test_no_menu_sound_is_a_car_sound(t) -> void:
	var sound: GDScript = load("res://scripts/autoload/sound.gd")
	for table: Dictionary in [sound.UI_SOUNDS, sound.STINGERS, sound.MUSIC]:
		for path: String in table.values():
			t.ok(not ("/engine/" in path or "/car/" in path or "/fx/" in path), path)
	for path: String in load("res://scripts/ui/screens/splash.gd").files():
		t.ok(not path.ends_with(".wav"), "the opening has the menu's music only: " + path)
