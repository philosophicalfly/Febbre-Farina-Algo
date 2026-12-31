extends "res://scripts/ui/screens/online/step.gd"
## The host chooses what is raced: one track, or a championship of five.

signal picked(cup: bool)

var _one: Button
var _five: Button


func _build() -> void:
	_title.text = "Choose the race"
	_one = big_card("Single race", "You choose the track", 320.0, picked.emit.bind(false))
	_five = big_card("Championship", "Five tracks, points in every race,\na podium at the end", 980.0, picked.emit.bind(true))
	label("1", 230, UITheme.RED, Rect2(0, 10, BIG.x, 250), _one, UITheme.FONT_TITLE, true)
	label(str(P.CUP_RACES), 230, UITheme.RED, Rect2(0, 10, BIG.x, 250), _five, UITheme.FONT_TITLE, true)
	link([_one, _five], back)
	back.focus_neighbor_bottom = _one.get_path()


func focus() -> void:
	(_five if not session.room().get("cup", []).is_empty() else _one).grab_focus()
