class_name CarMirror
extends MeshInstance3D
## A car's image in the ice under it: its merged mesh drawn a second time, flipped through the road
## (car_mirror.gdshaderinc). Drawn on ice only, near the camera.

const DEPTH := preload("res://shaders/car_mirror_depth.gdshader")
const COLOUR := preload("res://shaders/car_mirror.gdshader")
const SEEN_FROM := 60.0 ## m
const FADE := 5.0 ## 1/s, as the car comes onto the ice and leaves it

var _shine := 0.0
var _depth := ShaderMaterial.new()
var _colour := ShaderMaterial.new()


func _init(car_mesh: Mesh) -> void:
	mesh = car_mesh
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = SEEN_FROM
	lod_bias = 0.2 # a see-through image: the coarser copies do
	visible = false
	_depth.shader = DEPTH
	_depth.render_priority = -4 # both on the road, under its skid marks and shadows
	_colour.shader = COLOUR
	_colour.render_priority = -3
	_depth.next_pass = _colour
	material_override = _depth


## The road where the car is now: `road` has its right, its up and its back, `lateral` is measured from the
## middle.
func lay(on_ice: bool, ground: Vector3, road: Basis, lateral: float, half_width: float, dt: float) -> void:
	_shine = move_toward(_shine, float(on_ice), FADE * dt)
	visible = _shine > 0.0
	if not visible:
		return
	for m in [_depth, _colour]:
		m.set_shader_parameter("ground", ground)
		m.set_shader_parameter("ground_up", road.y)
	_colour.set_shader_parameter("road_right", road.x)
	_colour.set_shader_parameter("lateral", lateral)
	_colour.set_shader_parameter("half_width", half_width)
	_colour.set_shader_parameter("shine", _shine)
