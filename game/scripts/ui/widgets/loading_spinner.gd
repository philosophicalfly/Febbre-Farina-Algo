extends Control
## Loading indicator: a red arc going round.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")

@export var color := UITheme.RED

var _time := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(56, 56)


func _process(delta: float) -> void:
	_time += UIMotion.real_delta(delta)
	queue_redraw()


func _draw() -> void:
	var c := size * 0.5
	var r := minf(size.x, size.y) * 0.42
	draw_arc(c, r, _time * 6.0, _time * 6.0 + TAU * 0.7, 40, color, 6.0, true)
