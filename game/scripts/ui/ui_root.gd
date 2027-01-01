extends CanvasLayer
## The whole UI layer (scenes/ui/ui_root.tscn). The Main scene instantiates it once; it
## follows the Game autoload (state_changed, session_started, countdown_tick,
## checkpoint_passed, race_finished, race_classification_changed, paused_changed, notice,
## notice) and switches screens itself.
##
## API for Main (see docs/UI.md):
##   await ui.transition_out()       # ink covers the screen; load / unload behind it
##   await ui.transition_in()         # ink lifts off
##   ui.set_hud_visible(bool)         # race HUD only (e.g. for replays / photo mode)
##   ui.set_ui_visible(bool)          # everything (F1 toggles this for clean capture)
## The UI owns the `pause` action: it calls Game.set_paused() while driving.

const Celebration := preload("res://scripts/ui/widgets/celebration.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const TitleScreen := preload("res://scripts/ui/screens/title_screen.gd")
const SettingsPanel := preload("res://scripts/ui/screens/settings_panel.gd")
const RaceIntro := preload("res://scripts/ui/screens/race_intro.gd")
const Hud := preload("res://scripts/ui/screens/hud.gd")
const ResultsScreen := preload("res://scripts/ui/screens/results_screen.gd")
const PauseMenu := preload("res://scripts/ui/screens/pause_menu.gd")
const TransitionLayer := preload("res://scripts/ui/screens/transition_layer.gd")
const Splash := preload("res://scripts/ui/screens/splash.gd")
const OnlineScreen := preload("res://scripts/ui/screens/online_screen.gd")
const FocusRing := preload("res://scripts/ui/widgets/focus_ring.gd")


var title: TitleScreen
var settings: SettingsPanel
var race_intro: RaceIntro
var hud: Hud
var results: ResultsScreen
var pause_menu: PauseMenu
var online: OnlineScreen
var transition: TransitionLayer

var _root := Control.new() ## everything but the transition
var _hud_wanted := true
var _split_deltas: Array = []
var celebration: Celebration
var _run_id := 0


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = UITheme.get_theme()
	add_child(_root)

	hud = Hud.new()
	race_intro = RaceIntro.new()
	results = ResultsScreen.new()
	title = TitleScreen.new()
	pause_menu = PauseMenu.new()
	settings = SettingsPanel.new()
	online = OnlineScreen.new()
	celebration = Celebration.new()
	for c: Control in [hud, race_intro, results, celebration, title, online, pause_menu, settings]:
		_root.add_child(c)
	_root.add_child(FocusRing.new())
	transition = TransitionLayer.new()
	transition.theme = _root.theme
	add_child(transition)

	title.settings_requested.connect(settings.open)
	# options and online bring their own title and Back
	settings.visibility_changed.connect(_clear_hub)
	settings.closed.connect(_clear_hub)
	online.visibility_changed.connect(_clear_hub)
	pause_menu.settings_requested.connect(settings.open)
	results.leave_requested.connect(online.ask_to_leave_race)

	var game := UIApi.game()
	game.state_changed.connect(_on_state_changed)
	game.start_requested.connect(_on_start_requested)
	game.session_started.connect(_on_session_started)
	game.countdown_tick.connect(_on_countdown_tick)
	game.checkpoint_passed.connect(_on_checkpoint_passed)
	game.race_finished.connect(_on_race_finished)
	game.race_classification_changed.connect(results.update_classification)
	game.paused_changed.connect(_on_paused_changed)
	game.notice.connect(_on_notice)
	_on_state_changed(int(game.state), int(game.state))


# ---------------------------------------------------------------- public API

## The opening, over everything but the `curtain` (daleo.gd), under which it gets ready. The loading picture must be up
## behind it: it ends on the same one.
func play_splash(curtain: Node) -> void:
	var splash := Splash.new()
	splash.curtain = curtain
	add_child(splash)
	await splash.finished
	splash.queue_free()


## Cover the screen with the ink wipe. Returns a signal that fires once it is fully covered.
func transition_out() -> Signal:
	return transition.cover()


## Lift the ink off. Returns a signal that fires once the screen is clear.
func transition_in() -> Signal:
	return transition.reveal()


func is_screen_covered() -> bool:
	return transition.is_covered


func set_hud_visible(value: bool) -> void:
	_hud_wanted = value
	hud.modulate.a = 1.0 if value else 0.0


func set_ui_visible(value: bool) -> void:
	visible = value


func _clear_hub() -> void:
	title.hide_hub(settings.is_open or online.visible)
	pause_menu.hide_header(settings.is_open)


# ---------------------------------------------------------------- Game events

func _on_state_changed(new_state: int, _old_state: int) -> void:
	var game := UIApi.game()
	var states: Dictionary = game.State
	var state_name := str(states.find_key(new_state))
	match state_name:
		"MENU":
			hud.hide_hud(true)
			results.hide_result(true)
			race_intro.reset()
			pause_menu.close()
			var held := get_viewport().gui_get_focus_owner()
			title.enter() # its hub takes the focus
			if online.visible and held != null:
				held.grab_focus()
		"LOADING":
			title.leave()
			pause_menu.close()
		"INTRO":
			title.leave(true)
			results.hide_result(true)
			hud.hide_hud(true)
			race_intro.setup(str(game.map_id), str(game.mode))
			race_intro.show_card()
		"COUNTDOWN":
			title.leave(true)
			results.hide_result(true)
			_show_hud()
		"RACING":
			title.leave(true)
			results.hide_result(true)
			race_intro.hide_card()
			_show_hud()
		"FINISHED":
			hud.hide_hud()


func _show_hud() -> void:
	hud.show_hud()
	hud.modulate.a = 1.0 if _hud_wanted else 0.0


func _on_start_requested(_map_id: String, _mode: String) -> void:
	title.leave()


func _on_session_started(map_id: String, mode: String) -> void:
	_split_deltas.clear()
	_run_id += 1
	celebration.stop()
	results.hide_result(true)
	race_intro.reset()
	hud.hide_hud(true)
	hud.setup(map_id, mode)
	race_intro.setup(map_id, mode)
	if int(UIApi.game().state) == UIApi.state("INTRO"):
		race_intro.show_card()


func _on_countdown_tick(value: int) -> void:
	race_intro.tick(value)


func _on_checkpoint_passed(index: int, total: int, split_time: float, delta_to_best: float) -> void:
	while _split_deltas.size() <= index:
		_split_deltas.append(NAN)
	_split_deltas[index] = delta_to_best
	hud.on_checkpoint(index, total, split_time, delta_to_best)


func _on_race_finished(result: Dictionary) -> void:
	hud.hide_hud()
	var game := UIApi.game()
	var race := bool(result.get("race", false))
	var place := int(result.get("position", 0)) if race else 0
	var over := str(game.get_map(str(result.get("map_id", game.map_id))).get("name", ""))
	var time := str(game.format_time(float(result.get("time", 0.0))))
	UIApi.stinger(&"finish")
	if race and game.players > 1:
		celebration.play_sweep() # each view has its player's own band (SplitView.finish)
	else:
		celebration.play(str(game.current_car()["id"]), place, time, over, bool(result.get("is_record", false)))
	var run := _run_id
	await get_tree().create_timer(Celebration.COVER_AT, true, false, true).timeout
	if run == _run_id and int(game.state) == UIApi.state("FINISHED"):
		results.show_result(result, _split_deltas.duplicate())
		if race: # with those who came home under the band
			results.update_classification(game.race.classification())


## Online, home before the others: the band stays up with who is still out.
func show_finish(place: int, time: float) -> void:
	hud.hide_hud()
	var game := UIApi.game()
	UIApi.stinger(&"finish")
	celebration.play(str(game.current_car()["id"]), place, str(game.format_time(time)), str(game.get_map(game.map_id).get("name", "")))
	celebration.held = true
	online.wait_for_others(Celebration.ALL_IN)


## Online, the race is over: returns once the screen is swept shut.
func close_race() -> void:
	hud.hide_hud()
	online.stop_waiting()
	celebration.close()
	await celebration.covered


func _on_paused_changed(paused: bool) -> void:
	if paused:
		pause_menu.open()
	else:
		if settings.is_open:
			settings.close()
		pause_menu.close()


func _on_notice(text: String) -> void:
	if hud.shown:
		hud.on_notice(text)


# ---------------------------------------------------------------- input / frame

func _input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo and key.physical_keycode == KEY_F1:
		set_ui_visible(not visible)
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	var game := UIApi.game()
	if bool(game.paused):
		if settings.is_open:
			return
		if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
			UIApi.ui_sound(&"back")
			game.set_paused(false)
			get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("pause"):
		# online the race goes on: the online layer asks whether to leave
		if game.online != null and game.online.racing:
			return
		var s := int(game.state)
		if s == UIApi.state("RACING") or s == UIApi.state("COUNTDOWN") \
				or s == UIApi.state("LIAISON"):
			UIApi.ui_sound(&"click")
			game.set_paused(true)
			get_viewport().set_input_as_handled()
