extends Control
## The opening, a few seconds once at launch: the title scene comes together layer by layer, the grid races in from
## the horizon and the logo lands. Starts on the boot picture (the bare sky) and ends on the loading picture, so
## neither side of it jumps. Any button skips it. Layers and their places: tools/build/splash_art.gd.

signal finished

const DIR := "res://assets/ui/splash/"
const PAGE := Vector2(2560.0, 1080.0)
const HORIZON := Vector2(1280.0, 561.6) ## where the road's middle would meet it, were it straight
const LENGTH := 4.4 ## s
const LAND_AT := 3.05 ## s, when the logo hits
## Layer -> [starts (s), takes (s), comes from (px)], back to front.
const SCENERY := {
	"sky": [0.0, 0.01, Vector2.ZERO], "sun": [0.05, 1.0, Vector2(0.0, 420.0)], "clouds": [0.1, 1.5, Vector2(700.0, 0.0)],
	"hills": [0.25, 0.7, Vector2(0.0, 260.0)], "sea": [0.1, 0.7, Vector2(0.0, 420.0)], "land": [0.4, 0.7, Vector2(0.0, 560.0)],
	"village": [0.6, 0.8, Vector2(-1500.0, 0.0)], "garden": [0.8, 0.8, Vector2(-2100.0, 0.0)], "shore": [0.75, 0.8, Vector2(1300.0, 0.0)]}
## Car -> [starts (s), takes (s), how far ahead it stands in the picture (m)].
const GRID := {"car_3": [1.0, 1.3, 15.0], "car_2": [1.15, 1.3, 13.2], "car_1": [1.3, 1.35, 9.4], "hero": [1.6, 1.45, 5.9]}
const FROM := 150.0 ## m ahead, where the cars come into sight
const BEND := 1.63 ## px to the right the road swings for every metre ahead

var _layers := {} ## name -> [texture, place]
var _time := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var places: Dictionary = (load(DIR + "layers.json") as JSON).data
	for part: String in places:
		_layers[part] = [load(DIR + part + ".png"), Vector2(places[part][0], places[part][1])]


func _process(delta: float) -> void:
	_time += minf(delta, 0.05) # a slow first frame must not swallow the start
	queue_redraw()
	if _time >= LENGTH:
		_finish()


func _input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo():
		get_viewport().set_input_as_handled()
		_finish()


func _finish() -> void:
	set_process(false)
	set_process_input(false)
	finished.emit()


func _draw() -> void:
	# the page covers the screen, its middle in the middle, like the loading picture
	var fit := maxf(size.x / PAGE.x, size.y / PAGE.y)
	var hit := _time - LAND_AT
	var shake := Vector2(sin(hit * 71.0), cos(hit * 83.0)) * 13.0 * maxf(0.0, 1.0 - hit / 0.35) if hit > 0.0 else Vector2.ZERO
	var page := Transform2D(0.0, Vector2.ONE * fit, 0.0, size * 0.5 - (PAGE * 0.5 - shake) * fit)
	for part: String in SCENERY:
		var row: Array = SCENERY[part]
		var way := (row[2] as Vector2) * (1.0 - _arrive(row))
		if _time >= float(row[0]):
			_put(part, page * Transform2D(0.0, way))
	_draw_rush(page)
	_draw_cars(page)
	if hit > -0.3:
		var big := 1.0 + 3.0 * pow(clampf(-hit / 0.3, 0.0, 1.0), 2.0) + 0.05 * exp(-9.0 * maxf(hit, 0.0)) * sin(maxf(hit, 0.0) * 30.0)
		_put("logo", page * _scaled(big, Vector2(PAGE.x * 0.5, 220.0)), clampf((hit + 0.3) / 0.12, 0.0, 1.0))
	if hit > 0.0 and hit < 0.2:
		draw_set_transform_matrix(Transform2D.IDENTITY)
		draw_rect(Rect2(Vector2.ZERO, size), Color(1.0, 0.95, 0.82, 0.5 * (1.0 - hit / 0.2)))


func _put(part: String, at: Transform2D, alpha: float = 1.0) -> void:
	draw_set_transform_matrix(at)
	draw_texture(_layers[part][0], _layers[part][1], Color(1.0, 1.0, 1.0, alpha))


## The page scaled about a point of it.
func _scaled(by: float, about: Vector2) -> Transform2D:
	return Transform2D(0.0, Vector2.ONE * by, 0.0, about * (1.0 - by))


## 0 to 1 over a row's time, fast in and slow at the end.
func _arrive(row: Array) -> float:
	var left := 1.0 - clampf((_time - float(row[0])) / float(row[1]), 0.0, 1.0)
	return 1.0 - left * left * left


## Every car drives down the road to its place in the picture, the furthest drawn first.
func _draw_cars(page: Transform2D) -> void:
	var ahead := {}
	for part: String in GRID:
		if _time >= float(GRID[part][0]):
			var there := _arrive(GRID[part])
			ahead[part] = lerpf(FROM, GRID[part][2], there) * (1.0 - 0.1 * sin(PI * smoothstep(0.93, 1.0, there))) # rolls a little too far
	var order := ahead.keys()
	order.sort_custom(func(a: String, b: String) -> bool: return ahead[a] > ahead[b])
	for part: String in order:
		var stands: float = GRID[part][2]
		var swing := Vector2(BEND * (float(ahead[part]) - stands), 0.0)
		_put(part, page * Transform2D(0.0, swing) * _scaled(stands / float(ahead[part]), HORIZON))


## Streaks out of the horizon while the cars come.
func _draw_rush(page: Transform2D) -> void:
	var strength := smoothstep(1.2, 1.7, _time) * (1.0 - smoothstep(2.6, 3.1, _time))
	if strength <= 0.0:
		return
	draw_set_transform_matrix(page)
	for k in 44:
		var way := Vector2.from_angle(k * 2.39996)
		var out := pow(fposmod(_time * 1.9 + k * 0.618, 1.0), 2.0) * 1500.0 + 170.0
		var side := way.orthogonal() * out * 0.007
		var tip := HORIZON + way * out * 1.28
		draw_colored_polygon(PackedVector2Array([HORIZON + way * out, tip + side, tip - side]), Color(1.0, 0.93, 0.8, 0.5 * strength))
