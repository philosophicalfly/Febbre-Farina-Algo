extends Control
## World Tour: how many play, the globe, a country and its three races
## (docs/world_tour/ENGINE.md §2 and §3).

signal race_picked(track_id: String, players: int)
signal back_requested

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const PlayerCards := preload("res://scripts/ui/widgets/player_cards.gd")
const TrackCard := preload("res://scripts/ui/widgets/track_card.gd")
const WorldCard := preload("res://scripts/ui/widgets/world_card.gd")
const ConfirmDialog := preload("res://scripts/ui/widgets/confirm_dialog.gd")
const BuildWait := preload("res://scripts/ui/widgets/build_wait.gd")
const Globe := preload("res://scripts/ui/widgets/globe.gd")
const CountryPlate := preload("res://scripts/ui/widgets/country_plate.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const SKY := preload("res://shaders/ui/globe_sky.gdshader")

const STICK := 0.5
const REPEAT_AFTER := 0.4
const REPEAT_EVERY := 0.18
const CARDS_Y := 590.0 ## top of the race cards, on the 1920x1080 design
const CARD_GAP := 60.0
const SKY_RATE := 3.0 ## 1/s, at which the sky follows the globe

var step := "players" ## "players" | "globe" | "country"
var players := 1

var _root := Control.new() ## the 1920x1080 design, scaled to the screen
var _space := Control.new() ## the night and the globe; the player choice has the menu's car behind it instead
var _sky := ColorRect.new() ## behind the globe
var _dusk: Tween
var _globe: Globe
var _sky_turn := Vector2.ZERO
var _title: Label
var _title_plate := Panel.new()
var _plate := CountryPlate.new() ## the selected country
var _page := Control.new() ## the cards of the step
var _cards: Array[Button] = []
var _back: Button
var _confirm: ConfirmDialog
var _wait: BuildWait
var _held := Vector2.ZERO
var _repeat := 0.0
var _press := Vector2.ZERO ## where the mouse went down, to tell a click from a drag
var _dragged := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_space.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_space.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_space.modulate.a = 0.0
	add_child(_space)
	_sky.material = ShaderMaterial.new()
	(_sky.material as ShaderMaterial).shader = SKY
	_sky.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_space.add_child(_sky)
	_globe = Globe.new(UIApi.game().world_tour.countries)
	_globe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_space.add_child(_globe)

	_root.size = Vector2(1920, 1080)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_title_plate.add_theme_stylebox_override("panel", UITheme.plate())
	_title_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_title_plate)
	_title = TrackCard.label("", UITheme.PAGE, UITheme.INK, Rect2(660, 40, 1200, 90), _root)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_plate.position = Vector2((1920.0 - CountryPlate.SIZE.x) * 0.5, 1080.0 - CountryPlate.SIZE.y - 24.0)
	_root.add_child(_plate)
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_page)
	_back = InkButton.new()
	_back.text = "‹  Back"
	_back.theme_type_variation = &"QuietButton"
	_back.add_theme_font_size_override("font_size", UITheme.LEAD)
	_back.position = Vector2(60, 56)
	_back.size = Vector2(190, 52)
	_back.press_sound = &"back"
	_back.add_theme_stylebox_override("normal", UITheme.plate())
	_back.pressed.connect(back)
	_root.add_child(_back)
	_confirm = ConfirmDialog.new()
	add_child(_confirm)
	_wait = BuildWait.new()
	add_child(_wait)
	resized.connect(_fit)
	_fit()
	visible = false
	visibility_changed.connect(_hide_menu_scene)


func _fit() -> void:
	UIApi.fit(_root, size)
	(_sky.material as ShaderMaterial).set_shader_parameter("ratio", size.x / maxf(size.y, 1.0))


## Behind the globe the menu's 3D scene cannot be seen, so it need not be drawn (the globe has its own view).
func _hide_menu_scene() -> void:
	get_viewport().disable_3d = is_visible_in_tree() and _space.visible and _space.modulate.a >= 1.0


# ---------------------------------------------------------------- the steps

## From the hub: first how many play.
func open(delay := 0.0) -> void:
	_show()
	_globe.select(_selected_or_start(), true)
	_set_step("players")
	modulate.a = 0.0
	UIMotion.tween(self).tween_property(self, "modulate:a", 1.0, 0.25).set_delay(delay)


## Back to the hub.
func fade_out() -> void:
	var tw := UIMotion.tween(self)
	tw.tween_property(self, "modulate:a", 0.0, 0.22)
	tw.tween_callback(hide)


## Back from a race or from the car screen: the country it was in, or the globe once all three of
## its races are gold; a new country is announced.
func resume() -> void:
	_show()
	var game := UIApi.game()
	var news: Dictionary = game.world_news
	game.world_news = {}
	# the country just raced in (also after quitting half way), else where the globe was
	var code := WorldTour.country_of(str(game.map_id)) if AlgoLib.is_world(str(game.map_id)) else _selected_or_start()
	_globe.select(code, true)
	_set_step("globe" if news.get("all_gold", false) or not game.world_tour.is_open(code) else "country")
	var opened: Array = news.get("opened", [])
	if opened.is_empty():
		return
	var names := ", ".join(opened.map(_name))
	if await _confirm.ask("New country open!", "%s is now on your tour." % names, "OK", "OK, go there"):
		_globe.select(opened[-1])
		_set_step("country")
	else:
		_focus()


func _show() -> void:
	visible = true
	modulate.a = 1.0
	_confirm.cancel()
	var tour: RefCounted = UIApi.game().world_tour
	for c: Dictionary in _globe.countries:
		_globe.paint(c["code"], tour.trophy(c["code"]), tour.country_gem(c["code"]))
	_globe.show_trail(tour.open)


func _selected_or_start() -> String:
	return _globe.selected if _globe.selected != "" else WorldTour.START


func _set_step(to: String) -> void:
	step = to
	for old in _page.get_children():
		_page.remove_child(old)
		old.queue_free()
	_cards.clear()
	_back.focus_mode = Control.FOCUS_NONE if step == "globe" else Control.FOCUS_ALL
	_show_space(step != "players")
	_plate.visible = step == "globe"
	_title.text = {"players": "World Tour", "globe": "World Tour", "country": _name(_globe.selected)}[step]
	var wide := _title.get_minimum_size().x + 72.0
	_title_plate.size = Vector2(wide, 90)
	_title_plate.position = Vector2(1860.0 - wide + 24.0, 40)
	_globe.zoom(step == "country")
	if step == "players":
		_cards = PlayerCards.build(_page, _back, _pick_players)
	elif step == "country":
		_fill_cards()
	else:
		_describe()
	_focus()


## Once the step is laid out; never from under a question, whose buttons keep the focus.
func _focus() -> void:
	_take_focus.call_deferred()


func _take_focus() -> void:
	if _confirm.is_open or not is_visible_in_tree():
		return
	if step == "globe":
		get_viewport().gui_release_focus()
	else:
		PlayerCards.focus(_cards[players - 1 if step == "players" else 0], _back)


## The night comes up over the menu's scene, or goes.
func _show_space(on: bool) -> void:
	UIMotion.kill(_dusk)
	_space.visible = true
	_dusk = UIMotion.tween(_space)
	_dusk.tween_property(_space, "modulate:a", 1.0 if on else 0.0, 0.3)
	_dusk.tween_callback(func() -> void:
		_space.visible = on
		_hide_menu_scene())
	_hide_menu_scene()


func _pick_players(n: int) -> void:
	players = n
	UIApi.ui_sound(&"start")
	_set_step("globe")


func back() -> void:
	if _confirm.is_open or _wait.is_open:
		return
	match step:
		"players":
			back_requested.emit()
		"globe":
			_set_step("players")
		"country":
			_set_step("globe")


func _name(code: String) -> String:
	return _globe.country(code).get("name", code)


func _describe() -> void:
	var tour: RefCounted = UIApi.game().world_tour
	var code := _globe.selected
	var state: String = tour.trophy(code)
	if state == "locked":
		_plate.describe(_name(code), [], "Locked  ·  next to open: %s" % _name(tour.next_to_open()))
		return
	var medals: Array = tour.race_ids(code).map(func(id: String) -> String: return tour.medal(id))
	var hint := "Country complete"
	if state == "open":
		hint = "Finish all 3 races for its trophy" if code in tour.complete else "Win 2 races, or finish all 3 on the podium"
	_plate.describe(_name(code), medals, hint)


func _fill_cards() -> void:
	var game := UIApi.game()
	var ids: Array = game.world_tour.race_ids(_globe.selected)
	var wide := TrackCard.SIZE.x * WorldCard.GROW
	var left := (1920.0 - ids.size() * wide - (ids.size() - 1) * CARD_GAP) * 0.5
	for i in ids.size():
		var card := WorldCard.new()
		card.position = Vector2(left + i * (wide + CARD_GAP), CARDS_Y)
		_page.add_child(card)
		card.setup(game.get_map(ids[i]))
		card.button.pressed.connect(func() -> void:
			UIApi.ui_sound(&"start")
			_race(ids[i]))
		_cards.append(card.button)
	PlayerCards.link(_cards, _back)


## A track still being built is waited for.
func _race(id: String) -> void:
	if not AlgoLib.built(id):
		_wait.open([id], "Building the track", "Back")
		if not await _wait.closed:
			return
	race_picked.emit(id, players)


func _enter_country() -> void:
	if UIApi.game().world_tour.is_open(_globe.selected):
		UIApi.ui_sound(&"click")
		_set_step("country")
	else:
		UIApi.ui_sound(&"back")
		_globe.shake()


func _go(code: String) -> void:
	if code != _globe.selected:
		UIApi.ui_sound(&"hover")
		_globe.select(code)
		_describe()


## The next open country along the order they were opened.
func _cycle(by: int) -> void:
	var tour: RefCounted = UIApi.game().world_tour
	var list: Array = _globe.countries.map(func(c: Dictionary) -> String: return c["code"]) if tour.all_open else tour.open
	_go(list[posmod(list.find(_globe.selected) + by, list.size())])


# ---------------------------------------------------------------- input

## Keys, d-pad and stick, one step a push and repeating while held.
func _process(delta: float) -> void:
	if visible:
		# eased: once round the globe, the sky glides back to where it began
		_sky_turn = _sky_turn.lerp(_globe.turning(), UIMotion.damp(SKY_RATE, UIMotion.real_delta(delta)))
		(_sky.material as ShaderMaterial).set_shader_parameter("turn", _sky_turn)
	if not visible or step != "globe" or _confirm.is_open:
		_held = Vector2.ZERO
		return
	var push := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down", STICK)
	if push.length() < STICK:
		_held = Vector2.ZERO
		return
	var way := Vector2(signf(push.x), 0) if absf(push.x) >= absf(push.y) else Vector2(0, signf(push.y))
	_repeat -= UIMotion.real_delta(delta)
	if way != _held:
		_held = way
		_repeat = REPEAT_AFTER
	elif _repeat > 0.0:
		return
	else:
		_repeat = REPEAT_EVERY
	_go(Globe.neighbour(_globe.countries, _globe.selected, way))


func _unhandled_input(event: InputEvent) -> void:
	if not visible or _confirm.is_open or _wait.is_open:
		return
	var handled := true
	if event.is_action_pressed("ui_cancel"):
		UIApi.ui_sound(&"back")
		back()
	elif step == "globe" and event.is_action_pressed("ui_accept"):
		_enter_country()
	elif step == "globe" and UIApi.shoulder(event) != 0:
		_cycle(UIApi.shoulder(event))
	else:
		handled = false
	if handled:
		get_viewport().set_input_as_handled()


## Mouse on the globe: drag to turn, click a trophy to select it, click it again to go in.
func _gui_input(event: InputEvent) -> void:
	if step != "globe" or _confirm.is_open:
		return
	var button := event as InputEventMouseButton
	if button != null and button.button_index == MOUSE_BUTTON_LEFT:
		if button.pressed:
			_press = button.position
			_dragged = false
		elif not _dragged:
			var code := _globe.country_at(button.position)
			if code == _globe.selected:
				_enter_country()
			elif code != "":
				_go(code)
		accept_event()
	var motion := event as InputEventMouseMotion
	if motion != null and motion.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_dragged = _dragged or motion.position.distance_to(_press) > 6.0
		if _dragged:
			_globe.drag(motion.relative)
