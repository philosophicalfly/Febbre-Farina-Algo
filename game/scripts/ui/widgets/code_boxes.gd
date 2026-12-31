extends Control
## The digits of a room code in boxes, three and three. One value for all of them, so typing and pasting are the same.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const LENGTH := preload("res://scripts/net/protocol.gd").CODE_LENGTH

const BOX := Vector2(118, 158)
const GAP := 14.0
const MIDDLE := 34.0 ## more room between the two halves
const SHAKE := 0.4 ## seconds

var digits := "":
	set(value):
		digits = value
		queue_redraw()
var bad := false: ## it was refused
	set(value):
		if value and not bad:
			_shake = SHAKE
		bad = value
		queue_redraw()
var _box := UITheme.card_box(20)
var _rim := UITheme.card_box(20)
var _shake := 0.0


func _init() -> void:
	size = Vector2(LENGTH * BOX.x + (LENGTH - 1) * GAP + MIDDLE, BOX.y)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rim.draw_center = false
	_rim.set_border_width_all(UITheme.FOCUS_LINE)


func _process(delta: float) -> void:
	if _shake > 0.0:
		_shake = maxf(_shake - delta, 0.0)
		queue_redraw()


func _draw() -> void:
	var off := sin(_shake * 50.0) * 18.0 * _shake / SHAKE
	var font: Font = UITheme.FONT_TITLE
	var px := 110
	for i in LENGTH:
		var box := Rect2(Vector2(off + i * (BOX.x + GAP) + (MIDDLE if i * 2 >= LENGTH else 0.0), 0), BOX)
		draw_style_box(_box, box)
		_rim.border_color = UITheme.RED if bad or i == digits.length() else Color(UITheme.INK, 0.25 if i > digits.length() else 0.7)
		draw_style_box(_rim, box)
		if i < digits.length():
			draw_string(font, Vector2(box.position.x, box.get_center().y + px * 0.35), digits[i], HORIZONTAL_ALIGNMENT_CENTER, BOX.x, px,
					UITheme.RED if bad else UITheme.INK)
