extends Control
## The championship's end: "CONGRATULATIONS!" over the dimmed cinematic, the winners' cups with a
## name plate under each. Equal points are an equal place: the same cup at the same height (101,
## 101, 91: two golds on top and one bronze below). `closed` on Continue.

signal closed

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
## Per place: height of the cup's foot (share of the screen) and the size of the cup.
const PLACES: Array = [[0.6, 330.0], [0.66, 270.0], [0.72, 240.0]]
## Across the screen (share of the width), best first; four when a tie for third brings one more.
const ACROSS_3: Array = [0.5, 0.26, 0.74]
const ACROSS_4: Array = [0.38, 0.62, 0.15, 0.85]

var _top: Array = [] ## [{"name", "points", "player"}] best first
var _title := ""
var _t := 0.0


## The place of each row of a table sorted by points: one more than the rows strictly above it.
static func places(table: Array) -> Array[int]:
	var out: Array[int] = []
	for i in table.size():
		var level: bool = i > 0 and int(table[i]["points"]) == int(table[i - 1]["points"])
		out.append(out[i - 1] if level else i + 1)
	return out


func setup(table: Array, title: String) -> void:
	# the first three, and whoever is level with the third (four at most)
	var all := places(table)
	_top.clear()
	for i in mini(table.size(), 4):
		if i < 3 or all[i] == all[2]:
			_top.append(table[i])
	_title = title.to_upper()


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var go := InkButton.new()
	go.text = "Continue  ›"
	go.theme_type_variation = &"PrimaryButton"
	go.add_theme_font_size_override("font_size", UITheme.LEAD)
	go.press_sound = &"start"
	go.pressed.connect(func() -> void: closed.emit())
	add_child(go)
	go.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 40)
	go.grow_horizontal = Control.GROW_DIRECTION_BOTH
	go.grow_vertical = Control.GROW_DIRECTION_BEGIN
	go.grab_focus.call_deferred()


func _process(delta: float) -> void:
	_t += delta / maxf(Engine.time_scale, 0.001)
	queue_redraw()


func _line(text: String, x: float, y: float, px: float, color: Color) -> void:
	var font: Font = UITheme.FONT_TITLE
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x
	draw_string_outline(font, Vector2(x - wide * 0.5, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), int(px * 0.16), Color(0, 0, 0, 0.8))
	draw_string(font, Vector2(x - wide * 0.5, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), color)


func _draw() -> void:
	var s := size.y / 1080.0
	var w := size.x
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.02, 0.07, 0.78 * clampf(_t / 0.4, 0.0, 1.0)))
	_line("CONGRATULATIONS!", w * 0.5, 160.0 * s, 100.0 * s, Color.WHITE)
	draw_rect(Rect2(w * 0.3, 185.0 * s, w * 0.4, 4.0 * s), UITheme.RED)
	_line(_title, w * 0.5, 240.0 * s, 36.0 * s, UITheme.RED)
	var ranks := places(_top)
	var across: Array = ACROSS_4 if _top.size() > 3 else ACROSS_3
	for k in _top.size():
		var rank := ranks[k] - 1
		var spot: Array = PLACES[rank]
		# third comes up first, the winner last
		var rise := clampf((_t - 0.25 - (2 - rank) * 0.35) / 0.45, 0.0, 1.0)
		if rise <= 0.0:
			continue
		var pop := 1.0 + pow(rise - 1.0, 2.0) * (2.7 * (rise - 1.0) + 1.7)
		var x: float = w * float(across[k])
		var foot: float = size.y * float(spot[0])
		var tall: float = float(spot[1]) * s
		Trophy.paint(self, Vector2(x, foot + (sin(_t * 2.0 + rank) * 5.0) * s), tall * pop, rank + 1)
		var you := bool(_top[k].get("player", false))
		var plate := StyleBoxFlat.new()
		plate.bg_color = UITheme.GOLD if you else UITheme.PANEL
		UITheme.cut(plate, int(18 * s))
		var box := Rect2(x - 180.0 * s, foot + 30.0 * s, 360.0 * s, 64.0 * s)
		draw_style_box(plate, box)
		var font: Font = UITheme.FONT_TITLE
		var name_text := str(_top[k]["name"]).to_upper()
		var px := 34.0 * s
		while px > 14.0 and font.get_string_size(name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x > box.size.x - 40.0 * s:
			px -= 1.0
		var wide := font.get_string_size(name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x
		draw_string(font, Vector2(x - wide * 0.5, box.get_center().y + px * 0.36), name_text, HORIZONTAL_ALIGNMENT_LEFT,
				-1, int(px), Color.BLACK if you else Color.WHITE)
		_line("%d PTS" % int(_top[k]["points"]), x, box.end.y + 48.0 * s, 30.0 * s, Color(Trophy.METALS[rank][1]))
