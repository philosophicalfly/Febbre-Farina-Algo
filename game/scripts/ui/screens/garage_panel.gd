extends Control
## Garage page of the title hub: a card on the right with the chosen car's details
## (widgets/car_info: name, tagline, spec, stat bars), Back, and across the bottom of the screen the
## car strip (widgets/car_selector: a card per car in Game.CARS) with that car's colours over it
## (widgets/paint_tabs). Behind it all the workshop (widgets/garage_view) with the car seen from its front corner; every
## car is chosen here; a locked one is only a black shape. Choices save at once through Game.set_setting("car_id" / "car_color") and
## show on the car straight away: the car is just there, nothing drives in. The strip keeps the
## focus: left / right change the car, up / down the engine row; L1 / R1 (Q / E) the colour. Back / Esc returns to the hub.

signal back_requested
## The car was chosen (picking): the drive starts.
signal confirmed

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const PaperCard := preload("res://scripts/ui/widgets/paper_card.gd")
const CarSelector := preload("res://scripts/ui/widgets/car_selector.gd")
const CarInfo := preload("res://scripts/ui/widgets/car_info.gd")
const PaintTabs := preload("res://scripts/ui/widgets/paint_tabs.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const GarageView := preload("res://scripts/ui/widgets/garage_view.gd")
const SPIN_STICK := 3.0

const MARGIN := Vector2(60, 56)
## The car strip sits this far above the bottom edge.
const STRIP_MARGIN := 64.0

## The car strip (bottom of the screen).
var _help: Label
var car_selector: CarSelector
var car_info: CarInfo
var paint_tabs: PaintTabs
var back_button: Button

## Game.CARS entries whose car scene is in the project.
var _cars: Array[Dictionary] = []
var _card: PaperCard
var _heading: Label
var _race_button: Button
## Opened from a race page: a press on the strip confirms the car and goes back.
var picking := false
var go_text := "Race  ›" ## what the button that confirms it says
var _room := GarageView.new(0) ## the workshop behind the cards
var _at := 0 ## the car in view: the player's own, or a locked one they only look at
var _shown := "" ## what stands in the room: car and colour
var _sections: Array[Control] = []


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_room.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_room.visible = false
	_room.fov = 57.0
	_room.car_at = Vector2(-0.14, -0.05) # left of the figures' card, clear of the colours and the strip
	add_child(_room)
	_card = PaperCard.new()
	_card.padding = Vector4(40, 30, 40, 30)
	_card.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_card.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_card.offset_left = -MARGIN.x
	_card.offset_right = -MARGIN.x
	_card.offset_top = MARGIN.y + 84.0
	add_child(_card)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 14)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(col)

	_heading = UITheme.make_label("", UITheme.FONT_TITLE, UITheme.PAGE, UITheme.INK)
	_heading.label_settings.outline_size = 8
	_heading.label_settings.outline_color = Color(0, 0, 0, 0.5)
	add_child(_heading)
	_heading.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_heading.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_heading.offset_left = -60.0
	_heading.offset_right = -60.0
	_heading.offset_top = 40.0
	back_button = InkButton.new()
	back_button.text = "‹  Back"
	back_button.theme_type_variation = &"QuietButton"
	back_button.add_theme_font_size_override("font_size", UITheme.LEAD)
	back_button.position = Vector2(60, 56)
	back_button.size = Vector2(190, 52)
	back_button.press_sound = &"back"
	back_button.pressed.connect(func() -> void: back_requested.emit())
	add_child(back_button)

	var game := UIApi.game()
	_cars.assign(game.CARS)
	car_info = CarInfo.new()
	col.add_child(car_info)
	_sections.append(car_info)

	_race_button = InkButton.new()
	_race_button.theme_type_variation = &"PrimaryButton"
	_race_button.press_sound = &"start"
	_race_button.pressed.connect(_confirm)
	col.add_child(_race_button)

	car_selector = CarSelector.new()
	_at = _car_index()
	car_selector.setup(_cars, _at)
	car_selector.changed.connect(_on_car_picked)
	car_selector.gui_input.connect(func(e: InputEvent) -> void:
		if picking and e.is_action_pressed("ui_accept"):
			car_selector.accept_event()
			_confirm())
	add_child(car_selector)
	# Fixed size (a card per car), centred on the bottom edge.
	car_selector.custom_minimum_size = Vector2(1500, CarSelector.TALL)
	var strip := car_selector.custom_minimum_size
	car_selector.size = strip
	car_selector.anchor_left = 0.5
	car_selector.anchor_right = 0.5
	car_selector.anchor_top = 1.0
	car_selector.anchor_bottom = 1.0
	car_selector.offset_left = -strip.x * 0.5
	car_selector.offset_right = strip.x * 0.5
	car_selector.offset_top = -strip.y - STRIP_MARGIN
	car_selector.offset_bottom = -STRIP_MARGIN
	_sections.append(car_selector)

	_help = UITheme.make_label("", UITheme.FONT_UI, UITheme.CAPTION, UITheme.INK)
	_help.label_settings.outline_size = 6
	_help.label_settings.outline_color = Color(0, 0, 0, 0.6)
	add_child(_help)
	_help.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_help.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 24)
	_sections.append(_help)
	_name_keys()
	visibility_changed.connect(_name_keys)

	# the car's colours, in a row over the strip
	paint_tabs = PaintTabs.new()
	paint_tabs.changed.connect(func(k: int) -> void:
		game.set_setting("car_color", k)
		_stage())
	add_child(paint_tabs)
	var row := PaintTabs.size_for(_cars[0]["paints"].size())
	paint_tabs.anchor_left = 0.5
	paint_tabs.anchor_right = 0.5
	paint_tabs.anchor_top = 1.0
	paint_tabs.anchor_bottom = 1.0
	paint_tabs.offset_left = -row.x * 0.5
	paint_tabs.offset_right = row.x * 0.5
	paint_tabs.offset_bottom = car_selector.offset_top
	paint_tabs.offset_top = paint_tabs.offset_bottom - row.y
	_sections.append(paint_tabs)
	for c: Control in [car_selector, back_button]:
		c.focus_neighbor_left = c.get_path()
		c.focus_neighbor_right = c.get_path()
	car_selector.focus_neighbor_top = car_selector.get_path()
	car_selector.focus_neighbor_bottom = car_selector.get_path()
	back_button.focus_neighbor_bottom = car_selector.get_path()
	game.settings_changed.connect(_sync_car)
	visible = false


## A car chosen elsewhere (a tool, another screen) shows on the strip and the card.
func _sync_car() -> void:
	if not _locked():
		_at = _car_index()
	if visible:
		_stage()
	if _at == car_selector.selected:
		return
	var dir := CarSelector.way(car_selector.selected, _at, _cars.size()) if visible else 0.0
	car_selector.set_selected(_at)
	car_info.show_car(_cars[_at], dir)


func _locked() -> bool:
	return UIApi.game().is_locked(_cars[_at])


func _confirm() -> void:
	if _locked():
		UIApi.ui_sound(&"back")
	else:
		confirmed.emit()


## Stands the car in view, in its colour, in the room.
func _stage() -> void:
	var game := UIApi.game()
	var entry: Dictionary = _cars[_at]
	var tint := int(game.get_setting("car_color"))
	paint_tabs.show_paints(entry["paints"], tint)
	paint_tabs.visible = not _locked()
	_race_button.disabled = _locked()
	var key := "%s %d" % [entry["id"], tint]
	if key == _shown:
		return
	_shown = key
	_room.show_car(entry, game.paint_of(entry, tint).values(), car_selector.nearest())


## The help line, for the controller or the keyboard, whichever there is.
func _name_keys() -> void:
	var turn := "Z / C" if Input.get_connected_joypads().is_empty() else "Right stick"
	_help.text = "Left / right: car    Up / down: cylinders    %s / %s: colour    %s: look round" \
			% [UIApi.shoulder_name(-1), UIApi.shoulder_name(1), turn]


func _process(delta: float) -> void:
	if not visible:
		return
	var push := UIApi.look_round()
	if push != 0.0:
		_room.spin(push * SPIN_STICK * delta)


func _unhandled_input(event: InputEvent) -> void:
	var tint := UIApi.shoulder(event)
	if tint != 0 and paint_tabs.is_visible_in_tree():
		paint_tabs.step(tint)
		get_viewport().set_input_as_handled()


func _close_room() -> void:
	_room.running(false)
	_room.visible = false
	_room.clear()
	_shown = ""
	get_viewport().disable_3d = false


func _on_car_picked(i: int) -> void:
	var dir := CarSelector.way(_at, i, _cars.size())
	_at = i
	car_info.show_car(_cars[i], dir if dir != 0.0 else 1.0)
	if not _locked():
		UIApi.game().set_setting("car_id", str(_cars[i]["id"]))
	_stage()


func _car_index() -> int:
	var id := str(UIApi.game().get_setting("car_id"))
	for i in _cars.size():
		if str(_cars[i]["id"]) == id:
			return i
	return 0


## Washes the card and the strip in and focuses the strip. `delay` lets the screen wipe land first.
func enter(delay: float = 0.0) -> void:
	_close_room()
	visible = true
	modulate.a = 1.0
	_room.face()
	_room.visible = true
	_room.running(true)
	_at = _car_index()
	_stage()
	get_viewport().disable_3d = true
	_heading.text = "Choose the car" if picking else "Garage"
	_race_button.visible = picking
	_race_button.text = go_text
	car_selector.set_selected(_at)
	car_info.show_car(_cars[_at])
	UIMotion.layout_now(self)
	_card.reveal = 0.0
	UIMotion.tween(_card).tween_property(_card, "reveal", 1.0, 0.6).set_delay(delay) \
			.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	var d := delay + 0.12
	for s in _sections:
		UIMotion.rise_in(s, d, 22.0, 0.5)
		d += 0.07
	car_selector.grab_focus()


func leave() -> void:
	get_viewport().disable_3d = false # the menu shows again as the room fades
	var tw := UIMotion.tween(self)
	tw.tween_property(self, "modulate:a", 0.0, 0.22)
	tw.tween_callback(func() -> void:
		visible = false
		modulate.a = 1.0
		_close_room())
	visibility_changed.connect(func() -> void:
		if not visible:
			_close_room(), CONNECT_ONE_SHOT)
