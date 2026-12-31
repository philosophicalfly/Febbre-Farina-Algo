extends Control
## Typing a name with a pad or a keyboard: an on-screen key grid over a dark sheet.
## Pad: d-pad / stick moves, A types, B deletes (cancels when empty), Start saves.
## Keyboard: type, Backspace, Enter saves, Esc cancels.
## `closed` gives the name, or "" when cancelled; the widget then frees itself.

signal closed(text: String)

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")

const ROWS: Array[String] = ["ABCDEFGHIJ", "KLMNOPQRST", "UVWXYZ-'.!", "0123456789"]
const KEY := Vector2(96, 80)
const GAP := 12.0

var _root := Control.new()
var _field: Label
var _text := ""
var _fresh := true ## the suggested name: the first letter typed replaces it
var _grid: Array = [] ## rows of buttons
var _done := false
var title := "NAME THIS TRACK"
var most := AlgoLib.NAME_MAX ## letters


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.03, 0.04, 0.94)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	_root.size = Vector2(1920, 1080)
	add_child(_root)
	resized.connect(_fit)
	_fit()


func _fit() -> void:
	var s := minf(size.x / 1920.0, size.y / 1080.0)
	_root.scale = Vector2(s, s)
	_root.position = (size - Vector2(1920, 1080) * s) * 0.5


func open(suggested: String) -> void:
	_text = suggested.left(most)
	_label(title, UITheme.PAGE, UITheme.INK, Rect2(0, 100, 1920, 90))
	var rule := ColorRect.new()
	rule.color = UITheme.RED
	rule.position = Vector2(760, 200)
	rule.size = Vector2(400, 6)
	_root.add_child(rule)
	var box := ColorRect.new()
	box.color = UITheme.PANEL
	box.position = Vector2(460, 240)
	box.size = Vector2(1000, 110)
	_root.add_child(box)
	_field = _label("", UITheme.TITLE, UITheme.INK, Rect2(460, 240, 1000, 110))
	_show_text()

	var width := 10 * KEY.x + 9 * GAP
	var left := (1920.0 - width) * 0.5
	for r in ROWS.size():
		var row: Array = []
		for k in ROWS[r].length():
			var c := ROWS[r][k]
			row.append(_key(c, Rect2(Vector2(left + k * (KEY.x + GAP), 390 + r * (KEY.y + GAP)), KEY), _type.bind(c)))
		_grid.append(row)
	var y := 390 + ROWS.size() * (KEY.y + GAP) + 10
	_grid.append([
		_key("Space", Rect2(left, y, 300, KEY.y), _type.bind(" ")),
		_key("Delete", Rect2(left + 312, y, 240, KEY.y), _delete),
		_key("Cancel", Rect2(left + 564, y, 240, KEY.y), _close.bind(false)),
		_key("Save", Rect2(left + 816, y, width - 816, KEY.y), _close.bind(true)),
	])
	_link()
	_label("A: type    B / Backspace: delete    Start / Enter: save", UITheme.LEAD, Color(UITheme.INK, 0.7), Rect2(0, 930, 1920, 40))
	(_grid[-1][3] as Control).grab_focus()


func _label(text: String, size_px: int, color: Color, rect: Rect2) -> Label:
	var l := UITheme.make_label(text, UITheme.FONT_TITLE, size_px, color)
	l.position = rect.position
	l.size = rect.size
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(l)
	return l


func _key(text: String, rect: Rect2, pressed: Callable) -> Button:
	var b := InkButton.new()
	b.text = text
	b.add_theme_font_size_override("font_size", UITheme.HEAD)
	b.position = rect.position
	b.size = rect.size
	b.pressed.connect(pressed)
	_root.add_child(b)
	return b


## The focus stays inside the grid; rows of different lengths meet at the nearest key.
func _link() -> void:
	for r in _grid.size():
		var row: Array = _grid[r]
		for k in row.size():
			var b: Control = row[k]
			b.focus_neighbor_left = (row[wrapi(k - 1, 0, row.size())] as Control).get_path()
			b.focus_neighbor_right = (row[wrapi(k + 1, 0, row.size())] as Control).get_path()
			for way in [-1, 1]:
				var other: Array = _grid[wrapi(r + way, 0, _grid.size())]
				var centre := b.position.x + b.size.x * 0.5
				var best: Control = other[0]
				for o: Control in other:
					if absf(o.position.x + o.size.x * 0.5 - centre) < absf(best.position.x + best.size.x * 0.5 - centre):
						best = o
				if way < 0:
					b.focus_neighbor_top = best.get_path()
				else:
					b.focus_neighbor_bottom = best.get_path()
			b.focus_next = b.focus_neighbor_right
			b.focus_previous = b.focus_neighbor_left


func _show_text() -> void:
	_field.text = _text + "_"


func _type(c: String) -> void:
	if _fresh:
		_text = ""
		_fresh = false
	if _text.length() < most:
		_text += c
	_show_text()


func _delete() -> void:
	_fresh = false
	_text = _text.left(-1)
	_show_text()


func _close(save: bool) -> void:
	if _done:
		return
	_done = true
	closed.emit(_text.strip_edges() if save else "")
	queue_free()


func _input(event: InputEvent) -> void:
	if event is InputEventKey:
		var key := event as InputEventKey
		if key.keycode in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_TAB]:
			return # these move the focus
		get_viewport().set_input_as_handled()
		if not key.pressed:
			return
		if key.keycode == KEY_ESCAPE:
			UIApi.ui_sound(&"back")
			_close(false)
		elif key.keycode in [KEY_ENTER, KEY_KP_ENTER]:
			_close(true)
		elif key.keycode == KEY_BACKSPACE:
			_delete()
		elif key.keycode == KEY_V and key.is_command_or_control_pressed():
			for c in DisplayServer.clipboard_get().strip_edges().to_upper().left(most):
				if ROWS.any(func(row: String) -> bool: return c in row) or c == " ":
					_type(c)
		elif key.unicode >= 32 and key.unicode < 127:
			_type(String.chr(key.unicode).to_upper())
	elif event is InputEventJoypadButton and event.pressed:
		if event.button_index == JOY_BUTTON_B:
			get_viewport().set_input_as_handled()
			UIApi.ui_sound(&"back")
			if _text == "":
				_close(false)
			else:
				_delete()
		elif event.button_index == JOY_BUTTON_START:
			get_viewport().set_input_as_handled()
			_close(true)
