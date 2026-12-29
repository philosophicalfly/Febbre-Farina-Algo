extends RefCounted
## Shafts of sunlight in the air (sun_shafts.gdshader): one quad over the whole picture that follows every line
## of sight and asks the track's shade map where the sun reaches it.

const SunAir := preload("res://scripts/world/sun_air.gd")
const ShadeMap := preload("res://scripts/world/shade_map.gd")
const SHADER := preload("res://shaders/sun_shafts.gdshader")
const STEPS := {"medium": 9, "high": 16}


## `shade`: of shade_map.gd. Returns null where the air holds no light or nothing is known of the shadows.
static func make(meta: Dictionary, shade: Dictionary) -> MeshInstance3D:
	var light: Array = SunAir.of(meta)
	if light[0] <= 0.0 or shade.is_empty():
		return null
	var skin := ShaderMaterial.new()
	skin.shader = SHADER
	skin.render_priority = -127 # right after the ink lines: smoke and rain are drawn over it
	skin.set_shader_parameter("color", Color(str(light[1])))
	skin.set_shader_parameter("strength", light[0])
	ShadeMap.hand_over(shade, skin)
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	quad.material = skin
	var out := MeshInstance3D.new()
	out.name = "SunShafts"
	out.mesh = quad
	out.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


## None on Low, nor for a built-in chip that draws a big picture.
static func set_quality(shafts: MeshInstance3D, q: String, window: Window) -> void:
	shafts.visible = STEPS.has(q) and not Quality.big_medium(q, window)
	if shafts.visible:
		((shafts.mesh as QuadMesh).material as ShaderMaterial).set_shader_parameter("steps", STEPS[q])
