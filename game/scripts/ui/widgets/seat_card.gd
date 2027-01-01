extends Control
## One place in an online waiting room: the driver's car in its paint, their name, and what they are doing.

const P := preload("res://scripts/net/protocol.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const CarSelector := preload("res://scripts/ui/widgets/car_selector.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")
const PAINT := preload("res://shaders/ui/car_paint.gdshader")
const AMBER := Color("f0a83c")
const READY := Color(0.07, 0.3, 0.1, 0.92) ## the whole card of who is ready

var member: Dictionary = {} ## a row of ROOM; {} while the seat is free
var _host := false
var _you := false
var _loading := false ## the track is named, and not all of it is here
var _car := TextureRect.new()
var _paint := ShaderMaterial.new()
var _box := UITheme.card_box(20)
var _bar := StyleBoxFlat.new()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_paint.shader = PAINT
	_car.material = _paint
	_car.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_car.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_car.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_car)
	resized.connect(_lay_out)


## `row` {}: a free seat.
func show_member(row: Dictionary, host := false, you := false, track_named := false) -> void:
	var loading: bool = track_named and not row.is_empty() and row["loaded"] < 100 and not row["bits"] & P.BIT_AWAY
	if row == member and host == _host and you == _you and loading == _loading:
		return
	member = row
	_host = host
	_you = you
	_loading = loading
	_car.visible = not row.is_empty()
	if not row.is_empty():
		var game := UIApi.game()
		var entry: Dictionary = game.CARS[int(row["car"]) % game.CARS.size()]
		_car.texture = load("%s%s.png" % [CarSelector.THUMB_DIR, entry["id"]])
		_paint.set_shader_parameter("factory", entry["paints"][0])
		_paint.set_shader_parameter("paint", game.paint_of(entry, int(row["colour"]))["primary"])
		_car.modulate.a = 0.35 if row["bits"] & P.BIT_AWAY else 1.0
	queue_redraw()


func _narrow() -> bool:
	return size.x < 400.0


func _lay_out() -> void:
	var wide := size.x * (0.4 if _narrow() else 0.42)
	_car.position = Vector2(10, 8)
	_car.size = Vector2(wide, size.y - 16)
	queue_redraw()


## [text, colour] of what the driver is doing.
func state() -> Array:
	if member["bits"] & P.BIT_AWAY:
		return ["RECONNECTING", AMBER]
	if member["state"] == P.Seat.CHOOSING:
		return ["CHOOSING" if _host or _narrow() else "CHOOSING A CAR", UITheme.INK_SOFT]
	if _loading:
		return ["LOADING  %d %%" % member["loaded"], AMBER]
	if member["state"] == P.Seat.READY or _host:
		return ["READY  ✓", UITheme.LIVELY]
	return ["NOT READY", UITheme.INK_SOFT]


func _draw() -> void:
	var ready: bool = not member.is_empty() and state()[1] == UITheme.LIVELY
	_box.bg_color = READY if ready else Color(UITheme.PANEL, UITheme.PANEL.a if not member.is_empty() else 0.45)
	_box.border_color = UITheme.LIVELY
	_box.set_border_width_all(UITheme.FOCUS_LINE if ready else 0)
	draw_style_box(_box, Rect2(Vector2.ZERO, size))
	var px := UITheme.BODY if _narrow() else UITheme.LEAD
	if member.is_empty():
		draw_string(UITheme.FONT_UI, Vector2(0, size.y * 0.5 + px * 0.35), "Free seat" if _narrow() else "Waiting for a driver", HORIZONTAL_ALIGNMENT_CENTER,
				size.x, px, Color(UITheme.INK, 0.45))
		return
	var left := _car.position.x + _car.size.x + 14.0
	var room := size.x - left - 16.0
	var who: String = member["name"]
	var big := TrackCard.fitted(who, 24 if _narrow() else 40, room)
	var middle := size.y * 0.5
	draw_string(UITheme.FONT_TITLE, Vector2(left, middle + big * 0.1), who, HORIZONTAL_ALIGNMENT_LEFT, room, big, UITheme.INK)
	var tag := "HOST  ·  YOU" if _host and _you else "HOST" if _host else "YOU" if _you else ""
	if tag != "":
		draw_string(UITheme.FONT_UI, Vector2(left, middle - big * 0.95), tag, HORIZONTAL_ALIGNMENT_LEFT, room, UITheme.BODY, UITheme.RED)
	var doing := state()
	draw_string(UITheme.FONT_UI, Vector2(left, middle + big * 0.1 + px * 1.4), doing[0], HORIZONTAL_ALIGNMENT_LEFT, room, px, doing[1])
	if member["ping"] > 0 and not _narrow():
		draw_string(UITheme.FONT_UI, Vector2(0, size.y - 14), "%d ms" % member["ping"], HORIZONTAL_ALIGNMENT_RIGHT, size.x - 18.0, UITheme.BODY, Color(UITheme.INK, 0.5))
	if _loading:
		_bar.bg_color = AMBER
		draw_style_box(_bar, Rect2(0, size.y - 5, size.x * member["loaded"] / 100.0, 5))
