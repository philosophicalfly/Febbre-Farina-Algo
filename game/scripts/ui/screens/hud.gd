extends Control
## Driving HUD. Top-left: map card with stage progress.
## Top-right: stage timer (a race: the lap under it) and, in a race, the position under that.
## Top-centre: the sector times. Bottom-left: map and boost. Bottom-right: speed and tachometer. Centre: notices.
## Reads Game.player_car / Game.session / Game.race every frame (all may be null).

const NosGauge := preload("res://scripts/ui/widgets/nos_gauge.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const PaperCard := preload("res://scripts/ui/widgets/paper_card.gd")
const KineticText := preload("res://scripts/ui/widgets/kinetic_text.gd")
const Tachometer := preload("res://scripts/ui/widgets/tachometer.gd")
const Minimap := preload("res://scripts/ui/widgets/minimap.gd")

const EDGE := Vector2(56, 44)
const NOTICE_HOLD := 1.8
const PING_GOOD := 80 ## ms: green below
const PING_FAIR := 160 ## ms: yellow up to here
const PING_SILENT := 1.0 ## seconds without a word from the server

const SectorStrip := preload("res://scripts/ui/widgets/sector_strip.gd")
var _sectors: SectorStrip
var _trial: Array = [] ## [[time, colour]] of the run's sectors
var _trial_last := 0.0
var _trial_left := 0.0
var shown := false
## Split screen: the HUD of one view, around this player's car (null: the one player's).
var view_car: Car
var view_player := 0 ## its number, from 1
var _dial := 0.0 ## across the map and the rev counter: always the same
var narrow := false ## the view is taller than wide: the sectors squeeze in between the two top cards
var race := false

var _tl := Control.new()
var _tl_inner := Control.new()
## Height of the two top cards (track name, timer).
const TOP_CARD_H := 100.0
var _map_card: PaperCard
var _map_name: Label
var _mode_label: Label
var _minimap: Minimap
var _ping_card: PaperCard ## online, under the map card
var _ping: Label

var _tc := Control.new()
var _tc_inner := Control.new()
var _timer_card: PaperCard
var _timer: KineticText
var _best_label: Label
var _timer_pulse := 1.0
var _timer_tint := UITheme.INK


var _br := Control.new()
var _bl := Control.new()
var _sp := Control.new()
var _bl_inner := Control.new()
var _sp_inner := Control.new()
var _speed_card: PaperCard
var _speed: Label
var _unit: Label
var _nitro: Control
var _br_inner := Control.new()
var _tach: Tachometer

var _notice := Control.new()
var _notice_card: PaperCard
var _notice_label: Label
var _notice_tween: Tween

var _tr := Control.new()
var _tr_inner := Control.new()
var _pos_card: PaperCard
var _pos_value: Label
var _pos_of: Label
var _position := 0
var _pos_pulse := 1.0
var _pos_tint := UITheme.INK

var _enter_tween: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_top_left()
	_build_top_centre()
	_build_tach()
	_build_position()
	_build_notice()
	visible = false


const SPLIT_DIALS := 1.35 ## the map and the rev counter of a split screen, against the one-player ones
const BESIDE := 16.0 ## between a bottom card and the circle it stands beside
const SPEED_W := 190.0 ## wide enough for three digits: the card never breathes


func _holder(h: Control, inner: Control, preset: Control.LayoutPreset) -> void:
	h.set_anchors_and_offsets_preset(preset)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(h)
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(inner)


func _build_top_left() -> void:
	_holder(_tl, _tl_inner, Control.PRESET_TOP_LEFT)
	_tl.position = EDGE
	_map_card = PaperCard.new()
	_map_card.padding = Vector4(26, 18, 28, 16)
	_map_card.custom_minimum_size.y = TOP_CARD_H
	_map_card.radius = 20.0
	_tl_inner.add_child(_map_card)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map_card.add_child(col)
	var head := VBoxContainer.new()
	head.add_theme_constant_override("separation", 0)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(head)
	_map_name = UITheme.make_label("", UITheme.tracked(UITheme.FONT_TITLE, 2), UITheme.HEAD, UITheme.INK)
	head.add_child(_map_name)
	_mode_label = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 3), UITheme.HEAD, Color(UITheme.INK, 0.85))
	head.add_child(_mode_label)
	_ping_card = PaperCard.new()
	_ping_card.padding = Vector4(26, 8, 28, 8)
	_ping_card.radius = 16.0
	_ping_card.position.y = TOP_CARD_H + 14.0
	_ping_card.visible = false
	_tl_inner.add_child(_ping_card)
	_ping = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 2), UITheme.BODY, UITheme.INK)
	_ping_card.add_child(_ping)


func _build_top_centre() -> void:
	_holder(_tc, _tc_inner, Control.PRESET_TOP_RIGHT)
	_tc.offset_left = -EDGE.x
	_tc.offset_right = -EDGE.x
	_tc.offset_top = EDGE.y
	_tc.offset_bottom = EDGE.y
	_timer_card = PaperCard.new()
	_timer_card.padding = Vector4(40, 10, 40, 12)
	_timer_card.custom_minimum_size.y = TOP_CARD_H
	_timer_card.radius = 30.0
	_timer_card.mirror = true
	_tc_inner.add_child(_timer_card)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -2)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_timer_card.add_child(col)
	_timer = KineticText.new()
	_timer.font = UITheme.FONT_TITLE
	_timer.font_size = UITheme.TITLE
	_timer.mono_digits = true
	_timer.tracking = 1.0
	_timer.align = HORIZONTAL_ALIGNMENT_CENTER
	_timer.style = KineticText.Style.NONE
	_timer.text = "0:00.000"
	_timer.custom_minimum_size = Vector2(240, 44)
	col.add_child(_timer)
	_best_label = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 2), UITheme.BODY, Color(UITheme.INK, 0.8))
	_best_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_best_label)


func _build_tach() -> void:
	_holder(_br, _br_inner, Control.PRESET_BOTTOM_RIGHT)
	_tach = Tachometer.new()
	_dial = Minimap.SIZE * (SPLIT_DIALS if view_player > 0 else 1.0)
	_tach.dock_bottom_right(EDGE, _dial / Minimap.SIZE)
	_br_inner.add_child(_tach)
	_holder(_bl, _bl_inner, Control.PRESET_BOTTOM_LEFT)
	_minimap = Minimap.new()
	_minimap.scale = Vector2.ONE * _dial / Minimap.SIZE
	_minimap.position = Vector2(EDGE.x, -EDGE.y - _dial)
	_bl_inner.add_child(_minimap)
	# boost: bottom left, on the right of the map (the gauge's origin is its bottom left corner)
	_nitro = NosGauge.new()
	_nitro.scale = Vector2.ONE * 0.8
	_nitro.position = Vector2(EDGE.x + _dial + BESIDE, -EDGE.y)
	_bl_inner.add_child(_nitro)
	# speed: bottom right, on the left of the rev counter
	_speed_card = PaperCard.new()
	_speed_card.padding = Vector4(22, 6, 26, 10)
	_speed_card.custom_minimum_size = Vector2(SPEED_W, 0)
	_speed_card.radius = 20.0
	_speed_card.mirror = true
	_br_inner.add_child(_speed_card)
	_speed_card.resized.connect(_place_speed)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -10)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_speed_card.add_child(col)
	_speed = UITheme.make_label("0", UITheme.FONT_TITLE, UITheme.PAGE, UITheme.INK)
	_speed.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_speed)
	_unit = UITheme.make_label("km/h", UITheme.FONT_TITLE, UITheme.LEAD, UITheme.RED)
	_unit.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_unit)
	_place_speed()
	# the lap's sectors: top centre, at the same margin as the cards in the corners
	_holder(_sp, _sp_inner, Control.PRESET_CENTER_TOP)
	_sectors = SectorStrip.new()
	_sectors.size = Vector2(520, SectorStrip.CELL.y)
	_sectors.position = Vector2(-260.0, EDGE.y)
	_sp_inner.add_child(_sectors)


func _place_speed() -> void:
	_speed_card.position = Vector2(-EDGE.x - _dial - BESIDE - _speed_card.size.x, -EDGE.y - _speed_card.size.y)


## Race: position card in the top-right corner (right-aligned in _process).
func _build_position() -> void:
	_holder(_tr, _tr_inner, Control.PRESET_TOP_RIGHT)
	# Offsets from the right anchor (`position` counts from the parent's left edge).
	_tr.offset_left = -EDGE.x
	_tr.offset_right = -EDGE.x
	_tr.offset_top = EDGE.y
	_tr.offset_bottom = EDGE.y
	_pos_card = PaperCard.new()
	_pos_card.padding = Vector4(26, 12, 28, 16)
	_pos_card.radius = 20.0
	_pos_card.mirror = true
	_tr_inner.add_child(_pos_card)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 8)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pos_card.add_child(head)
	_pos_value = UITheme.make_label("", UITheme.FONT_TITLE, UITheme.TITLE, UITheme.INK)
	head.add_child(_pos_value)
	_pos_of = UITheme.make_label("", UITheme.FONT_TITLE, UITheme.HEAD, Color(UITheme.INK, 0.5))
	_pos_of.size_flags_vertical = Control.SIZE_SHRINK_END
	head.add_child(_pos_of)


func _build_notice() -> void:
	_notice.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_notice.position.y = 290.0
	_notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_notice)
	_notice_card = PaperCard.new()
	_notice_card.padding = Vector4(34, 12, 34, 14)
	_notice_card.radius = 26.0
	_notice.add_child(_notice_card)
	_notice_label = UITheme.make_label("", UITheme.FONT_UI, UITheme.LEAD, UITheme.INK)
	_notice_card.add_child(_notice_label)
	_notice.visible = false


# ---------------------------------------------------------------- lifecycle

## Configure for a session (map card, mode, checkpoints). Call before show_hud().
func setup(map_id: String, mode: String) -> void:
	var game := UIApi.game()
	var m: Dictionary = game.get_map(map_id)
	race = mode == str(game.MODE_RACE)
	_map_name.text = str(m.get("name", "")).to_upper()
	_mode_label.text = "RACE" if race else "TIME TRIAL"
	if race and game.championship_active:
		_mode_label.text = "ROUND %d / %d" % [int(game.championship["round"]) + 1, game.CUP_RACES]
	if view_player > 0:
		_mode_label.text = "PLAYER %d" % view_player
	_tr.visible = race
	_position = 0
	_pos_pulse = 1.0
	var best: float = game.best_time(map_id)
	_best_label.text = "BEST  %s" % game.format_time(best) if not is_inf(best) else "FIRST RUN"
	if race:
		_best_label.text = _lap_text()
	_best_label.label_settings.font_size = UITheme.LEAD if race else UITheme.BODY
	_timer.text = game.format_time(0.0)
	_timer_tint = UITheme.INK
	_trial.clear()
	_sectors.show_view(SectorStrip.NOTHING)
	_notice.visible = false


## How good the connection is: green, yellow or red, red also when nothing comes through.
func _show_ping(online: Node) -> void:
	_ping_card.visible = online != null and online.racing
	if not _ping_card.visible:
		return
	var silent: bool = online.client == null or online.client.quiet > PING_SILENT
	var ms := 0 if silent else int(online.client.clock.rtt_ms)
	_ping.text = "NO CONNECTION" if silent else "PING  %d MS" % ms
	_ping.label_settings.font_color = UITheme.RED if silent or ms > PING_FAIR else SectorStrip.YELLOW if ms >= PING_GOOD else UITheme.LIVELY


func show_hud() -> void:
	if shown:
		return
	shown = true
	visible = true
	modulate.a = 1.0
	UIMotion.kill(_enter_tween)
	_enter_tween = UIMotion.tween(self)
	_enter_tween.set_parallel(true)
	var blocks := [[_tl_inner, Vector2(-60, 0), 0.0], [_tc_inner, Vector2(0, -50), 0.08], [_tr_inner, Vector2(60, 0), 0.12],
			[_br_inner, Vector2(70, 40), 0.16], [_bl_inner, Vector2(-70, 40), 0.16], [_sp_inner, Vector2(0, -50), 0.08]]
	for b: Array in blocks:
		var c: Control = b[0]
		c.position = b[1]
		c.modulate.a = 0.0
		_enter_tween.tween_property(c, "position", Vector2.ZERO, 0.7).set_delay(b[2]).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_enter_tween.tween_property(c, "modulate:a", 1.0, 0.35).set_delay(b[2])


func hide_hud(instant: bool = false) -> void:
	if not shown:
		return
	shown = false
	UIMotion.kill(_enter_tween)
	if instant:
		visible = false
		return
	_enter_tween = UIMotion.tween(self)
	_enter_tween.set_parallel(true)
	var blocks := [[_tl_inner, Vector2(-50, 0)], [_tc_inner, Vector2(0, -40)], [_tr_inner, Vector2(50, 0)], [_br_inner, Vector2(60, 30)], [_bl_inner, Vector2(-60, 30)], [_sp_inner, Vector2(0, -40)]]
	for b: Array in blocks:
		var c: Control = b[0]
		_enter_tween.tween_property(c, "position", b[1], 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		_enter_tween.tween_property(c, "modulate:a", 0.0, 0.3)
	_enter_tween.chain().tween_callback(hide)


# ---------------------------------------------------------------- events

func on_checkpoint(index: int, _total: int, split_time: float, delta_to_best: float) -> void:
	UIApi.stinger(&"checkpoint")
	_timer_pulse = 0.0
	_timer_tint = UITheme.INK
	if not is_nan(delta_to_best):
		_timer_tint = UITheme.GREEN if delta_to_best < 0.0 else UITheme.RED
	if not race:
		_trial_sector(index, split_time)


## Time trial: the sectors against your own record run (purple) and this run (green).
func _trial_sector(index: int, split_time: float) -> void:
	if index > 2:
		return
	var game := UIApi.game()
	if index == 0:
		_trial.clear()
		_trial_last = 0.0
	var took := split_time - _trial_last
	_trial_last = split_time
	var record: Array = (game.records.get(game.map_id, {}) as Dictionary).get("splits", [])
	var best := INF
	if record.size() > index:
		best = float(record[index]) - (float(record[index - 1]) if index > 0 else 0.0)
	_trial.append([took, SectorStrip.PURPLE if took < best - 0.0005 else (SectorStrip.YELLOW if took > best + 0.0005 else SectorStrip.GREEN)])
	while _trial.size() > index + 1:
		_trial.pop_front()
	_trial_left = SectorStrip.LINGER if index == 2 else INF


func on_notice(text: String) -> void:
	UIMotion.kill(_notice_tween)
	_notice_label.text = text
	_notice.visible = true
	_notice_card.reset_size()
	var w := _notice_card.get_combined_minimum_size().x
	var base := Vector2(-w * 0.5, 0.0)
	_notice_card.position = base + Vector2(0, 22)
	_notice_card.pivot_offset = Vector2(w * 0.5, 30)
	_notice_card.scale = Vector2(0.94, 0.94)
	_notice.modulate.a = 0.0
	_notice_tween = UIMotion.tween(self)
	_notice_tween.set_parallel(true)
	_notice_tween.tween_property(_notice_card, "position", base, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_notice_tween.tween_property(_notice_card, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_notice_tween.tween_property(_notice, "modulate:a", 1.0, 0.2)
	_notice_tween.chain().tween_interval(NOTICE_HOLD)
	_notice_tween.chain().tween_property(_notice, "modulate:a", 0.0, 0.35)
	_notice_tween.parallel().tween_property(_notice_card, "position", base + Vector2(0, -12), 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_notice_tween.chain().tween_callback(_notice.hide)


# ---------------------------------------------------------------- per frame

func _process(delta: float) -> void:
	if not visible or modulate.a == 0.0: # hidden behind the two-player HUD
		return
	var d := UIMotion.real_delta(delta)
	var game := UIApi.game()
	if game == null:
		return
	var car: Object = view_car if view_car != null else game.player_car
	var session: Object = game.session
	var kmh := UIApi.num(car, &"speed_kmh")
	_tach.follow(car)
	if view_car == null:
		_minimap.follow(game, d)
	elif game.race != null:
		_minimap.follow_car(view_car, game.race.track, game.race, d)
	_speed.text = str(roundi(absf(UIApi.speed_in_units(kmh))))
	_unit.text = UIApi.unit_label()
	var driver: ArcadeDriver = car.get_node_or_null(^"ArcadeDriver") as ArcadeDriver if is_instance_valid(car) else null
	if driver != null:
		_nitro.show_nitro(driver.nitro, driver.nitro_left > 0.0, driver.bottle_shown())

	_show_ping(game.online)
	_timer_card.position.x = -_timer_card.size.x
	if narrow:
		_squeeze_sectors()
	# the position card sits under the timer
	var under := EDGE.y + _timer_card.size.y + 12.0
	_tr.offset_top = under
	_tr.offset_bottom = under
	var elapsed := UIApi.num(session, &"elapsed")
	_timer.text = game.format_time(elapsed)
	_timer_pulse = minf(_timer_pulse + d * 1.4, 1.0)
	var e := UIMotion.out_spring(_timer_pulse)
	var s := lerpf(1.12, 1.0, e)
	_timer.pivot_offset = _timer.size * 0.5
	_timer.scale = Vector2(s, s)
	_timer.color = _timer_tint.lerp(UITheme.INK, smoothstep(0.35, 1.0, _timer_pulse))
	if race:
		_update_race(d)
		if game.race != null:
			_sectors.show_view(game.race.sector_view(car))
	else:
		_trial_left -= delta
		var cells: Array = _trial.duplicate()
		while cells.size() < 3:
			cells.append([NAN, Color.BLACK])
		_sectors.show_view({"laps": [cells], "turn": 1.0} if _trial_left > 0.0 and not _trial.is_empty() else SectorStrip.NOTHING)


## Centred if there is room, else moved right of the track's name; a very long name makes them smaller.
func _squeeze_sectors() -> void:
	var from := EDGE.x + _map_card.size.x + BESIDE
	var room := size.x - EDGE.x - _timer_card.size.x - BESIDE - from
	_sectors.scale_by = minf(room / SectorStrip.width(), 1.0)
	var half := SectorStrip.width() * _sectors.scale_by * 0.5
	_sectors.position.x = clampf(0.0, from + half - size.x * 0.5, from + room - half - size.x * 0.5) - _sectors.size.x * 0.5


## Race: the lap under the timer and the position (a pulse when it changes, green for a place gained,
## red for one lost).
func _update_race(d: float) -> void:
	var r: Object = UIApi.game().race
	if r == null:
		return
	_best_label.text = _lap_text()
	var me := _entry()
	var pos: int = r.player_position() if me == null else me.position
	if pos != _position:
		if _position > 0:
			_pos_tint = UITheme.GREEN if pos < _position else UITheme.RED
			_pos_pulse = 0.0
		_position = pos
		_pos_value.text = str(pos)
		_pos_of.text = "/ %d" % r.entrants.size()
	_pos_pulse = minf(_pos_pulse + d * 1.4, 1.0)
	var s := lerpf(1.3, 1.0, UIMotion.out_spring(_pos_pulse))
	_pos_value.pivot_offset = _pos_value.size * 0.5
	_pos_value.scale = Vector2(s, s)
	_pos_value.label_settings.font_color = _pos_tint.lerp(UITheme.INK, smoothstep(0.35, 1.0, _pos_pulse))
	_pos_card.position.x = -_pos_card.size.x


## This view's car in the race (null: the one player's HUD).
func _entry() -> RaceField.Entrant:
	var r: RaceField = UIApi.game().race as RaceField
	if view_car == null or r == null:
		return null
	for e in r.entrants:
		if e.car == view_car:
			return e
	return null


## Race: the lap the player is on.
func _lap_text() -> String:
	var r: Object = UIApi.game().race
	if r == null:
		return ""
	var laps: int = r.laps
	var me := _entry()
	var lap: int = r.player_lap() if me == null else mini(me.laps_done + 1, laps)
	if not r.track.closed:
		return "POINT TO POINT"
	return "FINAL LAP" if lap == laps and laps > 1 else "LAP %d / %d" % [lap, laps]
