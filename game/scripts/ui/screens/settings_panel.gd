extends Control
## Options (menu and pause), one card with two tabs, changed with L1 / R1 (Q / E): the player's settings
## (sound, difficulty, quality, units, display) and the developer options (World Tour lock, new tracks).
## Every change is written immediately via Game.set_setting, except the resolution: Apply tries it, and
## it is kept only if confirmed within CONFIRM_SECONDS.
## Esc / B / Back button or "Done" closes; emits `closed`.

signal closed

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const BuildWait := preload("res://scripts/ui/widgets/build_wait.gd")
const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const TRACK_BYTES := 12_000_000 ## the scenery of one World Tour track, built
const UIApi := preload("res://scripts/ui/ui_api.gd")
const PaperCard := preload("res://scripts/ui/widgets/paper_card.gd")
const Segmented := preload("res://scripts/ui/widgets/segmented.gd")
const Stepper := preload("res://scripts/ui/widgets/stepper.gd")
const Resolutions := preload("res://scripts/game/resolutions.gd")
const PaperSlider := preload("res://scripts/ui/widgets/paper_slider.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const ConfirmDialog := preload("res://scripts/ui/widgets/confirm_dialog.gd")

const CONFIRM_SECONDS := 10.0

## [setting key, label, option values, option labels]
const CHOICES := [
	["difficulty", "Difficulty", ["easy", "normal", "hard"], ["Easy", "Normal", "Hard"]],
	["quality", "Quality", ["low", "medium", "high"], ["Low", "Medium", "High"]],
	["units", "Speed", ["kmh", "mph"], ["km/h", "mph"]],
	["fullscreen", "Display", [false, true], ["Window", "Fullscreen"]],
	["split_layout", "2 players", ["horizontal", "vertical", "optimized"], ["Horizontal", "Vertical", "Diagonal"]],
]
const DEVELOPER := [
	["world_open_all", "World Tour", [false, true], ["Earned", "All open"]],
	["cars_open_all", "Cars", [false, true], ["By amethyst", "All open"]],
]
const VOLUMES := [["master_volume", "Master"], ["music_volume", "Music"], ["sfx_volume", "Effects"]]

var is_open := false

var _dim := ColorRect.new()
var _tabs: Segmented
var _card: PaperCard
var _pages: Array[VBoxContainer] = [] ## one a tab
var _controls: Dictionary = {} ## key -> control
var _apply: Button
var _confirm: ConfirmDialog
var _wait: BuildWait
var _done: Button
var _regen: Button
var _regen_note: Label
var _progress: Array[InkButton] = [] ## reset and complete the World Tour
var _return_focus: Control
var _tween: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_dim.color = Color(0, 0, 0, 0.3)
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_dim)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	var sheet := VBoxContainer.new()
	sheet.add_theme_constant_override("separation", 20)
	sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	center.add_child(sheet)
	_tabs = Segmented.new()
	_tabs.options = PackedStringArray(["Game", "Developer"])
	_tabs.tabbed = true
	_tabs.min_segment_width = 220.0
	_tabs.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_tabs.changed.connect(_show_page)
	sheet.add_child(_tabs)
	_card = PaperCard.new()
	_card.padding = Vector4(52, 44, 52, 40)
	sheet.add_child(_card)
	var body := _column()
	_card.add_child(body)
	for i in 2:
		_pages.append(_column())
		body.add_child(_pages[i])
	var col := _pages[0]
	var tools := _pages[1]

	# title top right and Back top left, like every menu's
	var head := UITheme.make_label("Options", UITheme.FONT_TITLE, UITheme.PAGE, UITheme.INK)
	head.label_settings.outline_size = 8
	head.label_settings.outline_color = Color(0, 0, 0, 0.5)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(head)
	head.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	head.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	head.offset_left = -60.0
	head.offset_right = -60.0
	head.offset_top = 40.0
	var back := InkButton.new()
	back.text = "‹  Back"
	back.theme_type_variation = &"QuietButton"
	back.position = Vector2(60, 56)
	back.size = Vector2(190, 52)
	back.focus_mode = Control.FOCUS_NONE # B / Esc on a pad or keyboard, this for the mouse
	back.press_sound = &"back"
	back.pressed.connect(close)
	add_child(back)

	col.add_child(_section("SOUND"))
	for v: Array in VOLUMES:
		var slider := PaperSlider.new()
		slider.value = float(UIApi.setting(v[0]))
		slider.value_changed.connect(func(x: float) -> void: UIApi.game().set_setting(v[0], x))
		_controls[v[0]] = slider
		col.add_child(_row(v[1], slider))
	col.add_child(_spacer(8))
	col.add_child(_section("DRIVING  &  DISPLAY"))
	for c: Array in _choices():
		col.add_child(_choice(c))
	var fill := _spacer(14)
	fill.size_flags_vertical = Control.SIZE_EXPAND_FILL # the buttons keep to the foot of the card
	body.add_child(fill)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 14)
	buttons.alignment = BoxContainer.ALIGNMENT_END
	buttons.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(buttons)
	_apply = InkButton.new()
	_apply.text = "Apply resolution"
	_apply.pressed.connect(_apply_resolution)
	buttons.add_child(_apply)
	_done = InkButton.new()
	_done.text = "Done"
	_done.theme_type_variation = &"PrimaryButton"
	_done.custom_minimum_size = Vector2(220, 0)
	_done.press_sound = &"back"
	_done.pressed.connect(close)
	buttons.add_child(_done)

	tools.add_child(_section("DEVELOPER OPTIONS"))
	for c: Array in DEVELOPER:
		tools.add_child(_choice(c))
	tools.add_child(_spacer(8))
	_regen = InkButton.new()
	_regen.text = "REGEN"
	_regen.custom_minimum_size = Vector2(220, 0)
	_regen.pressed.connect(_regenerate)
	tools.add_child(_row("New tracks", _regen))
	_regen_note = UITheme.make_label("", UITheme.FONT_UI, UITheme.CAPTION, Color(UITheme.INK, 0.65))
	tools.add_child(_regen_note)
	UIApi.game().forge.changed.connect(_update_regen)
	tools.add_child(_spacer(8))
	for raced: bool in [false, true]:
		var button := InkButton.new()
		button.text = "COMPLETE" if raced else "RESET"
		button.custom_minimum_size = Vector2(220, 0)
		button.pressed.connect(_redo_tour.bind(raced, button))
		_progress.append(button)
		tools.add_child(_row("" if raced else "Progress", button))

	_confirm = ConfirmDialog.new()
	add_child(_confirm)
	_confirm.dim(0.85) # it sits on this sheet, whose rows would show through
	_wait = BuildWait.new()
	add_child(_wait)
	visible = false
	_show_page(0)
	_card.custom_minimum_size = _card.get_combined_minimum_size() # the longer page's, for both


## The rows of the page showing.
func _rows() -> Array:
	return _pages[_tabs.selected].get_children().filter(func(c: Node) -> bool: return c is HBoxContainer)


## Shows one tab. Its rows and the buttons under them make a ring for up and down; left and right stay
## inside the control.
func _show_page(page: int) -> void:
	for i in _pages.size():
		_pages[i].visible = i == page
	_apply.visible = page == 0
	var chain: Array = _rows().map(func(row: Node) -> Control: return row.get_child(1))
	if _apply.visible:
		chain.append(_apply)
	chain.append(_done)
	for i in chain.size():
		var here: Control = chain[i]
		var prev: Control = chain[i - 1]
		var next: Control = chain[(i + 1) % chain.size()]
		here.focus_neighbor_top = prev.get_path()
		here.focus_neighbor_bottom = next.get_path()
		here.focus_neighbor_left = here.get_path()
		here.focus_neighbor_right = here.get_path()
		here.focus_previous = prev.get_path()
		here.focus_next = next.get_path()
	if _apply.visible: # the two buttons sit side by side
		_apply.focus_neighbor_right = _done.get_path()
		_done.focus_neighbor_left = _apply.get_path()
	if is_open:
		(chain[0] as Control).grab_focus()


func _picked_resolution() -> String:
	return str(Resolutions.available(Resolutions.screen_size())[(_controls["resolution"] as Segmented).selected])


## Apply is live only while the picked resolution differs from the one in use.
func _update_apply() -> void:
	_apply.disabled = _picked_resolution() == str(UIApi.setting("resolution"))


func _apply_resolution() -> void:
	if _apply.disabled or _confirm.is_open:
		return
	UIApi.game().try_resolution(_picked_resolution())
	var keep: bool = await _confirm.ask("Keep this resolution?", "Going back to the previous one in %d seconds.",
			"Revert", "Keep", CONFIRM_SECONDS)
	if keep:
		UIApi.game().keep_resolution()
	else:
		UIApi.game().revert_resolution()
	_sync()
	if is_open:
		(_controls["resolution"] as Control).grab_focus()


## Every country open means every track built: asked first, then waited for, though the wait can be left.
func _open_all(on: bool) -> void:
	var game := UIApi.game()
	if not on:
		game.set_setting("world_open_all", false)
		return
	var missing := _unbuilt()
	if not missing.is_empty() and not await _confirm.ask("Open every country?",
			"%d tracks are built now, about %d MB of disk space." % [missing.size(), _megabytes(missing)],
			"Cancel", "Open all"):
		_sync()
		return
	game.set_setting("world_open_all", true)
	if not missing.is_empty():
		_wait.open(missing, "Building the World Tour", "In the background")


## The World Tour tracks not built yet.
func _unbuilt() -> Array:
	var tour: RefCounted = UIApi.game().world_tour
	var missing: Array = []
	for c: Dictionary in tour.countries:
		missing.append_array(tour.race_ids(c["code"]).filter(func(id: String) -> bool: return not AlgoLib.built(id)))
	return missing


func _megabytes(tracks: Array) -> int:
	return tracks.size() * TRACK_BYTES / 1_000_000


func _redo_tour(raced: bool, button: InkButton) -> void:
	if _confirm.is_open:
		return
	var missing := _unbuilt()
	var more := "Every race gets a random result and every country opens."
	if not missing.is_empty():
		more += " %d tracks are then built, about %d MB." % [missing.size(), _megabytes(missing)]
	if await _confirm.ask("Complete the World Tour?" if raced else "Reset the World Tour?",
			more if raced else "All its medals, amethysts, opened countries and the cars they opened are lost.",
			"Cancel", "Complete" if raced else "Reset"):
		UIApi.game().redo_world_tour(raced)
	button.grab_focus()


func _regenerate() -> void:
	if _confirm.is_open:
		return
	if await _confirm.ask("Build ten new tracks?", "All generated tracks, their records and the championship on them are deleted. Saved tracks stay.",
			"Cancel", "Regen"):
		UIApi.game().regenerate_tracks()
		_regen.grab_focus()


func _update_regen() -> void:
	var forge: Node = UIApi.game().forge
	if forge.running():
		_regen_note.text = "Building  ·  %d of %d ready" % [forge.done.size(), forge.ids.size()]
	else:
		_regen_note.text = forge.failed if forge.failed != "" else "Deletes the generated tracks, builds ten"


## CHOICES plus the resolutions this screen can show.
func _choices() -> Array:
	var screen := Resolutions.screen_size()
	var values := Resolutions.available(screen)
	var labels := values.map(func(v: String) -> String: return Resolutions.label(v, screen))
	return CHOICES + [["resolution", "Resolution", values, labels]]


func _column() -> VBoxContainer:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	col.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return col


## One row of CHOICES or DEVELOPER.
func _choice(c: Array) -> Control:
	# the resolution list is too long to lay side by side
	var seg: Segmented = Stepper.new() if c[0] == "resolution" else Segmented.new()
	seg.options = PackedStringArray(c[3])
	seg.min_segment_width = 90.0
	seg.font_size = UITheme.BODY
	seg.height = 48.0
	if c[0] == "resolution":
		seg.changed.connect(func(_i: int) -> void: _update_apply())
	else:
		if c[0] == "world_open_all":
			seg.changed.connect(func(i: int) -> void: _open_all((c[2] as Array)[i]))
		else:
			seg.changed.connect(func(i: int) -> void: UIApi.game().set_setting(c[0], (c[2] as Array)[i]))
	_controls[c[0]] = seg
	return _row(c[1], seg)


func _spacer(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


func _section(text: String) -> Control:
	var l := UITheme.make_label(text, UITheme.tracked(UITheme.FONT_UI, 3), UITheme.CAPTION, Color(UITheme.INK, 0.5))
	return l


func _row(label_text: String, control: Control) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UITheme.make_label(label_text, UITheme.FONT_UI, UITheme.BODY, UITheme.INK)
	l.custom_minimum_size = Vector2(150, 0)
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(l)
	row.add_child(control)
	return row


func _sync() -> void:
	for v: Array in VOLUMES:
		(_controls[v[0]] as PaperSlider).value = float(UIApi.setting(v[0]))
	for c: Array in _choices() + DEVELOPER:
		var idx := (c[2] as Array).find(UIApi.setting(c[0]))
		(_controls[c[0]] as Segmented).selected = maxi(idx, 0)
	_update_apply()
	_update_regen()


func open() -> void:
	if is_open:
		return
	is_open = true
	_return_focus = get_viewport().gui_get_focus_owner()
	_sync()
	for button: InkButton in [_regen] + _progress:
		button.disabled = UIApi.game().state != UIApi.state("MENU") # never under a race
	visible = true
	UIMotion.kill(_tween)
	_dim.modulate.a = 0.0
	_tween = UIMotion.tween(self)
	_tween.tween_property(_dim, "modulate:a", 1.0, 0.25)
	_card.reveal = 0.0
	_tween.parallel().tween_property(_card, "reveal", 1.0, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tabs.selected = 0
	_show_page(0)
	var rows := _rows()
	for r: Control in rows:
		r.modulate.a = 0.0
	_done.modulate.a = 0.0
	_apply.modulate.a = 0.0
	# Rows live in nested containers, sorted one after the other: rise_in needs their final places.
	for i in 3:
		await get_tree().process_frame
	if not is_open:
		return
	var d := 0.12
	for r: Control in rows:
		UIMotion.rise_in(r, d, 14.0, 0.4)
		d += 0.035
	UIMotion.rise_in(_apply, d + 0.05, 14.0, 0.4)
	UIMotion.rise_in(_done, d + 0.05, 14.0, 0.4)


func close() -> void:
	if not is_open:
		return
	is_open = false
	_confirm.cancel()
	_wait.visible = false
	_wait.is_open = false
	UIMotion.kill(_tween)
	_tween = UIMotion.tween(self)
	_tween.tween_property(_card, "reveal", 0.0, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_tween.parallel().tween_property(_dim, "modulate:a", 0.0, 0.3)
	_tween.tween_callback(hide)
	closed.emit() # what was behind shows again, and can take the focus back
	if _return_focus != null and is_instance_valid(_return_focus) and _return_focus.is_visible_in_tree():
		_return_focus.grab_focus()
	else:
		get_viewport().gui_release_focus()


func _unhandled_input(event: InputEvent) -> void:
	if is_open and _confirm.is_open and event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled() # Start must not reach the screen behind the question
	if not is_open or _confirm.is_open or _wait.is_open:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		UIApi.ui_sound(&"back")
		close()
		get_viewport().set_input_as_handled()
	elif UIApi.shoulder(event) != 0:
		_tabs.set_selected(wrapi(_tabs.selected + UIApi.shoulder(event), 0, _pages.size()), true)
		get_viewport().set_input_as_handled()
