extends Control
## The Radio: a dark grey car stereo of the nineties - ridged face, tape slot, an orange display with its
## equaliser, knobs and square keys. Everything that lights up is the display's amber. Every song of the
## game by name; pick one on the preset keys, or use the transport keys (L1 / R1 or Q / E: previous / next).
## Left / right on VOLUME set the music level. Back returns to the menu and its own song.

signal back_requested

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")

const BODY := Color("2c2e33")
const BODY_DARK := Color("1b1c20")
const BODY_LIGHT := Color("4a4d55")
const BLACK := Color("0b0c0e")
const CHROME := Color("8d9099")
const PRINT := Color("d6d8de") ## lettering painted on the face
const AMBER := Color("ff8a1e") ## every light: display, lamps, key and knob backlight
const AMBER_DIM := Color(1.0, 0.54, 0.12, 0.13)
const BARS := 24
const CELLS := 10
const LCD := Rect2(500, 370, 920, 198)

var _root := Control.new() ## the 1920x1080 design, scaled to the screen
var _face := Control.new()
var _presets: Array[Button] = []
var _keys: Array[Button] = []
var _volume: Button
var _levels := PackedFloat32Array()
var _peaks := PackedFloat32Array() ## the block that hangs above each bar
var _index := 0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var back := ColorRect.new()
	back.color = UITheme.NIGHT
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	_root.size = Vector2(1920, 1080)
	add_child(_root)
	_face.size = _root.size
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_face)
	_root.add_child(_face)
	_levels.resize(BARS)
	_peaks.resize(BARS)

	# transport, then the preset keys (rows of four), then volume and back
	var x := 330.0
	for part: Array in [["<<  PREV", func() -> void: _step(-1)], ["PLAY", func() -> void: _play(_index)],
			["STOP", func() -> void: _sound().radio_stop()], ["NEXT  >>", func() -> void: _step(1)]]:
		_keys.append(_key(str(part[0]), Rect2(x, 590, 230, 72), part[1]))
		x += 244.0
	_volume = _key("", Rect2(1320, 590, 270, 72), Callable())
	_volume.gui_input.connect(_on_volume_input)
	var songs: Array = _sound().SONGS
	for i in songs.size():
		var key := _key("%d   %s" % [i + 1, str(songs[i][1]).to_upper()],
				Rect2(330 + (i % 4) * 318, 700 + (i / 4) * 92, 306, 78), _play.bind(i))
		key.add_theme_font_size_override("font_size", 20)
		key.alignment = HORIZONTAL_ALIGNMENT_LEFT
		_presets.append(key)
	var back_b := InkButton.new()
	back_b.text = "‹  Back"
	back_b.theme_type_variation = &"QuietButton"
	back_b.position = Vector2(60, 56)
	back_b.size = Vector2(190, 52)
	back_b.press_sound = &"back"
	back_b.pressed.connect(func() -> void: back_requested.emit())
	_root.add_child(back_b)
	_keys.append(back_b)
	_link()
	resized.connect(_fit)
	_fit()
	visible = false
	set_process(false)


func _key(text: String, rect: Rect2, pressed: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = rect.position
	b.size = rect.size
	var normal := StyleBoxFlat.new()
	normal.bg_color = BODY_DARK
	normal.set_corner_radius_all(10)
	normal.border_color = BLACK
	normal.set_border_width_all(3)
	normal.border_width_bottom = 9 # the key stands proud of the face
	normal.content_margin_left = 22
	var lit: StyleBoxFlat = normal.duplicate()
	lit.bg_color = AMBER
	lit.border_color = AMBER.darkened(0.6)
	lit.border_width_bottom = 4 # pushed in
	b.add_theme_stylebox_override("normal", normal)
	for st in ["hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(st, lit)
	b.add_theme_stylebox_override("focus", lit)
	b.add_theme_color_override("font_color", AMBER)
	for c in ["font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(c, BLACK)
	b.add_theme_font_override("font", UITheme.FONT_TITLE)
	b.add_theme_font_size_override("font_size", 28)
	b.set_meta(&"no_focus_ring", true)
	b.mouse_entered.connect(b.grab_focus)
	b.focus_entered.connect(func() -> void: UIApi.ui_sound(&"hover"))
	if pressed.is_valid():
		b.pressed.connect(pressed)
	_root.add_child(b)
	return b


func _link() -> void:
	var top: Array = [_keys[0], _keys[1], _keys[2], _keys[3], _volume]
	var back_b := _keys[4]
	for i in top.size():
		var c: Button = top[i]
		c.focus_neighbor_left = (top[maxi(i - 1, 0)] as Button).get_path()
		c.focus_neighbor_right = (top[mini(i + 1, top.size() - 1)] as Button).get_path()
		c.focus_neighbor_top = back_b.get_path()
		c.focus_neighbor_bottom = _presets[mini(i * 4 / 5, 3)].get_path()
	for i in _presets.size():
		var p := _presets[i]
		p.focus_neighbor_left = _presets[i - 1 if i % 4 > 0 else i].get_path()
		p.focus_neighbor_right = _presets[i + 1 if i % 4 < 3 and i + 1 < _presets.size() else i].get_path()
		p.focus_neighbor_top = _presets[i - 4].get_path() if i >= 4 else (_keys[i]).get_path()
		p.focus_neighbor_bottom = _presets[mini(i + 4, _presets.size() - 1)].get_path() if i / 4 < (_presets.size() - 1) / 4 else p.get_path()
	back_b.focus_neighbor_bottom = (_keys[0] as Button).get_path()
	back_b.focus_neighbor_right = (_keys[0] as Button).get_path()


func _fit() -> void:
	UIApi.fit(_root, size)


func _sound() -> Node:
	return get_node(^"/root/Sound")


func open() -> void:
	visible = true
	set_process(true)
	get_viewport().disable_3d = true
	_index = maxi(_sound().song_index(), 0)
	_presets[_index].grab_focus()


func close() -> void:
	if not visible:
		return
	visible = false
	set_process(false)
	get_viewport().disable_3d = false
	_sound().radio_close()


func _play(i: int) -> void:
	_index = i
	UIApi.ui_sound(&"click")
	_sound().radio_play(i)


func _step(dir: int) -> void:
	_play(wrapi(_index + dir, 0, _presets.size()))


func _on_volume_input(event: InputEvent) -> void:
	var step := 0.0
	if event.is_action_pressed("ui_left", true):
		step = -0.1
	elif event.is_action_pressed("ui_right", true):
		step = 0.1
	if step != 0.0:
		var game := UIApi.game()
		game.set_setting("music_volume", clampf(snappedf(float(game.get_setting("music_volume")) + step, 0.1), 0.0, 1.0))
		UIApi.ui_sound(&"toggle")
		_volume.accept_event()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	var step := UIApi.shoulder(event)
	if step != 0:
		_step(step)
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	var heights: PackedFloat32Array = _sound().spectrum(BARS)
	for i in BARS:
		_levels[i] = maxf(heights[i], _levels[i] - delta * 1.8)
		_peaks[i] = maxf(_levels[i], _peaks[i] - delta * 0.35)
	_volume.text = "‹  VOL %d  ›" % roundi(float(UIApi.game().get_setting("music_volume")) * 10.0)
	_face.queue_redraw()


func _text(at: Vector2, text: String, size_px: int, color: Color, align: float = 0.0) -> void:
	var f: Font = UITheme.FONT_TITLE
	if align > 0.0:
		at.x -= f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x * align
	_face.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, color)


func _box(rect: Rect2, color: Color, round_px: int, border: Color = Color(0, 0, 0, 0), width: int = 0) -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	UITheme.cut(sb, round_px, 0.0)
	sb.border_color = border
	sb.set_border_width_all(width)
	_face.draw_style_box(sb, rect)


static func _clock(t: float) -> String:
	return "%d:%02d" % [int(t) / 60, int(t) % 60]


## A turned knob: ribbed grey ring, dark cap and a lit pointer at `turn` radians.
func _knob(at: Vector2, r: float, turn: float, label: String) -> void:
	_face.draw_circle(at + Vector2(0, 8), r + 8.0, Color(0, 0, 0, 0.5))
	_face.draw_circle(at, r + 8.0, BLACK)
	_face.draw_circle(at, r, BODY_LIGHT)
	for k in 48:
		var d := Vector2.from_angle(TAU * k / 48.0 + turn)
		_face.draw_line(at + d * r * 0.8, at + d * r, BODY_DARK, 3.0, true)
	_face.draw_circle(at, r * 0.7, BODY_DARK)
	_face.draw_arc(at, r * 0.7, 0, TAU, 48, CHROME, 2.0, true)
	var tip := Vector2.from_angle(turn - PI * 0.5)
	_face.draw_line(at + tip * r * 0.2, at + tip * r * 0.66, AMBER, r * 0.095, true)
	for k in 11:
		var mark := (k - 5) * 0.46
		var d := Vector2.from_angle(-PI * 0.5 + mark)
		_face.draw_line(at + d * (r + 16.0), at + d * (r + 26.0), AMBER if mark <= turn + 0.01 else AMBER_DIM, 3.0, true)
	_text(at + Vector2(0, r * 1.6 + 15.0), label, 22, AMBER, 0.5)


## A lamp behind a small window: `on` or only its dim glass.
func _lamp(rect: Rect2, on: bool) -> void:
	_box(rect.grow(2), BLACK, 3)
	_face.draw_rect(rect, AMBER if on else AMBER.darkened(0.8))


func _draw_face() -> void:
	_text(Vector2(1860, 105), "Radio", UITheme.PAGE, UITheme.INK, 1.0) # top right, like every menu's
	# the dashboard's opening, the unit's frame and its face
	_box(Rect2(150, 176, 1620, 760), BLACK, 40)
	_box(Rect2(166, 190, 1588, 732), BODY, 30, BODY_LIGHT, 4)
	for at: Vector2 in [Vector2(196, 220), Vector2(1724, 220), Vector2(196, 892), Vector2(1724, 892)]:
		_face.draw_circle(at, 11.0, BLACK)
		_face.draw_circle(at, 8.0, CHROME)
		_face.draw_line(at + Vector2(-5, -5), at + Vector2(5, 5), BODY_DARK, 3.0)
	_face.draw_rect(Rect2(200, 196, 1520, 2), Color(1, 1, 1, 0.12)) # light along the top edge
	for x: float in [198.0, 1722.0]: # the holes for the keys that pull the unit out
		for y: float in [510.0, 550.0]:
			_box(Rect2(x - 6, y, 12, 26), BLACK, 4, BODY_LIGHT, 1)
	# the ridged top panel with the maker's name
	for k in 7:
		var y := 212.0 + k * 17.0
		_face.draw_rect(Rect2(230, y, 1460, 9), BODY_DARK)
		_face.draw_rect(Rect2(230, y + 9, 1460, 3), BODY_LIGHT)
	_box(Rect2(250, 236, 190, 58), BODY, 8)
	_text(Vector2(345, 278), "FF 1000", 34, PRINT, 0.5)
	_box(Rect2(680, 236, 560, 58), BODY, 8)
	_text(Vector2(960, 275), "AM / FM  PLL  DIGITAL STEREO", 26, PRINT, 0.5)
	_box(Rect2(1370, 236, 300, 58), BODY, 8)
	_text(Vector2(1520, 278), "FEBBRE FARINA", 30, UITheme.RED, 0.5)
	var sound := _sound()
	var songs: Array = sound.SONGS
	var playing: int = sound.song_index()
	var shown := playing if playing >= 0 else _index
	# the tape slot
	_box(Rect2(520, 326, 880, 30), BLACK, 8, BODY_LIGHT, 2)
	_box(Rect2(532, 330, 856, 15), BODY_DARK, 4) # its spring door, with the finger notch
	_box(Rect2(900, 338, 120, 10), BLACK, 4)
	_text(Vector2(548, 344), "AUTO REVERSE", 13, CHROME)
	_text(Vector2(1372, 344), "METAL / CrO2", 13, CHROME, 1.0)
	_box(Rect2(456, 326, 48, 30), BLACK, 6) # eject
	_box(Rect2(458, 328, 44, 24), BODY_LIGHT, 5)
	_face.draw_colored_polygon(PackedVector2Array([Vector2(480, 332), Vector2(489, 341), Vector2(471, 341)]), AMBER)
	_face.draw_rect(Rect2(471, 344, 18, 3), AMBER)
	_lamp(Rect2(1424, 336, 34, 10), playing >= 0)
	# the display: station, song, time and an equaliser of little amber blocks
	_box(LCD.grow(10), BLACK, 18, BODY_LIGHT, 2)
	_box(LCD, Color("1a0d04"), 10)
	_text(LCD.position + Vector2(28, 52), "CH %d" % (shown + 1), 40, AMBER)
	_text(LCD.position + Vector2(150, 52), str(songs[shown][1]).to_upper(), 40, AMBER)
	_text(Vector2(LCD.end.x - 28, LCD.position.y + 52), _clock(sound.music_position()) if playing >= 0 else "-:--", 40, AMBER, 1.0)
	var lit_words := AMBER if playing >= 0 else AMBER_DIM
	_text(LCD.position + Vector2(28, 82), "STEREO", 18, lit_words)
	_text(LCD.position + Vector2(150, 82), "LOUD", 18, lit_words)
	_text(LCD.position + Vector2(240, 82), "EQ", 18, lit_words)
	_text(LCD.position + Vector2(300, 82), "STANDBY", 18, AMBER if playing < 0 else AMBER_DIM)
	_text(LCD.position + Vector2(590, 82), "FM %.1f MHz" % (88.5 + shown * 2.4), 18, AMBER, 0.5)
	_text(Vector2(LCD.end.x - 28, LCD.position.y + 82), "%d BPM" % int(songs[shown][2]), 18, AMBER, 1.0)
	var wide := (LCD.size.x - 56.0) / BARS
	for i in BARS:
		var lit := int(round(clampf(_levels[i], 0.0, 1.0) * CELLS))
		var peak := int(round(clampf(_peaks[i], 0.0, 1.0) * CELLS)) - 1
		for k in CELLS:
			_face.draw_rect(Rect2(LCD.position.x + 28.0 + i * wide, LCD.end.y - 18.0 - k * 9.0, wide - 6.0, 6.0),
					AMBER if k < lit or k == peak else AMBER_DIM)
	_face.draw_colored_polygon(PackedVector2Array([LCD.position + Vector2(560, 0), LCD.position + Vector2(760, 0),
			LCD.position + Vector2(640, LCD.size.y), LCD.position + Vector2(440, LCD.size.y)]), Color(1, 1, 1, 0.025)) # glass
	# a lamp over each preset key: lit on the song that plays
	for i in _presets.size():
		_lamp(Rect2(_presets[i].position + Vector2(133, -9), Vector2(40, 4)), i == playing)
	var volume := float(UIApi.game().get_setting("music_volume"))
	_knob(Vector2(340, 432), 74.0, (volume - 0.5) * 4.6, "VOLUME")
	_knob(Vector2(1580, 432), 74.0, (shown - (songs.size() - 1) * 0.5) * 0.7, "SEEK")
	_knob(Vector2(250, 645), 30.0, 0.46, "BASS")
	_knob(Vector2(250, 775), 30.0, 0.92, "TREBLE")
	_knob(Vector2(1670, 645), 30.0, 0.0, "BALANCE")
	_knob(Vector2(1670, 775), 30.0, 0.0, "FADER")
	_text(Vector2(330, 902), "HIGH POWER  45W x 4", 18, CHROME)
	_text(Vector2(960, 902), "CD CHANGER CONTROL", 18, CHROME, 0.5)
	_text(Vector2(1590, 902), "MADE IN ITALY", 18, CHROME, 1.0)
