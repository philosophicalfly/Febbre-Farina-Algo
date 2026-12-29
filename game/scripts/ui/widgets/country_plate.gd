extends Control
## The card under the World Tour globe: the selected country's name, a disc for each of its three races (the
## medal won there) and what is going on with it.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")

const SIZE := Vector2(760, 142)
const DISC := 24.0

var _country := ""
var _medals: Array = [] ## per race "gold" | "silver" | "bronze" | "", none while locked
var _hint := ""


func _init() -> void:
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func describe(country: String, medals: Array, hint: String) -> void:
	_country = country
	_medals = medals
	_hint = hint
	queue_redraw()


func _draw() -> void:
	draw_style_box(UITheme.card_box(), Rect2(Vector2.ZERO, SIZE))
	var left := 36.0
	var room := SIZE.x - left * 2.0 - _medals.size() * DISC * 2.6
	draw_string(UITheme.FONT_TITLE, Vector2(left, 62), _country, HORIZONTAL_ALIGNMENT_LEFT, room, UITheme.TITLE, UITheme.INK)
	draw_string(UITheme.FONT_UI, Vector2(left, 114), _hint, HORIZONTAL_ALIGNMENT_LEFT, SIZE.x - left * 2.0, UITheme.LEAD, UITheme.INK_SOFT)
	for k in _medals.size():
		var at := Vector2(SIZE.x - left - DISC - (_medals.size() - 1 - k) * DISC * 2.6, 48)
		var place := WorldTour.MEDALS.find(_medals[k]) + 1
		if place == 0:
			draw_circle(at, DISC, Color(UITheme.INK, 0.14), true, -1.0, true)
			draw_circle(at, DISC, UITheme.INK_SOFT, false, 3.0, true)
			continue
		var tone: Array = Trophy.METALS[place - 1]
		draw_circle(at, DISC + 3.0, tone[2], true, -1.0, true)
		draw_circle(at, DISC, tone[0], true, -1.0, true)
		draw_arc(at, DISC * 0.72, PI * 1.05, PI * 1.55, 12, tone[1], 5.0, true)
		draw_string(UITheme.FONT_TITLE, at + Vector2(-DISC, 11), str(place), HORIZONTAL_ALIGNMENT_CENTER, DISC * 2.0, UITheme.HEAD,
				UITheme.NIGHT)
