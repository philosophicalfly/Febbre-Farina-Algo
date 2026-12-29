extends RefCounted
## The running water of a track's waterfalls (waterfall.gdshader).

const SHADER := preload("res://shaders/waterfall.gdshader")


## `falls`: of a track's file; `base`: where its numbers begin in `blob`.
static func make(falls: Array, blob: PackedByteArray, base: int, fog: Dictionary) -> Array[MeshInstance3D]:
	var skin := ShaderMaterial.new()
	skin.shader = SHADER
	for key: String in fog:
		skin.set_shader_parameter(key, fog[key])
	var out: Array[MeshInstance3D] = []
	for f: Dictionary in falls:
		var n := int(f["n"])
		var at := base + int(f["offset"])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = blob.slice(at, at + n * 12).to_vector3_array()
		arrays[Mesh.ARRAY_CUSTOM0] = blob.slice(at + n * 12, at + n * 28).to_float32_array()
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {},
				Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		mesh.surface_set_material(0, skin)
		var sheet := MeshInstance3D.new()
		sheet.mesh = mesh
		sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sheet.visibility_range_end = float(fog["fog_far"]) + float(f["r"]) + 8.0
		out.append(sheet)
	return out
