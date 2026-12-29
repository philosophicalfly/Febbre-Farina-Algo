extends RefCounted
## The glow in the air round every lamp of a night track (lamp_air.gdshader): one draw for all of them.

const SHADER := preload("res://shaders/lamp_air.gdshader")


## `lamps`: x y z r g b each (shade_map.gd). Returns null when there are none.
static func make(lamps: PackedFloat32Array) -> MultiMeshInstance3D:
	if lamps.is_empty():
		return null
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	var skin := ShaderMaterial.new()
	skin.shader = SHADER
	quad.material = skin
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = quad
	mm.instance_count = lamps.size() / 6
	for k in mm.instance_count:
		var at := k * 6
		mm.set_instance_transform(k, Transform3D(Basis(), Vector3(lamps[at], lamps[at + 1], lamps[at + 2])))
		mm.set_instance_color(k, Color(lamps[at + 3], lamps[at + 4], lamps[at + 5]).linear_to_srgb())
	var out := MultiMeshInstance3D.new()
	out.name = "LampAir"
	out.multimesh = mm
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out
