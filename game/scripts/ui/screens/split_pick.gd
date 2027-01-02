extends Control
## Car choice for two to four, split like the race: each half its player's own workshop
## (widgets/garage_view), the car chosen by their own controls. The race starts once both are ready.
##
## Controls: with a pad for everyone each has one; short of pads player 1 uses the keyboard (A / D,
## Space) and one more player the arrows and Enter (Game.player_sources). Left / right
## chooses the car, up / down (W / S for player 1) the engine row, L1 / R1 (Q / E for player 1,
## comma / full stop for the arrows) the colour, A confirms, B steps back, the right stick walks the
## camera round that player's workshop.

signal confirmed
signal back_requested

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const CarInfo := preload("res://scripts/ui/widgets/car_info.gd")
const PaintTabs := preload("res://scripts/ui/widgets/paint_tabs.gd")
const CarSelector := preload("res://scripts/ui/widgets/car_selector.gd")
const GarageView := preload("res://scripts/ui/widgets/garage_view.gd")

const KEYS := ["car_id", "car2_id", "car3_id", "car4_id"]
const COLOR_KEYS := ["car_color", "car2_color", "car3_color", "car4_color"]
const SPIN_STICK := 2.0
const DEAD := 0.2

var players := 2 ## set before open()
var _rooms: Array[GarageView] = []
var _index := [0, 0, 0, 0]
var _colour := [0, 0, 0, 0]
var _ready_flags := [false, false, false, false]
var _spare: Control ## the empty quarter with three
var _overlay: Array[Control] = []
var _strips: Array = [] ## each player's carousel
var _tabs: Array = [] ## and the colours of the car on it
var _stick_held := [false, false, false, false]
var _stick_held_y := [false, false, false, false]
var _panel := StyleBoxFlat.new()
var _plate := UITheme.plate()
var _go := -1.0
var _frame := 0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.bg_color = UITheme.PANEL
	UITheme.cut(_panel, 20, 0.0)
	var back := ColorRect.new()
	back.color = UITheme.NIGHT
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var row := GridContainer.new()
	row.columns = 2
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.add_theme_constant_override("h_separation", 6)
	row.add_theme_constant_override("v_separation", 6)
	add_child(row)
	for i in 4:
		var box := GarageView.new(i % 2)
		box.detail = 0.3
		box.fov = 56.0
		box.car_at = Vector2(0.0, -0.1) # high: the carousel and figures are below
		box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		box.size_flags_vertical = Control.SIZE_EXPAND_FILL
		row.add_child(box)
		_rooms.append(box)
		var over := Control.new()
		over.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		over.mouse_filter = Control.MOUSE_FILTER_IGNORE
		over.draw.connect(_draw_half.bind(over, i))
		box.add_child(over)
		_overlay.append(over)
		var strip := CarSelector.new()
		strip.passive = true
		strip.setup(UIApi.game().CARS, 0)
		box.add_child(strip)
		_strips.append(strip)
		var tabs := PaintTabs.new()
		tabs.passive = true
		box.add_child(tabs)
		_tabs.append(tabs)
	_spare = Control.new()
	_spare.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_spare.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_spare.draw.connect(func() -> void:
		_text(_spare, _spare.size * 0.5, "FEBBRE FARINA", UITheme.PAGE, UITheme.RED, true))
	row.add_child(_spare)
	visible = false


## Shows the screen with each player's last car.
func open() -> void:
	var game := UIApi.game()
	_spare.visible = players == 3
	_ready_flags = [false, false, false, false]
	for i in 4:
		_rooms[i].visible = i < players
	for i in players:
		_rooms[i].clear()
		_rooms[i].face()
		# a quarter is short: the car stands higher, clear of the carousel
		_rooms[i].car_at.y = -0.1 if players == 2 else -0.2
		_rooms[i]._aim.call_deferred()
		var id := str(game.get_setting(KEYS[i]))
		for k in game.CARS.size():
			if str(game.CARS[k]["id"]) == id:
				_index[i] = k
		_colour[i] = int(game.get_setting(COLOR_KEYS[i]))
		_strips[i].setup(game.CARS, _index[i])
		_show(i)
		_rooms[i].running(true)
	_go = -1.0
	visible = true
	get_viewport().disable_3d = true


func close() -> void:
	if not visible:
		return
	visible = false
	get_viewport().disable_3d = false
	for i in 4:
		_rooms[i].running(false)
		_rooms[i].clear()


func _show(i: int) -> void:
	var game := UIApi.game()
	var entry: Dictionary = game.CARS[_index[i]]
	_strips[i].set_selected(_index[i])
	_rooms[i].show_car(entry, game.paint_of(entry, _colour[i]).values(), _strips[i].nearest())
	_tabs[i].show_paints(entry["paints"], _colour[i])
	_tabs[i].visible = not _locked(i)
	_overlay[i].queue_redraw()


func _process(delta: float) -> void:
	if not visible:
		return
	# the rooms take turns: half of them are drawn each frame
	_frame += 1
	var game := UIApi.game()
	for i in players:
		_rooms[i].view.render_target_update_mode = SubViewport.UPDATE_ONCE if (_frame + i) % 2 == 0 \
				else SubViewport.UPDATE_DISABLED
	for i in players:
		var pad := _pad_of(i)
		var stick := Input.get_joy_axis(pad, JOY_AXIS_RIGHT_X) if pad >= 0 else 0.0
		if absf(stick) > DEAD:
			_rooms[i].spin(stick * SPIN_STICK * delta)
		_overlay[i].queue_redraw()
		# the carousels sit above the figures, smaller in a quarter
		var s := 1.0 if players == 2 else 0.6
		var half: Vector2 = _overlay[i].size
		_strips[i].position = Vector2(20, half.y - (200.0 + CarSelector.TALL) * s)
		_strips[i].size = Vector2(half.x - 40, CarSelector.TALL * s)
		_tabs[i].size = PaintTabs.size_for(game.CARS[_index[i]]["paints"].size()) * s
		_tabs[i].position = Vector2((half.x - _tabs[i].size.x) * 0.5, _strips[i].position.y - _tabs[i].size.y)
	if _go >= 0.0:
		_go -= delta
		if _go < 0.0:
			_keep_cars()
			confirmed.emit()


## The cars as chosen, whether the race starts or the players go back to the tracks.
func _keep_cars() -> void:
	var game := UIApi.game()
	for i in players:
		if not _locked(i):
			game.set_setting(KEYS[i], str(game.CARS[_index[i]]["id"]))


## Whether player `i` is looking at a car that is not open yet.
func _locked(i: int) -> bool:
	return UIApi.game().is_locked(UIApi.game().CARS[_index[i]])


## Player `i`'s gamepad, or a negative number (keyboard, arrows, nothing).
func _pad_of(i: int) -> int:
	return UIApi.game().player_sources(players)[i]


func _input(event: InputEvent) -> void:
	if not visible:
		return
	var who := -1
	var step := 0
	var row := 0
	var tint := 0
	var ok := false
	var back := false
	if event is InputEventKey:
		get_viewport().set_input_as_handled()
		if not event.pressed or event.echo:
			return
		# the arrows belong to whoever has no pad (player 2's, when everyone has one and there are two)
		var sources: Array = UIApi.game().player_sources(players)
		var arrows: int = sources.find(-2) if -2 in sources else (1 if players == 2 else -1)
		match event.physical_keycode:
			KEY_A: who = 0; step = -1
			KEY_D: who = 0; step = 1
			KEY_W: who = 0; row = -1
			KEY_S: who = 0; row = 1
			KEY_Q: who = 0; tint = -1
			KEY_E: who = 0; tint = 1
			KEY_UP: who = arrows; row = -1
			KEY_DOWN: who = arrows; row = 1
			KEY_COMMA: who = arrows; tint = -1
			KEY_PERIOD: who = arrows; tint = 1
			KEY_SPACE: who = 0; ok = true
			KEY_LEFT: who = arrows; step = -1
			KEY_RIGHT: who = arrows; step = 1
			KEY_ENTER, KEY_KP_ENTER, KEY_CTRL: who = arrows; ok = true
			KEY_ESCAPE, KEY_BACKSPACE: back = true
	elif event is InputEventJoypadButton or event is InputEventJoypadMotion:
		get_viewport().set_input_as_handled()
		for i in players:
			if _pad_of(i) == event.device:
				who = i
		if who < 0:
			return
		if event is InputEventJoypadMotion:
			if event.axis == JOY_AXIS_LEFT_Y:
				if absf(event.axis_value) < 0.35:
					_stick_held_y[who] = false
				elif absf(event.axis_value) > 0.6 and not _stick_held_y[who]:
					_stick_held_y[who] = true
					row = int(signf(event.axis_value))
			elif event.axis != JOY_AXIS_LEFT_X:
				return
			elif absf(event.axis_value) < 0.35:
				_stick_held[who] = false
			elif absf(event.axis_value) > 0.6 and not _stick_held[who]:
				_stick_held[who] = true
				step = int(signf(event.axis_value))
		elif event.pressed:
			match event.button_index:
				JOY_BUTTON_DPAD_LEFT: step = -1
				JOY_BUTTON_DPAD_RIGHT: step = 1
				JOY_BUTTON_DPAD_UP: row = -1
				JOY_BUTTON_DPAD_DOWN: row = 1
				JOY_BUTTON_LEFT_SHOULDER: tint = -1
				JOY_BUTTON_RIGHT_SHOULDER: tint = 1
				JOY_BUTTON_A, JOY_BUTTON_START: ok = true
				JOY_BUTTON_B:
					if _ready_flags[who]:
						ok = true
					else:
						back = true
	if back:
		UIApi.ui_sound(&"back")
		_keep_cars()
		back_requested.emit()
		return
	if who < 0:
		return
	var game := UIApi.game()
	if (step != 0 or row != 0) and not _ready_flags[who]:
		if step != 0:
			_strips[who].step(step)
		else:
			_strips[who].change_row(row)
		_index[who] = _strips[who].selected
		_show(who)
	if tint != 0 and not _ready_flags[who] and not _locked(who):
		_tabs[who].step(tint)
		_colour[who] = _tabs[who].selected
		game.set_setting(COLOR_KEYS[who], _colour[who])
		_show(who)
	if ok and _locked(who):
		UIApi.ui_sound(&"back")
	elif ok:
		_ready_flags[who] = not _ready_flags[who]
		UIApi.ui_sound(&"start" if _ready_flags[who] else &"back")
		# a short beat so both see READY before the race loads
		_go = 0.7 if _ready_flags.slice(0, players).all(func(r: bool) -> bool: return r) else -1.0


func _text(on: Control, at: Vector2, text: String, size_px: int, color: Color = UITheme.INK, centred := false) -> void:
	var f: Font = UITheme.FONT_TITLE
	if centred:
		at.x -= f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x * 0.5
	on.draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 8, Color(0, 0, 0, 0.7))
	on.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, color)


func _draw_half(over: Control, i: int) -> void:
	var game := UIApi.game()
	var car: Dictionary = game.CARS[_index[i]]
	# quarters are half the size: the same layout, drawn smaller
	var s := 1.0 if players == 2 else 0.6
	over.draw_set_transform(Vector2.ZERO, 0.0, Vector2(s, s))
	var w := over.size.x / s
	var h := over.size.y / s
	over.draw_style_box(_plate, Rect2(40, 28, 250, 66))
	_text(over, Vector2(165, 77), "PLAYER %d" % (i + 1), UITheme.TITLE, UITheme.RED, true)
	over.draw_style_box(_panel, Rect2(28, h - 188, w - 56, 168))
	var locked: String = game.lock_text(car)
	var stats: Dictionary = car.get("stats", {}) if locked == "" else {}
	for k in CarInfo.STATS.size():
		var y := h - 176 + k * 26
		_text(over, Vector2(60, y + 15), str(CarInfo.STATS[k][1]), UITheme.CAPTION)
		CarInfo.bar(over, Rect2(220, y + 2, w - 280, 12), float(stats.get(CarInfo.STATS[k][0], 0.0)), UITheme.RED)
	var pad := _pad_of(i)
	var help := "D-pad: car    L1 / R1: colour    A: ready" if pad >= 0 \
			else ("WASD: car    Q / E: colour    Space: ready" if pad == -1 else "Arrows: car    , / .: colour    Enter: ready")
	_text(over, Vector2(w * 0.5, h - 44), "%s  ·  %s" % [car.get("drive", "") if locked == "" else locked, help], UITheme.CAPTION, Color(UITheme.INK, 0.75), true)
	if _ready_flags[i]:
		over.draw_style_box(_panel, Rect2(w * 0.5 - 20, 86, 220, 66))
		_text(over, Vector2(w * 0.5 + 90, 134), "READY!", UITheme.TITLE, UITheme.RED, true)
