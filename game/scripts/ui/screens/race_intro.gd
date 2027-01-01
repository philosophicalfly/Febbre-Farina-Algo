extends Control
## Race intro title card: the track's name on a red band, its line, the race type and best time, the
## championship round. Then the start lights and the "GO!", in every player's view.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const KineticText := preload("res://scripts/ui/widgets/kinetic_text.gd")
const ShaderRect := preload("res://scripts/ui/widgets/shader_rect.gd")
const SplitLayout := preload("res://scripts/game/split_layout.gd")
const BRUSH_BAND := preload("res://shaders/ui/brush_band.gdshader")

var card_visible := false

# Title card
var _card := Control.new()
var _swash: ShaderRect
var _name: KineticText
var _kicker: Label
var _tagline: Label
var _chips := HBoxContainer.new()
var _mode_chip: Label
var _best_chip: Label
var _card_tween: Tween

# Start lights: five red lamps come on one by one, then all go out on the start
const LAMPS := 5
const LAMP_EVERY := 0.6 ## seconds; all five are lit within the three of the countdown
const BEATS := 3
const LAMP_R := 44.0
const LAMP_GAP := 28.0
const GANTRY := Vector2(LAMPS * LAMP_R * 2.0 + (LAMPS + 1) * LAMP_GAP, LAMP_R * 2.0 + LAMP_GAP * 2.0)
const GO_SIZE := 180
const GO_MARGIN := 80.0
var _count := Control.new() ## holds a gantry and a "GO!" for each view
var _gantries: Array[Control] = []
var _gos: Array[Label] = []
var _lit := 0
var _housing := StyleBoxFlat.new()
var _count_tween: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_card()
	_build_countdown()
	_card.visible = false
	_count.visible = false


# ---------------------------------------------------------------- title card

func _build_card() -> void:
	_card.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	_card.offset_left = 110
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_card)

	var right := Control.new()
	right.position = Vector2(44, 0)
	right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(right)
	right.name = "Right"

	_swash = ShaderRect.new(BRUSH_BAND)
	_swash.position = Vector2(-44, 4)
	_swash.size = Vector2(760, 120)
	right.add_child(_swash)

	_kicker = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 4), UITheme.BODY, UITheme.INK)
	_kicker.label_settings.outline_size = 12
	_kicker.label_settings.outline_color = Color(0, 0, 0, 0.6)
	_kicker.position = Vector2(4, -30)
	right.add_child(_kicker)
	_name = KineticText.new()
	_name.font = UITheme.FONT_TITLE
	_name.font_size = UITheme.PAGE
	_name.tracking = 6.0
	_name.color = UITheme.INK
	_name.shadow = Color(0, 0, 0, 0.28)
	_name.shadow_offset = Vector2(0, 4)
	_name.style = KineticText.Style.DROP
	_name.stepped_fps = 12.0
	_name.stagger = 0.04
	_name.distance = 50.0
	_name.align = HORIZONTAL_ALIGNMENT_CENTER
	_name.position = _swash.position - Vector2(4, 0) # the font leans over to the right
	right.add_child(_name)

	_tagline = UITheme.make_label("", UITheme.FONT_UI, UITheme.LEAD, UITheme.INK)
	_tagline.label_settings.outline_size = 12
	_tagline.label_settings.outline_color = Color(0, 0, 0, 0.55)
	_tagline.position = Vector2(4, 150)
	right.add_child(_tagline)

	_chips.position = Vector2(2, 200)
	_chips.add_theme_constant_override("separation", 10)
	_chips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right.add_child(_chips)
	_mode_chip = _chip(_chips, UITheme.INK, UITheme.PAPER)
	_best_chip = _chip(_chips, Color(UITheme.PAPER, 0.92), UITheme.INK)


func _chip(parent: Control, bg: Color, fg: Color) -> Label:
	var p := PanelContainer.new()
	var sb := UITheme.pill(bg, 0.12)
	sb.content_margin_left = 16
	sb.content_margin_right = 16
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 2), UITheme.CAPTION, fg)
	p.add_child(l)
	parent.add_child(p)
	return l


func setup(map_id: String, mode: String) -> void:
	var game := UIApi.game()
	var tt: bool = mode == str(game.MODE_TIME_TRIAL)
	var race: bool = mode == str(game.MODE_RACE)
	var m: Dictionary = game.get_map(map_id)
	_name.text = str(m.get("name", "")).to_upper()
	_tagline.text = str(m.get("tagline", ""))
	_swash.set_param("paint", UITheme.RED)
	_swash.size.x = _name.text_width() + 110.0
	_name.size = _swash.size
	_kicker.visible = race and game.championship_active
	if _kicker.visible:
		_kicker.text = "CHAMPIONSHIP  ·  ROUND %d OF %d" % [int(game.championship["round"]) + 1, game.CUP_RACES]
	_mode_chip.text = "RACE" if race else "TIME TRIAL"
	var best: float = game.best_time(map_id)
	_best_chip.get_parent().visible = tt or race
	if tt:
		var gold: float = (m.get("medals", {}) as Dictionary).get("gold", INF)
		if is_inf(best):
			_best_chip.text = "GOLD  %s" % game.format_time(gold)
		else:
			_best_chip.text = "BEST  %s" % game.format_time(best)
	elif race:
		_best_chip.text = "%s  ·  %d CARS" % ["POINT TO POINT" if game.is_sprint(map_id) else "%d LAPS" % game.laps_of(map_id), game.RIVAL_TEAMS.size() + 1]
	var vp := get_viewport_rect().size
	_card.offset_top = vp.y * 0.30
	_card.offset_bottom = _card.offset_top


func show_card() -> void:
	UIMotion.kill(_card_tween)
	card_visible = true
	_card.visible = true
	_card.modulate.a = 1.0
	_swash.set_param("progress", 0.0)
	_swash.set_param("fade_out", 0.0)
	_swash.set_param("seed", randf() * 10.0)
	_name.play(0.35)
	_tagline.modulate.a = 0.0
	_chips.modulate.a = 0.0
	_kicker.modulate.a = 0.0
	_card_tween = UIMotion.tween(self)
	_card_tween.set_parallel(true)
	# Kicker: typed on in 12 fps steps as the swash lands.
	_kicker.visible_ratio = 0.0
	_card_tween.tween_property(_kicker, "modulate:a", 1.0, 0.2).set_delay(0.45)
	_card_tween.tween_method(func(v: float) -> void: _kicker.visible_ratio = UIMotion.stepped(v, 12.0 / 0.5), 0.0, 1.0, 0.5).set_delay(0.45)
	_card_tween.tween_method(_swash.param_setter(&"progress"), 0.0, 1.0, 0.55).set_delay(0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	var tp := _tagline.position
	_tagline.position = tp + Vector2(-24, 0)
	_card_tween.tween_property(_tagline, "modulate:a", 1.0, 0.5).set_delay(0.9)
	_card_tween.tween_property(_tagline, "position", tp, 0.6).set_delay(0.9).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	UIMotion.rise_in(_chips, 1.15, 14.0, 0.45)


func hide_card() -> void:
	if not card_visible:
		return
	card_visible = false
	UIMotion.kill(_card_tween)
	_card_tween = UIMotion.tween(self)
	_name.play_out()
	_card_tween.set_parallel(true)
	_card_tween.tween_method(_swash.param_setter(&"fade_out"), 0.0, 1.0, 0.5)
	_card_tween.tween_property(_tagline, "modulate:a", 0.0, 0.25)
	_card_tween.tween_property(_kicker, "modulate:a", 0.0, 0.2)
	_card_tween.tween_property(_chips, "modulate:a", 0.0, 0.2)
	_card_tween.chain().tween_callback(func() -> void: _card.visible = false)


# ---------------------------------------------------------------- countdown

func _build_countdown() -> void:
	_count.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_count)
	_housing.bg_color = Color("121214")
	UITheme.cut(_housing, 24)


## A dark gantry and a hidden "GO!" for each player's view, smaller in split screen.
func _place_countdown() -> void:
	for old in _count.get_children():
		old.queue_free()
	_gantries.clear()
	_gos.clear()
	var players: int = UIApi.game().players
	var scaled := 0.6 if players > 1 else 1.0
	# in split screen lower in the view, under its cards
	var drop := 0.24 if players > 1 else 0.16
	for view: Rect2 in SplitLayout.views(get_viewport_rect().size, players, str(UIApi.setting("split_layout"))):
		var gantry := Control.new()
		gantry.mouse_filter = Control.MOUSE_FILTER_IGNORE
		gantry.size = GANTRY
		gantry.scale = Vector2.ONE * scaled
		gantry.position = view.position + Vector2((view.size.x - GANTRY.x * scaled) * 0.5, view.size.y * drop)
		gantry.draw.connect(_draw_lights.bind(gantry))
		_count.add_child(gantry)
		_gantries.append(gantry)

		var go := UITheme.make_label("GO!", UITheme.FONT_TITLE, roundi(GO_SIZE * scaled), UITheme.GOLD)
		go.label_settings.outline_size = roundi(20 * scaled)
		go.label_settings.outline_color = Color(0, 0, 0, 0.7)
		_count.add_child(go)
		go.size = go.get_minimum_size()
		go.position = Vector2(view.end.x - go.size.x - GO_MARGIN * scaled, view.get_center().y - go.size.y * 0.5)
		go.visible = false
		_gos.append(go)


## `value`: 3, 2, 1 seconds to the start, over which the lamps come on; 0 is the start: the
## lights vanish and "GO!" flashes up.
func tick(value: int) -> void:
	hide_card()
	UIMotion.kill(_count_tween)
	if not _count.visible:
		_place_countdown()
		_count.visible = true
	_count_tween = UIMotion.tween(self)
	_count_tween.set_pause_mode(Tween.TWEEN_PAUSE_STOP) # the lamps wait with the countdown
	if value > 0:
		var since := float(BEATS - value)
		_count_tween.tween_method(_light, since, since + 1.0, 1.0)
		return
	UIApi.stinger(&"go")
	for gantry in _gantries:
		gantry.visible = false
	for go in _gos:
		go.visible = true
	_count_tween.tween_interval(0.5)
	_count_tween.tween_property(_count, "modulate:a", 0.0, 0.25)
	_count_tween.tween_callback(reset)


## Lights the lamps due `since` seconds into the countdown, each with its beep.
func _light(since: float) -> void:
	var due := mini(int(since / LAMP_EVERY) + 1, LAMPS)
	if due <= _lit:
		return
	_lit = due
	UIApi.stinger(&"countdown")
	for gantry in _gantries:
		gantry.queue_redraw()


## Flat paint, no glow: a lit lamp is solid red with a darker rim, an unlit one nearly black.
func _draw_lights(gantry: Control) -> void:
	gantry.draw_style_box(_housing, Rect2(Vector2.ZERO, GANTRY))
	for i in LAMPS:
		var c := Vector2(LAMP_GAP + LAMP_R + i * (LAMP_R * 2.0 + LAMP_GAP), GANTRY.y * 0.5)
		var on := i < _lit
		gantry.draw_circle(c, LAMP_R + 5.0, Color("34363d"), true, -1.0, true)
		gantry.draw_circle(c, LAMP_R, Color("8e0c12") if on else Color("1f1416"), true, -1.0, true)
		gantry.draw_circle(c, LAMP_R - 7.0, Color("ee1c1c") if on else Color("2a1a1c"), true, -1.0, true)


## Hide everything immediately (menu / restart).
func reset() -> void:
	UIMotion.kill(_card_tween)
	UIMotion.kill(_count_tween)
	card_visible = false
	_card.visible = false
	_lit = 0
	_count.visible = false
	_count.modulate.a = 1.0
