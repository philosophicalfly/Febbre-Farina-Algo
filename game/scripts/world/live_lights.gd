extends RefCounted
## Tells the road and the land which lamps are near the camera, for what shines in them
## (reflect.gdshaderinc), and lays the sky the mirror shows.

const LAMPS := 8

var _lamps := PackedFloat32Array() ## x y z r g b each (shade_map.gd)
var _materials: Array = []
var _level := 1 ## reflect.gdshaderinc's detail_level: 0 low, 1 medium, 2 high


func setup(meta: Dictionary, night: bool, lamps: PackedFloat32Array, materials: Array) -> void:
	_lamps = lamps
	_materials = materials
	for m: ShaderMaterial in materials:
		m.set_shader_parameter("mirror_top", Color(str(meta["top"])))
		m.set_shader_parameter("mirror_horizon", Color(str(meta["horizon"])))
		m.set_shader_parameter("mirror_sun", Color("dfe8ff") if night else Color(str(meta["sun_col"])))
		m.set_shader_parameter("mirror_night", 1.0 if night else 0.0)
		m.set_shader_parameter("detail_level", _level)


func set_level(level: int) -> void:
	_level = level
	for m: ShaderMaterial in _materials:
		m.set_shader_parameter("detail_level", level)


## The lamps nearest ahead of `eye`: they change slowly, so a few times a second will do.
func update_lamps(eye: Vector3, ahead: Vector3) -> void:
	if _lamps.is_empty():
		return
	var lamps := nearest_lamps(_lamps, eye + ahead * 25.0, LAMPS)
	var at := PackedVector4Array()
	var colour := PackedVector3Array()
	at.resize(LAMPS)
	colour.resize(LAMPS)
	for k in lamps.size():
		var i := lamps[k] * 6
		at[k] = Vector4(_lamps[i], _lamps[i + 1], _lamps[i + 2], 1.0)
		colour[k] = Vector3(_lamps[i + 3], _lamps[i + 4], _lamps[i + 5])
	for m: ShaderMaterial in _materials:
		m.set_shader_parameter("lamp_at", at)
		m.set_shader_parameter("lamp_colour", colour)


## Which of `lamps` (x y z r g b each) are nearest to `to`, at most `most`.
static func nearest_lamps(lamps: PackedFloat32Array, to: Vector3, most: int) -> Array[int]:
	var found: Array[int] = []
	var gaps: Array[float] = []
	for k in lamps.size() / 6:
		var gap := Vector3(lamps[k * 6], lamps[k * 6 + 1], lamps[k * 6 + 2]).distance_squared_to(to)
		if found.size() == most and gap >= gaps[-1]:
			continue
		var at := gaps.bsearch(gap)
		gaps.insert(at, gap)
		found.insert(at, k)
		if found.size() > most:
			gaps.pop_back()
			found.pop_back()
	return found
