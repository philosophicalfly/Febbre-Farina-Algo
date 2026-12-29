extends RefCounted
## Hands a track's shade map (tools/febbre/shade_map.py) to the materials of its land and road. A track
## from before there were such maps has none and is drawn without.

const TrackData := preload("res://scripts/sim/track_data.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const HEAD := 32 ## bytes: "SHD2", x0, z0, metres a texel, base, width, height, lamps


## Returns what it hands over: "open" (sky, sun, water) and "floors" as pictures with their "area" and "base",
## and "lamps", those beside the road, x y z r g b each; nothing when there is no map.
static func apply(id: String, materials: Array) -> Dictionary:
	var path := AlgoLib.path(id, "_shade.gz")
	if not FileAccess.file_exists(path):
		return {}
	var blob := TrackData.read_packed(path)
	if blob.size() < HEAD or blob.slice(0, 4).get_string_from_ascii() != "SHD2":
		push_warning("ShadeMap: %s is not a shade map" % path)
		return {}
	var texel := blob.decode_float(12)
	var width := blob.decode_s32(20)
	var height := blob.decode_s32(24)
	var texels := width * height
	var open := Image.create_from_data(width, height, false, Image.FORMAT_RGB8, blob.slice(HEAD, HEAD + texels * 3))
	var floors := Image.create_from_data(width, height, false, Image.FORMAT_RH, blob.slice(HEAD + texels * 3, HEAD + texels * 5))
	var area := Vector4(blob.decode_float(4), blob.decode_float(8), 1.0 / (width * texel), 1.0 / (height * texel))
	var shade := {"open": ImageTexture.create_from_image(open), "floors": ImageTexture.create_from_image(floors), "area": area, "base": blob.decode_float(16),
			"lamps": blob.slice(HEAD + texels * 5, HEAD + texels * 5 + blob.decode_s32(28) * 24).to_float32_array()}
	for m: ShaderMaterial in materials:
		hand_over(shade, m)
	return shade


## Gives the map to one more material: what shade_map.gdshaderinc reads.
static func hand_over(shade: Dictionary, m: ShaderMaterial) -> void:
	m.set_shader_parameter("shade_map", shade["open"])
	m.set_shader_parameter("shade_floor", shade["floors"])
	m.set_shader_parameter("shade_area", shade["area"])
	m.set_shader_parameter("shade_base", shade["base"])
	m.set_shader_parameter("shade_strength", 1.0)
