extends RefCounted
## The painted road of a track (tools/febbre/roads.py): its pieces and the material of each sector.
## Shared by the race (ThemeWorld) and the menu scenes (track_theatre.gd).

const SHADER := preload("res://shaders/road.gdshader")
const LIT_SHADER := preload("res://shaders/road_lit.gdshader")
const MARKS := ["line_color", "middle_color", "kerb_a", "kerb_b"] ## the four of a sector's "marks"
const TEXTURES := "res://assets/textures/roads/%s.png"
## road.gdshaderinc's `shine_kind`, by texture: puddles, ice, snow, polished.
const SHINE := {"wet": 1, "mud": 1, "ice": 2, "snow": 3, "marble": 4, "plates": 4}


## The arrays of one piece, cut out of the file without touching a number.
static func arrays(blob: PackedByteArray, piece: Dictionary, at: int = -1) -> Array:
	var n := int(piece["points"])
	var o := int(piece["offset"]) if at < 0 else at
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = blob.slice(o, o + n * 12).to_vector3_array()
	out[Mesh.ARRAY_CUSTOM0] = blob.slice(o + n * 12, o + n * 16)
	out[Mesh.ARRAY_TEX_UV] = blob.slice(o + n * 16, o + n * 24).to_vector2_array()
	out[Mesh.ARRAY_TEX_UV2] = blob.slice(o + n * 24, o + n * 32).to_vector2_array()
	out[Mesh.ARRAY_INDEX] = blob.slice(o + n * 32, o + n * 32 + int(piece["corners"]) * 4).to_int32_array()
	return out


static func mesh(from: Array) -> ArrayMesh:
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, from, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return made


## The road's materials, two for each sector: number `2 * sector` near the sector behind it,
## one more near the sector ahead (a piece's `skin`).
static func materials(meta: Dictionary, night: bool) -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = []
	var sun := Vector3(meta["sun"][0], meta["sun"][1], meta["sun"][2]).normalized()
	var level := 0.8 * maxf(sun.y, 0.0) + 0.1 * (sun.y + 1.0) # as build_tracks.py lights level ground
	var amb := Color(str(meta["amb"])).srgb_to_linear()
	var ray := Color(str(meta["sun_col"])).srgb_to_linear() * level * 0.95
	var paving: Array = meta.get("paving", [])
	for sector in paving.size():
		for ahead in 2:
			var pair := [paving[sector], paving[posmod(sector + (1 if ahead else -1), paving.size())]]
			var m := ShaderMaterial.new()
			m.shader = SHADER
			m.set_shader_parameter("fog_color", Color(str(meta["horizon"])))
			m.set_shader_parameter("fog_near", float(meta["fog"][0]))
			m.set_shader_parameter("fog_far", float(meta["fog"][1]))
			m.set_shader_parameter("comes_first", float(ahead))
			m.set_shader_parameter("daylight", Vector3(amb.r + ray.r, amb.g + ray.g, amb.b + ray.b))
			m.set_shader_parameter("lines_glow", 0.55 if night else 0.0)
			m.set_shader_parameter("detail", load(TEXTURES % pair[0]["texture"]))
			m.set_shader_parameter("other_detail", load(TEXTURES % pair[1]["texture"]))
			m.set_shader_parameter("tile", PackedFloat32Array(pair.map(func(p: Dictionary) -> float: return p["tile"])))
			m.set_shader_parameter("edge", PackedInt32Array(pair.map(func(p: Dictionary) -> int: return p["edge"])))
			m.set_shader_parameter("second_glow", PackedFloat32Array(pair.map(func(p: Dictionary) -> float: return float(p["glow"]))))
			m.set_shader_parameter("shine_kind", PackedInt32Array(pair.map(func(p: Dictionary) -> int: return SHINE.get(p["texture"], 0))))
			for name: String in ["base", "second", "rut"]:
				m.set_shader_parameter(name, _colours(pair.map(func(p: Dictionary) -> String: return p[name])))
			for k in MARKS.size():
				m.set_shader_parameter(MARKS[k], _colours(pair.map(func(p: Dictionary) -> String: return p["marks"][k])))
			out.append(m)
	return out


static func _colours(pair: Array) -> PackedColorArray:
	return PackedColorArray(pair.map(func(hex: String) -> Color: return Color(hex)))
