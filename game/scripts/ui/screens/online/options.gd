extends "res://scripts/ui/screens/online/step.gd"
## The host's one setting of the room: bots on the free places of the grid, and how good they are.

signal confirmed

const Segmented := preload("res://scripts/ui/widgets/segmented.gd")

var _bots := Segmented.new()
var _done: Button


func _build() -> void:
	_title.text = "Room options"
	plate(Rect2(360, 360, 1200, 152))
	label("Bots", UITheme.TITLE, UITheme.INK, Rect2(410, 390, 420, 56))
	label("They fill the grid up to sixteen cars", UITheme.BODY, UITheme.INK_SOFT, Rect2(410, 446, 460, 36), page, UITheme.FONT_UI)
	_bots.font_size = UITheme.LEAD
	_bots.height = 60.0
	_bots.options = ["Off", "Easy", "Normal", "Hard"] # Bots.LEVELS
	_bots.position = Vector2(930, 404)
	page.add_child(_bots)
	_bots.changed.connect(func(i: int) -> void:
		UIApi.game().set_setting("online_rivals", i)
		session.tell({"bots": i}))
	_done = button("Done", Rect2(760, 572, 400, 68), func() -> void: confirmed.emit(), &"PrimaryButton")
	link([_bots], back, _done)
	link([_done], _bots)
	back.focus_neighbor_bottom = _bots.get_path()


func refresh() -> void:
	_bots.set_selected(session.room().get("bots", 0))


func focus() -> void:
	_bots.grab_focus()
