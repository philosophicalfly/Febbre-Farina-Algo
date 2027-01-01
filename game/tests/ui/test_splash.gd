extends RefCounted
## The opening is short, no car is ever inside another, it ends on the loading picture, and any button skips it.

const Splash := preload("res://scripts/ui/screens/splash.gd")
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
