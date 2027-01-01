extends CanvasLayer
## Split screen for two to four. Two players, three layouts (setting "split_layout", geometry in split_layout.gd):
## "horizontal" (player 1 on top), "vertical" (player 1 on the left) and "optimized" (two views
## cut by a diagonal, player 1 top left, with a shared race board and circuit map). Each view is a
## SubViewport on the same world with its own chase camera. Three or four take a quarter each
## ("quad"); with three the last quarter is the race board and circuit map.

const BLUR_SHADER := preload("res://shaders/motion_blur_view.gdshader")
const SectorStrip := preload("res://scripts/ui/widgets/sector_strip.gd")
const NosGauge := preload("res://scripts/ui/widgets/nos_gauge.gd")
const Hud := preload("res://scripts/ui/screens/hud.gd")
const Resolutions := preload("res://scripts/game/resolutions.gd")
const SpeedLines := preload("res://scripts/game/speed_lines.gd")
const LensRain := preload("res://scripts/fx/lens_rain.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const Minimap := preload("res://scripts/ui/widgets/minimap.gd")
const SplitLayout := preload("res://scripts/game/split_layout.gd")
const TrackMap := preload("res://scripts/ui/widgets/track_map.gd")
const RaceBoard := preload("res://scripts/ui/widgets/race_board.gd")
const Celebration := preload("res://scripts/ui/widgets/celebration.gd")

const REV_CELLS := 8
const QUAD_FAR := 450.0
const SPLIT_FAR := 700.0
## Horizontal views are very wide: their cameras see this share of the usual height.
const WIDE_LENS := 0.78
## Two players: the one-player HUD, at this share of its size. A view beside another is narrower than
## one above another.
const HUD_SCALE := {"horizontal": 0.8, "vertical": 0.72}
## The shared panels, where there is no view behind.
const SHADE := Color(0.0, 0.0, 0.0, 1.0)
## Seconds between redraws of the race board.
const BOARD_EVERY := 0.125

var mode := "horizontal"
var _views: Array[SubViewport] = []
var _polys: Array[Polygon2D] = []
var _huds: Array[Control] = [] ## quarters and optimized: each player's gauges, drawn here
var _bands: Array[Celebration] = [] ## each view's own finish
var _maps: Array[Control] = [] ## quarters: each view's turning map
var _full: Array[Control] = [] ## two players, straight splits: each view's whole HUD
var _frames_of: Array[Control] = [] ## ... and the scaled box it sits in
var _panel_right := StyleBoxFlat.new() ## the cards on a view's right side lean the other way
var _world: Node
var _cameras: Array[Camera3D] = []
var _lines: Array[Control] = [] ## speed streaks, one inside each view
var _cars: Array = []
var _back: ColorRect
var _frame: Control
var _track_map: Control
var _board: Control
var _geo: Dictionary = {} ## optimized: SplitLayout.optimized()
var _screen := Vector2.ZERO
var _pixels := 0.0
var _turn := 0
var _board_wait := 0.0
var _panel := UITheme.plate()
var _cell := StyleBoxFlat.new() ## rev lamps and NOS charges: small cards of the same cut


## `cars`: the players' cars, two to four. The window's own 3D view is switched off while this shows.
func setup(cars: Array, world: Node) -> void:
	layer = 5 # under the menus and overlays (layer 10)
	_cars = cars
	_world = world
	mode = SplitLayout.mode_for(cars.size(), str(Game.get_setting("split_layout")))
	_panel_right.bg_color = UITheme.PANEL
	UITheme.cut(_panel_right, 18, -UITheme.LEAN)
	UITheme.cut(_cell, 6)
	_back = ColorRect.new()
	_back.color = UITheme.NIGHT
	_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_back)
	for i in cars.size():
		var view := _make_view(i)
		add_child(view)
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var poly := Polygon2D.new()
		poly.texture = view.get_texture()
		if PostFX.blurs(Quality.for_players(str(Game.get_setting("quality")), cars.size()), get_window()):
			var blur := ShaderMaterial.new()
			blur.shader = BLUR_SHADER
			poly.material = blur
		add_child(poly)
		_polys.append(poly)
		var camera := _cameras[i]
		view.add_child(camera)
		camera.target = cars[i]
		camera.look_back_held = _looking_back.bind(i)
		camera.make_current()
		camera.snap()
		# two or more views of sixteen cars: the far distance is cut (most for a quarter screen)
		camera.far = minf(camera.far, QUAD_FAR if mode == "quad" else SPLIT_FAR)
	if mode != "optimized":
		for i in cars.size():
			if mode == "quad":
				var hud := _make_hud(i)
				add_child(hud)
				var map := Minimap.new()
				map.scale = Vector2.ONE * SplitLayout.QUAD_MAP_SCALE
				hud.add_child(map)
				_maps.append(map)
			else:
				_add_full_hud(i)
	if mode == "optimized":
		_build_shared(world)
	elif cars.size() == 3:
		_frame = Control.new()
		_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_frame.draw.connect(func() -> void: _frame.draw_rect(_geo["cell"], SHADE))
		add_child(_frame)
		_add_board(world)
	_place()
	# two views at once: sun shadows would be drawn twice and cost medium its 60 fps (the cars
	# keep their own shadow under them)
	if str(Game.get_setting("quality")) == "medium" or (mode == "quad" and str(Game.get_setting("quality")) == "high"):
		(world as ThemeWorld).sun.shadow_enabled = false
	world.set("cameras", _cameras)
	get_viewport().disable_3d = true
	get_viewport().audio_listener_enable_3d = false
	tree_exiting.connect(func() -> void:
		get_viewport().disable_3d = false
		get_viewport().audio_listener_enable_3d = true
		if is_instance_valid(world):
			(world as ThemeWorld).sun.shadow_enabled = str(Game.get_setting("quality")) != "low"
			world.set("cameras", [] as Array[Camera3D]))


## Each player's own look-back button: player 2's pad or keys never turn player 1's camera.
func _looking_back(i: int) -> bool:
	var driver := (_cars[i] as Node).get_node_or_null(^"ArcadeDriver") as ArcadeDriver
	if driver != null and driver.pad == ArcadeDriver.NOBODY:
		return false
	if driver != null and driver.pad >= 0:
		return Input.is_joy_button_pressed(driver.pad, JOY_BUTTON_Y)
	if driver != null and driver.pad == ArcadeDriver.ARROWS:
		return Input.is_physical_key_pressed(KEY_SLASH)
	return Input.is_action_pressed(&"look_back")


## A view on the shared world, with its speed streaks, and its camera (added by the caller).
func _make_view(i: int) -> SubViewport:
	var view := SubViewport.new()
	view.world_3d = get_viewport().find_world_3d()
	view.gui_disable_input = true
	view.audio_listener_enable_3d = true # each player hears what is near their own camera
	# two views to draw: the cheap edge smoothing keeps 60 fps
	view.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	if mode == "quad": # four times the drawing calls: coarser distant models, no edge pass
		view.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
		view.mesh_lod_threshold = 4.0
	if Quality.big_medium(str(Game.get_setting("quality")), get_window()):
		view.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	view.scaling_3d_scale = Resolutions.scale_for(str(Game.get_setting("resolution")), get_viewport().get_visible_rect().size)
	_views.append(view)
	var camera := ChaseCamera.new()
	camera.name = "Camera%d" % (i + 1)
	camera.player_camera = false
	camera.cull_mask = ThemeWorld.split_mask(i)
	if mode == "horizontal":
		camera.lens = WIDE_LENS
	_cameras.append(camera)
	# speed streaks, drawn in the view itself: centred on it and cut with it
	var over := CanvasLayer.new()
	view.add_child(over)
	var lens := LensRain.new()
	lens.car = _cars[i]
	lens.world = _world as ThemeWorld
	lens.fine = PostFX.blurs(Quality.for_players(str(Game.get_setting("quality")), _cars.size()), get_window())
	over.add_child(lens)
	var lines := SpeedLines.new()
	lines.car = _cars[i]
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.add_child(lines)
	_lines.append(lines)
	var band := Celebration.new()
	band.sweeps = false # one sweep over the whole screen ends them all (UIRoot)
	over.add_child(band)
	_bands.append(band)
	return view


func _make_hud(i: int) -> Control:
	var hud := Control.new()
	if mode == "optimized":
		hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.draw.connect(_draw_hud.bind(i))
	_huds.append(hud)
	return hud


## The one-player HUD around player `i`'s car, scaled into that view.
func _add_full_hud(i: int) -> void:
	var frame := Control.new()
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.theme = UITheme.get_theme()
	add_child(frame)
	var full := Hud.new()
	full.view_car = _cars[i]
	full.view_player = i + 1
	full.narrow = mode == "vertical"
	frame.add_child(full)
	_frames_of.append(frame)
	_full.append(full)


## Optimized: the dividers and dark panels, the corner HUDs, the circuit map and the race board.
func _build_shared(world: Node) -> void:
	_frame = Control.new()
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_frame.draw.connect(_draw_frame)
	add_child(_frame)
	for i in 2:
		add_child(_make_hud(i))
	_add_board(world)


## The circuit map and the race board.
func _add_board(world: Node) -> void:
	var race: Object = _race()
	_track_map = TrackMap.new()
	add_child(_track_map)
	_track_map.setup(world.get("track") as Track, race, _cars)
	var title := str(Game.get_map(str(world.get("route_id"))).get("name", ""))
	_board = RaceBoard.new()
	add_child(_board)
	_board.setup(race, _cars, title)


## Sizes everything from the screen; again whenever the window changes.
func _place() -> void:
	_screen = get_viewport().get_visible_rect().size
	_pixels = get_viewport().get_final_transform().get_scale().y
	_back.size = _screen
	var boxes: Array[Rect2] = []
	var spare := Rect2()
	var shapes: Array[PackedVector2Array] = []
	if mode == "optimized":
		_geo = SplitLayout.optimized(_screen)
		for i in 2:
			boxes.append(_geo["views"][i])
			shapes.append(_under(i))
	else:
		for half in SplitLayout.halves(_screen, mode):
			# on whole window pixels, so the picture is shown one to one
			var box := Rect2((half.position * _pixels).round() / _pixels, (half.size * _pixels).round() / _pixels)
			boxes.append(box)
			shapes.append(PackedVector2Array([box.position, Vector2(box.end.x, box.position.y), box.end,
					Vector2(box.position.x, box.end.y)]))
		if boxes.size() > _views.size():
			spare = boxes[-1]
	for i in _views.size():
		var box := boxes[i]
		# the window's own pixels: no more is drawn than is shown
		var want := Vector2i((box.size * _pixels).round()).max(Vector2i(16, 16))
		_views[i].size = want
		var uv := PackedVector2Array()
		for p in shapes[i]:
			uv.append((p - box.position) * Vector2(want) / box.size)
		_polys[i].polygon = shapes[i]
		_polys[i].uv = uv
		# the streaks are laid out in screen units, as their widths are
		(_lines[i].get_parent() as CanvasLayer).scale = Vector2.ONE * _pixels
		_lines[i].size = Vector2(want) / _pixels
		_bands[i].size = _lines[i].size
		if mode == "quad":
			_huds[i].position = box.position
			_huds[i].size = box.size
		if i < _frames_of.size():
			var k: float = HUD_SCALE[mode] * minf(_screen.x / 1920.0, _screen.y / 1080.0)
			_frames_of[i].position = box.position
			_frames_of[i].scale = Vector2.ONE * k
			_frames_of[i].size = box.size / k
		if not _huds.is_empty():
			_huds[i].queue_redraw()
	if mode == "quad" and _board != null:
		_geo = {"cell": spare}
		_track_map.position = Vector2(spare.position.x, spare.position.y + spare.size.y * 0.66)
		_track_map.size = Vector2(spare.size.x, spare.size.y * 0.34)
		_board.position = spare.position
		_board.size = Vector2(spare.size.x, spare.size.y * 0.66)
		_frame.size = _screen
		_board.queue_redraw()
		_frame.queue_redraw()
	if mode != "optimized":
		return
	_frame.size = _screen
	var map: Rect2 = _geo["map"]
	_track_map.position = map.position
	_track_map.size = map.size
	var info: Rect2 = _geo["info"]
	_board.position = info.position
	_board.size = info.size
	_board.queue_redraw()
	_frame.queue_redraw()


## Optimized: what view `i` shows: its own shape and the corner triangle its gauges stand on.
func _under(i: int) -> PackedVector2Array:
	var own: PackedVector2Array = _geo["polys"][i]
	var box: Rect2 = _geo["views"][i]
	var a: Vector2 = _geo["corners"][i][1]
	var b: Vector2 = _geo["corners"][i][2]
	var corner := box.position if i == 0 else box.end
	# the cut across the corner is replaced by the corner itself
	var out := PackedVector2Array()
	for p in own:
		if p.is_equal_approx(a):
			out.append_array(PackedVector2Array([corner, a] if i == 1 else [a]))
		elif p.is_equal_approx(b):
			out.append_array(PackedVector2Array([b] if i == 1 else [b, corner]))
		else:
			out.append(p)
	return out


## The rivals' speech, drawn in each player's own view.
func show_bubbles(bubbles: Bubbles) -> void:
	for i in _views.size():
		var shout := BubbleView.new()
		shout.bubbles = bubbles
		shout.camera = _cameras[i]
		_lines[i].get_parent().add_child(shout)


## Player `i` is home: that view's camera stays where it is, at the finish line, under the red band
## with their own place; their gauges go.
func finish(i: int, place: int, time: float) -> void:
	_cameras[i].set_process(false)
	_bands[i].play(str(Game.get_setting(Game.car_key(i))), place, Game.format_time(time), str(Game.get_map(str(_world.get("route_id"))).get("name", "")))
	if i < _full.size():
		_full[i].hide_hud()
	if i < _maps.size():
		_maps[i].hide()


func _race() -> RaceField:
	return Game.race as RaceField if is_instance_valid(Game.race) else null


func _process(delta: float) -> void:
	for i in _polys.size():
		# a camera that stays at the flag is not fast, and the blur would smear the celebration
		var fast := Game.state == Game.State.RACING and _cameras[i].is_processing()
		_lines[i].visible = fast
		if _polys[i].material != null:
			(_polys[i].material as ShaderMaterial).set_shader_parameter("blur", PostFX.blur(_cars[i]) if fast else 0.0)
	if _screen != get_viewport().get_visible_rect().size \
			or not is_equal_approx(_pixels, get_viewport().get_final_transform().get_scale().y):
		_place()
	# the full HUDs come up once there is a race to read
	for i in _full.size():
		var full := _full[i]
		if not full.shown and not _bands[i].visible and _race() != null and not _race().entrants.is_empty():
			full.setup(str(_world.get("route_id")), Game.MODE_RACE) # a split screen is always a race
			full.show_hud()
	# the HUDs and maps are redrawn by turns, one a frame (two with four to draw)
	var n := _views.size()
	for k in (1 if n == 2 else 2):
		_turn = (_turn + 1) % n
		if not _huds.is_empty():
			_huds[_turn].queue_redraw()
		if mode == "quad":
			var map := _maps[_turn]
			map.position = (SplitLayout.cards(_huds[_turn].size)["map"] as Rect2).position
			var race := _race()
			if race != null and is_instance_valid(_cars[_turn]):
				map.follow_car(_cars[_turn], race.track, race, delta * (2.0 if n == 2 else n * 0.5))
	if _board == null:
		return
	if _turn == 0:
		_track_map.refresh()
	_board_wait -= delta
	if _board_wait <= 0.0:
		_board_wait = BOARD_EVERY
		_board.queue_redraw()


func _text(on: Control, at: Vector2, text: String, size_px: int, color: Color = UITheme.INK, centred := false) -> void:
	var f: Font = UITheme.FONT_TITLE
	if centred:
		at.x -= _width(text, size_px) * 0.5
	on.draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 8, Color(0, 0, 0, 0.7))
	on.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, color)


func _width(text: String, size_px: int) -> float:
	return UITheme.FONT_TITLE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x


func _draw_hud(i: int) -> void:
	if not is_instance_valid(_cars[i]) or _bands[i].visible:
		return
	var hud := _huds[i]
	var car: Car = _cars[i]
	var race := _race()
	if mode == "optimized":
		_draw_corner(hud, car, i)
		if race != null:
			var view: Rect2 = _geo["views"][i]
			var s: float = _geo["scale"]
			var sectors := race.sector_view(car)
			var top := view.position.y + 16.0 * s if i == 0 else view.end.y - 22.0 * s - SectorStrip.height(sectors, 0.66 * s)
			SectorStrip.paint(hud, view.get_center().x, top, sectors, 0.66 * s)
		return
	var entry: RaceField.Entrant = race.entrant_of(car) if race != null else null
	var driver := car.get_node_or_null(^"ArcadeDriver") as ArcadeDriver
	var cards := SplitLayout.cards(hud.size)
	# top left: who, where, which lap
	var left: Rect2 = cards["lap"]
	var top := left.position.y
	hud.draw_style_box(_panel, left)
	_text(hud, Vector2(left.position.x + 24, top + 22), "PLAYER %d" % (i + 1), UITheme.CAPTION, UITheme.PLAYERS[i])
	if entry != null:
		_text(hud, Vector2(left.position.x + 22, top + 54), "%d / %d" % [entry.position, race.entrants.size()], UITheme.HEAD)
		_text(hud, Vector2(left.position.x + 20, top + 78), ("LAP %d / %d" % [mini(entry.laps_done + 1, race.laps), race.laps]) if race.track.closed else ("ROAD %d%%" % clampi(int(100.0 * entry.dist / race.track.length), 0, 100)), UITheme.BODY)

	# top centre: the speed
	var mid: Rect2 = cards["speed"]
	hud.draw_style_box(_panel, mid)
	_text(hud, Vector2(mid.get_center().x, top + 54), str(roundi(absf(car.speed_kmh))), UITheme.TITLE, UITheme.INK, true)
	_text(hud, Vector2(mid.get_center().x, top + 78), "km/h", UITheme.CAPTION, UITheme.RED, true)

	# top right: the gear with its rev lamps
	_draw_gear(hud, car, cards["gear"])

	if race != null:
		SectorStrip.paint(hud, mid.get_center().x, mid.end.y + 6.0, race.sector_view(car), 0.5)

	if driver != null:
		# under the lap card: one red cell per charge, more add to the right
		var using := driver.nitro_left > 0.0
		var box: Rect2 = cards["nos"]
		box.size.x = 24 + NosGauge.slots(driver.nitro, using, driver.bottle_shown()) * 24
		hud.draw_style_box(_panel, box)
		NosGauge.row(hud, box.position.x + 12.0, box.end.y - 4.0, 29.0, 24.0, driver.nitro, using, driver.bottle_shown())


## Optimized: speed, gear with rev lamps and NOS stacked in the player's corner triangle.
## Player 2's rows end at the right edge.
func _draw_corner(hud: Control, car: Car, i: int) -> void:
	var s: float = _geo["scale"]
	var rows: Dictionary = _geo["rows"][i]

	var speed: Rect2 = rows["speed"]
	var number := str(roundi(absf(car.speed_kmh)))
	var big := roundi(56 * s)
	var small := roundi(16 * s)
	var wide := _width(number, big)
	var x := speed.position.x if i == 0 else speed.end.x - wide - 8.0 * s - _width("km/h", small)
	_text(hud, Vector2(x, speed.position.y + 58.0 * s), number, big)
	_text(hud, Vector2(x + wide + 8.0 * s, speed.position.y + 58.0 * s), "km/h", small, UITheme.RED)

	var gear: Rect2 = rows["gear"]
	var limit := maxf(car.max_rpm, 1000.0)
	var at_limit := car.rpm >= limit * 0.93
	_text(hud, gear.position + Vector2(0, 50.0 * s), "R" if car.gear < 0 else str(maxi(car.gear, 1)), roundi(46 * s),
			UITheme.RED if at_limit else UITheme.INK)
	_draw_lamps(hud, car, Rect2(gear.position.x + 48.0 * s, gear.position.y + 20.0 * s, gear.size.x - 48.0 * s, 24.0 * s), 3.0 * s)

	var driver := car.get_node_or_null(^"ArcadeDriver") as ArcadeDriver
	if driver == null:
		return
	var nos: Rect2 = rows["nos"]
	var using := driver.nitro_left > 0.0
	var n := NosGauge.slots(driver.nitro, using)
	# more charges, narrower cells: the row never grows
	var pitch := minf(24.0 * s, nos.size.x / n)
	var at := nos.position.x if i == 0 else nos.end.x - n * pitch
	NosGauge.row(hud, at, nos.end.y - 3.0 * s, 32.0 * s, pitch, driver.nitro, using, driver.bottle_shown())


## The black ground of the corner triangles and shared panels: no lines or borders round it.
func _draw_frame() -> void:
	var s: float = _geo["scale"]
	for key in ["info", "map"]:
		_frame.draw_rect(_geo[key], SHADE)
	for i in 2:
		_frame.draw_colored_polygon(_geo["corners"][i], UITheme.PANEL) # see-through, as the gauges
func _lamp(hud: Control, box: Rect2, color: Color) -> void:
	_cell.bg_color = color
	hud.draw_style_box(_cell, box)


## Eight slanted rev lamps filling `row`: they light with the revs and all flash at the limit.
func _draw_lamps(hud: Control, car: Car, row: Rect2, space: float) -> void:
	var limit := maxf(car.max_rpm, 1000.0)
	var lit := int(round(clampf((car.rpm - 900.0) / (limit * 0.93 - 900.0), 0.0, 1.0) * REV_CELLS))
	var at_limit := car.rpm >= limit * 0.93
	# the gaps sit between the lamps only, so the last one ends where the row does
	var cell := (row.size.x + space) / REV_CELLS
	for k in REV_CELLS:
		var on := Color("f4f4f0") if k < 4 else UITheme.RED
		if at_limit:
			on = Color("ff2a20") if Time.get_ticks_msec() % 160 < 80 else Color("ffffff")
		_lamp(hud, Rect2(row.position.x + k * cell, row.position.y, cell - space, row.size.y),
				on if k < lit else Color(1, 1, 1, 0.12))


## The gear card of the straight splits: the lamps over the gear number.
func _draw_gear(hud: Control, car: Car, box: Rect2) -> void:
	hud.draw_style_box(_panel_right, box)
	# the card leans, so its middle is further left near the top and further right near the foot
	var lean := func(y: float) -> float: return (box.size.y * 0.5 - y) * -UITheme.LEAN
	_draw_lamps(hud, car, Rect2(box.position.x + 14.0 + lean.call(18.0), box.position.y + 10.0, box.size.x - 28.0, 16.0), 3.0)
	var at_limit := car.rpm >= maxf(car.max_rpm, 1000.0) * 0.93
	var gear := "R" if car.gear < 0 else str(maxi(car.gear, 1))
	_text(hud, Vector2(box.get_center().x + lean.call(62.0), box.position.y + 80.0), gear, UITheme.TITLE, UITheme.RED if at_limit else UITheme.INK, true)
