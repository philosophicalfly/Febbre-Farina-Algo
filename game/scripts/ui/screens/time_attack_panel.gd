extends Control
## Quick Play, whole screens one after the other: how many play, for one player the kind of race, then the
## tracks - a grid five across with three tabs: Generated (two of each style), World Tour (those raced
## there) and Saved. The menu's car
## scene stays behind the choices; behind the tracks, a drive round the selected one.

signal back_requested
## A track was picked: the car screen comes next, then the drive.
signal track_picked(map_id: String, mode: String)

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")
const PlayerCards := preload("res://scripts/ui/widgets/player_cards.gd")
const TrackBackdrop := preload("res://scripts/ui/widgets/track_backdrop.gd")
const Segmented := preload("res://scripts/ui/widgets/segmented.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const BuildWait := preload("res://scripts/ui/widgets/build_wait.gd")
const ROW_FADE := preload("res://shaders/ui/row_fade.gdshader")

const MODES := ["race", "time_trial"]
const CHOICES := [
	["RACE", "Fifteen rivals, last on the grid", preload("res://assets/ui/modes/race.png")],
	["TIME TRIAL", "Three sectors against the clock", preload("res://assets/ui/modes/time_trial.png")],
]
const TABS := ["Generated Tracks", "World Tour", "Saved Tracks"]
const GENERATED := 0
const WORLD := 1
const SAVED := 2
const COLUMNS := 5
const CARD := TrackCard.SIZE
const GAP := TrackCard.GAP
## Where the rows are seen, low enough to leave the scene open above: the row in focus and a
## little of the next one below. The row above is cut off just under the tabs.
const AREA := Rect2(0, 660, 1920, 420)
const ROW_Y := 10.0 ## of the focused row, inside AREA

var face := "players" ## "players" | "kind" | "tracks"

var _root := Control.new() ## the 1920x1080 design, scaled to the screen
var _title: Label
var _sub: Label
var _page := Control.new()
var _mode := 0
var _players := 1
var _tab := 0
var _tabs: Segmented
var _rows: Control
var _cards: Array[Button] = []
var _row := 0
var _fade := ShaderMaterial.new()
var _empty: Label
var _empty_poll := 0.0
var _back: Button
var _backdrop := TrackBackdrop.new()
var _ids: Array = [] ## of the cards showing
var _wait := BuildWait.new() ## for a World Tour track whose scenery is still being built


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_backdrop)
	var back := ColorRect.new()
	back.color = Color(UITheme.NIGHT, 0.25) # a shade over the scene, not a wall in front of it
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["offset_left", "offset_top"]: # the menu layer drifts a few pixels
		back.set(side, -48.0)
	for side in ["offset_right", "offset_bottom"]:
		back.set(side, 48.0)
	add_child(back)
	_fade.shader = ROW_FADE
	_root.size = Vector2(1920, 1080)
	add_child(_root)
	_title = TrackCard.label("", UITheme.PAGE, UITheme.INK, Rect2(660, 40, 1200, 90), _root)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_sub = TrackCard.label("", UITheme.LEAD, UITheme.INK, Rect2(458, 128, 1400, 34), _root)
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_root.add_child(_page)
	add_child(_wait)
	resized.connect(_fit)
	_fit()
	visible = false


func _fit() -> void:
	UIApi.fit(_root, size)


func _clear(title: String, sub: String) -> void:
	_title.text = title
	_sub.text = sub
	for c in _page.get_children():
		_page.remove_child(c)
		c.queue_free()
	_cards.clear()
	_rows = null
	_tabs = null
	_empty = null
	_back = InkButton.new()
	_back.text = "‹  Back"
	_back.theme_type_variation = &"QuietButton"
	_back.add_theme_font_size_override("font_size", UITheme.LEAD)
	_back.position = Vector2(60, 56)
	_back.size = Vector2(190, 52)
	_back.press_sound = &"back"
	_back.pressed.connect(func() -> void: back_requested.emit())
	_page.add_child(_back)


# ---------------------------------------------------------------- choose

func _show_players() -> void:
	face = "players"
	_backdrop.clear()
	_clear("Quick Play", "")
	_cards = PlayerCards.build(_page, _back, func(n: int) -> void:
		_players = n
		UIApi.ui_sound(&"start")
		UIMotion.page(_root, _show_kind if n == 1 else _show_tracks))
	PlayerCards.focus(_cards[_players - 1], _back)


## One player: a race or a time trial.
func _show_kind() -> void:
	face = "kind"
	_backdrop.clear()
	_clear("Quick Play", "")
	for i in CHOICES.size():
		var card := TrackCard.button(Rect2(370 + i * 620, PlayerCards.TOP, 560, PlayerCards.HIGH), _page)
		_cards.append(card)
		var art := TextureRect.new()
		art.texture = CHOICES[i][2]
		art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		art.position = Vector2(20, 30)
		art.size = Vector2(520, 300)
		art.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(art)
		TrackCard.label(str(CHOICES[i][0]), UITheme.TITLE, UITheme.INK, Rect2(0, 346, 560, 60), card, UITheme.FONT_TITLE, true)
		TrackCard.label(str(CHOICES[i][1]), UITheme.BODY, Color(UITheme.INK, 0.65), Rect2(0, 420, 560, 40), card, UITheme.FONT_UI, true)
		card.pressed.connect(func() -> void:
			_mode = i
			UIApi.ui_sound(&"start")
			UIMotion.page(_root, _show_tracks))
	PlayerCards.link(_cards, _back)
	PlayerCards.focus(_cards[_mode], _back)


# ---------------------------------------------------------------- tracks

## The tracks of a tab, as cards of data.
func _list(tab: int) -> Array:
	var game := UIApi.game()
	var ids: Array = []
	if tab == GENERATED:
		for id: String in AlgoLib.shelf():
			if game.forge.ready_track(id):
				ids.append(id)
	elif tab == WORLD:
		ids = game.world_tour.played.duplicate()
		ids.sort()
	else:
		for e: Dictionary in AlgoLib.saved():
			ids.append(str(e["id"]))
	var out: Array = []
	for id: String in ids:
		var m := AlgoLib.card(id)
		if not m.is_empty():
			out.append(m)
	return out


func _show_tracks() -> void:
	face = "tracks"
	var kind: String = "RACE  ·  %d PLAYERS" % _players if _players > 1 else str(CHOICES[_mode][0])
	_clear("Choose the track", kind)
	_tabs = Segmented.new()
	_tabs.options = PackedStringArray(TABS)
	_tabs.tabbed = true
	_tabs.min_segment_width = 280.0
	_tabs.selected = _tab
	_tabs.position = Vector2(960.0 - _tabs.custom_minimum_size.x * 0.5, AREA.position.y + ROW_Y - _tabs.height - 12.0)
	_tabs.changed.connect(func(i: int) -> void:
		_tab = i
		_fill(0))
	_page.add_child(_tabs)
	var area := Control.new()
	area.position = AREA.position
	area.size = AREA.size
	area.clip_contents = true
	area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_page.add_child(area)
	_rows = Control.new()
	_rows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	area.add_child(_rows)
	_empty = TrackCard.label("", UITheme.LEAD, Color(UITheme.INK, 0.75), Rect2(0, 760, 1920, 60), _page, UITheme.FONT_UI, true)
	var at := 0
	var list := _list(_tab)
	for i in list.size():
		if str(list[i]["id"]) == str(UIApi.game().map_id):
			at = i
	_fill(at)


## Builds the tab's cards with card `focus` in front.
func _fill(focus: int) -> void:
	for c in _rows.get_children():
		_rows.remove_child(c)
		c.queue_free()
	_cards.clear()
	var list := _list(_tab)
	_ids = list.map(func(m: Dictionary) -> String: return str(m["id"]))
	_backdrop.prefetch(_ids)
	for i in list.size():
		_cards.append(_track_card(list[i], i))
		_faded(_cards[i])
	_empty.text = ""
	if list.is_empty():
		var problem: String = UIApi.game().forge.failed
		match _tab:
			SAVED:
				_empty.text = "No saved tracks yet  ·  save one from its results card"
			WORLD:
				_empty.text = "Race a track in the World Tour and it shows up here"
			_:
				_empty.text = problem if problem != "" else "New tracks are being built  ·  they appear here by themselves"
	_link(list.size())
	_row = -1
	if _cards.is_empty():
		_back.grab_focus.call_deferred()
		return
	focus = clampi(focus, 0, _cards.size() - 1)
	_on_focus(focus, true)
	_cards[focus].grab_focus.call_deferred()


func _track_card(m: Dictionary, i: int) -> Button:
	var id := str(m["id"])
	var at := Vector2(TrackCard.LEFT + (i % COLUMNS) * (CARD.x + GAP.x), floorf(i / float(COLUMNS)) * (CARD.y + GAP.y))
	var card := TrackCard.make(m, at, _rows)
	card.focus_entered.connect(func() -> void:
		_on_focus(i)
		_backdrop.show_track(id))
	card.pressed.connect(func() -> void:
		if not visible or modulate.a < 0.5:
			return
		UIApi.ui_sound(&"start")
		_pick(id))
	return card


## A World Tour track still being built is waited for.
func _pick(id: String) -> void:
	if AlgoLib.is_world(id) and not AlgoLib.built(id):
		_wait.open([id], "Building the track", "Back")
		if not await _wait.closed:
			return
	track_picked.emit(id, mode())


## Gives a card and all that is in it the grid's fade.
func _faded(node: Node) -> void:
	if node is CanvasItem:
		(node as CanvasItem).material = _fade
	for c in node.get_children():
		_faded(c)


func _link(n: int) -> void:
	for i in n:
		var c := _cards[i]
		c.focus_neighbor_left = _cards[maxi(i - 1, 0)].get_path()
		c.focus_neighbor_right = _cards[mini(i + 1, n - 1)].get_path()
		c.focus_neighbor_top = _cards[i - COLUMNS].get_path() if i >= COLUMNS else _back.get_path()
		var below := mini(i + COLUMNS, n - 1)
		c.focus_neighbor_bottom = _cards[below].get_path() if below / COLUMNS > i / COLUMNS else c.get_path()
	_back.focus_neighbor_bottom = _cards[0].get_path() if n > 0 else _back.get_path()
	_back.focus_neighbor_top = _back.get_path()


## The grid slides so that the row in focus stays put and its neighbours peek in.
func _on_focus(i: int, snap := false) -> void:
	var row := i / COLUMNS
	if row == _row:
		return
	_row = row
	_fade.set_shader_parameter("top_fade", 1.0 if row > 0 else 0.0)
	var y := ROW_Y - row * (CARD.y + GAP.y)
	if snap:
		_rows.position.y = y
	else:
		UIMotion.tween(_rows).tween_property(_rows, "position:y", y, 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	for k in _cards.size():
		var far := absi(k / COLUMNS - row)
		var alpha := 1.0 if far == 0 else (0.45 if far == 1 else 0.0)
		if snap:
			_cards[k].modulate.a = alpha
		else:
			UIMotion.tween(_cards[k]).tween_property(_cards[k], "modulate:a", alpha, 0.25)


func _process(delta: float) -> void:
	# the generated tab follows the builder as tracks arrive and are replaced
	if not visible or face != "tracks" or _tab != GENERATED:
		return
	_empty_poll -= delta / maxf(Engine.time_scale, 0.001)
	if _empty_poll > 0.0:
		return
	_empty_poll = 3.0
	if _list(GENERATED).map(func(m: Dictionary) -> String: return str(m["id"])) != _ids:
		_fill(maxi(_cards.find(get_viewport().gui_get_focus_owner()), 0))


## L1 / R1 (Q / E) change tab.
func _unhandled_input(event: InputEvent) -> void:
	var step := UIApi.shoulder(event)
	if step == 0 or _wait.is_open or not is_visible_in_tree() or _tabs == null:
		return
	_tabs.set_selected(wrapi(_tabs.selected + step, 0, TABS.size()), true)
	get_viewport().set_input_as_handled()


# ---------------------------------------------------------------- outside

func player_count() -> int:
	return _players


func mode() -> String:
	return "race" if _players > 1 else MODES[_mode]


## One step back inside; false when there is nowhere left to step.
func back() -> bool:
	if face == "players":
		return false
	UIMotion.page(_root, _show_kind if face == "tracks" and _players == 1 else _show_players)
	return true


## Shows the first screen, or (`tracks`: back from a car screen or a race) the grid.
func enter(delay: float = 0.0, tracks := false) -> void:
	visible = true
	modulate.a = 0.0
	_root.modulate.a = 1.0
	if tracks:
		var last := str(UIApi.game().map_id)
		_tab = WORLD if AlgoLib.is_world(last) else SAVED if AlgoLib.is_saved(last) else GENERATED
		_show_tracks()
	else:
		_show_players()
	get_viewport().disable_3d = false
	UIMotion.tween(self).tween_property(self, "modulate:a", 1.0, 0.25).set_delay(delay)


func leave() -> void:
	get_viewport().disable_3d = false
	var tw := UIMotion.tween(self)
	tw.tween_property(self, "modulate:a", 0.0, 0.24)
	tw.tween_callback(func() -> void:
		visible = false
		modulate.a = 1.0
		_backdrop.clear())


func leave_for_race() -> void:
	leave()
