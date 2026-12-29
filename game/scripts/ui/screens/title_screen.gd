extends Control
## Title hub over the live 3D scene: the logo and the hub menu.
## Time Attack and Garage are pages of the hub (time_attack_panel.gd, garage_panel.gd). The page
## showing is mirrored to Game.set_menu_view, so Main parks the car for the garage; the switch
## to and from the garage hides the camera cut under a quick ink wipe. Esc / B steps back from
## a page to the hub.

signal settings_requested

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const HubItem := preload("res://scripts/ui/widgets/hub_item.gd")
const ConfirmDialog := preload("res://scripts/ui/widgets/confirm_dialog.gd")
const KeyHints := preload("res://scripts/ui/widgets/key_hints.gd")
const ShaderRect := preload("res://scripts/ui/widgets/shader_rect.gd")
const TimeAttackPanel := preload("res://scripts/ui/screens/time_attack_panel.gd")
const GaragePanel := preload("res://scripts/ui/screens/garage_panel.gd")
const SplitPick := preload("res://scripts/ui/screens/split_pick.gd")
const CupScreen := preload("res://scripts/ui/screens/cup_screen.gd")
const RadioScreen := preload("res://scripts/ui/screens/radio_screen.gd")
const WorldScreen := preload("res://scripts/ui/screens/world_screen.gd")
const INK_WIPE := preload("res://shaders/ui/ink_wipe.gdshader")

const MARGIN := Vector2(96, 64)
const LOGO_POS := Vector2(96, 56)
## Garage switch: the ink wipe's cover and lift times (the loading wipe takes ~1 s each way).
const WIPE_COVER := 0.55
const WIPE_LIFT := 0.65

var active := false
## "title" (the hub), "time_attack" or "garage"; mirrored to Game.menu_view.
var view := "title"

var _scrim := TextureRect.new()
var _logo := Control.new()
var _hub := VBoxContainer.new()
var _world_item: HubItem
var _world: WorldScreen
var _cup_item: HubItem
var _time_attack_item: HubItem
var _online_item: HubItem
var _start := Label.new()
## The "Press Start" screen shows once, at boot.
var _started := false
var _garage_item: HubItem
var _settings_item: HubItem
var _quit_item: HubItem
var _time_attack: TimeAttackPanel
var _garage: GaragePanel
var _split_pick: SplitPick
## Championship: how many play, and its five tracks.
var _cup: CupScreen
var _radio: RadioScreen
var _radio_item: HubItem
## What the car screen leads to: {"map", "mode"} from a circuit card, {"cup": fresh},
## or {"world": track id, "players": n}.
var _pending: Dictionary = {}
var _back_to_tracks := false
var _wipe: ShaderRect
var _confirm: ConfirmDialog
var _hint: Control
## The key hints' fade (intro, garage, back to the hub): one at a time, so a late intro fade-in
## never brings them back over the garage.
var _hint_tween: Tween
var _time := 0.0
## Full-rect layers that carry only the parallax offset, so the anchored layout inside
## them is never overwritten.
var _logo_layer := Control.new()
var _menu_layer := Control.new()
var _parallax := Vector2.ZERO
var _intro_tween: Tween
var _wipe_tween: Tween
## Hub item to focus when coming back from a page.
var _last_hub: Control
## A garage switch is under way (ink wipe running); input waits for it.
var _switching := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_scrim()
	for layer: Control in [_logo_layer, _menu_layer]:
		layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(layer)
	_build_logo()
	_build_hub()
	_time_attack = TimeAttackPanel.new()
	_time_attack.back_requested.connect(_back_to_hub)
	_time_attack.track_picked.connect(_on_track_picked)
	_menu_layer.add_child(_time_attack)
	_garage = GaragePanel.new()
	_garage.back_requested.connect(_back_to_hub)
	_garage.confirmed.connect(_on_car_confirmed)
	_menu_layer.add_child(_garage)
	_hint = KeyHints.new()
	_hint.entries = [
		[["WASD", "Arrows"], ["A", "RT", "LB", "L"], "Drive"],
		[["Space"], ["X"], "Boost"],
		[["Shift"], ["LT"], "Drift"],
		[["B"], ["Y"], "Look back"],
		[["R"], ["Back"], "Reset"],
		[["Esc"], ["Start"], "Pause"],
	]
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_hint.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_hint.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_hint.offset_left = -MARGIN.x * 0.6
	_hint.offset_right = -MARGIN.x * 0.6
	_hint.offset_top = -MARGIN.y * 0.9
	_hint.offset_bottom = -MARGIN.y * 0.9
	add_child(_hint)
	_split_pick = SplitPick.new()
	_split_pick.confirmed.connect(_on_split_confirmed)
	_split_pick.back_requested.connect(_close_car_pick)
	add_child(_split_pick)
	_cup = CupScreen.new()
	_cup.race.connect(_on_cup_race)
	_cup.back_requested.connect(_back_to_hub)
	add_child(_cup)
	_radio = RadioScreen.new()
	_radio.back_requested.connect(_back_to_hub)
	add_child(_radio)
	_world = WorldScreen.new()
	_world.race_picked.connect(_on_world_race)
	_world.back_requested.connect(_back_to_hub)
	add_child(_world)
	_wipe = ShaderRect.new(INK_WIPE)
	_wipe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_wipe.set_param(&"ink", UITheme.NIGHT)
	_wipe.set_param(&"accent", UITheme.RED)
	_wipe.visible = false
	add_child(_wipe)
	_confirm = ConfirmDialog.new()
	add_child(_confirm)
	UIApi.game().online_closed.connect(_on_online_closed)
	visible = false


func _build_scrim() -> void:
	# Soft paper wash from the left so the menu column reads over a bright painted scene.
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.28, 0.5, 0.72])
	g.colors = PackedColorArray([Color(UITheme.PAPER, 0.62), Color(UITheme.PAPER, 0.42), Color(UITheme.PAPER, 0.14), Color(UITheme.PAPER, 0.0)])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.width = 512
	gt.height = 8
	gt.fill_from = Vector2(0, 0)
	gt.fill_to = Vector2(1, 0)
	_scrim.texture = gt
	_scrim.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_scrim.stretch_mode = TextureRect.STRETCH_SCALE
	_scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_scrim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_scrim)


func _build_logo() -> void:
	_logo.position = LOGO_POS
	_logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_logo_layer.add_child(_logo)
	var col := VBoxContainer.new()
	col.position = Vector2(0, 10)
	col.add_theme_constant_override("separation", 10)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_logo.add_child(col)
	# the drawn logo (tools/febbre/build_art.py)
	var mark := TextureRect.new()
	mark.texture = load("res://assets/ui/logo.png")
	mark.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mark.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	mark.custom_minimum_size = Vector2(590, 250)
	mark.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(mark)


func _build_start() -> void:
	_start.text = "PRESS START"
	var ls := LabelSettings.new()
	ls.font = UITheme.FONT_TITLE
	ls.font_size = UITheme.PAGE
	ls.font_color = UITheme.INK
	ls.outline_size = 18
	ls.outline_color = Color(0, 0, 0, 0.7)
	_start.label_settings = ls
	_start.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_start.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_start.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_start.offset_top = -170.0
	_start.offset_bottom = -80.0
	add_child(_start)


func _build_hub() -> void:
	_build_start()
	_hub.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_hub.grow_vertical = Control.GROW_DIRECTION_BEGIN
	# Items carry their own padding (room for the focus swash); align their text to the margin.
	_hub.offset_left = MARGIN.x - 22.0
	_hub.offset_right = MARGIN.x - 22.0
	_hub.offset_top = -MARGIN.y + 8.0
	_hub.offset_bottom = -MARGIN.y + 8.0
	_hub.add_theme_constant_override("separation", 2)
	_hub.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_menu_layer.add_child(_hub)

	_world_item = _item("World Tour")
	_world_item.press_sound = &"start"
	_world_item.pressed.connect(_open_world)
	_cup_item = _item("Championship")
	_cup_item.press_sound = &"start"
	_cup_item.pressed.connect(_on_cup_pressed)
	_time_attack_item = _item("Quick Play")
	_time_attack_item.pressed.connect(_open_time_attack)
	_online_item = _item("Online")
	_online_item.pressed.connect(_open_online)
	_garage_item = _item("Garage")
	_garage_item.pressed.connect(_open_garage)
	_radio_item = _item("Radio")
	_radio_item.pressed.connect(_open_radio)
	_settings_item = _item("Options")
	_settings_item.pressed.connect(func() -> void: settings_requested.emit())
	_quit_item = _item("Quit")
	_quit_item.press_sound = &"back"
	_quit_item.pressed.connect(func() -> void: UIApi.game().request_quit())
	_link_hub_focus()


func _item(title: String) -> HubItem:
	var item := HubItem.new()
	item.setup(title)
	item.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_hub.add_child(item)
	return item


func _fade_hint(alpha: float, time: float, delay := 0.0) -> void:
	UIMotion.kill(_hint_tween)
	_hint_tween = UIMotion.tween(_hint)
	_hint_tween.tween_property(_hint, "modulate:a", alpha, time).set_delay(delay)


func _hub_items() -> Array[HubItem]:
	var items: Array[HubItem] = [_world_item, _cup_item, _time_attack_item, _online_item, _garage_item, _radio_item,
			_settings_item, _quit_item]
	return items


## Up and down go round the column; nothing to either side.
func _link_hub_focus() -> void:
	var column := _hub_items()
	for i in column.size():
		var c := column[i]
		c.focus_neighbor_top = column[i - 1].get_path()
		c.focus_neighbor_bottom = column[(i + 1) % column.size()].get_path()
		c.focus_neighbor_left = c.get_path()
		c.focus_neighbor_right = c.get_path()


func _on_cup_pressed() -> void:
	if _switching or view != "title" or not _started:
		return
	_last_hub = _cup_item
	view = "cup"
	get_viewport().gui_release_focus()
	# no wipe: the same scene stays, the camera eases to the track-choice pose
	UIApi.game().set_menu_view("time_attack")
	_slide_hub_out(Vector2(-60, 0))
	_hide_hub_later()
	UIMotion.tween(_logo_layer).tween_property(_logo_layer, "modulate:a", 0.0, 0.2)
	_fade_hint(0.0, 0.2)
	_cup.open(0.14)


## The championship page wants a race: a new one picks the cars first.
func _on_cup_race(fresh: bool) -> void:
	if _switching or view != "cup":
		return
	var game := UIApi.game()
	if not fresh and game.championship_in_progress():
		_switching = true
		game.request_championship(false)
		return
	_pending = {"cup": fresh}
	UIMotion.slide_out(_logo, Vector2(0, -36))
	UIMotion.kill(_intro_tween)
	_pick_cars(game.championship["players"], _cup.close)


## To the car screen: the garage for one, the split one for more. `leave` clears the page behind the ink.
func _pick_cars(players: int, leave: Callable) -> void:
	_switching = true
	_pending["players"] = players
	view = "garage" if players == 1 else "split_pick"
	get_viewport().gui_release_focus()
	await _cover()
	if not active or not view in ["garage", "split_pick"]:
		return
	leave.call()
	if players == 1:
		_garage.picking = true
		UIApi.game().set_menu_view("garage")
		await get_tree().process_frame
		if not active or view != "garage":
			return
		_garage.enter(0.2)
	else:
		_split_pick.players = players
		_split_pick.open()
	_lift()
	_switching = false


## "PRESS START": any key or button brings up the menu.
func _press_start() -> void:
	_started = true
	_start.visible = false
	UIApi.ui_sound(&"start")
	_fade_hint(1.0, 0.4, 0.2)
	_show_hub(0.05)


func _input(event: InputEvent) -> void:
	if not active or _started or not visible:
		return
	if (event is InputEventKey or event is InputEventJoypadButton or event is InputEventMouseButton) \
			and event.is_pressed() and not event.is_echo():
		get_viewport().set_input_as_handled()
		_press_start()


# ---------------------------------------------------------------- show / hide

func enter() -> void:
	active = true
	visible = true
	modulate.a = 1.0
	_switching = false
	_end_wipe()
	_logo_layer.modulate.a = 1.0
	var game := UIApi.game()
	var quick: bool = _started and str(game.map_id) != "" and (view == "time_attack" or _back_to_tracks or game.menu_return == "tracks") and not game.championship_active
	_back_to_tracks = false
	game.menu_return = ""
	view = "time_attack" if quick else "title"
	# the next race of a championship is still being built: back to its building screen
	var waiting: bool = game.cup_waiting
	if waiting:
		view = "cup"
		_started = true
		_start.visible = false
	var touring: bool = _started and game.world_race
	if touring:
		view = "world"
	game.set_menu_view("time_attack" if waiting or touring else view)
	_hub.visible = view == "title" and _started
	_garage.visible = false
	_garage.picking = false
	_time_attack.visible = false
	_hint.modulate.a = 0.0
	# the items take their size first: the entrance tweens read the laid-out positions
	if view == "title" and _started:
		_last_hub = _world_item
		_world_item.grab_focus()
		_snap_hub()
	UIMotion.layout_now(self)
	_play_intro()
	_start.visible = not _started
	_world.visible = false
	if view == "time_attack" or view == "world": # these pages have their own buttons along the bottom
		_fade_hint(0.0, 0.01)
	if view == "world":
		_last_hub = _world_item
		_logo_layer.modulate.a = 0.0
		_world.resume()
	elif view == "cup":
		_last_hub = _cup_item
		_logo_layer.modulate.a = 0.0
		_cup.open()
	elif view == "time_attack":
		_logo_layer.modulate.a = 0.0
		_time_attack.enter(0.9, true)
	elif not _started:
		get_viewport().gui_release_focus()


func leave(instant: bool = false) -> void:
	if not active:
		return
	active = false
	UIMotion.kill(_intro_tween)
	if instant:
		visible = false
		return
	var tw := UIMotion.tween(self)
	tw.tween_property(self, "modulate:a", 0.0, 0.45).set_delay(0.15)
	tw.tween_callback(hide)
	UIMotion.slide_out(_logo, Vector2(0, -36))
	UIMotion.kill(_hint_tween)
	UIMotion.slide_out(_hint, Vector2(0, 20))
	match view:
		"split_pick":
			_split_pick.close()
		"time_attack":
			_time_attack.leave_for_race()
		"garage":
			_garage.leave()
		"cup":
			_cup.close()
		"radio":
			_radio.close()
		"world":
			_world.visible = false
		_:
			_slide_hub_out(Vector2(-40, 0))


func _play_intro() -> void:
	UIMotion.kill(_intro_tween)
	_logo.modulate.a = 1.0
	_logo.position = LOGO_POS
	_scrim.modulate.a = 0.0
	_intro_tween = UIMotion.tween(self)
	_intro_tween.tween_property(_scrim, "modulate:a", 1.0, 0.8)
	if view == "title" and _started:
		_rise_hub(0.95)
	_hint.position.y = _hint_rest_y()
	if _started:
		_fade_hint(1.0, 0.6, 1.6)


func _rise_hub(delay: float) -> void:
	var d := delay
	for item in _hub_items():
		item.content.position = Vector2.ZERO
		UIMotion.rise_in(item.content, d, 26.0, 0.6)
		d += 0.05


func _slide_hub_out(offset: Vector2) -> void:
	var i := 0
	for item in _hub_items():
		UIMotion.slide_out(item.content, offset, 0.02 * i, 0.24)
		i += 1


func _hint_rest_y() -> float:
	return size.y - MARGIN.y * 0.9 - _hint.size.y


func focus_settings_button() -> void:
	_settings_item.grab_focus()


# ---------------------------------------------------------------- pages

func _open_time_attack() -> void:
	if _switching or view != "title" or not _started:
		return
	_last_hub = _time_attack_item
	view = "time_attack"
	UIApi.game().set_menu_view(view)
	_slide_hub_out(Vector2(-60, 0))
	_hide_hub_later()
	# the page has its own heading where the logo sits
	UIMotion.tween(_logo_layer).tween_property(_logo_layer, "modulate:a", 0.0, 0.2)
	_fade_hint(0.0, 0.2)
	_time_attack.enter(0.14)


## A circuit was picked: the car comes next (two players: the split car screen, then the split style).
func _on_track_picked(map_id: String, mode: String) -> void:
	if _switching or view != "time_attack":
		return
	_pending = {"map": map_id, "mode": mode}
	_time_attack.leave()
	_fade_hint(0.0, 0.2)
	_pick_cars(_time_attack.player_count(), func() -> void: pass) # the page fades out by itself


func _on_car_confirmed() -> void:
	if _switching or view != "garage" or not _garage.picking:
		return
	UIApi.ui_sound(&"start")
	_drive()


## Every car is ready (how the screen is split is a setting).
func _on_split_confirmed() -> void:
	if not _switching and view == "split_pick":
		_drive()


## Starts what the cars were picked for.
func _drive() -> void:
	var game := UIApi.game()
	_switching = true
	_back_to_tracks = _pending.has("map")
	if _pending.has("world"):
		game.request_world_race(str(_pending["world"]), _pending["players"])
	elif _pending.has("cup"):
		game.request_championship(_pending["cup"])
	elif int(_pending["players"]) > 1:
		game.request_split(str(_pending["map"]), _pending["players"])
	else:
		game.request_start(str(_pending["map"]), str(_pending["mode"]))


## Back from the car screen to the page it was opened from.
func _close_car_pick() -> void:
	if _switching:
		return
	_switching = true
	get_viewport().gui_release_focus()
	if view == "garage":
		_garage.leave()
	await _cover()
	if not active or not view in ["garage", "split_pick"]:
		return
	_split_pick.close()
	_garage.picking = false
	view = "world" if _pending.has("world") else ("cup" if _pending.has("cup") else "time_attack")
	UIApi.game().set_menu_view("time_attack")
	await get_tree().process_frame
	if not active:
		return
	_lift()
	match view:
		"world":
			_world.resume()
		"cup":
			_logo_layer.modulate.a = 0.0
			_cup.reopen()
		"time_attack":
			_time_attack.enter(0.14, true)
	_switching = false


func _open_garage() -> void:
	if _switching or view != "title":
		return
	_switching = true
	_last_hub = _garage_item
	view = "garage"
	get_viewport().gui_release_focus()
	_slide_hub_out(Vector2(-60, 0))
	_hide_hub_later()
	UIMotion.slide_out(_logo, Vector2(0, -36))
	UIMotion.kill(_intro_tween)
	_fade_hint(0.0, 0.2)
	await _cover()
	if not active or view != "garage":
		return
	# The camera cut and the car parking happen under the ink.
	UIApi.game().set_menu_view("garage")
	await get_tree().process_frame
	if not active or view != "garage":
		return
	_lift()
	_garage.enter(0.2)
	_switching = false


func _open_world() -> void:
	if _switching or view != "title" or not _started:
		return
	_last_hub = _world_item
	view = "world"
	UIApi.game().set_menu_view("time_attack")
	_slide_hub_out(Vector2(-60, 0))
	_hide_hub_later()
	UIMotion.tween(_logo_layer).tween_property(_logo_layer, "modulate:a", 0.0, 0.2)
	_fade_hint(0.0, 0.2)
	_world.open(0.14)


## A race of the tour: the car (or cars) come next.
func _on_world_race(track_id: String, players: int) -> void:
	if _switching or view != "world":
		return
	_pending = {"world": track_id}
	_pick_cars(players, _world.hide)


## The online screens stand in for the hub; Game.online_closed brings the focus back.
func _open_online() -> void:
	if _switching or view != "title" or not _started:
		return
	_last_hub = _online_item
	get_viewport().gui_release_focus()
	UIApi.game().request_online()


func _on_online_closed() -> void:
	if active and view == "title" and _started:
		_online_item.grab_focus()


func _open_radio() -> void:
	if _switching or view != "title" or not _started:
		return
	_last_hub = _radio_item
	_switching = true
	view = "radio"
	get_viewport().gui_release_focus()
	_slide_hub_out(Vector2(-60, 0))
	_hide_hub_later()
	_fade_hint(0.0, 0.2)
	await _cover()
	if not active or view != "radio":
		return
	_radio.open()
	_lift()
	_switching = false


func _back_to_hub() -> void:
	if _switching:
		return
	match view:
		"world":
			view = "title"
			UIApi.game().world_race = false
			UIApi.game().set_menu_view(view)
			_world.fade_out()
			_logo.position = LOGO_POS
			_logo.modulate.a = 1.0
			UIMotion.tween(_logo_layer).tween_property(_logo_layer, "modulate:a", 1.0, 0.3)
			_fade_hint(1.0, 0.4, 0.3)
			_show_hub(0.12)
		"radio":
			_switching = true
			get_viewport().gui_release_focus()
			await _cover()
			if not active or view != "radio":
				return
			_radio.close()
			view = "title"
			_lift()
			_fade_hint(1.0, 0.4, 0.3)
			_show_hub(0.15)
			_switching = false
		"cup":
			# inside the page first; from its first face back to the hub
			if _cup.face != "choose":
				_cup.back()
				return
			view = "title"
			UIApi.game().set_menu_view(view)
			_cup.fade_out()
			_logo.position = LOGO_POS
			_logo.modulate.a = 1.0
			UIMotion.tween(_logo_layer).tween_property(_logo_layer, "modulate:a", 1.0, 0.3)
			_fade_hint(1.0, 0.4, 0.3)
			_show_hub(0.12)
		"time_attack":
			if _time_attack.back(): # from the tracks to the choice before them
				return
			view = "title"
			UIApi.game().set_menu_view(view)
			_time_attack.leave()
			UIMotion.tween(_logo_layer).tween_property(_logo_layer, "modulate:a", 1.0, 0.3)
			_fade_hint(1.0, 0.4, 0.3)
			_show_hub(0.12)
		"garage":
			if _garage.picking:
				_close_car_pick()
				return
			_switching = true
			get_viewport().gui_release_focus()
			_garage.leave()
			await _cover()
			if not active or view != "garage":
				return
			view = "title"
			UIApi.game().set_menu_view(view)
			await get_tree().process_frame
			if not active or view != "title":
				return
			_lift()
			_logo.position = LOGO_POS + Vector2(0, -30)
			_logo.modulate.a = 0.0
			var lt := UIMotion.tween(_logo)
			lt.set_parallel(true)
			lt.tween_property(_logo, "modulate:a", 1.0, 0.4).set_delay(0.15)
			lt.tween_property(_logo, "position", LOGO_POS, 0.6).set_delay(0.15).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			_fade_hint(1.0, 0.4, 0.5)
			_show_hub(0.3)
			_switching = false


func _show_hub(delay: float) -> void:
	_hub.visible = true
	var target: Control = _last_hub if _last_hub != null else _world_item
	target.grab_focus()
	_snap_hub()
	UIMotion.layout_now(_hub)
	_rise_hub(delay)


func _snap_hub() -> void:
	for item in _hub_items():
		item.snap()


## Hides the hub column once its exit slide is over (the pages take its input from here).
func _hide_hub_later() -> void:
	var tw := UIMotion.tween(_hub)
	tw.tween_interval(0.4)
	tw.tween_callback(func() -> void:
		if view != "title":
			_hub.visible = false)


func _cover() -> Signal:
	UIMotion.kill(_wipe_tween)
	_wipe.visible = true
	_wipe.mouse_filter = Control.MOUSE_FILTER_STOP
	_wipe.set_param(&"seed", randf() * 10.0)
	_wipe_tween = UIMotion.tween(_wipe)
	_wipe_tween.tween_method(_wipe.param_setter(&"progress"), 0.0, 1.0, WIPE_COVER)
	return _wipe_tween.finished


func _lift() -> void:
	UIMotion.kill(_wipe_tween)
	_wipe_tween = UIMotion.tween(_wipe)
	_wipe_tween.tween_method(_wipe.param_setter(&"progress"), 1.0, 2.0, WIPE_LIFT)
	_wipe_tween.tween_callback(_end_wipe)


func _end_wipe() -> void:
	UIMotion.kill(_wipe_tween)
	_wipe.visible = false
	_wipe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_wipe.set_param(&"progress", 0.0)


# ---------------------------------------------------------------- input / frame

func _unhandled_input(event: InputEvent) -> void:
	if not active or view == "title" or view == "world" or _switching or _confirm.is_open:
		return
	if event.is_action_pressed("ui_cancel"):
		UIApi.ui_sound(&"back")
		_back_to_hub()
		get_viewport().set_input_as_handled()


## Out of the way of a page that covers the hub (options, online).
func hide_hub(hidden: bool) -> void:
	for layer: Control in [_scrim, _logo_layer, _menu_layer, _hint]:
		layer.visible = not hidden


func _process(delta: float) -> void:
	if not visible:
		return
	var d := UIMotion.real_delta(delta)
	_time += d
	var vp := get_viewport_rect().size
	var m := (get_viewport().get_mouse_position() / vp - Vector2(0.5, 0.5)).clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5))
	var target := Vector2(-m.x * 14.0, -m.y * 8.0) + Vector2(sin(_time * 0.21) * 4.0, sin(_time * 0.17) * 3.0)
	_parallax = _parallax.lerp(target, UIMotion.damp(3.0, d))
	_logo_layer.position = _parallax
	_start.modulate.a = 0.8 + 0.2 * sin(_time * 3.0)
	_menu_layer.position = _parallax * 0.4
