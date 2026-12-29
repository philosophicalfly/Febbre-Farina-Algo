extends Control
## The colours of a car: a row of slanted tabs over the car carousel, each filled with its paint, the
## chosen one bigger and outlined. L1 / R1 (Q / E) step it while the carousel keeps the focus; a
## click picks. Where players share the screen it is `passive` and stepped by code.

signal changed(index: int)

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")

const TAB := Vector2(84, 22)
const GAP := 10.0
const GROW := 6.0 ## the chosen tab is this much taller and wider
const CAP := 76.0 ## room for the L1 / R1 marks at either end
const TALL := TAB.y + GROW * 2.0

var selected := 0
var passive := false ## display only: no pointer, no L1 / R1 marks

var _paints: Array = []
var _at := 0.0 ## the outline, sliding to the chosen tab
var _box := StyleBoxFlat.new()
var _rim := StyleBoxFlat.new()


## The size of a row of `count` colours at full scale.
static func size_for(count: int) -> Vector2:
	return Vector2(CAP * 2.0 + count * (TAB.x + GAP) - GAP, TALL)


func _init() -> void:
	UITheme.cut(_box, 6)
	_rim.draw_center = false
	_rim.border_color = UITheme.RED
	_rim.set_border_width_all(UITheme.FOCUS_LINE)
	UITheme.cut(_rim, 9)


func _ready() -> void:
	focus_mode = Control.FOCUS_NONE
	if passive:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	else:
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


## Shows the colours of a car, `index` chosen, without emitting.
func show_paints(paints: Array, index: int) -> void:
	_paints = paints
	selected = clampi(index, 0, paints.size() - 1)
	if not is_visible_in_tree():
		_at = selected
	queue_redraw()


## One colour left (-1) or right (+1), wrapping round.
func step(dir: int) -> void:
	_choose(wrapi(selected + dir, 0, _paints.size()))


func _choose(i: int) -> void:
	if i == selected:
		return
	selected = i
	UIApi.ui_sound(&"toggle")
	changed.emit(i)


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb != null and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
		var i := floori((mb.position.x / _scale() - CAP) / (TAB.x + GAP))
		if i >= 0 and i < _paints.size():
			_choose(i)
		accept_event()


func _scale() -> float:
	return size.y / TALL


func _process(delta: float) -> void:
	if is_visible_in_tree() and _at != selected:
		_at = lerpf(_at, selected, UIMotion.damp(18.0, minf(UIMotion.real_delta(delta), 0.05)))
		if absf(_at - selected) < 0.002:
			_at = selected
		queue_redraw()


func _draw() -> void:
	var s := _scale()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(s, s))
	for i in _paints.size():
		var near := clampf(1.0 - absf(i - _at), 0.0, 1.0)
		var tab := Rect2(CAP + i * (TAB.x + GAP), GROW, TAB.x, TAB.y).grow_individual(0, GROW * 0.5 * near, 0, GROW * 0.5 * near)
		_box.bg_color = UITheme.PANEL # a dark edge, so a black paint still reads as a tab
		draw_style_box(_box, tab.grow(3.0))
		_box.bg_color = _paints[i]
		draw_style_box(_box, tab)
	draw_style_box(_rim, Rect2(CAP + _at * (TAB.x + GAP), GROW * 0.5, TAB.x, TAB.y + GROW).grow(5.0))
	if not passive:
		_mark(UIApi.shoulder_name(-1), 34.0)
		_mark(UIApi.shoulder_name(1), size_for(_paints.size()).x - 34.0)


## A shoulder button's mark, centred on `x`.
func _mark(text: String, x: float) -> void:
	_box.bg_color = Color.WHITE
	draw_style_box(_box, Rect2(x - 24.0, TALL * 0.5 - 13.0, 48, 26))
	draw_string(UITheme.FONT_UI, Vector2(x - 24.0, TALL * 0.5 + 5.5), text, HORIZONTAL_ALIGNMENT_CENTER, 48, 16, UITheme.PAPER)
