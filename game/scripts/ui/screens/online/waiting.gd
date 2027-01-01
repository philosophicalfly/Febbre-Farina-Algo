extends Control
## Over the finish line of an online race: who is still out there, and for the host, once home, the
## way not to wait for them. Drawn at 1920x1080, under the words of the celebration.

signal end_requested

const P := preload("res://scripts/net/protocol.gd")
const Bots := preload("res://scripts/sim/bots.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")

const PLATE := Rect2(826, 560, 830, 380)
const HEAD := 64.0
const LINE := 52.0 ## the height of a row, at most

var session: Node
var end := InkButton.new()
var _box := UITheme.card_box(20)
var _rows: Array = [] ## [name, what they are doing, colour]


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = Vector2(1920, 1080)
	visible = false
	end.text = "End race"
	end.position = Vector2(PLATE.position.x, PLATE.end.y + 30.0)
	end.size = Vector2(300, 68)
	end.visible = false
	end.pressed.connect(end_requested.emit)
	add_child(end)


func open(after: float) -> void:
	visible = true
	UIMotion.rise_in(self, after)


func close() -> void:
	visible = false


func _process(_delta: float) -> void:
	if not visible or session.race == null or session.room().is_empty():
		return
	_rows = session.race.rows.filter(_is_out).map(_row)
	queue_redraw()
	if end.visible != (session.hosting() and not _rows.is_empty()):
		end.visible = not end.visible
		if end.visible:
			end.grab_focus()


func _is_out(row: Dictionary) -> bool:
	return row["bot"] == Bots.NONE and session.race.finished & (1 << session.race.rows.find(row)) == 0


func _row(row: Dictionary) -> Array:
	var bits := 0
	for m: Dictionary in session.room()["members"]:
		if m["id"] == row["id"]:
			bits = m["bits"]
	if bits & P.BIT_AWAY:
		return [row["name"], "RECONNECTING", UITheme.GOLD]
	if bits & P.BIT_IDLE:
		return [row["name"], "HAS NOT MOVED FOR 10 S", UITheme.RED]
	var race: RaceField = UIApi.game().race
	var entrant := race.entrants[session.race.rows.find(row)]
	var share := clampf(entrant.dist / (race.laps * race.track.length), 0.0, 1.0)
	return [row["name"], "LAP %d OF %d  ·  %d %%" % [mini(entrant.laps_done + 1, race.laps), race.laps, int(share * 100.0)], UITheme.INK]


func _draw() -> void:
	if _rows.is_empty():
		return
	var tall := minf(LINE, (PLATE.size.y - HEAD - 16.0) / _rows.size())
	draw_style_box(_box, Rect2(PLATE.position, Vector2(PLATE.size.x, HEAD + tall * _rows.size() + 16.0)))
	var at := PLATE.position + Vector2(30, 0)
	var wide := PLATE.size.x - 60.0
	draw_string(UITheme.FONT_TITLE, at + Vector2(0, 46), "STILL RACING", HORIZONTAL_ALIGNMENT_LEFT, wide, UITheme.HEAD, UITheme.INK)
	var px := UITheme.LEAD if tall >= 36.0 else UITheme.CAPTION
	for i in _rows.size():
		var y := HEAD + tall * (i + 0.72)
		draw_string(UITheme.FONT_UI, at + Vector2(0, y), _rows[i][0], HORIZONTAL_ALIGNMENT_LEFT, wide * 0.5, px, _rows[i][2])
		draw_string(UITheme.FONT_UI, at + Vector2(0, y), _rows[i][1], HORIZONTAL_ALIGNMENT_RIGHT, wide, px, _rows[i][2])
