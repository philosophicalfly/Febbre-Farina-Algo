extends Control
## Ink screen transition with the loading picture and a spinner shown while covered. cover() / reveal() return signals so callers can `await` them.

signal covered
signal revealed

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const Spinner := preload("res://scripts/ui/widgets/loading_spinner.gd")
const SHADER := preload("res://shaders/ui/ink_wipe.gdshader")

var is_covered := false
var busy := false

var _wipe := ColorRect.new()
var _mat := ShaderMaterial.new()
var _card := Control.new()
var _spinner: Control
var _tween: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mat.shader = SHADER
	_mat.set_shader_parameter("ink", UITheme.NIGHT)
	_mat.set_shader_parameter("accent", UITheme.RED)
	_wipe.material = _mat
	_wipe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_wipe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_wipe)

	_card.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_card)
	var art := TextureRect.new()
	art.texture = load("res://assets/ui/splash.png")
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(art)
	_spinner = Spinner.new()
	_spinner.custom_minimum_size = Vector2(46, 46)
	_card.add_child(_spinner)
	_spinner.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 48)
	_card.modulate.a = 0.0
	resized.connect(func() -> void: _mat.set_shader_parameter("rect_size", size))
	visible = false


## Paint the screen over with ink. Emits (and returns) `covered` when fully opaque.
func cover(duration: float = 0.45) -> Signal:
	UIMotion.kill(_tween)
	visible = true
	busy = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_mat.set_shader_parameter("rect_size", size)
	_mat.set_shader_parameter("seed", randf() * 10.0)
	var start := 0.0 if not is_covered else 1.0
	_mat.set_shader_parameter("progress", start)
	_tween = UIMotion.tween(self)
	_tween.tween_method(_set_progress, start, 1.0, duration * (1.0 - start)).set_trans(Tween.TRANS_LINEAR)
	_tween.tween_callback(_on_covered)
	_tween.tween_property(_card, "modulate:a", 1.0, 0.25)
	return covered


## Lift the ink off. Emits (and returns) `revealed` when fully transparent.
func reveal(duration: float = 0.45) -> Signal:
	UIMotion.kill(_tween)
	visible = true
	busy = true
	if not is_covered:
		_set_progress(1.0)
	_tween = UIMotion.tween(self)
	_tween.tween_property(_card, "modulate:a", 0.0, 0.18)
	_tween.tween_method(_set_progress, 1.0, 2.0, duration).set_trans(Tween.TRANS_LINEAR)
	_tween.tween_callback(_on_revealed)
	return revealed


func _set_progress(v: float) -> void:
	_mat.set_shader_parameter("progress", v)


func _on_covered() -> void:
	is_covered = true
	busy = false
	covered.emit()


func _on_revealed() -> void:
	is_covered = false
	busy = false
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	revealed.emit()
