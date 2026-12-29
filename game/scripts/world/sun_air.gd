extends RefCounted
## The warm light a clear sky leaves in the air (inc/sun_air.gdshaderinc, sun_shafts.gdshader). None under
## clouds, in rain or at night.

## Time of day (tools/febbre/skies.py) -> how much light the air holds, and its colour: warm, never white.
const LIGHT := {
	"golden": [0.6, "ff9a3a"], "sunset": [0.6, "ff7430"], "dawn": [0.45, "ffa866"],
	"morning": [0.3, "ffc074"], "afternoon": [0.3, "ffc070"], "noon": [0.2, "ffd080"],
}


## [strength, colour] of a track's file.
static func of(meta: Dictionary) -> Array:
	var sky: Dictionary = meta.get("sky", {})
	if str(sky.get("clouds")) in ["overcast", "storm"] or str(meta.get("effect", "")) == "rain":
		return [0.0, "ffffff"]
	return LIGHT.get(str(sky.get("time")), [0.0, "ffffff"])


## For the materials of the land, the road and the sky. `sun`: towards it, as the sky draws it.
static func apply(meta: Dictionary, sun: Vector3, materials: Array) -> void:
	var light := of(meta)
	for m: ShaderMaterial in materials:
		m.set_shader_parameter("sun_air", Vector4(sun.x, sun.y, sun.z, light[0]))
		m.set_shader_parameter("sun_air_color", Color(str(light[1])))
