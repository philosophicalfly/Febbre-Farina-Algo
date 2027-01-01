extends "res://scripts/ui/widgets/paper_card.gd"
## One thing a racer may not know, with a picture of it: a different one after every race.

const Tachometer := preload("res://scripts/ui/widgets/tachometer.gd")
const SectorStrip := preload("res://scripts/ui/widgets/sector_strip.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")

const PICTURE := Vector2(560, 250)
const GAP := 10 ## between two pictures
const REV_UP := 0.9 ## s the needle takes into the green, and then stays there as long
## [title, text, pictures side by side]; what has none is drawn (see _draw_picture).
const TIPS: Array = [
	["The perfect start", "Rev on the grid. Needle in the green, 5 to 8, at GO: free boost! Above 8 the tyres spin and you lose time.",
			[]],
	["The amethyst", "Set the best time of the race in all three sectors of a World Tour track, and the stone goes into your cup. On one screen, you win it together.",
			[]],
	["New countries", "Win two of a country's three races, or finish them all in the top three. The next country then opens.",
			[preload("res://assets/ui/tips/countries.jpg")]],
	["Endless tracks", "Quick Play builds new tracks for ever. Once raced, they go. Press Save track after the race to keep one you like.",
			[preload("res://assets/ui/tips/tracks.jpg")]],
	["Read the signs", "White arrows: an easy bend, just steer. Yellow arrows: brake or drift, or you run wide.",
			[preload("res://assets/ui/tips/sign_white.jpg"), preload("res://assets/ui/tips/sign_yellow.jpg")]],
	["Turning costs speed", "Every turn of the wheel slows you down, and a drift even more. Take the straightest line you can.",
			[preload("res://assets/ui/tips/drift.jpg")]],
]

static var _left: Array = [] ## the tips still to come before any comes twice

var _tip := 0
var _time := 0.0
var _dial: Tachometer
var _title: Label
var _text: Label
var _pictures := HBoxContainer.new()


func _init() -> void:
	super()
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 18)
	add_child(col)

	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 24)
	var badge := PanelContainer.new()
	badge.add_theme_stylebox_override("panel", UITheme.pill(UITheme.RED))
	badge.add_child(UITheme.make_label("TIP", UITheme.tracked(UITheme.FONT_TITLE, 2), UITheme.HEAD, UITheme.INK))
	head.add_child(badge)
	_title = UITheme.make_label("", UITheme.FONT_TITLE, UITheme.HEAD, UITheme.INK)
	head.add_child(_title)
	col.add_child(head)

	_pictures.custom_minimum_size = PICTURE
	_pictures.add_theme_constant_override("separation", GAP)
	_pictures.draw.connect(_draw_picture)
	col.add_child(_pictures)

	_text = UITheme.make_label("", UITheme.FONT_UI, UITheme.LEAD, UITheme.INK)
	_text.custom_minimum_size.x = PICTURE.x
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(_text)


## Turns the card to the next tip.
func deal() -> void:
	if _left.is_empty():
		_left = range(TIPS.size())
		_left.shuffle()
	show_tip(_left.pop_back())


func show_tip(tip: int) -> void:
	_tip = tip
	_title.text = TIPS[tip][0]
	_text.text = TIPS[tip][1]
	for old in _pictures.get_children():
		old.queue_free()
	for picture: Texture2D in TIPS[tip][2]:
		var rect := TextureRect.new()
		rect.texture = picture
		rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		rect.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_pictures.add_child(rect)
	_dial = null
	if tip == 0:
		_dial = Tachometer.new()
		_dial.revving = true
		_dial.max_rpm = Tachometer.CarSim.LIMITER_RPM
		_dial.scale = Vector2.ONE * PICTURE.y / _dial.custom_minimum_size.y
		_dial.position = Vector2((PICTURE.x - PICTURE.y) * 0.5, 0)
		var holder := Control.new()
		holder.add_child(_dial)
		_pictures.add_child(holder)
	size = Vector2.ZERO # as tall as this tip's text


func _process(delta: float) -> void:
	_time += delta
	if _dial != null:
		var into := minf(fmod(_time, REV_UP * 2.0) / REV_UP, 1.0)
		_dial.rpm = lerpf(1000.0, 6500.0, into)
	_pictures.queue_redraw()


func _draw_picture() -> void:
	if _tip != 1:
		return
	var middle := PICTURE.x * 0.5
	Trophy.paint(_pictures, Vector2(middle, 160), 156.0, 1, Amethyst.Cut.HEART, _time)
	var lap: Array = [21.408, 24.873, 19.652].map(func(time: float) -> Array: return [time, SectorStrip.PURPLE])
	SectorStrip.paint(_pictures, middle, 184.0, {"laps": [lap], "turn": 1.0})
