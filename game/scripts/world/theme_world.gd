class_name ThemeWorld
extends MapWorld
## Febbre Farina's tracks (tools/febbre/build_tracks.py): one loop loaded at a time, baked
## low-poly blocks, and nothing to hit but the road and its verges. Every frame the blocks behind
## the camera (and beyond the fog) are switched off, so nothing behind the car is drawn.

## Shown when a track asked for is gone.
const FALLBACK := "wt_br_1"
const SHADER := preload("res://shaders/track.gdshader")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const TrackData := preload("res://scripts/sim/track_data.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const RoadMesh := preload("res://scripts/world/road_mesh.gd")
const WeatherFx := preload("res://scripts/world/weather_fx.gd")
const ShadeMap := preload("res://scripts/world/shade_map.gd")
const SkyLight := preload("res://scripts/world/sky_light.gd")
const LiveLights := preload("res://scripts/world/live_lights.gd")
const LampAir := preload("res://scripts/world/lamp_air.gd")
const SunAir := preload("res://scripts/world/sun_air.gd")
const SunShafts := preload("res://scripts/world/sun_shafts.gd")
const RainFx := preload("res://scripts/world/rain_fx.gd")
const ViewFeed := preload("res://scripts/world/view_feed.gd")
const Falls := preload("res://scripts/world/falls.gd")
const Plumes := preload("res://scripts/world/plumes.gd")

## Obstacle kind of the sector poles (tools/febbre/build_tracks.py).
const POLE_KIND := 7

var _environment: Environment
var _root: Node3D
var look_id := "thunder" ## which theme's dressing
var night := false
var ground_colours: Array = ["4f8a3a"] ## of the land, for the tufts of the High preset
var stone_colour := "8a8680"
var _effect := "" ## what drifts through the air (WeatherFx)
var _quality := "medium"
var _air := {} ## camera -> its WeatherFx
## The views being drawn when there is more than one (split screen); empty: the window's camera.
var cameras: Array[Camera3D] = []
var _blocks: Array[MeshInstance3D] = []
var _centres := PackedVector3Array()
var _radii := PackedFloat32Array()
var _far: float = 800.0
## Roadside junk: {s, lat, node, home, down_until}.
var obstacles: Array[Dictionary] = []
## Where the boost bottles of this race lie (CarSim.bottle_spots), the same for every player.
var bottles: Array = []
var _mat: ShaderMaterial
var _live := LiveLights.new()
var _shafts: MeshInstance3D ## of sunlight; null on a track without any
var _rain: RainFx ## null on a dry track
var _feed: ViewFeed ## tells the rain about the cameras
var _paving: Array = [] ## what the road of each sector is made of (tools/febbre/roads.py)
var _road_mats: Array[ShaderMaterial] = [] ## one a sector


func build() -> void:
	sun = DirectionalLight3D.new()
	sun.name = "Sun"
	add_child(sun)
	_environment = Environment.new()
	var we := WorldEnvironment.new()
	we.environment = _environment
	add_child(we)
	process_priority = 900 # after the cameras have moved
	select_route(map_id if has_track(map_id) else FALLBACK)
	is_built = true
	set_process(true)
	built.emit()


## A World Tour track, or a generated one whose files are there.
static func has_track(id: String) -> bool:
	return AlgoLib.exists(id)


func select_route(id: String) -> void:
	if not has_track(id):
		push_error("ThemeWorld: no track '%s'" % id)
		return
	var knocks := get_node_or_null(^"CrashFX")
	if knocks != null: # the last race's tyre marks and wreckage; on another track they would hang in the air
		remove_child(knocks)
		knocks.free()
	if id != route_id or _root == null:
		_load(id)


func _load(id: String) -> void:
	var world := AlgoLib.is_world(id)
	if world and not AlgoLib.built(id):
		AlgoLib.build_now(id)
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(
			AlgoLib.path(id, ".scene.json" if world else ".json")))
	var blob: PackedByteArray = TrackData.read_packed(AlgoLib.path(id, ".bin.gz"))
	# the dressing and the glow of a generated track follow the theme it was drawn from
	look_id = str(meta.get("look", id))
	night = bool(meta.get("night", id == "night"))
	ground_colours = meta.get("ground", ["4f8a3a"])
	stone_colour = str(meta.get("stone", "8a8680"))
	_effect = str(meta.get("effect", ""))
	_clear_air()
	if _root != null:
		remove_child(_root)
		_root.free()
	_root = Node3D.new()
	_root.name = "Track"
	_root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF # a stretch laid elsewhere must not sweep there
	add_child(_root)
	route_id = id
	map_id = id

	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	_horizon = Color(str(meta["horizon"]))
	var fog := {"fog_color": _horizon, "fog_near": float(meta["fog"][0]), "fog_far": float(meta["fog"][1])}
	for key: String in fog:
		mat.set_shader_parameter(key, fog[key])
	_far = float(meta["fog"][1])
	_blocks.clear()
	_last.clear()
	_stretches.clear()
	_mat = mat
	for c: Dictionary in meta["chunks"]:
		_add_block(_baked(blob, c, mat), c)
	_road_mats = RoadMesh.materials(meta, night)
	_paving = meta.get("paving", [])
	for r: Dictionary in meta.get("roads", []): # a track from before painted roads has them in its blocks
		var ribbon := RoadMesh.mesh(RoadMesh.arrays(blob, r))
		ribbon.surface_set_material(0, _road_mats[int(r["skin"])])
		_add_block(ribbon, r)

	for sheet in Falls.make(meta.get("falls", []), blob, 0, fog):
		_root.add_child(sheet)
	var plumes := Plumes.make(meta.get("plumes", []), fog)
	if plumes != null:
		_root.add_child(plumes)

	for entry in [["road_col", &"tarmac"], ["verge_col", &"gravel"]]:
		var body := StaticBody3D.new()
		body.name = str(entry[0])
		body.collision_layer = LAYER_WORLD
		body.collision_mask = 0
		body.set_meta(&"surface", entry[1])
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		var soup: Dictionary = meta[entry[0]]
		shape.set_faces(blob.slice(int(soup["offset"]), int(soup["offset"]) + int(soup["bytes"])).to_vector3_array())
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		_root.add_child(body)

	var junk: Array[ArrayMesh] = []
	for d: Dictionary in meta["junk"]:
		junk.append(_baked(blob, d, mat))

	var t := Track.new()
	var loop := bool(meta.get("closed", true))
	var line: Dictionary = meta["track"]
	var samples := blob.slice(int(line["offset"]), int(line["offset"]) + int(line["bytes"]))
	if world: # the road and what stands on it as they shipped, the same on every machine
		var shipped: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(AlgoLib.path(id, ".json")))
		shipped.erase("track")
		meta.merge(shipped, true)
		samples = TrackData.read_packed(AlgoLib.path(id, ".road.gz"))
	t.setup(samples.to_float32_array(), meta["road"], loop)
	track = t
	closed = loop
	_last_length = float(meta.get("last_stretch", 0.0))
	_end = t.position_at_abs(t.built_s) if _last_length > 0.0 else Vector3.ZERO
	_end_forward = t.forward_at_abs(t.built_s) if _last_length > 0.0 else Vector3.FORWARD
	spawn = _pose(meta["spawn"])
	start_line = _pose(meta["start"])
	finish_stop = _pose(meta["finish_stop"])
	arrival = Transform3D() if loop else _pose(meta["finish"])
	arrival_radius = 0.0
	arrival_progress = 0.0
	checkpoints.clear()
	for c: Dictionary in meta["checkpoints"]:
		checkpoints.append({"index": int(c["index"]), "progress": float(c["s"]),
				"position": _vec3(c["pos"]), "yaw": float(c["yaw"]), "half_width": float(c["half_width"])})
	routes = {id: {"id": id, "track": t, "closed": loop, "arrival": arrival, "spawn": spawn, "start_line": start_line,
			"checkpoints": checkpoints, "finish_stop": finish_stop}}
	info = {"bounds": meta["bounds"], "water": {}}
	obstacles.clear()
	_buckets.clear()
	if _detail != null:
		_detail.queue_free()
		_detail = null
	for o: Dictionary in meta["obstacles"]:
		var node := MeshInstance3D.new()
		node.mesh = junk[int(o["kind"])]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visibility_range_end = OBSTACLE_SEEN
		node.transform = Transform3D(Basis.looking_at(t.forward_at_abs(float(o["s"])), Vector3.UP),
				t.position_at_abs(float(o["s"]), float(o["lat"])))
		_root.add_child(node)
		obstacles.append({"s": float(o["s"]), "lat": float(o["lat"]), "node": node, "home": node.position, "basis": node.basis,
				"kind": int(o["kind"]), "down_until": 0})
	_apply_sky(meta)
	var shining: Array = [_mat] + _road_mats
	var shade := ShadeMap.apply(id, shining)
	SunAir.apply(meta, PaintedSky.sun_at(sun_dir), shining)
	_shafts = SunShafts.make(meta, shade)
	if _shafts != null:
		_root.add_child(_shafts)
	_rain = RainFx.new(shade, _horizon) if raining() else null
	if _rain != null:
		_root.add_child(_rain.root)
	_feed = ViewFeed.new(track, _rain.skins if _rain != null else ([] as Array[ShaderMaterial])) # they grow with the cars it falls on
	_air_quality()
	var lamps: PackedFloat32Array = shade.get("lamps", PackedFloat32Array())
	_live.setup(meta, night, lamps, shining)
	var air := LampAir.make(lamps)
	if air != null:
		_root.add_child(air)
	for m in _road_mats:
		m.set_shader_parameter("rain", 1.0 if raining() else 0.0)
	SkyLight.apply(meta, sun_dir, night, [_mat])


func raining() -> bool:
	return _effect == "rain"


func in_the_open(at: Vector3) -> bool:
	return _feed.in_the_open(at)


## Lets the rain burst on a car's roof and bonnet.
func wet_car(car: Node3D) -> void:
	_rain.wet_car(car)


func _air_quality() -> void:
	if _shafts != null:
		SunShafts.set_quality(_shafts, _quality, (Engine.get_main_loop() as SceneTree).root) # a world is built before it is in the tree
	if _rain != null:
		_rain.set_quality(_quality)


func _add_block(mesh: ArrayMesh, d: Dictionary) -> void:
	# beyond this it is wholly inside the fog; what is behind a camera the engine leaves out itself
	_show_block(mesh, _far + float(d["r"]) + 8.0)
	if bool(d.get("last", false)):
		_last.append(_blocks.size() - 1)


func _show_block(mesh: Mesh, seen: float) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = seen
	_root.add_child(mi)
	_blocks.append(mi)


## Past the end of an open road its last stretch comes again and again, every other time mirrored so
## that road, land and water meet at the seams. Only what the cameras can see is there.
func _lay_runout(eyes: PackedVector3Array) -> void:
	var wanted := {}
	for eye in eyes:
		var past := (eye - _end).dot(_end_forward)
		for k in range(maxi(1, floori((past - _far) / _last_length) + 1), floori((past + _far) / _last_length) + 2):
			wanted[k] = true
	var spare: Array = []
	for k: int in _stretches.keys():
		if not wanted.erase(k):
			spare.append(k)
	for k: int in wanted:
		var first: int
		if spare.is_empty():
			first = _blocks.size()
			for b in _last:
				_show_block(_blocks[b].mesh, _blocks[b].visibility_range_end)
				_blocks[-1].cast_shadow = _blocks[b].cast_shadow
		else:
			var old: int = spare.pop_back()
			first = _stretches[old]
			_stretches.erase(old)
		_stretches[k] = first
		var there := Transform3D(Basis(), _end_forward * _last_length * k)
		if k % 2 == 1:
			var f := _end_forward
			var mirror := Basis(Vector3.RIGHT - 2.0 * f.x * f, Vector3.UP - 2.0 * f.y * f, Vector3.BACK - 2.0 * f.z * f)
			there = Transform3D(mirror, _end - mirror * _end + f * _last_length * (k - 1))
		for j in _last.size():
			_blocks[first + j].transform = there


const BUCKET := 8.0
const OBSTACLE_SEEN := 300.0 ## m
const BOTTLE_LAYER := 1 << 1 ## the render layer of player 1's boost bottles; those of players 2 to 4 follow
const BOTTLE_LAYERS := 0b1111 * BOTTLE_LAYER ## the cinematics leave them out
const LIT_SHADER := preload("res://shaders/track_lit.gdshader")
const PaintedSky := preload("res://scripts/world/painted_sky.gd")
const HighDetail := preload("res://scripts/world/high_detail.gd")
var _detail: Node3D
var _horizon := Color.WHITE
var _buckets: Array = []
var _last := PackedInt32Array() ## the blocks of an open road's last stretch
var _last_length := 0.0 ## 0: there is none to repeat
var _end := Vector3.ZERO ## where the built road ends
var _end_forward := Vector3.FORWARD
var _stretches: Dictionary = {} ## how manieth repeat -> its first block


func _apply_sky(meta: Dictionary) -> void:
	var env := _environment
	env.background_mode = Environment.BG_SKY
	env.sky = PaintedSky.make(meta, look_id, night)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(str(meta["amb"]))
	env.ambient_light_energy = 0.8
	env.ambient_light_sky_contribution = 0.35 # the cars take some of their ambient from the painted sky
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var dir := Vector3(meta["sun"][0], meta["sun"][1], meta["sun"][2]).normalized()
	sun.basis = Basis.looking_at(-dir, Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT)
	sun.light_color = Color(str(meta["sun_col"]))
	sun_dir = dir
	RenderingServer.global_shader_parameter_set("sr_sun", dir)
	RenderingServer.global_shader_parameter_set("sr_shade_tint", Color(str(meta["amb"])))
	RenderingServer.global_shader_parameter_set("sr_rim_color", Color(str(meta["sun_col"])))
	RenderingServer.global_shader_parameter_set("sr_glow", 0.8 if night else 0.0)


## One block of the land or of a roadside thing. Its file holds the positions and then the colours
## (four bytes a corner, read from CUSTOM0) just as the graphics chip takes them.
static func _baked(blob: PackedByteArray, d: Dictionary, mat: Material) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var at := int(d["offset"])
	if d.has("n"):
		var n := int(d["n"])
		arrays[Mesh.ARRAY_VERTEX] = blob.slice(at, at + n * 12).to_vector3_array()
		arrays[Mesh.ARRAY_CUSTOM0] = blob.slice(at + n * 12, at + n * 16)
	else: # a track saved by an older generator: rows of x y z r g b, taken apart one by one
		var rows := blob.slice(at, at + int(d["bytes"])).to_float32_array()
		var verts := PackedVector3Array()
		var cols := PackedByteArray()
		verts.resize(rows.size() / 6)
		cols.resize(verts.size() * 4)
		for i in verts.size():
			var o := i * 6
			verts[i] = Vector3(rows[o], rows[o + 1], rows[o + 2])
			for c in 3:
				cols[i * 4 + c] = clampi(roundi(rows[o + 3 + c] * 255.0), 0, 255)
			cols[i * 4 + 3] = 255
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_CUSTOM0] = cols
	var mesh := ArrayMesh.new()
	# 16-bit positions within the block's own box: a quarter less to hold and to send
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {},
			Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	mesh.surface_set_material(0, mat)
	return mesh


## A hit piece of junk flies off down the road and comes back a few seconds later.
func knock(o: Dictionary, velocity: Vector3) -> void:
	var node: MeshInstance3D = o["node"]
	if int(o["kind"]) == POLE_KIND:
		_break_pole(node, velocity)
		return
	var home: Vector3 = o["home"]
	var away := velocity * 0.5 + Vector3(randf_range(-6.0, 6.0), 0.0, randf_range(-6.0, 6.0))
	var tw := node.create_tween()
	tw.tween_method(func(k: float) -> void:
		node.position = home + away * k + Vector3.UP * (7.0 * k - 7.0 * k * k)
		node.basis = Basis.from_euler(Vector3(k * 9.0, k * 5.0, k * 7.0)) * (o["basis"] as Basis), 0.0, 1.0, 1.0)
	tw.tween_callback(node.hide)
	tw.tween_interval(7.5)
	tw.tween_callback(func() -> void:
		node.position = home
		node.basis = o["basis"]
		node.show())


## A sector pole snaps in two above its stump; it stands again for the next lap.
func _break_pole(node: MeshInstance3D, velocity: Vector3) -> void:
	node.hide()
	var home := node.global_position
	for half in 2:
		var piece := MeshInstance3D.new()
		piece.mesh = node.mesh
		piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_root.add_child(piece)
		var from := home + Vector3.UP * (1.3 * half)
		var away := velocity * (0.35 + 0.25 * half) + Vector3(randf_range(-7.0, 7.0), 0.0, randf_range(-7.0, 7.0))
		var spin := Vector3(randf_range(6.0, 11.0), randf_range(-5.0, 5.0), randf_range(-9.0, 9.0))
		var fly := piece.create_tween()
		fly.tween_method(func(k: float) -> void:
			piece.global_transform = Transform3D(Basis.from_euler(spin * k).scaled_local(Vector3(1.0, 0.5, 1.0)),
					from + away * k + Vector3.UP * ((9.0 + 4.0 * half) * k - 11.0 * k * k)), 0.0, 1.0, 1.0)
		fly.tween_callback(piece.queue_free)
	var back := node.create_tween()
	back.tween_interval(7.5)
	back.tween_callback(node.show)


var _pickup: Node3D ## the one built; every pickup is a copy that shares its meshes


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _pickup != null:
		_pickup.free() # it is in no tree


## The race's bottles as `player` (0 to 3) sees them, put on the road.
func make_pickups(player: int) -> Array[Node3D]:
	if _pickup == null:
		_pickup = _build_pickup()
	var out: Array[Node3D] = []
	for b: Dictionary in bottles:
		var node: Node3D = _pickup.duplicate()
		for part: VisualInstance3D in node.find_children("*", "VisualInstance3D", true, false):
			part.layers = BOTTLE_LAYER << player
		add_child(node)
		node.position = track.position_at_abs(b["s"], b["lat"]) + Vector3.UP
		out.append(node)
	return out


## What the camera of a split-screen `player` draws: everything but the others' bottles.
static func split_mask(player: int) -> int:
	return 0xFFFFF & ~BOTTLE_LAYERS | BOTTLE_LAYER << player


## The boost bottle, as on the gauge: plain red, steel neck and black valve, leaning.
static func _build_pickup() -> Node3D:
	var root := Node3D.new()
	var bottle := Node3D.new()
	bottle.scale = Vector3.ONE * 0.7
	root.add_child(bottle)
	var red := Color("e0121a")
	var steel := Color("c9ccd2")
	var black := Color("17171a")
	# bottom radius, top radius, height, centre y, colour
	for part: Array in [[0.34, 0.45, 0.14, -0.73, red], [0.45, 0.45, 1.18, -0.07, red], [0.45, 0.2, 0.3, 0.67, red],
			[0.462, 0.462, 0.1, 0.3, Color("8e0c12")], [0.14, 0.14, 0.14, 0.88, steel], [0.2, 0.2, 0.16, 1.01, black],
			[0.07, 0.07, 0.16, 1.16, steel], [0.27, 0.27, 0.06, 1.25, black]]:
		var mesh := CylinderMesh.new()
		mesh.bottom_radius = part[0]
		mesh.top_radius = part[1]
		mesh.height = part[2]
		mesh.radial_segments = 20
		mesh.rings = 1
		var m := StandardMaterial3D.new()
		m.albedo_color = part[4]
		m.roughness = 0.3
		m.metallic = 0.25
		m.emission_enabled = true # readable at dusk and at night
		m.emission = (part[4] as Color) * 0.7
		mesh.material = m
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.position.y = part[3]
		bottle.add_child(mi)
	bottle.rotation.z = -0.25 # leaning, like the ones on the HUD
	# a glint ring on the road under it
	var ring := TorusMesh.new()
	ring.inner_radius = 0.75
	ring.outer_radius = 0.95
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color("ffb018")
	ring.material = glow
	var halo := MeshInstance3D.new()
	halo.mesh = ring
	halo.position.y = -1.0
	root.add_child(halo)
	return root


static func _pose(d: Dictionary) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, float(d["yaw"])), _vec3(d["pos"]))


## The colour of the road at `s`, or of the bare land beside it.
func ground_colour(s: float, beside: bool) -> Color:
	if _paving.is_empty():
		return Color("8a7a66")
	var part: Dictionary = _paving[clampi(int((fposmod(s - track.start_s, track.length) if closed else s - track.start_s) / track.length * 3.0), 0, 2)]
	return Color(str(part["verge" if beside else "base"]))


## The obstacles within a few metres of `s` along the road: they are filed in buckets, so that
## sixteen cars do not each walk the whole roadside every physics tick.
func obstacles_near(s: float) -> Array:
	if _buckets.is_empty():
		var count := int(ceilf(track.span() / BUCKET))
		_buckets.resize(count)
		for i in count:
			_buckets[i] = []
		for o: Dictionary in obstacles:
			var at := int(track.wrap_s(float(o["s"])) / BUCKET)
			for k in [-1, 0, 1]:
				(_buckets[wrapi(at + k, 0, count)] as Array).append(o)
	return _buckets[mini(int(track.wrap_s(s) / BUCKET), _buckets.size() - 1)]


func _clear_air() -> void:
	for fx: Node in _air.values():
		if is_instance_valid(fx):
			fx.queue_free()
	_air.clear()


## Every view gets its own drifting pieces, except on the Low preset.
func _fill_air(views: Array[Camera3D]) -> void:
	if _quality == "low" or not WeatherFx.has(_effect):
		return
	for cam in views:
		if not is_instance_valid(_air.get(cam)):
			var fx := WeatherFx.new()
			fx.setup(_effect, cam)
			add_child(fx)
			_air[cam] = fx


## High: the sun casts shadows on the baked land and the extra dressing is drawn.
func set_quality(q: String) -> void:
	var high := q == "high"
	_quality = q
	_clear_air()
	if _mat == null:
		return
	_live.set_level(["low", "medium", "high"].find(q))
	_air_quality()
	_mat.shader = LIT_SHADER if high else SHADER
	_mat.set_shader_parameter("relief", 1.0 if high else 0.0)
	_mat.set_shader_parameter("rock_detail", 0.0 if q == "low" else 1.0)
	for m in _road_mats:
		m.shader = RoadMesh.LIT_SHADER if high else RoadMesh.SHADER
	var casting := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if high else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for block: MeshInstance3D in _blocks:
		block.cast_shadow = casting
	for o: Dictionary in obstacles:
		(o["node"] as MeshInstance3D).cast_shadow = casting
	if high and _detail == null:
		# its tufts are dropped onto the road's collision, which needs one physics tick to exist
		var node := HighDetail.new()
		_detail = node
		add_child(node)
		await get_tree().physics_frame
		if _detail == node and is_instance_valid(node):
			node.build(self, _mat)
	if _detail != null:
		_detail.visible = high


func _process(delta: float) -> void:
	var views: Array[Camera3D] = cameras
	if views.is_empty():
		var cam := get_viewport().get_camera_3d()
		if cam == null:
			return
		views = [cam]
	if _quality != "low" and Engine.get_process_frames() % 4 == 0: # the lamps are far: not every frame
		_live.update_lamps(views[0].global_position, -views[0].global_basis.z)
	if _feed != null:
		_feed.update(views, delta)
	if _air.size() < views.size():
		_fill_air(views)
	if _last_length > 0.0:
		var eyes := PackedVector3Array()
		for cam in views:
			eyes.append(cam.global_position)
		_lay_runout(eyes)
