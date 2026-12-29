extends SubViewportContainer
## The scene behind the track cards: the player's car driving the start of a track, seen by a film
## camera (camera/shot_rig.gd). It draws a track's preview (widgets/track_views.gd), which must be ready
## when asked for, so changing track is instant. A theatre is used again for the next one.

const TrackViews := preload("res://scripts/ui/widgets/track_views.gd")
const PaintedSky := preload("res://scripts/world/painted_sky.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const RoadMesh := preload("res://scripts/world/road_mesh.gd")
const SunAir := preload("res://scripts/world/sun_air.gd")
const Falls := preload("res://scripts/world/falls.gd")
const Plumes := preload("res://scripts/world/plumes.gd")
const ShotRig := preload("res://scripts/camera/shot_rig.gd")
const PaceBot := preload("res://scripts/ai/pace_bot.gd")
const SHADER := preload("res://shaders/track.gdshader")
const SPEED := 42.0 ## m/s
const SPIN := 17.0 ## rad/s the wheels are shown turning: faster and the spokes seem to stand still
const SIGHT := 1000.0 ## metres: the preview holds only what is worth drawing

## Draw every other frame: set while two pictures share the screen.
var easy := false
var turn := 0
## The camera: whoever shows this advances it, and two theatres that take turns share one.
var rig: ShotRig

var _heading := Vector3.ZERO
var _id := ""
var _view := SubViewport.new()
var _cam := Camera3D.new()
var _env := WorldEnvironment.new()
var _sun := DirectionalLight3D.new()
var _car: Car
var _visuals: CarVisuals
var _spin := 0.0
var _track: Track
var _blocks: Array[MeshInstance3D] = [] ## used again from track to track
var _used := 0 ## how many of them hold this track
var _moving := Node3D.new() ## the waterfalls and plumes of this track
var _mat := ShaderMaterial.new()
var _run := 800.0
var _s := 0.0
var _frame := 0


func _init() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.own_world_3d = true
	_view.handle_input_locally = false
	_view.gui_disable_input = true
	_view.msaa_3d = Viewport.MSAA_2X
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_view)
	_cam.far = 2000.0
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_view.add_child(_cam)
	_view.add_child(_env)
	_view.add_child(_sun)
	_view.add_child(_moving)
	_mat.shader = SHADER


## True once a track has been put in.
func live() -> bool:
	return _track != null


func track_id() -> String:
	return _id


func show_track(id: String) -> void:
	_id = id
	var view := TrackViews.view(id)
	var head_: Dictionary = view["head"]
	_set_up(head_, view["floats"])
	var meshes: Array = view["meshes"]
	var skins: PackedInt32Array = view["skins"]
	var roads := RoadMesh.materials(head_, bool(AlgoLib.card(id).get("night", false)))
	SunAir.apply(head_, PaintedSky.sun_at(_sun.basis.z), [_mat] + roads)
	var radii: PackedFloat32Array = view["radii"]
	_used = 0
	for mesh: ArrayMesh in meshes:
		if _used == _blocks.size():
			var mi := MeshInstance3D.new()
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_view.add_child(mi)
			_blocks.append(mi)
		# a kept mesh may come from the other theatre
		mesh.surface_set_material(0, _mat if skins[_used] < 0 else roads[skins[_used]])
		_blocks[_used].mesh = mesh
		_blocks[_used].visible = true
		_blocks[_used].visibility_range_end = SIGHT + radii[_used] + 8.0
		_used += 1
	for i in range(_used, _blocks.size()):
		_blocks[i].visible = false
		_blocks[i].mesh = null
	_add_moving(head_, view["water"])
	if _car == null:
		_add_car()
	_drive(0.0)


func _process(delta: float) -> void:
	_frame += 1
	if _track == null or not is_visible_in_tree():
		return
	_drive(delta / maxf(Engine.time_scale, 0.001))
	if modulate.a > 0.0 and (not easy or _frame % 2 == turn % 2):
		_view.render_target_update_mode = SubViewport.UPDATE_ONCE


func _set_up(meta: Dictionary, floats: PackedFloat32Array) -> void:
	var fog := _fog(meta)
	for key: String in fog:
		_mat.set_shader_parameter(key, fog[key])
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var card := AlgoLib.card(_id)
	env.sky = PaintedSky.make(meta, str(card.get("look", "")), bool(card.get("night", false)))
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(str(meta["amb"]))
	env.ambient_light_energy = 0.8
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env.environment = env
	var dir := Vector3(meta["sun"][0], meta["sun"][1], meta["sun"][2]).normalized()
	_sun.basis = Basis.looking_at(-dir, Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT)
	_sun.light_color = Color(str(meta["sun_col"]))
	_track = Track.new()
	_track.setup(floats, meta["road"], bool(meta.get("closed", true)))
	_run = float(meta["run"])
	_s = _track.start_s
	_heading = Vector3.ZERO


func _fog(meta: Dictionary) -> Dictionary:
	return {"fog_color": Color(str(meta["horizon"])), "fog_near": float(meta["fog"][0]), "fog_far": float(meta["fog"][1])}


func _add_moving(meta: Dictionary, water: PackedByteArray) -> void:
	for old in _moving.get_children():
		old.queue_free()
	var falls: Array = meta.get("falls", [])
	if not falls.is_empty():
		for sheet in Falls.make(falls, water, -int(falls[0]["offset"]), _fog(meta)):
			_moving.add_child(sheet)
	var plumes := Plumes.make(meta.get("plumes", []), _fog(meta))
	if plumes != null:
		_moving.add_child(plumes)


func _add_car() -> void:
	var game: Node = get_node("/root/Game")
	var entry: Dictionary = game.current_car()
	_car = (load(str(entry["scene"])) as PackedScene).instantiate() as Car
	_car.controlled_by_player = false
	_car.with_audio = false
	_car.process_mode = Node.PROCESS_MODE_DISABLED
	# moved every frame here: blending between physics ticks would throw it back and forth
	_car.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_car.freeze = true
	_view.add_child(_car)
	var c: Dictionary = game.car_colors()
	_car.set_livery(c["primary"], c["secondary"])
	CarLook.apply(_car)
	_visuals = _car.get_node(^"Visuals") as CarVisuals
	CarPlates.add(_car)
	_car.add_child(PaceBot.blob_shadow())


## The car a step further along the road, with the camera riding along.
func _drive(delta: float) -> void:
	_s += SPEED * delta
	_spin = wrapf(_spin + SPIN * delta, 0.0, TAU)
	_visuals.roll(_spin)
	if _s > _track.start_s + _run: # the preview ends: from the line again
		_s = _track.start_s
		_heading = Vector3.ZERO
	var here := _track.position_at_abs(_s)
	var ahead := (_track.position_at_abs(_s + 3.0) - here).normalized()
	_car.global_transform = Transform3D(Basis.looking_at(ahead, Vector3.UP), here)
	var flat := Vector3(ahead.x, 0.0, ahead.z).normalized()
	_heading = flat if _heading == Vector3.ZERO else _heading.slerp(flat, 1.0 - exp(-delta * 1.6)).normalized()
	rig.place(_cam, here, _heading, func(on: float) -> float: return _track.position_at_abs(_s + on).y)
