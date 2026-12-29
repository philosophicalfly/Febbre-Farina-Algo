class_name CarFX
extends Node3D
## Wheel effects for one car: dust and clods of a loose road thrown by the driven wheels, tyre
## marks, brake lights and backfire flashes. Lives in world space (a sibling of the car,
## not a child), reads Car.wheels every physics tick.

const DUST_SHADER := preload("res://shaders/dust.gdshader")
const SKID_SHADER := preload("res://shaders/skid.gdshader")
const FLAME_SHADER := preload("res://shaders/flame.gdshader")
const HEADLIGHT_SHADER := preload("res://shaders/headlight.gdshader")

const PUFFS := preload("res://assets/textures/fx/puffs.png")

## What each loose surface throws up. Clouds: how thick at speed (a slide always gives the most), the
## smallest and largest (m across), how much paler than the ground. Clods: how many, smallest and largest.
const THROWN := {
	&"gravel": [0.55, 0.5, 0.95, 0.2, 1.0, 0.06, 0.13],
	&"dirt": [0.8, 0.6, 1.2, 0.14, 0.5, 0.07, 0.15],
	&"sand": [0.8, 0.55, 1.15, 0.16, 0.0, 0.05, 0.05],
	&"grass": [0.2, 0.35, 0.65, 0.12, 0.8, 0.07, 0.15],
	&"snow": [0.8, 0.6, 1.25, 0.45, 0.6, 0.07, 0.17],
	&"ice": [0.0, 0.35, 0.75, 0.6, 0.5, 0.05, 0.11], # no smoke: chips only
	&"spray": [0.95, 0.55, 1.35, 0.55, 0.8, 0.03, 0.06], # off a road in the rain
}
## How deep a tyre sinks, 0 rubber left on a hard road (skid.gdshader).
const RUTS := {&"snow": 1.0, &"sand": 0.9, &"dirt": 0.7, &"gravel": 0.55, &"grass": 0.3}
const CLOUDS_IN_AIR := {"high": 18, "medium": 14, "low": 9} ## of each rear wheel
const CLODS_IN_AIR := {"high": 14, "medium": 10, "low": 6}
const CLOUD_LIFE := 0.62 ## seconds; with CARRIED and DRAG it ends a little before the chase camera
const CLOD_LIFE := 0.5
const REACH := 70.0 ## metres from the camera beyond which nobody sees them
const CARRIED := 0.92 ## of the car's speed: left standing, they would hit the camera in five frames
const DRAG := 9.0 ## m/s lost each second, so that a cloud falls behind
const JUMP := 3.0 ## metres in one tick: the car was put elsewhere, or the stream had stopped
const SKID_SEGMENTS := 2400
const SKID_STEP := 0.45

var car: Car
var sun_dir: Vector3 = Vector3(0.45, 0.7, 0.3)
var quality: String = "high"
var _wet := false ## it rains on this track: the tyres throw spray off tarmac

var _clouds: Array[GPUParticles3D] = [] ## one a rear wheel
var _clods: Array[GPUParticles3D] = []
var _skins: Array[ShaderMaterial] = [] ## of the clouds and of the clods
var _skids: MultiMeshInstance3D
var _skid_next: int = 0
var _skid_last: Array = [null, null, null, null] # last mark point per wheel or null
var _tail: Array = []
var _head: Array = []
var _flash: MeshInstance3D
var _flash_t: float = 0.0


func setup(new_car: Car, lights: Dictionary, map: MapWorld) -> void:
	car = new_car
	sun_dir = map.sun_dir
	var track := map as ThemeWorld
	_wet = track != null and track.raining()
	if _wet:
		track.wet_car(car)
	_tail = lights.get("tail", [])
	_head = lights.get("head", [])
	top_level = true
	global_transform = Transform3D.IDENTITY
	for clod in 2:
		var skin := ShaderMaterial.new()
		skin.shader = DUST_SHADER
		skin.set_shader_parameter("puffs", PUFFS)
		skin.set_shader_parameter("sun_dir", sun_dir)
		skin.set_shader_parameter("clod", float(clod))
		skin.render_priority = clod
		_skins.append(skin)
	for i in 2:
		_clouds.append(_make_thrown(_skins[0], CLOUDS_IN_AIR[quality], CLOUD_LIFE))
		_clods.append(_make_thrown(_skins[1], CLODS_IN_AIR[quality], CLOD_LIFE))
	_build_skids()
	_build_flash()
	if track != null and track.night:
		_build_beams()
	car.backfire.connect(_on_backfire)


func set_quality(q: String) -> void:
	quality = q
	for i in 2:
		_clouds[i].amount = CLOUDS_IN_AIR[q]
		_clods[i].amount = CLODS_IN_AIR[q]


func clear_marks() -> void:
	_skids.multimesh.visible_instance_count = 0
	_skid_next = 0
	_skid_last = [null, null, null, null]


# ------------------------------------------------------------------ build

func _make_thrown(skin: ShaderMaterial, count: int, life: float) -> GPUParticles3D:
	var clouds := skin == _skins[0]
	var p := GPUParticles3D.new()
	p.amount = count
	p.lifetime = life
	p.randomness = 0.4
	p.local_coords = false
	p.emitting = false
	p.amount_ratio = 0.0
	p.visibility_aabb = AABB(Vector3(-20, -10, -20), Vector3(40, 20, 40))
	p.draw_order = GPUParticles3D.DRAW_ORDER_REVERSE_LIFETIME # the oldest are the nearest to a camera behind
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = 0.12
	m.lifetime_randomness = 0.3
	m.gravity = Vector3(0, 0.8, 0) if clouds else Vector3(0, -13.0, 0)
	m.damping_min = DRAG * 0.8 if clouds else 2.0
	m.damping_max = DRAG * 1.2 if clouds else 4.0
	m.angle_min = -180.0
	m.angle_max = 180.0
	m.angular_velocity_min = -40.0 if clouds else -300.0
	m.angular_velocity_max = 40.0 if clouds else 300.0
	var tones := Gradient.new() # no two of quite the same colour
	tones.set_color(0, Color(0.9, 0.9, 0.9) if clouds else Color(0.65, 0.65, 0.65))
	tones.set_color(1, Color.WHITE)
	var ramp := GradientTexture1D.new()
	ramp.gradient = tones
	m.color_initial_ramp = ramp
	p.process_material = m
	var mesh := QuadMesh.new()
	mesh.material = skin
	p.draw_pass_1 = mesh
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p


func _build_skids() -> void:
	var quad := PlaneMesh.new()
	quad.size = Vector2(1.0, 1.0)
	var mat := ShaderMaterial.new()
	mat.shader = SKID_SHADER
	mat.render_priority = -1 # on the road, under every cloud of smoke
	quad.material = mat
	_skids = CrashFX.mark_pool(quad, SKID_SEGMENTS)
	_skids.name = "SkidMarks"
	add_child(_skids)

func _build_flash() -> void:
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 0.13
	cone.height = 0.55
	cone.radial_segments = 9
	cone.rings = 4
	var m := ShaderMaterial.new()
	m.shader = FLAME_SHADER
	cone.material = m
	_flash = MeshInstance3D.new()
	_flash.mesh = cone
	_flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_flash.visible = false
	car.add_child(_flash)
	# exhaust at the right rear, pointing backwards (+Z)
	_flash.position = (Game.current_car()["exhaust"][0] as Vector3) + Vector3(0.0, 0.0, 0.08)
	_flash.rotation = Vector3(deg_to_rad(90.0), 0.0, 0.0)


func _build_beams() -> void:
	var quad := PlaneMesh.new()
	quad.size = Vector2(9.0, 17.0)
	var m := ShaderMaterial.new()
	m.shader = HEADLIGHT_SHADER
	quad.material = m
	var beams := MeshInstance3D.new()
	beams.name = "Beams"
	beams.mesh = quad
	beams.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beams.position = Vector3(0.0, 0.07, -10.4)
	car.add_child(beams)


# ------------------------------------------------------------------ runtime

func _on_backfire() -> void:
	_flash_t = 0.09
	_flash.visible = true
	_flash.scale = Vector3.ONE * randf_range(0.8, 1.25)


## Keeps the shaders' line of sight to the car current (render rate, interpolated).
func _process(_delta: float) -> void:
	if car != null and is_instance_valid(car):
		var middle := car.get_global_transform_interpolated().origin + Vector3.UP * 0.7
		for skin in _skins:
			skin.set_shader_parameter("focus", middle)


func _physics_process(delta: float) -> void:
	if car == null or not is_instance_valid(car):
		return
	var vel := car.linear_velocity
	var speed := vel.length()
	var cam := get_viewport().get_camera_3d()
	var seen := cam != null and cam.global_position.distance_squared_to(car.global_position) < REACH * REACH
	for i in 4:
		var w: WheelState = car.wheels[i]
		if not w.contact:
			_skid_last[i] = null
		else:
			_update_skid(i, w, speed)
		if not w.is_front:
			_throw(i - 2, w, speed if seen and w.contact else 0.0)
	# brake lights and exhaust flash
	var b := clampf(car.brake + car.handbrake * 0.5, 0.0, 1.0)
	for m: ShaderMaterial in _tail:
		m.set_shader_parameter("emission_energy", 0.35 + 2.2 * b)
	if _flash_t > 0.0:
		_flash_t -= delta
		if _flash_t <= 0.0:
			_flash.visible = false


## The dust and clods behind a rear wheel; in a slide more, and out to the side.
func _throw(side: int, w: WheelState, speed: float) -> void:
	var surface := &"spray" if _wet and w.surface == &"tarmac" else w.surface
	var on := speed > 8.0 and THROWN.has(surface)
	_clouds[side].emitting = on and float(THROWN[surface][0]) > 0.0
	_clods[side].emitting = on and float(THROWN[surface][4]) > 0.0
	if not on:
		return
	var kind: Array = THROWN[surface]
	var pace := smoothstep(8.0, 40.0, speed)
	var slide := clampf(car.drift_intent, 0.0, 1.0)
	var axes := car.global_transform.basis
	var out := axes.x * ((w.contact_point - car.global_position).dot(axes.x)) # away from the car's middle, about 0.7 m
	var slip := axes.x * signf(car.body_slip) * slide * -2.5
	var ground := Color("9fb0c4") if surface == &"spray" else w.ground
	_send(_clouds[side], w, lerpf(float(kind[0]), 1.0, slide) * pace, out * 1.3 + slip + Vector3.UP * (0.7 + 0.5 * slide), 0.9, float(kind[1]), float(kind[2]) * (0.75 + 0.25 * pace),
			ground.lerp(Color.WHITE, float(kind[3])))
	_send(_clods[side], w, float(kind[4]) * maxf(pace, slide), out * 0.8 + slip + Vector3.UP * (2.3 + slide), 1.4, float(kind[5]), float(kind[6]), ground)


## Sets one stream going: `push` on top of the car's own speed, give or take `scatter` (m/s).
func _send(p: GPUParticles3D, w: WheelState, share: float, push: Vector3, scatter: float, small: float, large: float, colour: Color) -> void:
	p.amount_ratio = share
	var from := p.global_position
	p.global_position = w.contact_point + w.contact_normal * (small * 0.3)
	if from.distance_to(p.global_position) > JUMP:
		p.reset_physics_interpolation() # or it would leave dust all the way there
	var m := p.process_material as ParticleProcessMaterial
	var velocity := car.linear_velocity * CARRIED + push
	var pace := maxf(velocity.length(), 0.1)
	m.direction = velocity / pace
	m.spread = rad_to_deg(atan(scatter / pace))
	m.initial_velocity_min = maxf(pace - scatter, 0.0)
	m.initial_velocity_max = pace + scatter * 0.4
	m.scale_min = small
	m.scale_max = large
	m.color = colour


func _update_skid(i: int, w: WheelState, speed: float) -> void:
	var strength := 0.0
	if w.surface == &"tarmac":
		# dark for a drift; a wheelspin off the line or a hard stop only leaves a faint trace
		strength = clampf((w.slip - 0.6) * 1.5, 0.0, 0.8 if car.drift_intent > 0.15 else 0.22)
	elif THROWN.has(w.surface): # a rut: the road a little darker, by day and by night
		strength = 0.1 + clampf(w.slip - 0.4, 0.0, 1.0) * 0.2
	if strength <= 0.01 or speed < 1.5:
		_skid_last[i] = null
		return
	var pt := w.contact_point + w.contact_normal * 0.03
	if _skid_last[i] == null:
		_skid_last[i] = pt
		return
	var last: Vector3 = _skid_last[i]
	var d := pt - last
	var len := d.length()
	if len < SKID_STEP:
		return
	if len > 3.0:
		_skid_last[i] = pt
		return
	var fwd := d / len
	var n := w.contact_normal
	var right := fwd.cross(n).normalized()
	var basis := Basis(right * 0.3, n, fwd * (len + 0.04))
	CrashFX.lay(_skids, _skid_next, Transform3D(basis, (pt + last) * 0.5), Color(RUTS.get(w.surface, 0.0), 0.0, 0.0, strength))
	_skid_next = (_skid_next + 1) % SKID_SEGMENTS
	_skid_last[i] = pt
