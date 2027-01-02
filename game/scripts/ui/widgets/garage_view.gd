extends SubViewportContainer
## The workshop a car is chosen in, after the old Lotus games: a plank wall, two mechanics in blue,
## tyre stacks, a coiled hose, and the car on a dynamometer in the middle, seen from its front corner, its
## driven wheels turning. The right stick walks the camera round the shop.
## A room of its own (its own 3D world). `variant` 1 is player 2's: another paint on the walls,
## the props the other way round and the car facing right.

const PaceBot := preload("res://scripts/ai/pace_bot.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")
const LampAir := preload("res://scripts/world/lamp_air.gd")
const WorkshopMesh := preload("res://scripts/ui/widgets/workshop_mesh.gd")
const SHADER := preload("res://shaders/workshop.gdshader")
const FLOOR_SHADER := preload("res://shaders/workshop_floor.gdshader")
const SHAFT_SHADER := preload("res://shaders/window_shaft.gdshader")
const INK_SHADER := preload("res://shaders/post_ink.gdshader")
## What a thing is made of; AUTO tells it from the colour.
enum Stuff { AUTO = -1, CLOTH, PAINT, STEEL, WOOD, BRICK, RUBBER, GLOW, EVENING }
const DYNO_H := 0.24 ## the car stands this high, on the rollers
const RAMP := 1.1 ## length of the ramp up to it
const HOME := 0.75 ## radians from side-on towards the nose: where the camera stands first
const ROLL := 14.0 ## wheel speed on the rollers, rad/s
const FRONT := 12.0 ## the wall behind the camera
const WALL := 11.5 ## the side walls, either way
const LAMPS: Array[Vector3] = [Vector3(-2.6, 3.8, -1.6), Vector3(2.6, 3.8, -1.6), Vector3(-2.6, 3.8, -6.0), Vector3(2.6, 3.8, -6.0),
		Vector3(-6.0, 3.8, -10.0), Vector3(6.0, 3.8, -10.0), Vector3(0.0, 3.8, 7.0)] ## the bulbs (workshop.gdshaderinc)
const WINDOWS: Array[float] = [-5.7, 3.6, 6.1] ## along the far wall, between what hangs on it; mirrored in the other shop
const SUN_RAY := Vector3(0.12, -0.42, 0.9) ## the way the evening falls in through them
const HOUSE_LAYER := 2 ## of the room: the lights of the cars leave it alone

var variant := 0
## Camera: horizontal field of view (degrees), distance, and how far right and down of the
## middle of the picture the car stands (fractions of the width / height).
var fov := 60.0
var distance := 7.4
var car_at := Vector2(0.09, 0.09)

## Share of the full roundness: split screen's small rooms are built lighter.
var detail := 1.0
var view := SubViewport.new()
var camera := Camera3D.new()
var car: Node3D ## the one showing
var _cars: Dictionary = {} ## car id -> its holder in the room, built once and kept hidden
var _paints: Dictionary = {} ## car id -> the paint it wears
var _waiting: Array = [] ## cars still to be built, one a frame
var turn := 0.0: ## radians the camera has walked round the shop
	set(value):
		turn = value
		if camera.is_inside_tree():
			_aim()
var _drive := "FWD"
var _rollers: Array = [] ## [mesh, on the front axle]
var _fan := Node3D.new() ## the blades before the car's nose
var _angle := 0.0
var _stuff := Stuff.AUTO ## of what is being built
var _rich := false ## can show shadows, reflections, glints and ink: not in small rooms or on a chip built into a processor
var _extras: Array[Node3D] = [] ## what draws them, hidden on Low
var _furnished := false
var _skin := ShaderMaterial.new()
var _floor_skin := ShaderMaterial.new()
var _image: Node3D ## the room and the car upside down under the floor
var _dark_glass := StandardMaterial3D.new() ## of the car's image: real glass would be drawn over the floor
var _black := StandardMaterial3D.new() ## all there is to see of a locked car
var _price := Control.new() ## over the picture: what the locked car showing costs
var _missing := 0 ## amethysts, until the car showing opens
var _twins: Array = [] ## [part of the car showing, its image]


func _init(p_variant: int = 0) -> void:
	variant = p_variant
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	view.own_world_3d = true
	_dark_glass.albedo_color = CarLook.WINDOW
	_dark_glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_black.albedo_color = Color.BLACK
	_black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_black.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA # drawn after the ink, whose lines would tell too much, and before the floor
	_black.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
	_black.render_priority = -20
	var strong := detail >= 1.0 and not Quality.big_for_chip(get_window())
	_rich = strong and not Quality.small_chip()
	view.msaa_3d = Viewport.MSAA_2X if strong else Viewport.MSAA_DISABLED
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(view)
	move_child(view, 0)
	_price.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_price.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_price.draw.connect(_draw_price)
	add_child(_price)
	move_child(_price, 1)
	Game.settings_changed.connect(_set_quality)
	view.add_child(camera)
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	resized.connect(_aim)
	_aim()


## The room itself, built when its first car comes in: the game starts sooner without it.
func furnish() -> void:
	if _furnished:
		return
	_furnished = true
	_build_room()
	_set_quality()


func _set_quality() -> void:
	var on := _rich and str(Game.get_setting("quality")) != "low"
	for extra in _extras:
		extra.visible = on
	for skin: ShaderMaterial in [_skin, _floor_skin]:
		skin.set_shader_parameter("rich", 1.0 if on else 0.0)
	_floor_skin.set_shader_parameter("mirror", 1.0 if on else 0.0)


func running(on: bool) -> void:
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED


func clear() -> void:
	for holder: Node3D in _cars.values():
		holder.queue_free()
	_cars.clear()
	_paints.clear()
	_waiting.clear()
	car = null


func _aim() -> void:
	camera.fov = fov
	var target := Vector3(0.0, 0.85, 0.0)
	camera.look_at_from_position(target + Vector3(sin(turn) * distance, 1.45, cos(turn) * distance), target, Vector3.UP)
	var width := 2.0 * distance * tan(deg_to_rad(fov) * 0.5)
	camera.h_offset = -car_at.x * width
	camera.v_offset = car_at.y * width * size.y / maxf(size.x, 1.0)


## A locked car's price, on the middle of its shape.
func _draw_price() -> void:
	if _missing > 0:
		Amethyst.paint_price(_price, UITheme.FONT_TITLE, camera.unproject_position(Vector3(0.0, DYNO_H + 0.6, 0.0)), size.x * 0.022, _missing, UITheme.INK)


## Stands `entry` (an entry of Game.CARS) in the room, painted `paint` ([primary, secondary]). It
## is simply there: the `others` are built behind it, hidden, in their order, so that a change is instant.
func show_car(entry: Dictionary, paint: Array, others: Array = []) -> void:
	furnish()
	var id := str(entry["id"])
	var next := _holder(entry, paint)
	if _paints[id] != paint:
		_paints[id] = paint
		(next.get_child(0) as Car).set_livery(paint[0], paint[1])
	if car != null and car != next:
		_stand(car, false)
	car = next
	_stand(car, true)
	_reflect(next)
	_drive = str(entry.get("drive", "FWD"))
	_missing = Game.gems_missing(entry)
	_price.queue_redraw()
	_waiting = others.filter(func(other: Dictionary) -> bool: return not _cars.has(str(other["id"])))


func _stand(holder: Node3D, on: bool) -> void:
	holder.visible = on
	holder.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED


## Hangs the car's parts upside down under the floor.
func _reflect(holder: Node3D) -> void:
	if _image == null:
		return
	for pair: Array in _twins:
		(pair[1] as Node).queue_free()
	_twins.clear()
	for part: MeshInstance3D in holder.get_child(0).get_node(^"Visuals").find_children("*", "MeshInstance3D", true, false):
		if part.mesh == null or not part.visible:
			continue
		var twin := MeshInstance3D.new()
		twin.mesh = part.mesh
		for i in part.mesh.get_surface_count():
			var skin := part.get_active_material(i)
			twin.set_surface_override_material(i, _dark_glass if CarLook.is_window(skin) else skin)
		twin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_image.add_child(twin)
		_twins.append([part, twin])


## The car's place in the room, built the first time.
func _holder(entry: Dictionary, paint: Array) -> Node3D:
	var id := str(entry["id"])
	if not _cars.has(id):
		var next := _car_of(entry)
		var holder := Node3D.new()
		holder.add_child(next)
		holder.add_child(PaceBot.blob_shadow())
		view.add_child(holder)
		_dress(next, paint)
		if Game.is_locked(entry):
			for part: GeometryInstance3D in next.find_children("*", "GeometryInstance3D", true, false):
				part.material_override = _black
		holder.rotation.y = _facing()
		holder.position.y = DYNO_H
		_stand(holder, false)
		_cars[id] = holder
		_paints[id] = paint
	return _cars[id]


func _car_of(entry: Dictionary) -> Car:
	var next := (load(str(entry["scene"])) as PackedScene).instantiate() as Car
	next.controlled_by_player = false
	next.with_audio = false
	next.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	next.freeze = true
	return next


## Paint and cel look, once the car is in the room.
func _dress(car_node: Car, paint: Array) -> void:
	car_node.set_livery(paint[0], paint[1])
	CarLook.apply(car_node)
	car_node.external_drive = true
	car_node.launch_hold = true


## Which way along x the car faces.
func _nose() -> float:
	return -1.0 if variant == 0 else 1.0


func _facing() -> float:
	return -PI * 0.5 * _nose()


## The camera back to where it stands first.
func face() -> void:
	turn = HOME * _nose()


func spin(by: float) -> void:
	turn = wrapf(turn + by, -PI, PI)


## True when the axle (`front` or rear) is one the car drives.
func _driven(front: bool) -> bool:
	return _drive == "AWD" or (_drive == "FWD") == front


## The engine on the dynamometer: the driven wheels and the rollers under them turn.
func _process(delta: float) -> void:
	if car == null or not is_visible_in_tree():
		return
	if not _waiting.is_empty() and Engine.get_process_frames() % 3 == 0:
		var entry: Dictionary = _waiting.pop_front()
		_holder(entry, Game.paint_of(entry).values())
	_angle = wrapf(_angle + ROLL * delta / maxf(Engine.time_scale, 0.001), 0.0, TAU)
	for w: Variant in (car.get_child(0) as Car).wheels:
		if _driven(w.is_front):
			w.spin_angle = _angle
			w.spin_speed = ROLL
	for pair: Array in _twins:
		(pair[1] as Node3D).transform = (pair[0] as Node3D).global_transform
	for r: Array in _rollers:
		if _driven(r[1]):
			(r[0] as Node3D).rotation.y = -_angle * 2.0
	_fan.rotation.x = _angle
	if _missing > 0: # it stays on the shape as the camera walks
		_price.queue_redraw()


## The dynamometer: a low steel deck with two rollers under each axle, straps to the floor.
func _dyno(room: Node3D) -> void:
	var steel := Color("34363d")
	var dark := Color("1b1c21")
	var yellow := Color("d8a514")
	var nose := _nose()
	var axles := [[Car.FRONT_AXLE_Z, true], [Car.REAR_AXLE_Z, false]]
	var xs: Array = []
	for a: Array in axles:
		xs.append(-float(a[0]) * nose)
	var lo: float = minf(xs[0], xs[1])
	var hi: float = maxf(xs[0], xs[1])
	# the deck, in three lengths so that the rollers show in the gaps
	for part: Array in [[-2.7, lo - 0.45], [lo + 0.45, hi - 0.45], [hi + 0.45, 2.7]]:
		var long: float = float(part[1]) - float(part[0])
		if long > 0.05:
			_box(Vector3(long, DYNO_H, 2.3), steel, Vector3((float(part[0]) + float(part[1])) * 0.5, DYNO_H * 0.5, 0.0), room)
	for side: float in [-1.14, 1.14]:
		_box(Vector3(5.44, DYNO_H + 0.02, 0.12), yellow, # longer than the deck, or their ends flicker
				Vector3(0.0, DYNO_H * 0.5, side), room)
	# the ramp it drove up, behind the tail
	var ramp := Node3D.new()
	ramp.position = Vector3(-2.7 * nose, DYNO_H, 0.0)
	ramp.rotation = Vector3(0.0, PI if nose > 0.0 else 0.0, -asin(DYNO_H / RAMP))
	room.add_child(ramp)
	_box(Vector3(RAMP, 0.04, 2.0), steel, Vector3(RAMP * 0.5, -0.02, 0.0), ramp)
	for side: float in [-1.04, 1.04]:
		_box(Vector3(RAMP, 0.1, 0.08), yellow, Vector3(RAMP * 0.5, -0.03, side), ramp)
	for k in 6: # grip for the tyres
		_box(Vector3(0.03, 0.02, 1.96), Color("8d9099"), Vector3(0.12 + k * 0.17, 0.005, 0.0), ramp)
	for i in 2:
		var x: float = xs[i]
		_box(Vector3(0.9, 0.04, 2.2), dark, Vector3(x, 0.02, 0.0), room)
		for side: float in [-0.74, 0.74]:
			for off: float in [-0.21, 0.21]:
				var spin_box := Node3D.new()
				spin_box.position = Vector3(x + off, DYNO_H - 0.14, side)
				spin_box.rotation.x = PI * 0.5
				room.add_child(spin_box)
				var roll := Node3D.new()
				spin_box.add_child(roll)
				_cyl(0.14, 0.14, 0.5, Color("8d9099"), Vector3.ZERO, roll)
				for k in 8: # knurls, so that the turning is seen
					_box(Vector3(0.02, 0.51, 0.02), dark, Vector3(cos(TAU * k / 8.0) * 0.138, 0, sin(TAU * k / 8.0) * 0.138), roll)
				_rollers.append([roll, axles[i][1]])
	for x: float in [-2.45, 2.45]:
		for side: float in [-0.7, 0.7]:
			_rod(Vector3(x * 0.82, 0.55, side), Vector3(x * 1.2, 0.02, side * 1.7), 0.022, Color("c4141c"), room)
	# the big fan ahead of the nose and the console
	var fan := Vector3(4.0 * nose, 0.0, -0.3)
	_box(Vector3(0.5, 0.1, 1.0), steel, fan + Vector3(0, 0.05, 0), room)
	_ring(0.5, 0.62, steel, fan + Vector3(0, 0.72, 0), room, Vector3(0, 0, PI * 0.5))
	_fan.position = fan + Vector3(0, 0.72, 0)
	room.add_child(_fan)
	for k in 6:
		var arm := Node3D.new()
		arm.rotation.x = TAU * k / 6.0
		_fan.add_child(arm)
		_box(Vector3(0.03, 0.5, 0.14), Color("71757f"), Vector3(0, 0.25, 0), arm, Vector3(0, 0.5, 0))
	var desk := Vector3(-3.7 * nose, 0.0, -1.7)
	_box(Vector3(0.5, 0.95, 0.4), Color("23326b"), desk + Vector3(0, 0.475, 0), room)
	_box(Vector3(0.62, 0.4, 0.08), dark, desk + Vector3(0, 1.2, 0), room)
	_box(Vector3(0.54, 0.32, 0.02), Color("123a1c"), desk + Vector3(0, 1.2, 0.05), room, Vector3.ZERO, true)


## A pegboard full of tools, `wide` metres, facing +z before `yaw` turns it.
func _tool_board(at: Vector3, yaw: float, wide: float, parent: Node3D) -> void:
	var silver := Color("b9bdc8")
	var board := Node3D.new()
	board.position = at
	board.rotation.y = yaw
	parent.add_child(board)
	_box(Vector3(wide, 1.7, 0.06), Color("2b2622"), Vector3.ZERO, board)
	var n := int(wide / 0.28)
	for k in n:
		var x := -wide * 0.5 + 0.2 + k * (wide - 0.3) / n
		var long := 0.8 - (k % 5) * 0.09
		match k % 4:
			0, 1: # spanner
				_tube(Vector3(x, -long * 0.5, 0.08), Vector3(x, long * 0.5, 0.08), 0.028, 0.022, silver, board)
				_ring(0.035, 0.085, silver, Vector3(x, long * 0.5 + 0.04, 0.08), board, Vector3(PI * 0.5, 0, 0))
			2: # hammer
				_tube(Vector3(x, -long * 0.5, 0.08), Vector3(x, long * 0.4, 0.08), 0.026, 0.026, Color("8a5a2a"), board)
				_box(Vector3(0.2, 0.09, 0.09), Color("3c3f47"), Vector3(x, long * 0.42, 0.08), board)
			3: # screwdriver
				_tube(Vector3(x, -0.1, 0.08), Vector3(x, 0.35, 0.08), 0.014, 0.014, silver, board)
				_tube(Vector3(x, -0.34, 0.08), Vector3(x, -0.1, 0.08), 0.042, 0.035, Color("c4141c"), board)


## A shut roller door with its red frame, facing +z before `yaw` turns it.
func _shut_door(at: Vector3, yaw: float, parent: Node3D) -> void:
	var door := Node3D.new()
	door.position = at
	door.rotation.y = yaw
	parent.add_child(door)
	var red := Color("8f0f15")
	for k in 19:
		_box(Vector3(4.2, 0.17, 0.07), Color("71757f").darkened(0.12 * (k % 2)), Vector3(0, 0.14 + k * 0.195, 0), door)
	for side: float in [-2.22, 2.22]:
		_box(Vector3(0.22, 3.95, 0.16), red, Vector3(side, 1.97, 0.03), door)
	_box(Vector3(4.66, 0.32, 0.22), red, Vector3(0, 3.95, 0.05), door)
	_box(Vector3(0.5, 0.06, 0.06), Color("15161a"), Vector3(0, 0.55, 0.07), door)


## What stands behind the camera and along the sides: shut doors, parked cars, racks and tools.
func _far_side(room: Node3D, wood: Color, rng: RandomNumberGenerator) -> void:
	_box(Vector3(24.0, 8.0, 0.2), wood.darkened(0.45), Vector3(0, 4.0, FRONT + 0.2), room)
	_stuff = Stuff.WOOD
	var x := -11.5
	while x < 11.5:
		_box(Vector3(0.46, 8.0, 0.06), wood.darkened(0.15 + rng.randf_range(0.0, 0.2)), Vector3(x + 0.25, 4.0, FRONT + 0.07), room)
		x += 0.5
	_stuff = Stuff.AUTO
	_shut_door(Vector3(-5.2, 0.0, FRONT), PI, room)
	_shut_door(Vector3(5.2, 0.0, FRONT), PI, room)
	_tool_board(Vector3(0.0, 2.3, FRONT - 0.05), PI, 4.6, room)
	_box(Vector3(4.6, 0.12, 0.7), Color("6b4a2a"), Vector3(0, 0.95, FRONT - 0.4), room)
	for k in 8:
		_box(Vector3(0.36, 0.24, 0.3), [Color("c4141c"), Color("23326b"), Color("d8a514")][k % 3], Vector3(-1.9 + k * 0.54, 1.13, FRONT - 0.4), room)
		_box(Vector3(0.08, 0.95, 0.6), Color("34363d"), Vector3(-2.2 + k * 0.63, 0.475, FRONT - 0.4), room)
	# cars waiting their turn
	for c: Array in ([[-6.0, 4], [1.2 if variant == 0 else -1.2, 6]] if detail >= 1.0 else []):
		_spare_car(int(c[1]), Vector3(float(c[0]), 0.0, FRONT - 2.0), PI * 0.5 + 0.06 * float(c[1]), room) # outside the camera's walk
	_tyres(Vector3(7.8, 0.0, FRONT - 1.2), 6, room)
	_tyres(Vector3(9.0, 0.0, FRONT - 1.7), 4, room)
	for d: Array in [[10.2, 9.0, Color("23326b")], [10.4, 8.1, Color("c4141c")], [-10.4, 9.6, Color("1f5236")]]:
		_drum(Vector3(float(d[0]), 0.0, float(d[1])), d[2], room)
	for side: float in [-1.0, 1.0]:
		var yaw := -side * PI * 0.5
		_shut_door(Vector3(side * 11.4, 0.0, 6.0), yaw, room)
		_tool_board(Vector3(side * 11.38, 2.2, 0.2), yaw, 4.0, room)
		_tool_board(Vector3(side * 11.38, 2.2, -5.0), yaw, 3.2, room)
		var chest := Color("b01218") if side < 0.0 else Color("1e4a8a")
		for z: float in [-0.6, 1.0]:
			_box(Vector3(0.6, 1.1, 1.3), chest, Vector3(side * 10.9, 0.68, z), room)
			for k in 5:
				_box(Vector3(0.02, 0.03, 1.1), Color("b9bdc8"), Vector3(side * 10.58, 0.3 + k * 0.21, z), room)


# ---------------------------------------------------------------- the room

func _seg(full: int) -> int:
	return maxi(int(full * detail), 8)


## What a thing of this colour is made of.
func _made_of(color: Color) -> Stuff:
	if color.v < 0.2:
		return Stuff.RUBBER
	if color.s < 0.25:
		return Stuff.STEEL
	return Stuff.WOOD if color.h > 0.05 and color.h < 0.12 and color.s < 0.8 and color.v < 0.6 else Stuff.PAINT


## A part of the room, `mesh` stretched by `by`; _bake gives it its place in the one mesh.
func _add(mesh: Mesh, by: Vector3, color: Color, at: Vector3, parent: Node3D, rot := Vector3.ZERO, glow := false) -> MeshInstance3D:
	var stuff := _stuff
	if glow and stuff != Stuff.EVENING:
		stuff = Stuff.GLOW
	elif stuff == Stuff.AUTO:
		stuff = _made_of(color)
	var paint := color.srgb_to_linear()
	paint.a = stuff / 8.0
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = at
	mi.rotation = rot
	mi.scale = by
	mi.set_meta(&"paint", paint)
	parent.add_child(mi)
	return mi


func _box(size_m: Vector3, color: Color, at: Vector3, parent: Node3D, rot := Vector3.ZERO, glow := false) -> MeshInstance3D:
	if minf(size_m.x, minf(size_m.y, size_m.z)) >= 0.1 and detail >= 1.0 and not glow:
		return _add(WorkshopMesh.worn_box(size_m), Vector3.ONE, color, at, parent, rot)
	return _add(WorkshopMesh.shape(WorkshopMesh.Shape.BOX), size_m, color, at, parent, rot, glow)


func _rod(a: Vector3, b: Vector3, radius: float, color: Color, parent: Node3D) -> void:
	var rod := WorkshopMesh.shape(WorkshopMesh.Shape.CYLINDER, _seg(24), 4)
	_span(_add(rod, Vector3(radius, a.distance_to(b), radius), color, (a + b) * 0.5, parent), b - a)


## Turns a part that stands upright to point along `way`.
func _span(part: MeshInstance3D, way: Vector3) -> void:
	var up := way.normalized()
	var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.FORWARD).normalized()
	part.basis = Basis(side, up, side.cross(up)) * Basis.from_scale(part.scale)


func _ball(radius: float, color: Color, at: Vector3, parent: Node3D) -> void:
	_add(WorkshopMesh.shape(WorkshopMesh.Shape.BALL, _seg(40), _seg(20) / 2), Vector3.ONE * radius, color, at, parent)


func _ring(inner: float, outer: float, color: Color, at: Vector3, parent: Node3D, rot := Vector3.ZERO) -> void:
	var ring := WorkshopMesh.shape(WorkshopMesh.Shape.RING, _seg(64), _seg(24) / 2 if detail < 1.0 else 24, inner / outer)
	_add(ring, Vector3.ONE * outer, color, at, parent, rot)


# ---------------------------------------------------------------- people

func _capsule(radius: float, height: float, color: Color, at: Vector3, parent: Node3D, rot := Vector3.ZERO) -> MeshInstance3D:
	var capsule := WorkshopMesh.shape(WorkshopMesh.Shape.CAPSULE, _seg(48), _seg(16) / 2, height / radius)
	return _add(capsule, Vector3.ONE * radius, color, at, parent, rot)


func _cyl(top: float, bottom: float, height: float, color: Color, at: Vector3, parent: Node3D, rot := Vector3.ZERO, glow := false) -> MeshInstance3D:
	var cylinder := WorkshopMesh.shape(WorkshopMesh.Shape.CYLINDER, _seg(56), 1, top / bottom)
	return _add(cylinder, Vector3(bottom, height, bottom), color, at, parent, rot, glow)


## A limb as two tapered tubes with a round joint: shoulder or hip, elbow or knee, hand or foot.
func _limb(a: Vector3, b: Vector3, c: Vector3, r: float, upper: Color, lower: Color, parent: Node3D) -> void:
	_ball(r * 1.05, upper, a, parent)
	_tube(a, b, r, r * 0.85, upper, parent)
	_ball(r * 0.87, upper, b, parent)
	_tube(b, c, r * 0.84, r * 0.66, lower, parent)


func _tube(a: Vector3, b: Vector3, ra: float, rb: float, color: Color, parent: Node3D) -> void:
	_span(_cyl(rb, ra, a.distance_to(b), color, (a + b) * 0.5, parent), b - a)


## A mechanic in blue overalls and cap, facing +z. `pose`: "stand" (spanner in hand), "lean"
## (bent over the car) or "kneel" (down at a wheel).
func _mechanic(at: Vector3, pose: String, face: float, parent: Node3D) -> void:
	_stuff = Stuff.CLOTH
	var man := Node3D.new()
	man.position = at
	man.rotation.y = face
	parent.add_child(man)
	var blue := Color("2a3d80")
	var dark := Color("1c2752")
	var skin := Color("c98a62")
	var boot := Color("17171b")
	var hip := 0.96
	if pose == "kneel":
		hip = 0.58
		_limb(Vector3(-0.14, hip, 0.0), Vector3(-0.19, 0.55, 0.46), Vector3(-0.19, 0.09, 0.44), 0.125, blue, blue, man)
		_limb(Vector3(0.14, hip, 0.0), Vector3(0.18, 0.11, 0.18), Vector3(0.19, 0.11, -0.3), 0.125, blue, blue, man)
		_capsule(0.085, 0.3, boot, Vector3(-0.19, 0.06, 0.52), man, Vector3(PI * 0.5, 0, 0))
		_capsule(0.085, 0.3, boot, Vector3(0.19, 0.1, -0.4), man, Vector3(PI * 0.5, 0, 0))
	else:
		for x: float in [-0.15, 0.15]:
			_limb(Vector3(x, hip, 0.0), Vector3(x * 1.15, 0.52, 0.02), Vector3(x * 1.25, 0.12, 0.0), 0.125, blue, blue, man)
			_capsule(0.09, 0.34, boot, Vector3(x * 1.25, 0.08, 0.07), man, Vector3(PI * 0.5, 0, 0))
	var body := Node3D.new()
	body.position.y = hip
	body.rotation.x = 0.55 if pose == "lean" else (0.2 if pose == "kneel" else 0.04)
	man.add_child(body)
	_cyl(0.235, 0.225, 0.2, blue, Vector3(0, 0.08, 0), body).scale.z *= 0.72
	_cyl(0.245, 0.245, 0.07, boot, Vector3(0, 0.17, 0), body).scale.z *= 0.74 # belt
	_box(Vector3(0.09, 0.06, 0.02), Color("b9bdc8"), Vector3(0, 0.17, 0.18), body)
	_cyl(0.33, 0.23, 0.46, blue, Vector3(0, 0.43, 0), body).scale.z *= 0.66 # chest
	_capsule(0.15, 0.7, blue, Vector3(0, 0.64, 0), body, Vector3(0, 0, PI * 0.5)) # shoulders
	_box(Vector3(0.022, 0.5, 0.012), Color("b9bdc8"), Vector3(0, 0.44, 0.185), body) # zip
	_box(Vector3(0.15, 0.11, 0.015), dark, Vector3(-0.14, 0.53, 0.19), body) # pocket
	_box(Vector3(0.09, 0.03, 0.02), Color("c4141c"), Vector3(0.13, 0.57, 0.195), body) # name tab
	for x: float in [-0.08, 0.08]:
		_box(Vector3(0.12, 0.1, 0.04), dark, Vector3(x, 0.74, 0.15), body, Vector3(0.3, 0, x * 5.0)) # collar
	_cyl(0.085, 0.095, 0.12, skin, Vector3(0, 0.79, 0), body) # neck
	for x: float in [-1.0, 1.0]:
		var shoulder := Vector3(x * 0.38, 0.64, 0.0)
		var elbow := Vector3(x * 0.47, 0.33, 0.1)
		var hand := Vector3(x * 0.36, 0.14, 0.38)
		if pose == "stand" and x > 0.0:
			elbow = Vector3(0.5, 0.4, 0.14)
			hand = Vector3(0.34, 0.52, 0.42)
		_limb(shoulder, elbow, hand, 0.098, blue, skin, body)
		_ball(0.074, skin, hand, body)
		_capsule(0.028, 0.11, skin, hand + Vector3(-x * 0.055, 0.02, 0.05), body, Vector3(0.9, 0, x * 0.5)) # thumb
		for f in 4:
			_capsule(0.017, 0.095, skin, hand + Vector3((f - 1.5) * 0.031, -0.055, 0.045), body, Vector3(0.6, 0, 0))
		_ring(0.062, 0.084, dark, hand.lerp(elbow, 0.22), body, Vector3(1.0, 0, -x * 0.35)) # cuff
		if pose != "lean" and x > 0.0:
			_tube(hand + Vector3(0, -0.04, 0.02), hand + Vector3(0.02, 0.26, 0.1), 0.022, 0.022, Color("b9bdc8"), body)
			_ring(0.028, 0.062, Color("b9bdc8"), hand + Vector3(0.022, 0.3, 0.114), body, Vector3(PI * 0.5, 0, 0))
	var head := Node3D.new()
	head.position = Vector3(0, 0.98, 0.01)
	head.rotation.x = -body.rotation.x * 0.6
	body.add_child(head)
	_ball(0.17, skin, Vector3.ZERO, head)
	_ball(0.135, skin, Vector3(0, -0.055, 0.035), head) # jaw
	_capsule(0.032, 0.085, skin.darkened(0.08), Vector3(0, -0.005, 0.17), head, Vector3(-0.3, 0, 0)) # nose
	for x: float in [-1.0, 1.0]:
		_ball(0.038, skin, Vector3(x * 0.17, 0.0, 0.0), head)
		_ball(0.022, Color("15100c"), Vector3(x * 0.062, 0.035, 0.153), head)
		_box(Vector3(0.07, 0.018, 0.02), Color("2a1c14"), Vector3(x * 0.064, 0.072, 0.155), head, Vector3(0, 0, -x * 0.12))
		_capsule(0.026, 0.1, Color("2a1c14"), Vector3(x * 0.045, -0.062, 0.165), head, Vector3(0, 0, PI * 0.5 + x * 0.25)) # moustache
	_ball(0.172, Color("2a1c14"), Vector3(0, 0.02, -0.022), head) # hair
	_cyl(0.135, 0.185, 0.11, blue, Vector3(0, 0.135, -0.005), head)
	_ball(0.028, dark, Vector3(0, 0.195, -0.005), head)
	_cyl(0.12, 0.12, 0.022, dark, Vector3(0, 0.095, 0.16), head).scale.z *= 0.75 # peak
	_stuff = Stuff.AUTO


func _tyres(at: Vector3, count: int, parent: Node3D) -> void:
	for k in count:
		var y := at.y + 0.13 + k * 0.245
		var x := at.x + (0.05 if k % 2 else -0.03)
		_ring(0.22, 0.46, Color("15151a"), Vector3(x, y, at.z), parent)
		_ring(0.16, 0.24, Color("8d9099"), Vector3(x, y, at.z), parent)
		for tread: float in [-0.06, 0.0, 0.06]:
			_ring(0.449, 0.468, Color("2c2c33"), Vector3(x, y + tread, at.z), parent)
	# the rim of the top one: hub, five spokes and their bolts
	var top := Vector3(at.x + (0.05 if (count - 1) % 2 else -0.03), at.y + 0.13 + (count - 1) * 0.245 + 0.05, at.z)
	_cyl(0.07, 0.07, 0.06, Color("b9bdc8"), top, parent)
	for k in 5:
		var out := Vector3(cos(TAU * k / 5.0), 0.0, sin(TAU * k / 5.0))
		_rod(top + out * 0.05, top + out * 0.2, 0.022, Color("8d9099"), parent)
		_ball(0.014, Color("3c3f47"), top + out * 0.045 + Vector3(0, 0.035, 0), parent)


func _drum(at: Vector3, color: Color, parent: Node3D) -> void:
	_cyl(0.34, 0.34, 0.95, color, at + Vector3(0, 0.475, 0), parent)
	for y: float in [0.03, 0.33, 0.64, 0.93]:
		_ring(0.325, 0.37, color.darkened(0.3), at + Vector3(0, y, 0), parent)
	_cyl(0.05, 0.05, 0.04, Color("b9bdc8"), at + Vector3(0.16, 0.97, 0.06), parent)
	_ring(0.29, 0.34, color.lightened(0.12), at + Vector3(0, 0.955, 0), parent)
	for k in 10: # the lid's clamp bolts
		_ball(0.014, Color("b9bdc8"), at + Vector3(cos(TAU * k / 10.0) * 0.305, 0.985, sin(TAU * k / 10.0) * 0.305), parent)


func _spare_car(which: int, at: Vector3, yaw: float, parent: Node3D) -> void:
	var entry: Dictionary = Game.CARS[which]
	var other := _car_of(entry)
	var holder := Node3D.new()
	holder.position = at
	holder.rotation.y = yaw
	holder.add_child(other)
	parent.add_child(holder)
	_dress(other, Game.paint_of(entry).values())


# ---------------------------------------------------------------- the room

const BACK := -13.0 ## the far wall

func _build_room() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("0c0a09")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("8a8494")
	env.ambient_light_energy = 0.75
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	view.add_child(we)
	var sun := DirectionalLight3D.new() # for the cars, as all that follows
	sun.rotation_degrees = Vector3(-38.0, 22.0, 0.0)
	sun.light_energy = 0.75
	sun.light_color = Color("ffe6c8")
	sun.light_cull_mask = 1
	view.add_child(sun)
	if _rich:
		_light_the_car()

	var room := Node3D.new()
	view.add_child(room)
	var mirror := 1.0 if variant == 0 else -1.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 90 + variant
	var wood := Color("5a2f17") if variant == 0 else Color("2f4a44")
	var steel := Color("34363d")
	var silver := Color("b9bdc8")
	var red := Color("c4141c")

	_stuff = Stuff.WOOD
	# the far wall: brick footing, planks, each its own shade
	_box(Vector3(46.0, 12.0, 0.2), Color("170c06"), Vector3(0, 5.0, BACK - 0.2), room)
	var x := -20.0
	while x < 20.0:
		var wide := rng.randf_range(0.34, 0.52)
		var shade := wood.darkened(rng.randf_range(0.0, 0.28))
		_box(Vector3(wide - 0.035, 8.0, 0.08), shade, Vector3(x + wide * 0.5, 5.0, BACK), room)
		x += wide
	_stuff = Stuff.BRICK
	for row in 6:
		var bx := -20.0 + (0.3 if row % 2 else 0.0)
		while bx < 20.0:
			_box(Vector3(0.58, 0.15, 0.1), Color("6e3526").darkened(rng.randf_range(0.0, 0.3)), Vector3(bx, 0.09 + row * 0.17, BACK + 0.06), room)
			bx += 0.62
	_stuff = Stuff.AUTO
	_box(Vector3(46.0, 0.24, 0.14), wood.darkened(0.5), Vector3(0, 4.6, BACK + 0.08), room)
	# roller door with its frame
	var door_x := -0.6 * mirror
	_box(Vector3(5.4, 3.9, 0.06), Color("15161a"), Vector3(door_x, 1.95, BACK + 0.12), room)
	for k in 19:
		_box(Vector3(5.0, 0.17, 0.07), Color("71757f").darkened(0.12 * (k % 2)), Vector3(door_x, 0.14 + k * 0.195, BACK + 0.17), room)
	for side: float in [-2.65, 2.65]:
		_box(Vector3(0.22, 4.1, 0.2), red.darkened(0.25), Vector3(door_x + side, 2.05, BACK + 0.2), room)
	_box(Vector3(5.6, 0.34, 0.3), red.darkened(0.25), Vector3(door_x, 4.12, BACK + 0.2), room)
	# windows on the evening
	for wx in _windows():
		_box(Vector3(2.3, 1.5, 0.08), steel, Vector3(wx, 3.3, BACK + 0.12), room)
		_stuff = Stuff.EVENING
		_box(Vector3(2.1, 1.3, 0.04), Color.WHITE, Vector3(wx, 3.3, BACK + 0.18), room, Vector3.ZERO, true)
		_stuff = Stuff.AUTO
		for k: float in [-0.52, 0.0, 0.52]:
			_box(Vector3(0.06, 1.3, 0.04), steel, Vector3(wx + k, 3.3, BACK + 0.21), room)
		_box(Vector3(2.1, 0.06, 0.04), steel, Vector3(wx, 3.3, BACK + 0.21), room)
	# side walls
	_stuff = Stuff.WOOD
	for side: float in [-WALL, WALL]:
		var z := BACK
		while z < FRONT:
			_box(Vector3(0.1, 8.0, 0.46), wood.darkened(0.2 + rng.randf_range(0.0, 0.2)), Vector3(side, 4.0, z), room)
			z += 0.5
	_stuff = Stuff.AUTO
	# steel columns and roof beams going back
	for z: float in [-3.6, -8.0]:
		for side: float in [-10.0, 10.0]:
			_box(Vector3(0.26, 6.0, 0.08), steel, Vector3(side, 3.0, z), room)
			for f: float in [-0.13, 0.13]:
				_box(Vector3(0.05, 6.0, 0.24), steel.darkened(0.25), Vector3(side + f, 3.0, z), room)
			for k in 6:
				_ball(0.035, silver.darkened(0.4), Vector3(side, 0.4 + k * 0.9, z + 0.06), room)
		_box(Vector3(20.0, 0.3, 0.24), steel, Vector3(0, 4.55, z), room)
		_box(Vector3(20.0, 0.09, 0.3), steel.darkened(0.25), Vector3(0, 4.95, z), room)
		for k in 20:
			_rod(Vector3(-10.0 + k, 4.55, z), Vector3(-9.5 + k, 4.95, z), 0.035, steel, room)
			_rod(Vector3(-9.5 + k, 4.95, z), Vector3(-9.0 + k, 4.55, z), 0.035, steel, room)

	# concrete floor in slabs, yellow bay lines running back
	for k in 7:
		_box(Vector3(23.0, 0.004, 0.025), Color("333236"), Vector3(0, 0.002, -11.0 + k * 2.2), room)
	for k in 9:
		_box(Vector3(0.025, 0.004, 18.0), Color("333236"), Vector3(-10.0 + k * 2.5, 0.002, -4.0), room)
	_box(Vector3(7.4, 0.006, 0.12), Color("d8a514"), Vector3(0, 0.007, 1.75), room)
	for side: float in [-3.7, 3.7]:
		_box(Vector3(0.12, 0.006, 3.4), Color("d8a514"), Vector3(side, 0.007, 0.0), room)
		_box(Vector3(0.12, 0.006, 6.0), Color("d8a514"), Vector3(side * 1.45, 0.007, -7.6), room)

	# a second car up on a two-post lift at the back
	var lift_x := 3.7 * mirror
	var lift_z := -10.2 # well off the far wall, towards the car being chosen
	for side: float in [-1.45, 1.45]:
		_box(Vector3(0.28, 3.3, 0.34), red, Vector3(lift_x + side, 1.65, lift_z), room)
		_box(Vector3(0.6, 0.06, 0.7), steel, Vector3(lift_x + side, 0.03, lift_z), room)
		for k: float in [-0.7, 0.7]:
			_rod(Vector3(lift_x + side, 1.45, lift_z), Vector3(lift_x + side * 0.45, 1.45, lift_z + k), 0.06, steel, room)
	_box(Vector3(3.2, 0.14, 0.2), red, Vector3(lift_x, 3.35, lift_z), room)
	if detail >= 1.0: # one car a room is enough where four rooms are drawn at once
		_spare_car(8 if variant == 0 else 3, Vector3(lift_x, 1.5, lift_z), 0.35 * mirror + PI * 0.5 * mirror, room)

	# workbench along the far wall, with vice, boxes and cans
	var bench_x := -9.1 * mirror
	_box(Vector3(4.4, 0.12, 0.85), Color("6b4a2a"), Vector3(bench_x, 0.95, BACK + 0.7), room)
	for k: float in [-2.05, -0.7, 0.7, 2.05]:
		_box(Vector3(0.1, 0.9, 0.7), steel, Vector3(bench_x + k, 0.45, BACK + 0.7), room)
	_box(Vector3(4.3, 0.06, 0.7), steel.darkened(0.2), Vector3(bench_x, 0.3, BACK + 0.7), room)
	_box(Vector3(0.26, 0.2, 0.3), steel, Vector3(bench_x - 1.6, 1.11, BACK + 0.9), room)
	_rod(Vector3(bench_x - 1.8, 1.14, BACK + 1.05), Vector3(bench_x - 1.4, 1.14, BACK + 1.05), 0.025, silver, room)
	for k in 6:
		_cyl(0.11, 0.11, 0.26, [red, Color("23326b"), Color("d8a514")][k % 3], Vector3(bench_x - 0.6 + k * 0.28, 1.14, BACK + 0.55), room)
		_cyl(0.09, 0.11, 0.05, silver, Vector3(bench_x - 0.6 + k * 0.28, 1.29, BACK + 0.55), room)
	_box(Vector3(0.62, 0.26, 0.34), red, Vector3(bench_x + 1.6, 1.14, BACK + 0.7), room)
	_box(Vector3(0.4, 0.05, 0.05), silver, Vector3(bench_x + 1.6, 1.32, BACK + 0.7), room)
	# tool board over it: spanners, hammers, saw
	_box(Vector3(4.0, 1.5, 0.06), Color("2b2622"), Vector3(bench_x, 2.35, BACK + 0.14), room)
	for k in 11:
		var sx := bench_x - 1.75 + k * 0.33
		var long := 0.85 - (k % 6) * 0.08
		_tube(Vector3(sx, 2.35 - long * 0.5, BACK + 0.22), Vector3(sx + 0.03, 2.35 + long * 0.5, BACK + 0.22), 0.028, 0.022, silver, room)
		_ring(0.035, 0.085, silver, Vector3(sx + 0.033, 2.35 + long * 0.5 + 0.05, BACK + 0.22), room, Vector3(PI * 0.5, 0, 0))

	# racking with spare tyres and boxes
	var rack_x := 8.9 * mirror
	for k: float in [-1.6, 0.0, 1.6]:
		for dz: float in [-0.4, 0.4]:
			_box(Vector3(0.07, 3.4, 0.07), Color("23326b"), Vector3(rack_x + k, 1.7, BACK + 0.8 + dz), room)
	for y: float in [0.45, 1.55, 2.65]:
		_box(Vector3(3.3, 0.07, 0.9), steel, Vector3(rack_x, y, BACK + 0.8), room)
		for k in 4:
			if y > 2.0:
				_box(Vector3(0.6, 0.45, 0.55), Color("8a6a40").darkened(rng.randf_range(0.0, 0.3)), Vector3(rack_x - 1.2 + k * 0.8, y + 0.26, BACK + 0.8), room)
			else:
				_ring(0.2, 0.42, Color("15151a"), Vector3(rack_x - 1.2 + k * 0.8, y + 0.45, BACK + 0.8), room, Vector3(0, 0, PI * 0.5))
				_ring(0.13, 0.22, silver.darkened(0.3), Vector3(rack_x - 1.2 + k * 0.8, y + 0.45, BACK + 0.8), room, Vector3(0, 0, PI * 0.5))
	# oil drums
	for d: Array in [[-8.6, -7.2, Color("23326b")], [-7.8, -7.8, red], [-9.0, -8.2, Color("1f5236")], [3.2, -12.0, red]]:
		_drum(Vector3(float(d[0]) * mirror, 0.0, d[1]), d[2], room)
	# engine hoist with an engine hanging from it
	var hx := -3.9 * mirror
	const hz := -9.6
	for side: float in [-0.55, 0.55]:
		_box(Vector3(0.12, 0.12, 1.9), Color("d8a514"), Vector3(hx + side, 0.14, hz), room)
		for dz: float in [-0.85, 0.85]:
			_ring(0.03, 0.09, Color("15151a"), Vector3(hx + side, 0.09, hz + dz), room, Vector3(0, 0, PI * 0.5))
	_box(Vector3(1.2, 0.12, 0.14), Color("d8a514"), Vector3(hx, 0.14, hz - 0.9), room)
	_box(Vector3(0.16, 2.3, 0.16), Color("d8a514"), Vector3(hx, 1.25, hz - 0.9), room)
	_rod(Vector3(hx, 2.4, hz - 0.9), Vector3(hx, 2.75, hz + 0.5), 0.08, Color("d8a514"), room)
	_rod(Vector3(hx, 1.3, hz - 0.8), Vector3(hx, 2.45, hz - 0.2), 0.055, silver, room)
	_rod(Vector3(hx, 2.7, hz + 0.45), Vector3(hx, 1.75, hz + 0.45), 0.014, silver, room)
	_box(Vector3(0.62, 0.42, 0.8), Color("5b5e66"), Vector3(hx, 1.42, hz + 0.45), room)
	_box(Vector3(0.5, 0.16, 0.74), red, Vector3(hx, 1.7, hz + 0.45), room)
	for k in 4:
		_ring(0.035, 0.075, silver, Vector3(hx - 0.35, 1.45, hz + 0.15 + k * 0.2), room, Vector3(0, 0, PI * 0.5))
		_tube(Vector3(hx + 0.31, 1.5, hz + 0.15 + k * 0.2), Vector3(hx + 0.55, 1.22, hz + 0.15 + k * 0.2), 0.05, 0.05, Color("2b2622"), room)

	# the mechanics, at work towards the back of the shop
	_mechanic(Vector3(1.2 * mirror, 0.0, -9.3), "lean", -0.25 * mirror, room)
	_mechanic(Vector3(-3.0 * mirror, 0.0, -8.6), "kneel", 0.7 * mirror, room)
	_mechanic(Vector3(-7.6 * mirror, 0.0, -11.6), "stand", PI - 0.4 * mirror, room)
	# near the car: tyres, battery, jerrycan, tool chest, hose on its reel
	_tyres(Vector3(5.3 * mirror, 0.0, -4.4), 5, room)
	_tyres(Vector3(6.2 * mirror, 0.0, -3.7), 3, room)
	_box(Vector3(0.6, 0.38, 0.36), Color("1d1f24"), Vector3(3.0 * mirror, 0.19, -1.6), room)
	for k: float in [-0.16, 0.16]:
		_cyl(0.045, 0.045, 0.08, red if k < 0.0 else Color("23326b"), Vector3(3.0 * mirror + k, 0.42, -1.6), room)
	_box(Vector3(0.34, 0.52, 0.2), Color("a9121a"), Vector3(-4.6 * mirror, 0.26, -0.6), room, Vector3(0, 0.4, 0))
	var chest := Color("b01218") if variant == 0 else Color("1e4a8a")
	var cx := -4.6 * mirror
	_box(Vector3(1.3, 1.1, 0.6), chest, Vector3(cx, 0.68, -2.6), room)
	_box(Vector3(1.38, 0.07, 0.66), steel, Vector3(cx, 1.26, -2.6), room)
	for k in 5:
		_rod(Vector3(cx - 0.5, 0.3 + k * 0.21, -2.27), Vector3(cx + 0.5, 0.3 + k * 0.21, -2.27), 0.018, silver, room)
	for k: float in [-0.55, 0.55]:
		_ring(0.02, 0.08, Color("15151a"), Vector3(cx + k, 0.08, -2.42), room, Vector3(0, 0, PI * 0.5))
	for k in 4:
		_ring(0.46 - k * 0.012, 0.53 - k * 0.012, Color("0e0e10"), Vector3((-11.34 + k * 0.01) * mirror, 2.5 - k * 0.03, -2.3 + k * 0.03),
				room, Vector3(0.0, 0.0, PI * 0.5))
	# hanging lamps, one row behind another
	for bulb in LAMPS:
		_rod(bulb + Vector3(0, 2.2, 0), bulb + Vector3(0, 0.25, 0), 0.018, Color("101012"), room)
		_cyl(0.09, 0.34, 0.24, Color("1f4a38"), bulb + Vector3(0, 0.15, 0), room)
		_cyl(0.2, 0.2, 0.03, Color("ffd890"), bulb + Vector3(0, 0.02, 0), room, Vector3.ZERO, true)
	_dyno(room)
	_far_side(room, wood, rng)
	_fittings(room, mirror)
	_finish(room)


func _windows() -> Array:
	return WINDOWS.map(func(x: float) -> float: return x if variant == 0 else -x)


## What runs along walls and beams: pipes, cables, an extinguisher, posters and a flag.
func _fittings(room: Node3D, mirror: float) -> void:
	var copper := Color("9a5a34")
	var black := Color("141416")
	for k in 3: # pipes under the wall's beam, down beside the racking
		var y := 5.1 - k * 0.1
		var out := BACK + 0.24 + k * 0.03
		var drop := (10.95 - k * 0.12) * mirror
		_rod(Vector3(-11.2 * mirror, y, out), Vector3(drop, y, out), 0.028, copper if k == 1 else Color("71757f"), room)
		_rod(Vector3(drop, y, out), Vector3(drop, 0.1, out), 0.028, copper if k == 1 else Color("71757f"), room)
		_ball(0.036, copper, Vector3(drop, y, out), room)
	for z: float in [-3.6, -8.0]: # cables slung between the beams' joints
		for k in 5:
			var from := Vector3(-10.0 + k * 4.0, 4.5, z + 0.14)
			for j in 6:
				var a := j / 6.0
				var b := (j + 1) / 6.0
				_rod(from + Vector3(a * 4.0, -1.1 * a * (1.0 - a), 0), from + Vector3(b * 4.0, -1.1 * b * (1.0 - b), 0), 0.014, black, room)
	var hook := Vector3(-9.9 * mirror, 1.1, -3.45) # an extinguisher on a column
	_cyl(0.085, 0.085, 0.42, Color("c4141c"), hook, room)
	_ball(0.085, Color("c4141c"), hook + Vector3(0, 0.21, 0), room)
	_cyl(0.025, 0.03, 0.1, black, hook + Vector3(0, 0.33, 0), room)
	_rod(hook + Vector3(0.03, 0.34, 0), hook + Vector3(0.12, 0.05, 0.05), 0.014, black, room)
	var flag := Vector3(11.38 * mirror, 3.4, -8.4) # chequered, on the side wall
	for row in 6:
		for k in 9:
			_box(Vector3(0.02, 0.2, 0.2), Color("d8d4c8") if (row + k) % 2 else black, flag + Vector3(0, -row * 0.2, k * 0.2), room)
	var bill := Vector3(-11.38 * mirror, 2.9, -8.0) # a race bill opposite it
	_box(Vector3(0.03, 1.5, 1.1), Color("d9c9a0"), bill, room)
	_box(Vector3(0.04, 0.5, 1.0), Color("b01218"), bill + Vector3(0, 0.4, 0), room)
	for k in 4:
		_box(Vector3(0.04, 0.05, 0.8 - 0.12 * k), Color("3a3430"), bill + Vector3(0, -0.12 - k * 0.14, 0), room)


## The lamp over the car, whose shadow falls on the deck and the floor, and the lamps of the back of the
## shop as the cars there see them.
func _light_the_car() -> void:
	var spot := SpotLight3D.new()
	view.add_child(spot)
	_extras.append(spot)
	spot.look_at_from_position(Vector3(-1.2, 5.6, 2.6), Vector3(0.0, 0.3, 0.0), Vector3.UP)
	spot.spot_range = 11.0
	spot.spot_angle = 42.0
	spot.spot_angle_attenuation = 0.7
	spot.light_color = Color("ffcf94")
	spot.light_energy = 2.4
	spot.shadow_enabled = true
	spot.shadow_blur = 2.5
	view.positional_shadow_atlas_size = 2048
	for at: Vector3 in [Vector3(-4.0, 4.2, -9.0), Vector3(4.5, 4.2, -7.0), Vector3(0.0, 4.2, 8.0)]:
		var lamp := OmniLight3D.new()
		lamp.position = at
		lamp.omni_range = 10.0
		lamp.light_energy = 1.2
		lamp.light_color = Color("ffd49a")
		lamp.light_cull_mask = 1
		view.add_child(lamp)
		_extras.append(lamp)


## The room as it is drawn: its parts in one mesh, their shadows, the floor, and what hangs in the air.
func _finish(room: Node3D) -> void:
	var wall_area := Rect2(-12.0, 0.0, 24.0, 6.0)
	var floor_area := Rect2(-12.0, BACK - 0.5, 24.0, FRONT - BACK + 1.0)
	var under := WorkshopMesh.footprints(_parts(room), floor_area, func(box: AABB) -> Rect2:
			return Rect2(box.position.x, box.position.z, box.size.x, box.size.z) if box.position.y < 0.5 and box.end.y > 0.05 else Rect2())
	var behind := WorkshopMesh.footprints(_parts(room), wall_area, func(box: AABB) -> Rect2:
			return Rect2(box.position.x, box.position.y, box.size.x, box.size.y) if box.position.z > BACK + 0.09 and box.position.z < BACK + 0.4 else Rect2())
	_skin.shader = SHADER
	_floor_skin.shader = FLOOR_SHADER
	for skin: ShaderMaterial in [_skin, _floor_skin]:
		skin.set_shader_parameter("lamps", PackedVector3Array(LAMPS))
		skin.set_shader_parameter("windows", PackedFloat32Array(_windows()))
		skin.set_shader_parameter("sun_ray", SUN_RAY.normalized())
		skin.set_shader_parameter("wall_z", BACK)
		skin.set_shader_parameter("floor_dark", under)
		skin.set_shader_parameter("floor_area", _per_metre(floor_area))
		skin.set_shader_parameter("wall_dark", behind)
		skin.set_shader_parameter("wall_area", _per_metre(wall_area))
	_floor_skin.render_priority = -10 # under the cars' shadows
	var whole := _bake(room)
	var slab := PlaneMesh.new()
	slab.size = Vector2(24.0, FRONT - BACK + 1.0)
	_show(slab, _floor_skin, room).position.z = (FRONT + BACK) * 0.5
	if _rich:
		_image = Node3D.new()
		_image.scale.y = -1.0
		view.add_child(_image)
		_show(whole, _skin, _image)
		var air := Node3D.new()
		room.add_child(air)
		_hang_air(air)
		_extras.append_array([_image, air])


func _per_metre(area: Rect2) -> Vector4:
	return Vector4(area.position.x, area.position.y, 1.0 / area.size.x, 1.0 / area.size.y)


func _show(mesh: Mesh, skin: Material, parent: Node3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = skin
	mi.layers = HOUSE_LAYER
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


## The parts _add made that are still to be joined.
func _parts(room: Node3D) -> Array:
	return room.find_children("*", "MeshInstance3D", true, false).filter(func(n: Node) -> bool: return n.has_meta(&"paint"))


## The lamps' glow, the evening's shafts and the dust that drifts in them, and the ink lines of the race.
func _hang_air(air: Node3D) -> void:
	var glow := PackedFloat32Array()
	for bulb in LAMPS:
		glow.append_array([bulb.x, bulb.y, bulb.z, 0.9, 0.24, 0.04])
	air.add_child(LampAir.make(glow))
	var skin := ShaderMaterial.new()
	skin.shader = SHAFT_SHADER
	var down := SUN_RAY * (3.9 / -SUN_RAY.y)
	for wx in _windows():
		for k in 3: # sheets one beside the other, for some depth
			var from := Vector3(wx - 0.7 + k * 0.7, 3.9, BACK + 0.25)
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([from, from + Vector3(0.35, -1.2, 0), from + down, from + down + Vector3(0.35, 0, -2.0)])
			arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)])
			var sheet := ArrayMesh.new()
			sheet.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arrays)
			_show(sheet, skin, air)
	var dust := CPUParticles3D.new()
	dust.amount = 70
	dust.lifetime = 14.0
	dust.preprocess = 14.0
	dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	dust.emission_box_extents = Vector3(9.0, 1.8, 5.0)
	dust.position = Vector3(0, 2.0, -5.0)
	dust.gravity = Vector3.ZERO
	dust.initial_velocity_min = 0.02
	dust.initial_velocity_max = 0.09
	dust.spread = 180.0
	dust.color = Color(1.0, 0.72, 0.42, 0.3)
	var mote := QuadMesh.new()
	mote.size = Vector2(0.011, 0.011)
	var bright := StandardMaterial3D.new()
	bright.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bright.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bright.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	bright.vertex_color_use_as_albedo = true
	mote.material = bright
	dust.mesh = mote
	air.add_child(dust)
	var ink := ShaderMaterial.new()
	ink.shader = INK_SHADER
	ink.render_priority = -128
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	_show(quad, ink, air).custom_aabb = AABB(Vector3.ONE * -100.0, Vector3.ONE * 200.0)


## Joins the room's standing parts into one mesh, and each turning roller and the fan into one of its own: a thousand
## draws become a few, which four workshops on one screen need. Returns the room's.
func _bake(room: Node3D) -> ArrayMesh:
	var turning := _rollers.map(func(r: Array) -> Node3D: return r[0]) + [_fan]
	var homes := {room: []} # where a mesh goes -> its parts
	for part: MeshInstance3D in _parts(room):
		var home: Node3D = room
		for node: Node3D in turning:
			if node.is_ancestor_of(part):
				home = node
		homes.get_or_add(home, []).append(part)
	var whole: ArrayMesh
	for home: Node3D in homes:
		var mesh := WorkshopMesh.joined(homes[home], home.global_transform.affine_inverse())
		_show(mesh, _skin, home)
		if home == room:
			whole = mesh
	return whole
