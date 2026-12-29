extends Control
## The whole circuit, still, fitted to the widget, with every car on it and the two players large
## and numbered. The road is drawn once; only the dots are redrawn (refresh()).

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const STEP := 10.0 ## metres of road per drawn piece
const PAD := 26.0

var _road := PackedVector2Array() ## world x, z
var _start := 0
var _turned := false
var _scale := 1.0
var _mid := Vector2.ZERO
var _dots := Control.new()
var _players: Array = []
var _loop := true ## false: a point-to-point road
var _race: Object


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dots.draw.connect(_draw_dots)
	add_child(_dots)
	resized.connect(_fit)


## `players`: the two players' cars.
func setup(track: Track, race: Object, players: Array) -> void:
	_race = race
	_players = players
	_road.clear()
	if track == null:
		return
	_loop = track.closed
	var count := int(track.length / STEP) + (0 if _loop else 1)
	var from := 0.0 if _loop else track.start_s
	for i in count:
		var p := track.position_at_abs(from + i * STEP)
		_road.append(Vector2(p.x, p.z))
	_start = int(track.start_s / STEP) % maxi(count, 1) if _loop else 0
	_fit()


func refresh() -> void:
	_dots.queue_redraw()


## North up; a quarter turn when the circuit then fills the rectangle better.
func _fit() -> void:
	_dots.size = size
	if _road.is_empty():
		return
	var lo := Vector2.INF
	var hi := -Vector2.INF
	for p in _road:
		lo = lo.min(p)
		hi = hi.max(p)
	var span := (hi - lo).max(Vector2.ONE)
	var room := (size - Vector2.ONE * PAD * 2.0).max(Vector2.ONE)
	var flat := minf(room.x / span.x, room.y / span.y)
	var quarter := minf(room.x / span.y, room.y / span.x)
	_turned = quarter > flat * 1.05
	_scale = quarter if _turned else flat
	_mid = (lo + hi) * 0.5
	queue_redraw()
	_dots.queue_redraw()


## World metres (x, z) to widget pixels.
func to_map(p: Vector2) -> Vector2:
	var d := (p - _mid) * _scale
	if _turned:
		d = Vector2(d.y, -d.x) # a turn, not a mirror
	return size * 0.5 + d


func _draw() -> void:
	var n := _road.size()
	if n < 2:
		return
	var line := PackedVector2Array()
	for p in _road:
		line.append(to_map(p))
	if _loop:
		line.append(line[0])
	draw_polyline(line, Color(0, 0, 0), 14.0, true)
	draw_polyline(line, Color(0.92, 0.92, 0.9), 7.0, true)
	# the line across the road at the start
	var at := line[_start]
	var side := (line[_start + 1] - at).normalized().orthogonal() * 11.0
	draw_line(at - side, at + side, UITheme.RED, 5.0, true)
	if not _loop: # and the finish
		var end := line[line.size() - 1]
		draw_line(end - (end - line[line.size() - 2]).normalized().orthogonal() * 11.0,
				end + (end - line[line.size() - 2]).normalized().orthogonal() * 11.0, Color(1.0, 0.8, 0.1), 7.0, true)


func _draw_dots() -> void:
	if _road.is_empty():
		return
	if _race != null and is_instance_valid(_race):
		for e: Object in _race.order:
			if is_instance_valid(e.car) and not e.car in _players:
				var at := to_map(Vector2(e.car.global_position.x, e.car.global_position.z))
				_dots.draw_circle(at, 6.0, Color(0, 0, 0, 0.9))
				_dots.draw_circle(at, 4.0, Color(0.62, 0.64, 0.68))
	var font: Font = UITheme.FONT_TITLE
	# player 1 last, on top
	for i in [1, 0]:
		if i >= _players.size() or not is_instance_valid(_players[i]):
			continue
		var car: Node3D = _players[i]
		var at := to_map(Vector2(car.global_position.x, car.global_position.z))
		_dots.draw_circle(at, 14.0, Color(0, 0, 0, 0.95))
		_dots.draw_circle(at, 11.5, UITheme.PLAYERS[i])
		var label := str(i + 1)
		var wide := font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		_dots.draw_string(font, at + Vector2(-wide * 0.5, 6.0), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 17,
				Color.BLACK if i == 1 else Color.WHITE)
