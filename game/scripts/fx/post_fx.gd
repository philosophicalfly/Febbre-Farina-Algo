class_name PostFX
extends Node3D
## Screen passes: depth-curvature ink lines (a full-screen quad drawn first in the
## transparent pass) and the filter overlay (a CanvasLayer under the UI: grain, speed lines,
## letterbox, fades; it never changes the picture's colours).

const INK_SHADER := preload("res://shaders/post_ink.gdshader")
const GRADE_SHADER := preload("res://shaders/post_grade.gdshader")
const BLUR_SHADER := preload("res://shaders/motion_blur.gdshader")
const LensRain := preload("res://scripts/fx/lens_rain.gd")
const GRADE_LAYER := 0 ## UI layers must be above this

var ink_quad: MeshInstance3D
var ink_material: ShaderMaterial
var lens := LensRain.new()
var grade_layer: CanvasLayer
var grade_rect: ColorRect
var grade_material: ShaderMaterial
var occlusion_mask: int = 1 # kept for callers

## Driven by gameplay/cinematics, eased every frame.
var speed_target: float = 0.0
var blur_target: float = 0.0
var letterbox_target: float = 0.0
var fade_target: float = 0.0
var _speed: float = 0.0
var _blur: float = 0.0
var _blurs := true ## the preset has it
var _blur_rect: ColorRect
var _letterbox: float = 0.0
var _fade: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	ink_material = ShaderMaterial.new()
	ink_material.shader = INK_SHADER
	ink_material.render_priority = -128
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	quad.material = ink_material
	ink_quad = MeshInstance3D.new()
	ink_quad.name = "InkQuad"
	ink_quad.mesh = quad
	ink_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ink_quad.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	ink_quad.extra_cull_margin = 16384.0
	add_child(ink_quad)

	grade_layer = CanvasLayer.new()
	grade_layer.name = "GradeLayer"
	grade_layer.layer = GRADE_LAYER
	add_child(grade_layer)
	_blur_rect = ColorRect.new()
	_blur_rect.name = "SpeedBlur"
	_blur_rect.material = ShaderMaterial.new()
	(_blur_rect.material as ShaderMaterial).shader = BLUR_SHADER
	_blur_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_blur_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_blur_rect.visible = false # hidden, it copies nothing
	grade_layer.add_child(_blur_rect)
	grade_layer.add_child(lens) # after the blur, which would wipe it off again
	grade_material = ShaderMaterial.new()
	grade_material.shader = GRADE_SHADER
	grade_rect = ColorRect.new()
	grade_rect.name = "Grade"
	grade_rect.material = grade_material
	grade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	grade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	grade_layer.add_child(grade_rect)
	apply_quality("high")


## How strong the speed streaks are for this car: from 90 km/h, full at 260, more on nitro.
static func streaks(c: Car) -> float:
	return clampf(smoothstep(90.0, 260.0, c.speed_kmh) + c.boost * 0.25, 0.0, 1.0)


## The speed blur for this car: from 160 km/h, full at 300, more on nitro.
static func blur(c: Car) -> float:
	return clampf(smoothstep(160.0, 300.0, c.speed_kmh) + c.boost * 0.25, 0.0, 1.0) if c.speed_kmh > 160.0 else 0.0


## Medium and High; not a built-in chip drawing a big picture, which has no time to spare.
static func blurs(q: String, window: Window) -> bool:
	return q != "low" and not Quality.big_medium(q, window)


func apply_quality(q: String) -> void:
	_blurs = blurs(q, get_window())
	lens.fine = _blurs
	# The ink is part of the look on medium and high; it reads nine depths a pixel,
	# too dear for low. The overlay (grain, speed lines) is the same everywhere.
	ink_material.set_shader_parameter("thickness", 1.25)
	ink_quad.visible = q != "low"


func set_enabled(on: bool) -> void:
	ink_quad.visible = on
	grade_material.set_shader_parameter("enabled", 1.0 if on else 0.0)


func snap() -> void:
	## Jump eased values to their targets (after a cut).
	_speed = speed_target
	_blur = blur_target
	_letterbox = letterbox_target
	_fade = fade_target


## No streaks and no blur from this moment: the camera has stopped.
func still() -> void:
	speed_target = 0.0
	blur_target = 0.0
	_speed = 0.0
	_blur = 0.0


func _process(delta: float) -> void:
	var k := 1.0 - exp(-delta * 6.0)
	_speed = lerpf(_speed, speed_target, k)
	_letterbox = lerpf(_letterbox, letterbox_target, 1.0 - exp(-delta * 4.0))
	_fade = move_toward(_fade, fade_target, delta * 2.5)
	grade_material.set_shader_parameter("speed", _speed)
	grade_material.set_shader_parameter("letterbox", _letterbox)
	grade_material.set_shader_parameter("fade", _fade)
	_blur = lerpf(_blur, blur_target if _blurs else 0.0, k)
	_blur_rect.visible = _blur > 0.01
	(_blur_rect.material as ShaderMaterial).set_shader_parameter("blur", _blur)
