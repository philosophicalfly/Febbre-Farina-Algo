class_name PaceBot
extends Node
## A rival that follows the road without simulating tyres or a driver: it costs next to nothing,
## cannot get stuck and (car contacts being off) never blocks anyone. The car is frozen and placed
## along the track each tick from the road's corner-speed profile.

const SHADOW_SHADER := preload("res://shaders/car_shadow.gdshader")

const ACCEL := 11.0
const BRAKE := 20.0
const LOOK_M := 70.0

var track: Track
var car: Car
## Share of the profile speed this driver holds.
var pace: float = 1.0
## Lateral position it settles into (m right of the centre line).
var lane: float = 0.0
## Past the flag: roll to a stop.
var stopping := false

var _ref := PackedFloat32Array()
var _s: float = 0.0
var _v: float = 0.0
var _lat: float = 0.0
var _target: float = 0.0
var _tick: int = 0


func _ready() -> void:
	car = get_parent() as Car
	car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	car.freeze = true
	car.external_drive = true
	_ref = profile(track)
	var i := track.nearest(car.global_position)
	_s = track.abs_s(i, car.global_position)
	_lat = track.lateral(i, car.global_position)


func _physics_process(delta: float) -> void:
	if car.launch_hold:
		return
	_tick += 1
	if _tick % 12 == 1:
		_target = 0.0
		var n := _ref.size()
		if not stopping and n > 0:
			_target = INF
			for m in range(0, int(LOOK_M / 2.0), 2):
				var v := pace * _ref[wrapi(int(_s / 2.0) + m, 0, n)]
				_target = minf(_target, sqrt(v * v + 2.0 * BRAKE * m * 2.0))
	_v = move_toward(_v, _target, (ACCEL if _target > _v else BRAKE) * delta)
	_s = fposmod(_s + _v * delta, track.length)
	_lat = move_toward(_lat, lane, 1.2 * delta)
	var here := track.position_at_abs(_s, _lat)
	var ahead := track.position_at_abs(_s + 3.0, _lat)
	car.global_transform = Transform3D(Basis.looking_at((ahead - here).normalized(), Vector3.UP), here)
	car.linear_velocity = -car.global_basis.z * _v
	car.speed_kmh = _v * 3.6
	for w: WheelState in car.wheels:
		w.spin_speed = _v / Car.WHEEL_RADIUS
		w.spin_angle = wrapf(w.spin_angle + w.spin_speed * delta, 0.0, TAU)


## Corner-speed profile of the road, one value every 2 m.
static func profile(t: Track) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i in int(t.length / 2.0):
		var s := i * 2.0
		var bend := t.forward_at_abs(s - 8.0).angle_to(t.forward_at_abs(s + 8.0)) / 16.0
		out.append(minf(sqrt(30.0 / maxf(bend, 0.0001)), 64.0))
	return out


## The soft shadow that stands a car on the road (car_shadow.gdshader).
static func blob_shadow() -> MeshInstance3D:
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(3.6, 5.8)
	var mat := ShaderMaterial.new()
	mat.shader = SHADOW_SHADER
	mat.render_priority = -1
	mesh.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position.y = 0.05
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Replaces a rival's dozens of car surfaces with one vertex-coloured mesh (a draw call for the body and one for the
## windows), with coarser copies the engine swaps in by screen size: fifteen rivals cost little more than five.
static var _flat: Dictionary = {}
static var _glass: ShaderMaterial
const SHADER := preload("res://shaders/car_flat.gdshader")
const WHEEL_LIGHT := 0.7 ## the same all round: light baked onto a wheel would turn with it


static func flatten(rivals: Array[Car]) -> void:
	var meshes := flat_meshes(rivals)
	for r in rivals.size():
		for mi in _parts(rivals[r]):
			mi.visible = false
		var wheel := rivals[r].find_child("SteeringWheel", true, false) as MeshInstance3D
		wheel.reparent(rivals[r]) # the driver turns it, in sight
		wheel.visibility_range_end = Pilot.SEEN
		for s in wheel.mesh.get_surface_count():
			var mat := wheel.mesh.surface_get_material(s) as BaseMaterial3D
			wheel.set_surface_override_material(s, CarLook.surface(mat.resource_name.to_lower(), mat.albedo_color, mat))
		var body := MeshInstance3D.new()
		body.name = "Flat"
		body.mesh = meshes[r]
		# keep lamps and body lines at race distance: swap to the coarser copies later
		body.lod_bias = 2.5
		body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rivals[r].add_child(body)
		CarPlates.add(rivals[r])
		rivals[r].add_child(blob_shadow())


## The merged mesh of each of `cars`, made once per model and livery.
static func flat_meshes(cars: Array[Car]) -> Array[ArrayMesh]:
	var keys := cars.map(func(c: Car) -> String: return "%s|%s|%s" % [c.scene_file_path, c.livery_primary, c.livery_secondary])
	var wanted: Dictionary = {} # key -> the surfaces to merge
	for i in cars.size():
		if not _flat.has(keys[i]) and not wanted.has(keys[i]):
			wanted[keys[i]] = _surfaces(cars[i], _parts(cars[i]))
	if _glass == null: # here, not in the threads
		_glass = ShaderMaterial.new()
		_glass.shader = CarLook.GLASS_SHADER
		_glass.set_shader_parameter(&"solid_from", Pilot.SEEN)
	if not wanted.is_empty():
		# the scene tree was read above: what is left is arithmetic, one car to a core
		var jobs := wanted.values()
		var made: Array[ArrayMesh] = []
		made.resize(jobs.size())
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(
				func(i: int) -> void: made[i] = _merge(jobs[i]), jobs.size(), -1, true))
		for i in jobs.size():
			_flat[wanted.keys()[i]] = made[i]
	var out: Array[ArrayMesh] = []
	out.assign(keys.map(func(key: String) -> ArrayMesh: return _flat[key]))
	return out


## The meshes of a car's model (its shadow, lights and smoke hang on the car itself).
static func _parts(car: Car) -> Array[MeshInstance3D]:
	var parts: Array[MeshInstance3D] = []
	for node in car.get_node(^"Visuals").find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.is_visible_in_tree() and not mi.name in [&"Plates", &"SteeringWheel"]:
			parts.append(mi)
	return parts


## [arrays, transform in the car, colour, wheel hub (wheels.gdshaderinc), whether it is a window] of every surface.
static func _surfaces(rival: Car, parts: Array[MeshInstance3D]) -> Array:
	var out: Array = []
	var inverse := rival.global_transform.affine_inverse()
	for mi in parts:
		var xf := inverse * mi.global_transform
		var hub := _hub(mi, inverse)
		for surface in mi.mesh.get_surface_count():
			var mat := mi.get_active_material(surface)
			var albedo := Color.GRAY
			var window := CarLook.is_window(mat)
			if window:
				albedo = CarLook.WINDOW
			elif mat is BaseMaterial3D:
				albedo = (mat as BaseMaterial3D).albedo_color
			elif mat is ShaderMaterial and (mat as ShaderMaterial).get_shader_parameter("albedo") != null:
				albedo = (mat as ShaderMaterial).get_shader_parameter("albedo")
			out.append([mi.mesh.surface_get_arrays(surface), xf, albedo.srgb_to_linear(), hub, window])
	return out


## The hub of the wheel `part` belongs to, w 2 in front and 1 behind; all 0 for the rest of the car.
static func _hub(part: Node3D, to_car: Transform3D) -> Vector4:
	var node := part
	while node != null and not node is Car:
		var wheel := CarVisuals.WHEEL_NAMES.find(node.name)
		if wheel >= 0:
			var at := to_car * node.global_position
			return Vector4(at.x, at.y, at.z, 2.0 if wheel < 2 else 1.0)
		node = node.get_parent_node_3d()
	return Vector4.ZERO


static func _merge(surfaces: Array) -> ArrayMesh:
	var importer := ImporterMesh.new()
	for windows: bool in [false, true]:
		importer.add_surface(Mesh.PRIMITIVE_TRIANGLES, _merged_arrays(surfaces.filter(func(part: Array) -> bool: return part[4] == windows)), [], {}, null, "",
				Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	importer.generate_lods(60.0, 60.0, [])
	var mesh := importer.get_mesh()
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mesh.surface_set_material(0, mat)
	mesh.surface_set_material(1, _glass)
	return mesh


static func _merged_arrays(surfaces: Array) -> Array:
	var verts := PackedVector3Array()
	var cols := PackedColorArray()
	var norms := PackedVector3Array()
	var hubs := PackedVector4Array()
	for part: Array in surfaces:
		var arrays: Array = part[0]
		var xf: Transform3D = part[1]
		var base: Color = part[2]
		var hub: Vector4 = part[3]
		var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for k in (index.size() if index.size() > 0 else v.size()):
			var i: int = index[k] if index.size() > 0 else k
			var n := (xf.basis * normals[i]).normalized()
			var light := 0.55 + 0.6 * maxf(n.y, 0.0) if hub.w == 0.0 else WHEEL_LIGHT
			verts.append(xf * v[i])
			norms.append(n)
			hubs.append(hub)
			var c := base * (light / 1.6)
			cols.append(Color(sqrt(c.r), sqrt(c.g), sqrt(c.b)))
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = verts
	out[Mesh.ARRAY_NORMAL] = norms
	out[Mesh.ARRAY_COLOR] = cols
	out[Mesh.ARRAY_CUSTOM0] = hubs.to_byte_array().to_float32_array()
	var tool := SurfaceTool.new()
	tool.create_from_arrays(out)
	tool.index()
	return tool.commit_to_arrays()
