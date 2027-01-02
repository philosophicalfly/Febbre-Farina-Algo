extends Control
## The only way to pick a car, everywhere: one endless carousel per engine, slowest car first. The chosen car stands in
## the middle, the others slide past it on either side. Only the chosen row is shown: the edges of the
## rows above and below fade away, and the arrows by its name say which way there are more. Focused:
## left / right turns the row, up / down changes row (past the first or last row the press moves the
## focus on). Where players share the screen it takes no focus and is turned by code (`step`,
## `change_row`). A locked car can be turned to as well, under its padlock: whoever asks for the car decides.

signal changed(index: int)

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")

const THUMB_DIR := "res://assets/ui/cars/"
const CARD := Vector2(236, 156)
const THUMB := Vector2(203, 98)
const STEP := 246.0
const ROW_NAMES := {"i5": "5 CYL", "v6": "6 CYL", "v8": "8 CYL", "v12": "12+ CYL"}
const GAP := 8.0
const TAB := Vector2(100, 38) ## a tab of the engine switch
const PEEK := 50.0 ## what is left above and below the row, where the next ones fade away
const TALL := CARD.y + PEEK * 2.0
const FADE := preload("res://shaders/ui/edge_fade.gdshader")

var selected := 0 ## index in the list given to setup
var passive := false ## display only: no focus, no pointer

var _cars: Array = []
var _textures: Array = []
var _rows: Array[PackedInt32Array] = [] ## car indices, a row per engine
var _row := 0
var _target := PackedInt32Array() ## per row, unwrapped: keeps counting round and round
var _pos := PackedFloat32Array()
var _view := 0.0 ## the row in view, sliding to _row
var _card := StyleBoxFlat.new()
var _rim := StyleBoxFlat.new()
var _tab := StyleBoxFlat.new()


## -1, 0 or 1: which way round is shorter from car `from` to car `to` of `count`.
static func way(from: int, to: int, count: int) -> float:
	var d := posmod(to - from, maxi(count, 1))
	return 0.0 if d == 0 else (1.0 if d * 2 <= count else -1.0)


func setup(cars: Array, index: int) -> void:
	_cars = cars
	_textures.clear()
	_rows.clear()
	var engines: Array[String] = []
	for i in cars.size():
		var car: Dictionary = cars[i]
		var path := "%s%s.png" % [THUMB_DIR, car.get("id", "")]
		_textures.append(load(path) if ResourceLoader.exists(path) else null)
		var engine := str(car.get("engine", ""))
		if not engines.has(engine):
			engines.append(engine)
			_rows.append(PackedInt32Array())
		_rows[engines.find(engine)].append(i)
	for r in _rows.size():
		var row := Array(_rows[r])
		row.sort_custom(func(a: int, b: int) -> bool: return [cars[a]["top"], cars[a]["accel"]] < [cars[b]["top"], cars[b]["accel"]])
		_rows[r] = PackedInt32Array(row)
	_target.resize(_rows.size())
	_target.fill(0)
	_pos.resize(_rows.size())
	_pos.fill(0.0)
	selected = 0
	set_selected(index)
	_snap()
	queue_redraw()


func _init() -> void:
	custom_minimum_size = Vector2(1100, TALL)
	UITheme.cut(_card, 18, 0.0)
	UITheme.cut(_tab, 6)
	_rim.draw_center = false
	_rim.set_border_width_all(UITheme.FOCUS_LINE)
	UITheme.cut(_rim, 22, 0.0)
	clip_contents = true
	var fade := ShaderMaterial.new()
	fade.shader = FADE
	material = fade


func _ready() -> void:
	if passive:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2.ZERO
	else:
		focus_mode = Control.FOCUS_ALL
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	set_meta(&"no_focus_ring", true)


## Turns to car `i` the short way round, without emitting.
func set_selected(i: int) -> void:
	if _cars.is_empty():
		return
	selected = posmod(i, _cars.size())
	for r in _rows.size():
		var at := _rows[r].find(selected)
		if at >= 0:
			_row = r
			var n := _rows[r].size()
			var d := posmod(at - _target[r], n)
			_target[r] += d if d * 2 <= n else d - n
	if not is_visible_in_tree():
		_snap()


## One place round the chosen row, as the player asks.
func step(dir: int) -> void:
	if not _rows.is_empty():
		_pick(_row, dir)


## The row above (-1) or below (+1); false when there is none.
func change_row(dir: int) -> bool:
	if _row + dir < 0 or _row + dir >= _rows.size():
		return false
	_pick(_row + dir, 0)
	return true


## Every other car, the soonest reached first: this row either way, then the other rows from where they stand.
func nearest() -> Array:
	var out: Array = []
	var row := _rows[_row]
	for k in range(1, row.size()):
		out.append(row[posmod(_target[_row] + (k + 1) / 2 * (1 if k % 2 else -1), row.size())])
	for r in _rows.size():
		for k in _rows[r].size() if r != _row else 0:
			out.append(_rows[r][posmod(_target[r] + k, _rows[r].size())])
	return out.map(func(i: int) -> Dictionary: return _cars[i])


## Chooses row `r`, turned `turn` places.
func _pick(r: int, turn: int) -> void:
	_row = r
	_target[r] += turn
	selected = _rows[r][posmod(_target[r], _rows[r].size())]
	UIApi.ui_sound(&"toggle")
	changed.emit(selected)


func _snap() -> void:
	for r in _rows.size():
		_pos[r] = _target[r]
	_view = _row


func _gui_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_up", true):
		if change_row(-1):
			accept_event()
	elif event.is_action_pressed("ui_down", true):
		if change_row(1):
			accept_event()
	elif event.is_action_pressed("ui_left", true):
		step(-1)
		accept_event()
	elif event.is_action_pressed("ui_right", true):
		step(1)
		accept_event()
	elif event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
			grab_focus()
			var s := _scale()
			var off := mb.position.y - size.y * 0.5
			if absf(off) > CARD.y * s * 0.5 or mb.position.x < TAB.x * s:
				change_row(int(signf(off)))
			else:
				var turn := roundi((mb.position.x - size.x * 0.5) / (STEP * s))
				if turn != 0:
					_pick(_row, turn)
			accept_event()


func _scale() -> float:
	return minf(size.y / TALL, clampf(size.x / 800.0, 0.3, 1.0))


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	var d := minf(UIMotion.real_delta(delta), 0.05)
	for r in _rows.size():
		_pos[r] = lerpf(_pos[r], float(_target[r]), UIMotion.damp(9.0, d))
		if absf(_pos[r] - _target[r]) < 0.001:
			_pos[r] = _target[r]
	_view = lerpf(_view, float(_row), UIMotion.damp(12.0, d))
	queue_redraw()


func _draw() -> void:
	var s := _scale()
	if s < 0.1: # not laid out yet
		return
	var fade := material as ShaderMaterial
	fade.set_shader_parameter("height", size.y)
	fade.set_shader_parameter("edge", (size.y - CARD.y * s) * 0.5)
	for r in _rows.size():
		if absf(r - _view) < 1.5:
			_draw_row(r, size.y * 0.5 + (r - _view) * (CARD.y + GAP) * s, s)
	_draw_switch(s)


## The engine switch at the left end: a tab a row, the chosen one red, between an up and a down key.
## The key that leads somewhere nods.
func _draw_switch(s: float) -> void:
	# no draw_set_transform: the edge fade reads the heights as they are drawn
	var mid := size.y * 0.5
	var wide := TAB.x * s
	var tall := TAB.y * s
	var top := mid - _rows.size() * tall * 0.5
	var px := int(20.0 * s)
	for r in _rows.size():
		var tab := Rect2(6.0, top + r * tall + 2.0, wide, tall - 4.0)
		_tab.bg_color = UITheme.RED if r == _row else UITheme.PANEL
		draw_style_box(_tab, tab)
		var label := str(ROW_NAMES.get(_cars[_rows[r][0]].get("engine", ""), ""))
		draw_string(UITheme.FONT_TITLE, Vector2(tab.position.x, tab.get_center().y + px * 0.35), label, HORIZONTAL_ALIGNMENT_CENTER, wide, px,
				Color(UITheme.INK, 1.0 if r == _row else 0.6))
	var nod := 3.0 * absf(sin(Time.get_ticks_msec() * 0.004))
	for dir: int in [-1, 1]:
		var there := _row + dir >= 0 and _row + dir < _rows.size()
		var middle := Vector2(6.0 + wide * 0.5, mid + dir * (mid - top + (18.0 + (nod if there else 0.0)) * s))
		_tab.bg_color = Color(Color.WHITE, 1.0 if there else 0.2)
		draw_style_box(_tab, Rect2(middle - Vector2(24, 13) * s, Vector2(48, 26) * s))
		draw_colored_polygon(PackedVector2Array([middle + Vector2(0, dir * 7) * s, middle + Vector2(-9, -dir * 6) * s,
				middle + Vector2(9, -dir * 6) * s]), UITheme.PAPER)


## Row `r` centred on height `mid`, its cards at scale `s`.
func _draw_row(r: int, mid: float, s: float) -> void:
	var centre := size.x * 0.5
	var reach := int(ceil(centre / (STEP * s))) + 1
	var around := roundi(_pos[r])
	for k in range(around - reach, around + reach + 1):
		var off := k - _pos[r]
		var grow := 1.0 - clampf(absf(off), 0.0, 1.0)
		var sc := s * (0.82 + 0.18 * grow)
		var x := centre + off * STEP * s
		# gone by the time it reaches the engine switch, and as far from the other end
		var clear := centre - absf(x - centre) - CARD.x * sc * 0.5 - TAB.x * s
		var alpha := clampf(1.0 + clear / (CARD.x * sc * 0.25), 0.0, 1.0)
		alpha *= lerpf(0.72, 1.0, grow)
		if alpha <= 0.01:
			continue
		var i := _rows[r][posmod(k, _rows[r].size())]
		var box := Rect2(Vector2(x, mid) - CARD * sc * 0.5, CARD * sc)
		_card.bg_color = Color(UITheme.PANEL, UITheme.PANEL.a * alpha)
		draw_style_box(_card, box)
		var tex: Texture2D = _textures[i]
		var missing: int = UIApi.game().gems_missing(_cars[i])
		if tex != null:
			var area: Vector2 = THUMB * sc
			var fit := tex.get_size() * minf(area.x / tex.get_width(), area.y / tex.get_height())
			draw_texture_rect(tex, Rect2(box.position + Vector2((box.size.x - fit.x) * 0.5, 12.0 * sc + (area.y - fit.y) * 0.5), fit),
					false, Color(1, 1, 1, alpha * (1.0 if missing == 0 else 0.3)))
		if missing > 0:
			_draw_lock(Vector2(x, box.position.y + 60.0 * sc), sc, alpha, missing)
		var font: Font = UITheme.FONT_TITLE
		var name_text := str(_cars[i].get("name", ""))
		var px := int(26 * sc)
		while px > 8 and font.get_string_size(name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > box.size.x - 30.0 * sc:
			px -= 1
		var wide := font.get_string_size(name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		draw_string(font, Vector2(x - wide * 0.5, box.end.y - 18.0 * sc), name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, px,
				Color(UITheme.INK, alpha))
		if r == _row and grow > 0.01:
			_rim.border_color = Color(UITheme.RED, grow * (1.0 if passive or has_focus() else 0.5))
			draw_style_box(_rim, box.grow(5.0))


## A padlock round `at`, and the amethysts still missing beside it.
func _draw_lock(at: Vector2, s: float, alpha: float, missing: int) -> void:
	var ink := Color(UITheme.INK, alpha)
	var lock := at - Vector2(38, 0) * s
	draw_arc(lock - Vector2(0, 8) * s, 12.0 * s, PI, TAU, 12, ink, 6.0 * s)
	draw_rect(Rect2(lock + Vector2(-19, -8) * s, Vector2(38, 30) * s), ink)
	draw_circle(lock + Vector2(0, 7) * s, 5.0 * s, UITheme.PAPER)
	Amethyst.paint(self, at + Vector2(14, 6) * s, 15.0 * s, Amethyst.Cut.ROUND, 0.0)
	draw_string(UITheme.FONT_TITLE, at + Vector2(36, 17) * s, str(missing), HORIZONTAL_ALIGNMENT_LEFT, -1, int(30.0 * s), ink)
