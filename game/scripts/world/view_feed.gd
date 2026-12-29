extends RefCounted
## Tells the rain's shaders about every camera of the picture (inc/views.gdshaderinc): where it
## is, how fast it moves and whether it is out in the open.

const FLAG_TUNNEL := 4 ## of a road sample (tools/febbre/algo_tracks.py)
const MOST := 4 ## cameras
const EVERY := 4 ## road samples between two roof points
const UNDER := 11.0 ## m from a roof point that count as under the roof
const JUMP := 150.0 ## m/s: faster, the camera was put elsewhere

var _roofs := PackedVector3Array() ## points of the road that lie in a tunnel
var _eyes := PackedVector4Array()
var _speeds := PackedVector3Array()
var _materials: Array[ShaderMaterial] = []


func _init(track: Track, materials: Array[ShaderMaterial]) -> void:
	_materials = materials
	for i in range(0, track.count, EVERY):
		if track.flags(i) & FLAG_TUNNEL:
			_roofs.append(track.point(i))
	_eyes.resize(MOST)
	_eyes.fill(Vector4(INF, INF, INF, 0.0))
	_speeds.resize(MOST)


func in_the_open(at: Vector3) -> bool:
	for roof in _roofs:
		if roof.distance_squared_to(at) < UNDER * UNDER:
			return false
	return true


func update(cameras: Array[Camera3D], delta: float) -> void:
	if _materials.is_empty():
		return
	for i in MOST:
		if i >= cameras.size():
			_eyes[i] = Vector4(1e6, 1e6, 1e6, 0.0)
			continue
		var at := cameras[i].global_position
		var was := _eyes[i]
		var speed := (at - Vector3(was.x, was.y, was.z)) / maxf(delta, 0.001)
		var cut := not speed.length() < JUMP # also when there is no last place
		_speeds[i] = Vector3.ZERO if cut else speed
		var open := 1.0 if in_the_open(at) else 0.0
		_eyes[i] = Vector4(at.x, at.y, at.z, open if cut else move_toward(was.w, open, delta * 3.0))
	for m in _materials:
		m.set_shader_parameter("eyes", _eyes)
		m.set_shader_parameter("speeds", _speeds)
