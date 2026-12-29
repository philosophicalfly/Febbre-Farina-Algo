extends RefCounted
## Rain round every camera: falling drops (rain.gdshader) and the little crowns where they burst
## (rain_splash.gdshader), each one draw. Low has the drops only, and fewer.

const ShadeMap := preload("res://scripts/world/shade_map.gd")
const RAIN := preload("res://shaders/rain.gdshader")
const SPLASH := preload("res://shaders/rain_splash.gdshader")
const DROPS := {"low": 1100, "medium": 2400, "high": 4200}
const SPLASHES := {"low": 0, "medium": 450, "high": 900}
const ON_CAR := 26

var root := Node3D.new()
var _colour: Color ## of the water
var skins: Array[ShaderMaterial] = [] ## all that must know the cameras (view_feed.gd)
var _drops: MultiMeshInstance3D
var _splashes: MultiMeshInstance3D


## `sky`: the colour of the horizon, which the drops catch.
func _init(shade: Dictionary, sky: Color) -> void:
	root.name = "Rain"
	_colour = sky.lerp(Color.WHITE, 0.45)
	_drops = _cloud(DROPS["high"], _skin(RAIN))
	root.add_child(_drops)
	if not shade.is_empty(): # it knows how high the ground is
		var skin := _skin(SPLASH)
		ShadeMap.hand_over(shade, skin)
		_splashes = _cloud(SPLASHES["high"], skin)
		root.add_child(_splashes)


func set_quality(q: String) -> void:
	_drops.multimesh.visible_instance_count = DROPS[q]
	if _splashes != null:
		_splashes.multimesh.visible_instance_count = SPLASHES[q]
		_splashes.visible = SPLASHES[q] > 0


func _skin(shader: Shader) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("color", _colour)
	m.render_priority = 2 # over smoke and dust
	skins.append(m)
	return m


## `count` quads that their shader puts in place.
static func _cloud(count: int, skin: ShaderMaterial) -> MultiMeshInstance3D:
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	quad.material = skin
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = quad
	mm.instance_count = count
	for k in count:
		mm.set_instance_transform(k, Transform3D.IDENTITY)
	var out := MultiMeshInstance3D.new()
	out.multimesh = mm
	out.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


## Where drops land on a car, in its own metres: what faces up and has nothing of the car above it, so neither
## seats nor dashboard.
static func tops(car: Node3D) -> PackedVector3Array:
	var faces := PackedVector3Array()
	for part: MeshInstance3D in car.find_children("*", "MeshInstance3D", true, false):
		if part.mesh is ArrayMesh:
			faces.append_array(car.global_transform.affine_inverse() * part.global_transform * part.mesh.get_faces())
	var whole := TriangleMesh.new()
	whole.create_from_faces(faces)
	var out := PackedVector3Array()
	for k in range(0, faces.size(), 3):
		var a := faces[k]
		var up := (faces[k + 2] - a).cross(faces[k + 1] - a)
		if up.length() > 0.02 and up.normalized().y > 0.8 and a.y > 0.6:
			var middle := (a + faces[k + 1] + faces[k + 2]) / 3.0
			if whole.intersect_ray(middle + Vector3.UP * 0.03, Vector3.UP).is_empty():
				out.append(middle)
	return out


## Drops bursting on the roof and bonnet of a car.
func wet_car(car: Node3D) -> void:
	var places := tops(car)
	if places.is_empty():
		return
	var skin := _skin(SPLASH)
	skin.set_shader_parameter("on_car", true)
	var cloud := _cloud(ON_CAR, skin)
	for k in ON_CAR:
		cloud.multimesh.set_instance_transform(k, Transform3D(Basis.IDENTITY, places[k * places.size() / ON_CAR]))
	cloud.tree_exiting.connect(skins.erase.bind(skin))
	car.add_child(cloud)
