extends Control
## The HUD's turning map: the player sits in the middle always heading up, the track turns around
## them. Most of the circuit around you is in view, fading out to the rim. A second dot shows
## the race leader (second place while the player leads), pinned to the rim when out of view.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const SIZE := 260.0 ## the same circle as the rev counter
const STEP := 14.0 ## metres of road per drawn piece
const MOST := 800.0 ## the map never shows further than this from the car

var _track: Track
var _road := PackedVector2Array()
var _range := 300.0
var _at := Vector2.ZERO
var _fwd := Vector2(0, -1)
var _rival := Vector2.INF
var _odd := false


func _init() -> void:
	custom_minimum_size = Vector2(SIZE, SIZE)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER


func follow(game: Object, delta: float) -> void:
	var session: Object = game.session
	if session == null or not is_instance_valid(session):
		return
	follow_car(game.player_car, session.get(&"track") as Track, game.race, delta)


## The map around any car (the split screen has one per player).
func follow_car(car: Node3D, track: Track, race: Object, delta: float) -> void:
	if car == null or not is_instance_valid(car) or track == null:
		return
	if track != _track:
		_load(track)
	_at = Vector2(car.global_position.x, car.global_position.z)
	var f3: Vector3 = car.get_meta(&"cam_dir", -car.global_basis.z)
	var f := Vector2(f3.x, f3.z).normalized()
	if f != Vector2.ZERO:
		_fwd = _fwd.rotated(_fwd.angle_to(f) * (1.0 - exp(-10.0 * delta)))
	_rival = Vector2.INF
	if race != null and is_instance_valid(race):
		var order: Array = race.order
		for e: Object in order:
			if e.car != car and is_instance_valid(e.car):
				_rival = Vector2(e.car.global_position.x, e.car.global_position.z)
				break
	# 30 times a second looks the same, and two maps every frame cost the split screen its 60
	_odd = not _odd
	if _odd:
		queue_redraw()


func _load(track: Track) -> void:
	_track = track
	_road.clear()
	var lo := Vector2.INF
	var hi := -Vector2.INF
	var from := 0.0 if track.closed else track.start_s
	for i in int(track.length / STEP) + (0 if track.closed else 1):
		var p := track.position_at_abs(from + i * STEP)
		var v := Vector2(p.x, p.z)
		_road.append(v)
		lo = lo.min(v)
		hi = hi.max(v)
	# a long point-to-point road shows the stretch around you, not all eight kilometres
	_range = minf(maxf(hi.x - lo.x, hi.y - lo.y) * 0.55, MOST)


## World metres (x, z) to widget pixels, the car's heading pointing up.
func _to_map(p: Vector2) -> Vector2:
	var d := p - _at
	var right := Vector2(-_fwd.y, _fwd.x)
	return Vector2(d.dot(right), -d.dot(_fwd)) * (SIZE * 0.5 / _range)


func _draw() -> void:
	var c := Vector2(SIZE, SIZE) * 0.5
	var radius := SIZE * 0.5
	draw_circle(c, radius, UITheme.PANEL)
	var n := _road.size()
	# gathered and drawn in one go per pass: a line at a time costs frames with two maps
	var lines := PackedVector2Array()
	var fades := PackedFloat32Array()
	for i in (n if n == 0 or _track.closed else n - 1):
		var a := _to_map(_road[i])
		var b := _to_map(_road[(i + 1) % n])
		var r := ((a + b) * 0.5).length() / radius
		if r > 0.97:
			continue
		lines.append(c + a)
		lines.append(c + b)
		fades.append(clampf((0.97 - r) * 2.2, 0.0, 1.0))
	if not fades.is_empty():
		for pass_width: Array in [[10.0, Color(0, 0, 0)], [5.0, Color(0.92, 0.92, 0.9)]]:
			var cols := PackedColorArray()
			cols.resize(fades.size())
			for i in fades.size():
				cols[i] = Color(pass_width[1], fades[i])
			draw_multiline_colors(lines, cols, pass_width[0])
	if n > 0:
		var start := _to_map(_road[int(_track.start_s / STEP) % n if _track.closed else 0])
		if not _track.closed: # the finish line of a point-to-point road
			var end := _to_map(_road[n - 1])
			if end.length() < radius * 0.8:
				draw_rect(Rect2(c + end - Vector2(5, 5), Vector2(10, 10)), UITheme.RED)
		if start.length() < radius * 0.8:
			draw_rect(Rect2(c + start - Vector2(5, 5), Vector2(10, 10)), Color(1.0, 0.8, 0.1))
	if _rival != Vector2.INF:
		var m := _to_map(_rival).limit_length(radius - 9.0)
		draw_circle(c + m, 9.0, Color(0, 0, 0, 0.9))
		draw_circle(c + m, 6.5, Color(1.0, 0.83, 0.1))
	var arrow := PackedVector2Array([c + Vector2(0, -13), c + Vector2(9, 10), c + Vector2(0, 5), c + Vector2(-9, 10)])
	draw_colored_polygon(arrow, Color(1.0, 0.25, 0.05))
	arrow.append(arrow[0])
	draw_polyline(arrow, Color.WHITE, 2.0, true)
