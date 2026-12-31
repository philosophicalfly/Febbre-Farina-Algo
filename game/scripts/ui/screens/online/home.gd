extends "res://scripts/ui/screens/online/step.gd"
## The first step: create a room or join one, and the name the others see.

signal create_requested
signal join_requested
signal name_requested

var _create: Button
var _join: Button
var _name: Button


func _build() -> void:
	_title.text = "Online"
	_create = big_card("Create room", "Get a code, choose the race\nand wait for your friends", 320.0, create_requested.emit)
	_join = big_card("Join room", "Type the six digits\na friend gave you", 980.0, join_requested.emit)
	_draw_flag(_create)
	_draw_digits(_join)
	_name = button("", Rect2(660, 800, 600, 64), func() -> void: name_requested.emit())
	_note.position.y = 900
	link([_create, _join], back, _name)
	link([_name], _create)
	back.focus_neighbor_bottom = _create.get_path()


## A chequered flag's worth of squares over the card that starts a race.
func _draw_flag(card: Button) -> void:
	card.draw.connect(func() -> void:
		for i in 18:
			var at := Vector2(i % 6, i / 6) * 46.0 + Vector2((BIG.x - 276.0) * 0.5, 70.0)
			card.draw_colored_polygon(PackedVector2Array([at, at + Vector2(46, 0), at + Vector2(36, 46), at + Vector2(-10, 46)]),
					UITheme.RED if (i % 6 + i / 6) % 2 == 0 else Color(UITheme.INK, 0.9)))


## Six empty boxes, as on the next step.
func _draw_digits(card: Button) -> void:
	var box := StyleBoxFlat.new()
	box.draw_center = false
	box.border_color = UITheme.RED
	box.set_border_width_all(4)
	UITheme.cut(box, 14, 0.0)
	card.draw.connect(func() -> void:
		for i in 6:
			card.draw_style_box(box, Rect2(82.0 + i * 78.0, 86.0, 66.0, 96.0)))


func refresh() -> void:
	_name.text = "Your name:  %s" % UIApi.game().get_setting("online_name")
	var busy: bool = session.client != null
	_create.disabled = busy
	_join.disabled = busy
	tell(session.status, session.status != "" and not busy)


func focus() -> void:
	_create.grab_focus()
