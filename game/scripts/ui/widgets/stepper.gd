extends "res://scripts/ui/widgets/segmented.gd"
## One value at a time with arrows, for lists too long to lay side by side. Same signals and
## input as the segmented selector; a click on the left half steps back, on the right forward.

const WIDTH := 360.0


func _layout() -> void:
	custom_minimum_size = Vector2(WIDTH, height)
	queue_redraw()


func _process(_delta: float) -> void:
	queue_redraw()


func _index_at(x: float) -> int:
	var i := selected + (-1 if x < size.x * 0.5 else 1)
	return i if i >= 0 and i < options.size() else -1


func _draw() -> void:
	var r := size.y * 0.5
	UITheme.cut(_track, int(r), UITheme.LEAN)
	draw_style_box(_track, Rect2(Vector2.ZERO, size))
	if options.is_empty():
		return
	var baseline := (size.y + _font.get_ascent(font_size) - _font.get_descent(font_size)) * 0.5
	var text: String = options[selected]
	var w := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	draw_string(_font, Vector2((size.x - w) * 0.5, baseline), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size,
			accent if has_focus() else UITheme.INK)
	draw_string(_font, Vector2(26, baseline), "‹", HORIZONTAL_ALIGNMENT_LEFT, -1, font_size,
			Color(UITheme.INK, 0.7 if selected > 0 else 0.15))
	draw_string(_font, Vector2(size.x - 40, baseline), "›", HORIZONTAL_ALIGNMENT_LEFT, -1, font_size,
			Color(UITheme.INK, 0.7 if selected < options.size() - 1 else 0.15))
