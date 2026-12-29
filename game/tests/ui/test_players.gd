extends RefCounted
## What two to four players share: anyone pauses and uses the menus, each drives with their own pad.

const UIApi := preload("res://scripts/ui/ui_api.gd")
const ArcadeDriver := preload("res://scripts/vehicle/arcade_driver.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")


static func _press(button: JoyButton, device: int) -> InputEventJoypadButton:
	var ev := InputEventJoypadButton.new()
	ev.button_index = button
	ev.device = device
	ev.pressed = true
	return ev


func test_any_pad_pauses(t) -> void:
	var game: Node = UIApi.game()
	game.share_pads(2)
	for device in 4:
		t.ok(_press(JOY_BUTTON_START, device).is_action(&"pause"), "pad %d pauses" % device)
		t.ok(_press(JOY_BUTTON_A, device).is_action(&"ui_accept"), "pad %d accepts" % device)
		t.ok(_press(JOY_BUTTON_B, device).is_action(&"ui_cancel"), "pad %d goes back" % device)
		t.ok(_press(JOY_BUTTON_DPAD_DOWN, device).is_action(&"ui_down"), "pad %d moves" % device)
	for ev in InputMap.action_get_events(&"throttle"):
		t.ok(not ev is InputEventJoypadMotion or ev.device != -1, "the throttle is player 1's own")
	game.share_pads(1)


func test_start_boost_bottle(t) -> void:
	var driver := ArcadeDriver.new()
	t.ok(driver.bottle_shown() == 1.0, "a boost out of a bottle shows whole")
	driver._free_boost = true
	driver.nitro_left = CarSim.NITRO_TIME
	t.ok(driver.bottle_shown() == 0.0, "the start's comes from nothing")
	driver.nitro_left = CarSim.NITRO_TIME * 0.5
	t.ok(driver.bottle_shown() == 1.0, "is whole while it burns")
	driver.free()


## In split screen a camera shows its own player's bottles only, and the cinematics nobody's.
func test_bottle_layers(t) -> void:
	for i in 4:
		var mask := ThemeWorld.split_mask(i)
		for k in 4:
			t.ok((mask & ThemeWorld.BOTTLE_LAYER << k != 0) == (i == k), "view %d, bottles of %d" % [i, k])
		t.ok(mask & 1 == 1, "and the world")


## The eighth car home ends the race: whoever is still out is told the place the results give them.
func test_places_at_the_cut(t) -> void:
	var race := RaceField.new()
	race.track = Track.new()
	race.track.length = 1000.0
	race.elapsed = 20.0
	for metres: float in [500.0, 700.0, 600.0]:
		var e := RaceField.Entrant.new()
		e.car = Car.new()
		e.dist = metres
		race.entrants.append(e)
	var told := {}
	race.car_finished.connect(func(car: Car, place: int) -> void: told[car] = place)
	race._close()
	for e in race.entrants:
		t.ok(told[e.car] == e.position, "told %d, placed %d" % [told[e.car], e.position])
		e.car.free()
	race.free()


func test_a_whole_bottle_is_on_its_players_layer(t) -> void:
	var world := ThemeWorld.new()
	world.track = TrackData.load_world("wt_bo_2").track
	world.bottles = [{"s": 10.0, "lat": 0.0}]
	for bottle in world.make_pickups(2):
		for part: MeshInstance3D in bottle.find_children("*", "MeshInstance3D", true, false):
			t.ok(part.layers == ThemeWorld.BOTTLE_LAYER << 2, "%s is on player 3's layer" % part.mesh.get_class())
	world.free()
