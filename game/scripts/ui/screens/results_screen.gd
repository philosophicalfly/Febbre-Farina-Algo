extends Control
## The results card, shown once the finish celebration has swept the screen shut. A time trial:
## time, best, sectors, record. A race: place, best lap and the classification; in a championship
## "Next" turns the card to the table (and after the last race on to the podium); a single race
## only continues back to the tracks.


signal leave_requested ## online: out of the room?

const GAP_MAX := 600.0 ## s behind the winner: more only says that the car stood still

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const PaperCard := preload("res://scripts/ui/widgets/paper_card.gd")
const KineticText := preload("res://scripts/ui/widgets/kinetic_text.gd")
const TipCard := preload("res://scripts/ui/widgets/tip_card.gd")
const Podium := preload("res://scripts/ui/widgets/podium.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const NameEntry := preload("res://scripts/ui/widgets/name_entry.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")

const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")

const CARD_W := 640.0
const CUP := Vector2(170, 118) ## room for the trophy on a race's card

const GOLD_RETURN := 7.0 ## s on the results before the globe takes over

var shown := false
var result: Dictionary = {}


var _card_holder := Control.new()
var _card: PaperCard
var _tip := TipCard.new()
var _rows: Array[Control] = []
var _map_name: Label
var _kind_label: Label
var _time_big: KineticText
var _best_value: Label
var _delta_value: Label
var _speed_value: Label
var _standing_value: Label
var _position_value: Label
var _best_lap_value: Label
var _splits_head: Label
var _splits_box := GridContainer.new()
var _split_deltas: Array = []
var _medal_hint: Label
var _cup := Control.new() ## a race: the trophy won, with its amethyst
var _gem := Trophy.NO_GEM ## its cut; set when the last car is home
var _gem_in := 0.0 ## 0 to 1: how far the stone has dropped into place
var _gem_line: Label
var _record := PanelContainer.new()
var _buttons := HBoxContainer.new()
var _continue: Button
var _retry: Button
var _next: Button
var _menu: Button
## Algo Tracks only: keep this one under a name.
var _save_track: Button
## A championship card is on its second side, the table.
var _table_side := false
var _podium: Control
var _name_entry: NameEntry


var _tween: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_card()
	_tip.position = Vector2(48, 40)
	add_child(_tip)
	visible = false


# ---------------------------------------------------------------- build

func _build_card() -> void:
	_card_holder.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	_card_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_card_holder)
	_card = PaperCard.new()
	_card.padding = Vector4(48, 40, 48, 36)
	_card.custom_minimum_size = Vector2(CARD_W, 0)
	_card_holder.add_child(_card)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(col)

	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var hv := VBoxContainer.new()
	hv.add_theme_constant_override("separation", -2)
	hv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map_name = UITheme.make_label("", UITheme.tracked(UITheme.FONT_TITLE, 2), UITheme.HEAD, UITheme.INK)
	hv.add_child(_map_name)
	_kind_label = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 3), UITheme.CAPTION, UITheme.INK_SOFT)
	hv.add_child(_kind_label)
	hv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(hv)
	_cup.custom_minimum_size = CUP
	_cup.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cup.draw.connect(_draw_cup)
	head.add_child(_cup)
	_add_row(col, head)

	_time_big = KineticText.new()
	_time_big.font = UITheme.FONT_TITLE
	_time_big.font_size = UITheme.HUGE
	_time_big.mono_digits = true
	_time_big.tracking = 2.0
	_time_big.style = KineticText.Style.RISE
	_time_big.stagger = 0.035
	_time_big.distance = 30.0
	_time_big.custom_minimum_size = Vector2(0, 108)
	_add_row(col, _time_big)

	_record.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_record.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var rsb := UITheme.pill(UITheme.GOLD, 0.2)
	rsb.content_margin_top = 7
	rsb.content_margin_bottom = 8
	rsb.content_margin_left = 20
	rsb.content_margin_right = 22
	_record.add_theme_stylebox_override("panel", rsb)
	var rrow := HBoxContainer.new()
	rrow.add_theme_constant_override("separation", 12)
	rrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rrow.add_child(UITheme.make_label("NEW RECORD", UITheme.tracked(UITheme.FONT_UI, 3), UITheme.CAPTION, UITheme.PAPER))
	_record.add_child(rrow)
	_add_row(col, _record)

	_gem_line = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 2), UITheme.CAPTION, Amethyst.LIT)
	_add_row(col, _gem_line)

	col.add_child(_divider())
	_best_value = _stat_row(col, "Best")
	_delta_value = _stat_row(col, "Versus best")
	_position_value = _stat_row(col, "Finished")
	_best_lap_value = _stat_row(col, "Best lap")
	_speed_value = _stat_row(col, "Top speed")
	_standing_value = _stat_row(col, "Championship")
	col.add_child(_divider())

	_splits_head = UITheme.make_label("SPLITS", UITheme.tracked(UITheme.FONT_UI, 3), UITheme.CAPTION, UITheme.INK_SOFT)
	_add_row(col, _splits_head)
	_splits_box.columns = 3
	_splits_box.add_theme_constant_override("h_separation", 22)
	_splits_box.add_theme_constant_override("v_separation", 4)
	_splits_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_add_row(col, _splits_box)
	_medal_hint = UITheme.make_label("", UITheme.FONT_UI, UITheme.BODY, UITheme.INK_SOFT)
	_add_row(col, _medal_hint)

	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 10)
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(gap)
	_buttons.add_theme_constant_override("separation", 30)
	_buttons.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_continue = InkButton.new()
	_continue.text = "Next  ›"
	_continue.theme_type_variation = &"PrimaryButton"
	_continue.custom_minimum_size = Vector2(180, 0)
	_continue.press_sound = &"start"
	_continue.pressed.connect(_on_continue)
	_buttons.add_child(_continue)
	_retry = InkButton.new()
	_retry.text = "Retry"
	_retry.custom_minimum_size = Vector2(180, 0)
	_retry.press_sound = &"start"
	_retry.pressed.connect(_on_retry)
	_buttons.add_child(_retry)
	_next = InkButton.new()
	_next.text = "Next race"
	_next.theme_type_variation = &"PrimaryButton"
	_next.press_sound = &"start"
	_next.pressed.connect(_on_next)
	_buttons.add_child(_next)
	_buttons.move_child(_next, _retry.get_index())
	_save_track = InkButton.new()
	_save_track.text = "Save track"
	_save_track.press_sound = &"start"
	_save_track.pressed.connect(_on_save_track)
	_buttons.add_child(_save_track)
	_menu = InkButton.new()
	_menu.text = "Menu"
	_menu.theme_type_variation = &"QuietButton"
	_menu.press_sound = &"back"
	_menu.pressed.connect(_on_menu)
	_buttons.add_child(_menu)
	_add_row(col, _buttons)


func _add_row(col: VBoxContainer, c: Control) -> void:
	col.add_child(c)
	_rows.append(c)


func _divider() -> Control:
	var d := ColorRect.new()
	d.color = Color(UITheme.INK, 0.1)
	d.custom_minimum_size = Vector2(0, 2)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rows.append(d)
	return d


func _stat_row(col: VBoxContainer, caption: String) -> Label:
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UITheme.make_label(caption, UITheme.FONT_UI, UITheme.BODY, UITheme.INK_SOFT)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(l)
	var v := UITheme.make_label("", UITheme.FONT_TITLE, UITheme.LEAD, UITheme.INK)
	row.add_child(v)
	_add_row(col, row)
	return v


# ---------------------------------------------------------------- show

## `split_deltas`: the delta_to_best of each checkpoint_passed seen this run (NAN = none).
func show_result(res: Dictionary, split_deltas: Array = []) -> void:
	result = res
	_split_deltas = split_deltas
	shown = true
	visible = true
	_card_holder.visible = true
	_time_big.visible = true
	modulate.a = 1.0
	var game := UIApi.game()
	var map_id := str(res.get("map_id", game.map_id))
	var m: Dictionary = game.get_map(map_id)
	_table_side = false
	_tip.deal()
	_tip.visible = true
	if _podium != null:
		_podium.queue_free()
		_podium = null
	_fill_card(res, m)
	_record.modulate.a = 0.0
	UIMotion.kill(_tween)
	_enter_card()


func _fill_card(res: Dictionary, m: Dictionary) -> void:
	var game := UIApi.game()
	var t := float(res.get("time", 0.0))
	var race := bool(res.get("race", false))
	var online: bool = game.online.racing
	_map_name.text = str(m.get("name", "")).to_upper()
	_time_big.text = game.format_time(t)
	var top := float(res.get("top_speed_kmh", 0.0))
	_speed_value.text = "%d %s" % [roundi(UIApi.speed_in_units(top)), UIApi.unit_label()]
	for v: Label in [_best_value, _delta_value]:
		v.get_parent().visible = not race
	for v: Label in [_position_value, _best_lap_value]:
		v.get_parent().visible = race
	_splits_head.text = "CLASSIFICATION" if race else "SECTORS"
	_cup.visible = race
	_gem = Trophy.NO_GEM
	_gem_line.visible = false
	if race:
		_fill_race(res)
	else:
		_fill_time_trial(res, m)
	var champ: Dictionary = res.get("championship", {})
	var cup := not champ.is_empty()
	_standing_value.get_parent().visible = false
	_kind_label.text = "RACE  ·  %d LAPS" % res.get("lap_count", game.laps_of(str(game.map_id))) if race else "TIME TRIAL  ·  RESULT"
	if cup:
		_kind_label.text = "ROUND %d OF %d  ·  RACE RESULT" % [champ["round"], champ["rounds"]]
	_kind_label.label_settings.font_size = UITheme.CAPTION
	_kind_label.label_settings.font_color = UITheme.INK_SOFT
	var id := str(res.get("map_id", game.map_id))
	_continue.text = "Next  ›" if cup else "Continue  ›"
	_continue.visible = cup or race
	_retry.visible = not race
	_retry.text = "Retry"
	_retry.theme_type_variation = &"QuietButton"
	_next.visible = not race and _track_ids(id).any(func(other: String) -> bool: return other != id)
	_menu.visible = not race or online
	_menu.text = "Leave room" if online else "Menu"
	_menu.theme_type_variation = &"QuietButton"
	var world: Dictionary = res.get("world", {})
	if game.world_race:
		_continue.text = "World map  ›"
	if world.get("all_gold", false): # all three golds: the globe comes back by itself
		get_tree().create_timer(GOLD_RETURN, true, false, true).timeout.connect(func() -> void:
			if shown and result == res:
				_on_continue())
	_save_track.visible = not AlgoLib.is_world(id) and AlgoLib.exists(id)
	_save_track.disabled = AlgoLib.is_saved(id)
	_save_track.text = "Saved" if _save_track.disabled else "Save track"


## The championship card's other side: the table after this race.
func _show_table() -> void:
	_table_side = true
	var champ: Dictionary = result["championship"]
	var over := int(champ["round"]) >= int(champ["rounds"])
	var table: Array = champ["standings"]
	var places: PackedStringArray = []
	for i in table.size():
		if table[i]["player"]:
			places.append("P%d" % (i + 1))
	_kind_label.text = "CHAMPIONSHIP  ·  AFTER ROUND %d OF %d" % [champ["round"], champ["rounds"]]
	_kind_label.label_settings.font_size = UITheme.BODY
	_cup.visible = false
	_gem_line.visible = false
	for v: Label in [_position_value, _best_lap_value, _speed_value]:
		v.get_parent().visible = false
	_time_big.visible = false
	_standing_value.get_parent().visible = true
	_standing_value.text = "%s of %d" % ["  ·  ".join(places), table.size()]
	_splits_head.text = "STANDINGS"
	_clear_grid()
	for i in table.size():
		var you := bool(table[i]["player"])
		var ink := UITheme.RED if you else UITheme.INK
		_grid_row([str(i + 1), str(table[i]["name"]), "%d pts" % table[i]["points"]], [ink, ink, ink])
	_continue.text = "Podium  ›" if over else "Next race  ›"
	_save_track.visible = false
	_menu.visible = not over or UIApi.game().online.racing
	_enter_card()


func _on_continue() -> void:
	var game := UIApi.game()
	var champ: Dictionary = result.get("championship", {})
	if champ.is_empty() and game.online.racing:
		game.online.start()
	elif champ.is_empty():
		# a single race: back to where it was chosen
		game.menu_return = "tracks"
		game.request_menu()
	elif not _table_side:
		_show_table()
	elif game.online.racing:
		game.online.start()
	elif int(champ["round"]) >= int(champ["rounds"]):
		_show_podium(champ["standings"])
	else:
		game.request_championship(false)


func _show_podium(table: Array) -> void:
	_card_holder.visible = false
	_tip.visible = false
	# the rivals' name tags float over the dimmed picture, behind the cups
	for tag in get_tree().root.find_children("NameTag", "Label3D", true, false):
		(tag as Label3D).visible = false
	_podium = Podium.new()
	_podium.setup(table, "Championship")
	_podium.closed.connect(func() -> void: UIApi.game().request_menu())
	add_child(_podium)


## Time trial: best, versus best, splits with their deltas, the record ribbon and
## the next medal to go for.
func _fill_time_trial(res: Dictionary, m: Dictionary) -> void:
	var game := UIApi.game()
	var t := float(res.get("time", 0.0))
	var prev := float(res.get("previous_best", INF))
	_best_value.text = game.format_time(float(res.get("best_time", t)))
	if is_inf(prev):
		_delta_value.text = "First run"
		_delta_value.label_settings.font = UITheme.FONT_UI
		_delta_value.label_settings.font_size = UITheme.BODY
		_delta_value.label_settings.font_color = UITheme.INK_SOFT
	else:
		_delta_value.label_settings.font = UITheme.FONT_TITLE
		_delta_value.label_settings.font_size = UITheme.LEAD
		var dlt := t - prev
		_delta_value.text = game.format_delta(dlt)
		_delta_value.label_settings.font_color = UITheme.GREEN if dlt < 0.0 else UITheme.RED
	_clear_grid()
	var splits: Array = res.get("splits", [])
	for i in splits.size():
		var dtxt := ""
		var dcol := Color(UITheme.INK, 0.4)
		var dd := float(_split_deltas[i]) if i < _split_deltas.size() else NAN
		if not is_nan(dd):
			dtxt = game.format_delta(dd)
			dcol = UITheme.GREEN if dd < 0.0 else UITheme.RED
		_grid_row([str(i + 1), game.format_time(float(splits[i])), dtxt], [UITheme.INK_SOFT, UITheme.INK, dcol])
	_splits_head.visible = not splits.is_empty()
	_splits_box.visible = not splits.is_empty()
	var medal := str(res.get("medal", ""))
	_record.visible = bool(res.get("is_record", false))
	var medals: Dictionary = m.get("medals", {})
	var next_medal := ""
	for k in ["bronze", "silver", "gold"]:
		if medals.has(k) and t > float(medals[k]):
			next_medal = k
			break
	if medal == "gold":
		_medal_hint.text = "Gold medal"
	elif next_medal != "":
		_medal_hint.text = "%s at %s" % [next_medal.capitalize(), game.format_time(float(medals[next_medal]))]
	else:
		_medal_hint.text = ""
	_medal_hint.visible = _medal_hint.text != ""


## Race: the position, the best lap and the
## classification. No record, no medal: a race is driven in traffic.
func _fill_race(res: Dictionary) -> void:
	var game := UIApi.game()
	var pos := int(res.get("position", 0))
	var field := int(res.get("field", 0))
	_position_value.text = "P%d of %d" % [pos, field] if pos > 0 else "—"
	var rows: Array = res.get("classification", [])
	var first := rows.find_custom(func(r: Dictionary) -> bool: return r["human"])
	res["best_place"] = pos if game.online.racing else first + 1 if first >= 0 else pos
	_best_lap_value.text = game.format_time(float(res.get("best_lap", INF)))
	_record.visible = false
	_medal_hint.visible = false
	_splits_head.visible = true
	_splits_box.visible = true
	update_classification(rows)


## Race: the classification in the grid (position, driver, time: the winner's race time, then each
## gap to it; "—" for a car still racing). Rivals that finish after the player fill in their rows
## while the card is up (Game.race_classification_changed).
func update_classification(rows: Array) -> void:
	if not bool(result.get("race", false)):
		return
	_set_gem(rows)
	if _table_side:
		return
	var game := UIApi.game()
	_clear_grid()
	for i in rows.size():
		var row: Dictionary = rows[i]
		var you := bool(row.get("player", false)) or str(row.get("name", "")).begins_with("Player ")
		var ink := UITheme.RED if you else UITheme.INK
		var t := float(row.get("time", INF))
		var text := "—"
		var gap := float(row.get("gap", 0.0))
		if not is_inf(t) and gap < GAP_MAX:
			text = game.format_time(t) if i == 0 else "+%.3f" % gap
		_grid_row([str(i + 1), str(row.get("name", "")), text], [ink, ink, ink])


## Every car home: players who won the amethyst get it in the trophy, with what each of them gave.
func _set_gem(rows: Array) -> void:
	if _gem != Trophy.NO_GEM or not rows.all(func(row: Dictionary) -> bool: return row["finished"]) or not Amethyst.won(rows):
		return
	_gem = UIApi.game().world_tour.gems.get(str(result["map_id"]), Amethyst.random())
	_gem_line.text = "AMETHYST  ·  " + Amethyst.credit(rows)
	var opened: Dictionary = UIApi.game().new_car
	if not opened.is_empty():
		_gem_line.text += "\nNEW CAR IN THE GARAGE: " + str(opened["name"]).to_upper()
	_gem_line.visible = true
	_gem_in = 0.0
	UIApi.stinger(&"record")


func _process(delta: float) -> void:
	if shown and UIApi.game().online.racing:
		_wait_for_host()
	if shown and _cup.visible and _gem != Trophy.NO_GEM: # the stone falls and glitters
		_gem_in = minf(_gem_in + UIMotion.real_delta(delta) / 0.6, 1.0)
		_cup.queue_redraw()


## Online the host goes on from the last side of the card, and takes everybody along.
func _wait_for_host() -> void:
	var online: Node = UIApi.game().online
	var waits: bool = (_table_side or result["championship"].is_empty()) and not online.hosting()
	if waits == _continue.disabled:
		return
	_continue.disabled = waits
	if waits:
		_continue.text = "Waiting for the host"
		_menu.grab_focus()
	else:
		_continue.text = "Continue  ›"
		_continue.grab_focus()


func _draw_cup() -> void:
	var foot := Vector2(CUP.x * 0.5, CUP.y - 4.0)
	var t := Time.get_ticks_msec() / 1000.0
	var place := int(result.get("best_place", 0))
	if _gem == Trophy.NO_GEM or _gem_in < 0.6: # the stone comes down large and lands in the bowl
		Trophy.paint(_cup, foot, CUP.y - 10.0, place)
		if _gem != Trophy.NO_GEM:
			var k := _gem_in / 0.6
			Amethyst.paint(_cup, foot - Vector2(0, lerpf(150.0, 78.0, k * k)), lerpf(60.0, 23.0, k * k), _gem, t)
	else:
		Trophy.paint(_cup, foot, CUP.y - 10.0, place, _gem, t)


## One line of the grid: the middle column takes the room, the last one ends at the card's edge.
func _grid_row(texts: Array[String], inks: Array[Color]) -> void:
	for i in 3:
		var l := UITheme.make_label(texts[i], UITheme.FONT_UI if i == 1 else UITheme.FONT_TITLE, UITheme.BODY, inks[i])
		if i == 1:
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_splits_box.add_child(l)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT if i == 2 else HORIZONTAL_ALIGNMENT_LEFT


func _clear_grid() -> void:
	for ch in _splits_box.get_children():
		_splits_box.remove_child(ch)
		ch.queue_free()


func _enter_card() -> void:
	var vp := get_viewport_rect().size
	_card_holder.visible = true
	_card.reset_size()
	var h := _card.get_combined_minimum_size().y
	var base := Vector2(-CARD_W - vp.x * 0.07, (vp.y - h) * 0.5)
	_card.position = base + Vector2(120, 0)
	_card.modulate.a = 0.0
	_card.reveal = 0.0
	var tw := UIMotion.tween(_card)
	tw.set_parallel(true)
	tw.tween_property(_card, "position", base, 0.75).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(_card, "modulate:a", 1.0, 0.3)
	tw.tween_property(_card, "reveal", 1.0, 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	var d := 0.18
	for r in _rows:
		if not r.visible or r == _record:
			continue
		r.modulate.a = 0.0
		var rt := UIMotion.tween(r)
		rt.tween_property(r, "modulate:a", 1.0, 0.35).set_delay(d)
		d += 0.05
	_time_big.play(0.2)
	if _record.visible:
		_record.pivot_offset = _record.size * 0.5
		_record.scale = Vector2(0.6, 0.6)
		var rct := UIMotion.tween(_record)
		rct.set_parallel(true)
		rct.tween_property(_record, "modulate:a", 1.0, 0.2).set_delay(d + 0.5)
		rct.tween_property(_record, "scale", Vector2.ONE, 0.55).set_delay(d + 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
		rct.tween_callback(UIApi.stinger.bind(&"record")).set_delay(d + 0.5)
	_first_button().grab_focus.call_deferred()


func hide_result(instant: bool = false) -> void:
	if not shown:
		return
	shown = false
	if _name_entry != null:
		_name_entry.queue_free()
		_name_entry = null
	UIMotion.kill(_tween)
	if _podium != null:
		_podium.queue_free()
		_podium = null
	if instant:
		visible = false
		return
	_tween = UIMotion.tween(self)
	_tween.tween_property(self, "modulate:a", 0.0, 0.3)
	_tween.tween_callback(hide)


# ---------------------------------------------------------------- buttons

## What a press does straight away: on to the next race wherever there is one.
func _first_button() -> Button:
	for b: Button in [_continue, _next, _retry]:
		if b.visible:
			return b
	return _menu


func _on_retry() -> void:
	UIApi.game().request_restart()


func _on_menu() -> void:
	if UIApi.game().online.racing:
		leave_requested.emit()
		return
	UIApi.game().request_menu()


## Next stage of the Time Attack list (a race after a race, a time trial otherwise).
func _on_next() -> void:
	var game := UIApi.game()
	var cur := str(result.get("map_id", game.map_id))
	var ids := _track_ids(cur)
	var idx := -1 # a generated track just raced is off its list: on to the first one
	for i in ids.size():
		if ids[i] == cur:
			idx = i
	var nxt: Dictionary = AlgoLib.card(ids[(idx + 1) % ids.size()])
	# a two-player race stays two-player
	if game.players > 1:
		game.request_split(str(nxt["id"]), game.players)
		return
	game.request_start(str(nxt["id"]), str(game.MODE_RACE if bool(result.get("race", false)) else game.MODE_TIME_TRIAL))


## The tracks "Next track" goes through from `id`: the World Tour ones raced, the saved or those on offer.
func _track_ids(id: String) -> Array:
	if AlgoLib.is_world(id):
		return UIApi.game().world_tour.played
	if AlgoLib.is_saved(id):
		return AlgoLib.saved().map(func(m: Dictionary) -> String: return str(m["id"]))
	return AlgoLib.shelf()


func _on_save_track() -> void:
	var id := str(result.get("map_id", UIApi.game().map_id))
	_name_entry = NameEntry.new()
	_name_entry.closed.connect(func(text: String) -> void:
		if text != "" and AlgoLib.keep(id, text):
			_save_track.text = "Saved"
			_save_track.disabled = true
			_map_name.text = AlgoLib.saved_name(id).to_upper()
		_name_entry = null
		_first_button().grab_focus())
	add_child(_name_entry)
	_name_entry.open(str(UIApi.game().get_map(id).get("name", "")))


func _unhandled_input(event: InputEvent) -> void:
	if not shown or not _card_holder.visible or _name_entry != null or _podium != null:
		return
	if event.is_action_pressed("ui_cancel"):
		UIApi.ui_sound(&"back")
		_on_menu()
		get_viewport().set_input_as_handled()
