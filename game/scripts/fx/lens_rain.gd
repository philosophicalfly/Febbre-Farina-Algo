extends ColorRect
## Raindrops on the lens of one player's view (lens_rain.gdshader). None under a tunnel's roof, nor on Low.

const SHADER := preload("res://shaders/lens_rain.gdshader")

var car: Car ## whose view this is
var world: ThemeWorld
var driving := true
var fine := true ## the preset has it
var _wet := 0.0


func _init() -> void:
	name = "LensRain"
	material = ShaderMaterial.new()
	(material as ShaderMaterial).shader = SHADER
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	visible = false # hidden, it copies nothing


func _process(delta: float) -> void:
	var falling := driving and fine and is_instance_valid(car) and is_instance_valid(world) and world.raining() and world.in_the_open(car.global_position)
	_wet = move_toward(_wet, 1.0 if falling else 0.0, delta * 1.5)
	visible = _wet > 0.0
	if visible:
		material.set_shader_parameter("wet", _wet)
		material.set_shader_parameter("wind", smoothstep(30.0, 180.0, car.speed_kmh) if is_instance_valid(car) else 0.0)
