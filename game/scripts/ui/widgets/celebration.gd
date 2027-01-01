extends Control
## Over the finish line, while the car runs off to the horizon: the player's car, seen from
## above, shoots up the screen and lays a stripe of track. The trophy lands on it, and the place and
## time slam in beside it. At COVER_AT three cars have pulled the screen shut (the camera changes
## behind it), and it opens again on the cinematic.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const COVER_AT := 3.8 ## s
const SWEEP := 0.55 ## s to shut, and again to open
const ALL_IN := 2.0 ## s after which the band and its words are in place
const RUN := 0.5 ## s the car takes up the stripe
const LANES := 3
const DARK_RED := Color("8e0c12")
const SHAPES := "res://assets/ui/cars/shapes/%s_%s.png" ## silhouettes: tools/febbre/car_shapes_blender.py
const TOP_ASPECT := 2.2 / 4.8
const SIDE_ASPECT := 1.6 / 4.8

signal done
signal covered ## the screen is shut: what is behind it may change

var held := false ## the band stays up until close()
var sweeps := true ## false: the band stays until the node goes (one player's view of a split screen)

var _t := -1.0
var _place := 1
var _time := ""
var _over := ""
var _record := false
var _banded := true
var _car: Texture2D ## the player's, from above
var _racers: Array[Texture2D] = [] ## the sweep's, from the side


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	visible = false
	set_process(false)


func play(car: String, place: int, time: String, over: String, record := false) -> void:
	_car = load(SHAPES % [car, "top"])
	_record = record
	_place = place
	_time = time
	_over = over.to_upper()
	_banded = true
	_start()


## Only the sweep: the players' own bands are in their views.
func play_sweep() -> void:
	_banded = false
	_start()


func _start() -> void:
	held = false
	if sweeps:
		var cars: Array = UIApi.game().CARS.duplicate()
		cars.shuffle()
		_racers.clear()
		for i in LANES:
			_racers.append(load(SHAPES % [cars[i]["id"], "side"]))
	_t = 0.0
	visible = true
	set_process(true)


## Sweeps the screen shut: at once, or with a band up as soon as that has had its time.
func close() -> void:
	if _t < 0.0:
		play_sweep()
		_t = COVER_AT - SWEEP
	held = false


func stop() -> void:
	_t = -1.0
	visible = false
	set_process(false)


static func ordinal(n: int) -> String:
	if n % 100 in [11, 12, 13]:
		return "%dTH" % n
	return "%d%s" % [n, ["TH", "ST", "ND", "RD", "TH", "TH", "TH", "TH", "TH", "TH"][n % 10]]


func _process(delta: float) -> void:
	var before := _t
	_t += delta / maxf(Engine.time_scale, 0.001)
	if held:
		_t = minf(_t, COVER_AT - SWEEP)
	elif before < COVER_AT and _t >= COVER_AT:
		covered.emit()
	queue_redraw()
	if not sweeps and _t > ALL_IN:
		set_process(false) # it stands still from here
	if sweeps and _t >= COVER_AT + SWEEP:
		stop()
		done.emit()


static func _back(x: float) -> float:
	x = clampf(x, 0.0, 1.0) - 1.0
	return 1.0 + x * x * (2.7 * x + 1.7)


func _draw() -> void:
	if _t < 0.0:
		return
	var s := size.y / 1080.0
	var w := size.x
	var h := size.y
	if _banded and (_t < COVER_AT or not sweeps):
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.05, 0.42 * clampf(_t / 0.4, 0.0, 1.0)))
		var x := w * 0.22
		var band := 250.0 * s
		var lean := h * 0.2
		_stripe(x, band, lean, s)
		# (no place: a time trial, where the cup is for a record)
		var prize := _place if _place > 0 and _place <= 3 else (1 if _record else 0)
		var cup := _back((_t - 0.35) / 0.45)
		if cup > 0.0 and prize > 0:
			var bob := sin(_t * 3.0) * 6.0 * s
			Trophy.paint(self, Vector2(x + lean * 0.55 + band * 0.07, h * 0.32 + 130.0 * s + bob), 270.0 * s * cup, prize)
		_line(_over, Vector2(w * 0.43, h * 0.14), 46.0 * s, Color.WHITE, 0.6)
		var rule := clampf((_t - 0.7) / 0.3, 0.0, 1.0)
		draw_rect(Rect2(w * 0.43, h * 0.165, w * 0.46 * rule, 4.0 * s), UITheme.RED)
		var head := "%s PLACE" % ordinal(_place) if _place > 0 else ("NEW RECORD" if _record else "FINISH")
		_line(head, Vector2(w * 0.43, h * 0.30), 150.0 * s, UITheme.GOLD if prize == 1 else Color.WHITE, 0.8)
		_line(_time, Vector2(w * 0.43, h * 0.385), 66.0 * s, UITheme.GOLD, 1.1)
		if _place > 0:
			var cry := "WINNER!" if _place == 1 else ("ON THE PODIUM!" if _place <= 3 else "FINISHED")
			_line(cry, Vector2(w * 0.43, h * 0.46), 52.0 * s, UITheme.RED if _place > 3 else Color.WHITE, 1.4)
	if sweeps and _t > COVER_AT - SWEEP:
		_sweep((_t - COVER_AT) / SWEEP + 1.0, s)


## The stripe: a piece of black track with red edges, laid by the player's car, which shoots up it
## and off the top and leaves its tyre marks. `x` is its middle at the bottom of the screen.
func _stripe(x: float, band: float, lean: float, s: float) -> void:
	var h := size.y
	var long := 480.0 * s # the car
	var car_y := lerpf(h + long, -long, clampf(_t / RUN, 0.0, 1.0))
	var at := func(across: float, y: float) -> Vector2: return Vector2(x + across * band + lean * (1.0 - y / h), y)
	var top := clampf(car_y + long * 0.5, 0.0, h) # the track's shoulders, behind the car
	var tip := clampf(car_y - long * 0.6, 0.0, h)
	if tip >= h:
		return
	draw_colored_polygon(PackedVector2Array([at.call(-0.62, h), at.call(-0.62, top), at.call(-0.36, tip), at.call(0.47, tip),
			at.call(0.73, top), at.call(0.73, h)]), UITheme.NIGHT)
	for edge: float in [-0.56, 0.67]:
		draw_line(at.call(edge, h), at.call(edge, top), UITheme.RED, 8.0 * s)
	var treads := PackedVector2Array()
	var y := h
	while y > top:
		for wheel: float in [-0.24, 0.35]:
			treads.append_array([at.call(wheel - 0.05, y), at.call(wheel, y - 9.0 * s), at.call(wheel, y - 9.0 * s), at.call(wheel + 0.05, y)])
		y -= 20.0 * s
	if not treads.is_empty():
		draw_multiline(treads, DARK_RED, 8.0 * s)
	if _t < RUN:
		draw_set_transform(at.call(0.055, car_y), atan2(lean, h))
		draw_texture_rect(_car, Rect2(Vector2(-0.5 * TOP_ASPECT, -0.5) * long, Vector2(TOP_ASPECT, 1.0) * long), false, UITheme.RED)
		draw_set_transform(Vector2.ZERO)


## Three lanes of black, each pulled over the picture by a car, that then go on their way.
## `k` 0..1 shuts, 1..2 opens.
func _sweep(k: float, s: float) -> void:
	var h := size.y / LANES
	var lean := h * UITheme.LEAN
	var car := Vector2(760.0, 760.0 * SIDE_ASPECT) * s
	var way := size.x + car.x + lean * 2.0
	for i in LANES:
		var late: float = [0.12, 0.0, 0.24][i]
		var front := way * maxf(k * 1.3 - late, 0.0)
		var back := way * maxf((k - 1.0) * 1.3 - late, 0.0)
		var y := h * i
		if front <= 0.0 or back >= way:
			continue
		draw_colored_polygon(PackedVector2Array([Vector2(back, y), Vector2(front, y), Vector2(front - lean, y + h + 1.0),
				Vector2(back - lean, y + h + 1.0)]), UITheme.NIGHT)
		if i > 0:
			draw_line(Vector2(back, y), Vector2(front, y), UITheme.RED, 6.0 * s)
		var corner := Vector2(front - lean - car.x, y + (h - car.y) * 0.5)
		draw_texture_rect(_racers[i], Rect2(corner, car), false, UITheme.RED)
		for streak: Vector2 in [Vector2(0.38, 520.0), Vector2(0.56, 860.0), Vector2(0.74, 400.0)]: # height on the car, length
			var tail := corner + Vector2(-30.0 * s, car.y * streak.x)
			draw_line(tail, Vector2(maxf(tail.x - streak.y * s, back), tail.y), UITheme.RED, 5.0 * s)


## A line of the title face that slides in from the right after `delay`.
func _line(text: String, at: Vector2, px: float, color: Color, delay: float) -> void:
	var k := clampf((_t - delay) / 0.3, 0.0, 1.0)
	if k <= 0.0 or text == "":
		return
	var pos := at + Vector2((1.0 - _back(k)) * 260.0, 0.0)
	var font: Font = UITheme.FONT_TITLE
	# a long line is set smaller so that it stays on the screen
	var room := size.x - at.x - 40.0 * size.y / 1080.0
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x
	if wide > room:
		px *= room / wide
	draw_string_outline(font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), int(px * 0.16), Color(0, 0, 0, 0.75 * k))
	draw_string(font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), Color(color, k))
