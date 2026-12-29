extends SceneTree
## The pictures on Quick Play's race type cards, in the game's own look: its cel cars with their inked
## hulls on a poster in the logo's stripes. Writes assets/ui/modes/race.png and time_trial.png.
## Needs a window (headless has no pixels), then re-import:
##   godot --path game -s res://tools/build/mode_art.gd

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const OUT_DIR := "res://assets/ui/modes/"
const SIZE := Vector2i(1040, 600) ## twice what the card shows
const OUTLINE := Color("14121a")
const FOV := 26.0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	# [car id, paint, where it stands (x, z), turned (degrees)], the rearmost first
	await _save("race", _sunset, [
			["alfa_gtv", 2, Vector2(-2.5, -3.4), 0.0], ["lancia_kappa", 1, Vector2(2.6, -2.2), 0.0],
			["fiat_coupe", 2, Vector2(0.0, 0.6), 0.0]], Vector3(-5.6, 3.1, -12.8), Vector3(0.0, 0.6, -0.8), _flags)
	await _save("time_trial", _dusk, [["fiat_coupe", 1, Vector2(0.0, 0.0), 0.0]],
			Vector3(-7.4, 1.9, -5.8), Vector3(0.9, 0.85, 0.0), _watch)
	quit()


## Backdrop and road, the cars rendered by themselves over it, then what lies on top.
func _save(name: String, back: Callable, cars: Array, eye: Vector3, at: Vector3, front: Callable) -> void:
	var cut := await _cars(cars, eye, at)
	var page := SubViewport.new()
	page.size = SIZE
	page.transparent_bg = true
	page.msaa_2d = Viewport.MSAA_8X
	page.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(page)
	for part: Callable in [back, Callable(), front]:
		var layer := Control.new()
		layer.size = SIZE
		page.add_child(layer)
		if part.is_valid():
			layer.draw.connect(part.bind(layer))
		else:
			var t := TextureRect.new()
			t.texture = ImageTexture.create_from_image(cut)
			t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			t.size = SIZE
			layer.add_child(t)
	var img := await _shot(page)
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + name + ".png"))
	print("MODE_ART ", name)


func _shot(view: SubViewport) -> Image:
	for f in 8:
		await process_frame
	RenderingServer.force_draw()
	var img := view.get_texture().get_image()
	view.queue_free()
	await process_frame
	return img


func _cars(list: Array, eye: Vector3, at: Vector3) -> Image:
	var game: Node = root.get_node("Game")
	var view := SubViewport.new()
	view.size = SIZE
	view.transparent_bg = true
	view.msaa_3d = Viewport.MSAA_8X
	view.own_world_3d = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("f2e6f0")
	env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new()
	we.environment = env
	view.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("fff1dc")
	sun.light_energy = 1.25
	sun.rotation_degrees = Vector3(-48.0, 150.0, 0.0)
	view.add_child(sun)
	for entry: Array in list:
		var data: Dictionary = game.get_car(entry[0])
		var car := (load(str(data["scene"])) as PackedScene).instantiate() as Car
		car.process_mode = Node.PROCESS_MODE_DISABLED
		car.freeze = true
		view.add_child(car)
		var paint: Color = data["paints"][entry[1]]
		car.set_livery(paint, game.TRIM)
		CarLook.apply(car)
		car.position = Vector3(entry[2].x, 0.0, entry[2].y)
		car.rotation_degrees.y = entry[3]
		car.add_child(_shadow())
	var cam := Camera3D.new()
	cam.fov = FOV
	view.add_child(cam)
	cam.look_at_from_position(eye, at, Vector3.UP)
	cam.make_current()
	return await _shot(view)


## A flat oval under a car.
func _shadow() -> MeshInstance3D:
	var disc := CylinderMesh.new()
	disc.top_radius = 1.0
	disc.bottom_radius = 1.0
	disc.height = 0.01
	var dark := StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dark.albedo_color = Color(OUTLINE, 0.6)
	disc.material = dark
	var node := MeshInstance3D.new()
	node.mesh = disc
	node.scale = Vector3(1.15, 1.0, 2.35)
	return node


## The poster every picture is painted on: bands of sky in an upright frame with round corners, and a road.
func _poster(on: Control, sky: Array) -> void:
	var frame := _round_box(Rect2(10, 20, SIZE.x - 20, 540), 44.0)
	var clip := func(points: PackedVector2Array, color: Color) -> void:
		for part: PackedVector2Array in Geometry2D.intersect_polygons(points, frame):
			on.draw_colored_polygon(part, color)
	var high := 20.0
	for k in sky.size():
		var deep: float = [110.0, 80.0, 62.0, 50.0, 200.0][k]
		clip.call(_box(0, high, SIZE.x, high + deep), sky[k])
		if k > 0: # the logo's thin gaps between the bands
			clip.call(_box(0, high + 9.0, SIZE.x, high + 15.0), sky[k - 1])
		high += deep
	# road, its verge and dashes, running to a point on the horizon
	clip.call(_box(0, 350, SIZE.x, 600), Color("3b3d49"))
	clip.call(_box(0, 350, SIZE.x, 362), OUTLINE)
	for k in 7:
		var x := -100.0 + k * 210.0
		clip.call(_box(x, 520, x + 110, 544), UITheme.INK)
	on.draw_polyline(frame + PackedVector2Array([frame[0]]), OUTLINE, 10.0, true)


func _box(x0: float, y0: float, x1: float, y1: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)])


func _round_box(rect: Rect2, radius: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	var inner := rect.grow(-radius)
	var corners := [inner.end, Vector2(inner.position.x, inner.end.y), inner.position, Vector2(inner.end.x, inner.position.y)]
	for corner in 4:
		for k in 9:
			points.append(corners[corner] + Vector2.from_angle((corner + k / 8.0) * PI * 0.5) * radius)
	return points


func _sunset(on: Control) -> void:
	_poster(on, [UITheme.RED, Color("f25a17"), Color("ff8a1e"), Color("ffb51f"), Color("ffd94a")])


func _dusk(on: Control) -> void:
	_poster(on, [Color("1b1d4a"), Color("2b3a8c"), Color("2f66c8"), Color("3f9be0"), Color("8fd3ee")])
	for k in 9: # speed lines behind the car
		var y := 150.0 + k * 38.0
		var from := 640.0 + (k * 97) % 160
		on.draw_line(Vector2(from, y), Vector2(from + 190.0 + (k * 53) % 90, y), Color(1, 1, 1, 0.85), 9.0 - (k % 3) * 2.0, true)


## Two chequered flags on their poles in the top corners.
func _flags(on: Control) -> void:
	for side: float in [1.0, -1.0]:
		var foot := Vector2(SIZE.x * 0.5 - side * 405.0, 330.0)
		var top := foot + Vector2(side * 34.0, -282.0)
		var cloth := func(u: float, v: float) -> Vector2:
			return top + Vector2(side * u * 190.0 - side * v * 14.0, v * 112.0 + sin(u * 5.6) * 17.0 * (0.2 + u) + u * 14.0)
		on.draw_line(foot, top + Vector2(side * 2.0, -10.0), OUTLINE, 20.0, true)
		on.draw_line(foot, top + Vector2(side * 2.0, -10.0), UITheme.INK, 9.0, true)
		var edge := PackedVector2Array()
		for c in 5:
			for r in 4:
				var quad := PackedVector2Array([cloth.call(c / 5.0, r / 4.0), cloth.call((c + 1) / 5.0, r / 4.0),
						cloth.call((c + 1) / 5.0, (r + 1) / 4.0), cloth.call(c / 5.0, (r + 1) / 4.0)])
				on.draw_colored_polygon(quad, OUTLINE if (c + r) % 2 == 0 else UITheme.INK)
		for k in 11:
			edge.append(cloth.call(k / 10.0, 0.0))
		for k in 11:
			edge.append(cloth.call(1.0 - k / 10.0, 1.0))
		edge.append(edge[0])
		on.draw_polyline(edge, OUTLINE, 8.0, true)
		on.draw_circle(top + Vector2(side * 2.0, -16.0), 15.0, UITheme.GOLD, true, -1.0, true)
		on.draw_arc(top + Vector2(side * 2.0, -16.0), 15.0, 0.0, TAU, 24, OUTLINE, 6.0, true)


## A big stopwatch in the corner, inked like the cars.
func _watch(on: Control) -> void:
	var c := Vector2(862.0, 190.0)
	const R := 132.0
	var knob := func(at: float, far: float, wide: float, color: Color) -> void:
		var d := Vector2.from_angle(at)
		on.draw_line(c + d * R, c + d * (R + far), OUTLINE, wide + 16.0, true)
		on.draw_line(c + d * R, c + d * (R + far - 8.0), color, wide, true)
	knob.call(-PI * 0.5, 46.0, 34.0, UITheme.GOLD)
	knob.call(-PI * 0.24, 36.0, 24.0, UITheme.RED)
	on.draw_circle(c, R + 10.0, OUTLINE, true, -1.0, true)
	on.draw_circle(c, R, UITheme.RED, true, -1.0, true)
	on.draw_arc(c, R - 12.0, PI * 0.9, PI * 1.55, 32, Color("ff7a5c"), 11.0, true)
	on.draw_circle(c, R - 24.0, OUTLINE, true, -1.0, true)
	on.draw_circle(c, R - 32.0, Color("fdf6e3"), true, -1.0, true)
	var run := PackedVector2Array([c])
	for k in 33:
		run.append(c + Vector2.from_angle(-PI * 0.5 + TAU * 0.34 * k / 32.0) * (R - 46.0))
	on.draw_colored_polygon(run, Color("ffb51f"))
	for k in 12:
		var d := Vector2.from_angle(TAU * k / 12.0)
		on.draw_line(c + d * (R - (64.0 if k % 3 == 0 else 54.0)), c + d * (R - 42.0), OUTLINE, 10.0 if k % 3 == 0 else 5.0, true)
	var hand := Vector2.from_angle(-PI * 0.5 + TAU * 0.34)
	on.draw_line(c - hand * 24.0, c + hand * (R - 48.0), OUTLINE, 12.0, true)
	on.draw_circle(c, 17.0, OUTLINE, true, -1.0, true)
	on.draw_circle(c, 7.0, UITheme.RED, true, -1.0, true)
