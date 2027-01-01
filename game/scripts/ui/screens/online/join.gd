extends "res://scripts/ui/screens/online/step.gd"
## Typing a friend's room code: keyboard, number pad on the screen, or paste. It joins at the last digit.

signal code_entered(code: String)

const CodeBoxes := preload("res://scripts/ui/widgets/code_boxes.gd")
const KEYS: Array[String] = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "Delete", "0", "Paste"]
const KEY := Vector2(170, 84)
const SPACE := 14.0

var _boxes := CodeBoxes.new()
var _keys: Array[Button] = []
var _asked := false ## a code is on its way to the server


func _build() -> void:
	_title.text = "Join room"
	label("TYPE THE CODE OF THE ROOM", UITheme.HEAD, UITheme.INK, Rect2(260, 180, 1400, 50), page, UITheme.FONT_TITLE, true)
	_boxes.position = Vector2(960.0 - _boxes.size.x * 0.5, 260)
	page.add_child(_boxes)
	_note.position.y = 440
	var left := 960.0 - (KEY.x * 3.0 + SPACE * 2.0) * 0.5
	for i in KEYS.size():
		var at := Vector2(left + i % 3 * (KEY.x + SPACE), 520 + i / 3 * (KEY.y + SPACE))
		var key := button(KEYS[i], Rect2(at, KEY), _press.bind(KEYS[i]))
		key.add_theme_font_size_override("font_size", UITheme.HEAD if KEYS[i].length() == 1 else UITheme.LEAD)
		_keys.append(key)
	for r in 4:
		link(_keys.slice(r * 3, r * 3 + 3))
		for c in 3:
			var key := _keys[r * 3 + c]
			key.focus_neighbor_top = (_keys[r * 3 - 3 + c] if r > 0 else back).get_path()
			key.focus_neighbor_bottom = _keys[mini(r * 3 + 3, 9) + c].get_path()
	back.focus_neighbor_bottom = _keys[1].get_path()


func enter() -> void:
	_asked = false
	_boxes.digits = ""
	_boxes.bad = false
	super()


func focus() -> void:
	_keys[4].grab_focus()


func refresh() -> void:
	if session.client != null:
		tell("JOINING …" if session.status == "CONNECTING" else session.status)
		return
	if _asked:
		_asked = false
		_boxes.bad = true
		UIApi.ui_sound(&"back")
	tell(session.status if _boxes.bad else "", true)


func _press(key: String) -> void:
	if _asked:
		return
	match key:
		"Paste":
			_paste()
		"Delete":
			_boxes.digits = _boxes.digits.left(-1)
			_edited()
		_:
			_type(key)


## A digit after a refused code starts another one.
func _type(digit: String) -> void:
	_boxes.digits = ("" if _boxes.bad else _boxes.digits) + digit
	_edited()


func _edited() -> void:
	_boxes.bad = false
	tell("")
	if _boxes.digits.length() == P.CODE_LENGTH:
		_asked = true
		code_entered.emit(_boxes.digits)


## The first six digits of what was copied, whatever stands around them.
func _paste() -> void:
	var found := RegEx.create_from_string("[0-9]{3}[ -]?[0-9]{3}").search(DisplayServer.clipboard_get())
	if found == null:
		tell("THERE IS NO CODE TO PASTE", true)
		return
	_boxes.digits = found.get_string().replace(" ", "").replace("-", "")
	_edited()


func _input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if not is_visible_in_tree() or key == null or not key.pressed:
		return
	if key.keycode == KEY_V and key.is_command_or_control_pressed():
		_press("Paste")
	elif key.keycode == KEY_BACKSPACE:
		_press("Delete")
	elif key.unicode >= 48 and key.unicode <= 57:
		_press(String.chr(key.unicode))
	else:
		return
	get_viewport().set_input_as_handled()
