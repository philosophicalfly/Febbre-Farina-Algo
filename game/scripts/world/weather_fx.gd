class_name WeatherFx
extends GPUParticles3D
## What drifts through the air of a track (petals, leaves, embers, snow, fireflies): one cloud of
## little pieces kept round one camera. The Low preset has none.

## kind: pieces, size (m), how long they live (s), drift (m/s), sway (m/s), colours, shining, tumbling
const KINDS := {
	"petals": [220, Vector2(0.16, 0.12), 5.0, Vector3(1.2, -0.9, 0.3), 1.2, ["ffd0e0", "ff9fc0", "ffffff"], false, true],
	"leaves": [150, Vector2(0.24, 0.18), 5.0, Vector3(1.6, -1.2, 0.4), 1.6, ["e08a2c", "c8481f", "f2b53a"], false, true],
	"embers": [170, Vector2(0.09, 0.09), 3.5, Vector3(0.6, 1.8, 0.2), 1.4, ["ff7a1c", "ffc23c", "ff4a12"], true, false],
	"snow": [420, Vector2(0.11, 0.11), 5.0, Vector3(0.9, -2.2, 0.3), 0.8, ["ffffff", "e4eefc", "f6faff"], false, false],
	"fireflies": [90, Vector2(0.1, 0.1), 4.0, Vector3(0.2, 0.15, 0.1), 0.9, ["d8ff6a", "fff08a", "a8ffb0"], true, false],
}
const REACH := Vector3(26, 9, 26) ## half the box they appear in
const LEAD := 0.9 ## s: the box runs this far ahead of a moving camera

var _camera: Camera3D
var _was := Vector3.INF


static func has(kind: String) -> bool:
	return KINDS.has(kind)


func setup(kind: String, camera: Camera3D) -> void:
	var look: Array = KINDS[kind]
	_camera = camera
	amount = look[0]
	lifetime = look[2]
	preprocess = lifetime
	local_coords = false
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_aabb = AABB(-REACH * 6.0, REACH * 12.0)
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = REACH
	var drift: Vector3 = look[3]
	m.gravity = Vector3.ZERO
	m.direction = drift.normalized()
	m.initial_velocity_min = drift.length() * 0.75
	m.initial_velocity_max = drift.length() * 1.25
	m.spread = 24.0
	m.turbulence_enabled = true
	m.turbulence_noise_strength = look[4]
	m.turbulence_noise_scale = 4.0
	if look[7]:
		m.angle_min = -180.0
		m.angle_max = 180.0
		m.angular_velocity_min = -160.0
		m.angular_velocity_max = 160.0
	var tones := Gradient.new()
	tones.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	tones.offsets = PackedFloat32Array([0.0, 0.4, 0.75])
	tones.colors = PackedColorArray((look[5] as Array).map(func(c: String) -> Color: return Color(c)))
	var ramp := GradientTexture1D.new()
	ramp.gradient = tones
	m.color_initial_ramp = ramp
	process_material = m
	var piece := QuadMesh.new()
	piece.size = look[1]
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.vertex_color_use_as_albedo = true
	skin.vertex_color_is_srgb = true
	skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	skin.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	skin.albedo_texture = _shape(kind) # flakes, leaves and sparks of their own shapes, not little squares
	skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.scale_min = 0.6
	m.scale_max = 1.5
	skin.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER # none right before the lens
	skin.distance_fade_min_distance = 1.0
	skin.distance_fade_max_distance = 3.0
	if look[6]:
		skin.albedo_color = Color(1.6, 1.6, 1.6) # bright enough for the bloom
	piece.material = skin
	draw_pass_1 = piece


## A cut-out: a six-armed flake, a pointed leaf, a notched petal, or a dot.
static func _shape(kind: String) -> ImageTexture:
	const SIDE := 32
	var img := Image.create(SIDE, SIDE, false, Image.FORMAT_RGBA8)
	for y in SIDE:
		for x in SIDE:
			var p := Vector2(x + 0.5, y + 0.5) / SIDE * 2.0 - Vector2.ONE
			var r := p.length()
			var edge := 0.9
			match kind:
				"snow":
					edge = 0.45 + 0.5 * pow(absf(cos(p.angle() * 3.0)), 8.0)
				"petals":
					edge = 0.9 - 0.45 * pow(maxf(-p.y / maxf(r, 0.001), 0.0), 12.0)
			var inside := absf(p.x) < 0.55 * (1.0 - p.y * p.y) if kind == "leaves" else r < edge
			img.set_pixel(x, y, Color(1, 1, 1, 1.0 if inside else 0.0))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


func _process(delta: float) -> void:
	if not is_instance_valid(_camera):
		queue_free()
		return
	var at := _camera.global_position
	var speed := (at - _was) / maxf(delta, 0.001) if _was != Vector3.INF else Vector3.ZERO
	_was = at
	if speed.length() > 150.0: # the camera was put elsewhere
		speed = Vector3.ZERO
	global_position = at + speed * LEAD + Vector3(0, 2.5, 0)
