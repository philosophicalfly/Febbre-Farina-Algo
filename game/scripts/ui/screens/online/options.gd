extends "res://scripts/ui/screens/online/step.gd"
## The host's settings of the room: how many places, and whether bots take the free ones.

signal confirmed

const Stepper := preload("res://scripts/ui/widgets/stepper.gd")
const Segmented := preload("res://scripts/ui/widgets/segmented.gd")
const SIZES: Array[int] = [2, 4, 6, 8, 12, 16]

var _places := Stepper.new()
var _bots := Segmented.new()
var _done: Button


func _build() -> void:
	_title.text = "Room options"
	plate(Rect2(460, 300, 1000, 400))
	_row("Drivers", "How many cars race", 350.0, _places)
	_places.options = PackedStringArray(SIZES.map(func(n: int) -> String: return str(n)))
	_row("Bots", "They drive the cars nobody takes", 500.0, _bots)
	_bots.options = ["Off", "On"]
	_places.changed.connect(func(i: int) -> void:
		UIApi.game().set_setting("online_max", SIZES[i])
		session.tell({"max": SIZES[i]}))
	_bots.changed.connect(func(i: int) -> void:
		UIApi.game().set_setting("online_bots", i == 1)
		session.tell({"flags": P.FLAG_BOT_FILL * i}))
	_done = button("Done", Rect2(760, 760, 400, 68), func() -> void: confirmed.emit(), &"PrimaryButton")
	link([_places], back, _bots)
	link([_bots], _places, _done)
	link([_done], _bots)
	back.focus_neighbor_bottom = _places.get_path()


func _row(title: String, text: String, y: float, choice: Control) -> void:
	label(title, UITheme.TITLE, UITheme.INK, Rect2(510, y, 420, 56))
	label(text, UITheme.BODY, UITheme.INK_SOFT, Rect2(510, y + 56, 460, 36), page, UITheme.FONT_UI)
	choice.font_size = UITheme.LEAD
	choice.height = 60.0
	choice.position = Vector2(1050, y + 14)
	page.add_child(choice)


func refresh() -> void:
	var room: Dictionary = session.room()
	if room.is_empty():
		return
	_places.set_selected(maxi(SIZES.find(int(room["max"])), 0))
	_bots.set_selected(int(room["flags"] & P.FLAG_BOT_FILL != 0))


func focus() -> void:
	_places.grab_focus()
