extends RefCounted
## The opening is short, no car is ever inside another, it ends on the loading picture, and any button skips it.

const Splash := preload("res://scripts/ui/screens/splash.gd")
const Daleo := preload("res://scripts/ui/screens/daleo.gd")
const ModeArt := preload("res://scripts/ui/widgets/mode_art.gd")


func test_cars_never_touch(t) -> void:
	var chase := Splash.Chase.new()
	(Engine.get_main_loop() as SceneTree).root.add_child(chase)
	for frame in int(Splash.LENGTH * 60.0) + 1:
		chase.show_at(frame / 60.0)
		var apart := true
		for a in chase._cars.size():
			for b in a:
				apart = apart and Geometry2D.intersect_polygons(_footprint(chase._cars[a]), _footprint(chase._cars[b])).is_empty()
		t.ok(apart, "the cars are clear of each other in frame %d" % frame)
	chase.free()


func _footprint(car: Car) -> PackedVector2Array:
	var out := PackedVector2Array()
	for corner: Vector2 in [Vector2(-0.88, -2.15), Vector2(0.88, -2.15), Vector2(0.88, 2.15), Vector2(-0.88, 2.15)]:
		var at := car.transform * Vector3(corner.x, 0.0, corner.y)
		out.append(Vector2(at.x, at.z))
	return out


func test_nobody_sits_in_the_cars(t) -> void:
	var chase := Splash.Chase.new()
	t.root.add_child(chase)
	t.ok(chase.find_children("*", "Pilot", true, false).is_empty(), "the cars of the opening are empty")
	chase.free()


func test_it_ends_at_rest(t) -> void:
	t.ok(Splash.LENGTH <= 3.0, "it is short")
	t.ok(Splash.Chase.REST_AT <= Splash.LENGTH - Splash.FADE, "the cars stand before it fades")
	t.ok(Splash.Chase.blur(Splash.LENGTH) == 0.0, "the picture is sharp")
	t.ok(Splash.shake(Splash.LENGTH) == Vector2.ZERO, "the shaking is over")
	t.ok(absf(Splash.logo_size(Splash.LENGTH) - 1.0) < 0.001, "the logo is at its size")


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


func test_card_pictures_rest_out_of_sight(t) -> void:
	for timed: bool in [false, true]:
		var art := ModeArt.new(timed)
		art.size = Vector2(520.0, 280.0)
		(Engine.get_main_loop() as SceneTree).root.add_child(art)
		t.ok(art.is_processing(), "it moves while it is seen")
		art.hide()
		t.ok(not art.is_processing() and art._stage.render_target_update_mode == SubViewport.UPDATE_DISABLED, "hidden, it costs nothing")
		art.free()


## The card pictures glide: level, through a long lens, with no jump that is not faded out, and no car in another.
func test_card_pictures_are_calm(t) -> void:
	for alone: bool in [true, false]:
		var stage := ModeArt.Cruise.new(alone)
		(Engine.get_main_loop() as SceneTree).root.add_child(stage)
		var was := Transform3D.IDENTITY
		var level := true
		var steady := true
		var apart := true
		for frame in int(ModeArt.Cruise.SHOT * 4.0 * 60.0):
			var time := frame / 60.0
			stage.show_at(time)
			var seen := stage._cars[0].transform.affine_inverse() * stage._camera.transform
			level = level and absf(stage._camera.transform.basis.x.y) < 0.001
			if frame > 0 and ModeArt.Cruise.shown(time) > 0.02:
				steady = steady and seen.origin.distance_to(was.origin) < 0.03
			was = seen
			for a in stage._cars.size():
				for b in a:
					apart = apart and Geometry2D.intersect_polygons(_footprint(stage._cars[a]), _footprint(stage._cars[b])).is_empty()
		t.ok(level, "the horizon is level")
		t.ok(steady, "nothing trembles or jumps in sight")
		t.ok(apart, "the cars are clear of each other")
		t.ok(stage._camera.fov <= 38.0, "a long lens: nothing is stretched")
		stage.free()


class Curtain:
	extends Node
	signal up
	var asked := false

	func leave() -> void:
		asked = true
		await up


## Under the maker's logo the opening gets ready and stands still; it starts at its beginning once the logo is gone.
func test_it_waits_under_the_curtain(t) -> void:
	var splash := Splash.new()
	var curtain := Curtain.new()
	splash.curtain = curtain
	t.root.add_child(splash)
	splash.set_process(false)
	t.ok(not splash.is_processing_input(), "no button reaches it while it is hidden")
	for k in Splash.Chase.CUTS.size() * Splash.WARM_UP + 1:
		splash._process(0.1)
	t.ok(curtain.asked and splash._time == 0.0, "it asks the logo to go, and has not begun")
	curtain.up.emit()
	t.ok(splash.is_processing() and splash.is_processing_input() and splash._time == 0.0, "then it starts from its first moment")
	splash.free()
	curtain.free()


func test_the_makers_logo(t) -> void:
	var daleo := Daleo.new()
	t.root.add_child(daleo)
	daleo.set_process(false)
	var key := InputEventKey.new()
	key.pressed = true
	daleo._input(key)
	t.ok(daleo._time == 0.0, "no button skips it while the game loads")
	daleo._ready_to_leave = true
	daleo._input(key)
	t.ok(daleo._time >= Daleo.LENGTH, "then any does")
	t.ok(ProjectSettings.get_setting("application/run/main_scene") == "res://scenes/daleo.tscn", "the game starts with it")
	t.ok(FileAccess.file_exists(ProjectSettings.get_setting("application/boot_splash/image")), "its boot picture is there")
	for file: String in Splash.files():
		t.ok(ResourceLoader.exists(file), "%s can be loaded ahead" % file)
	ResourceLoader.load_threaded_get(Daleo.MAIN) # wait for the thread
	daleo.free()
