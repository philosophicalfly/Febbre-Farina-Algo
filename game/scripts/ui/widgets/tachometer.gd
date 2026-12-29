extends Control
## Analog-style tachometer drawn with _draw: frosted paper dial, 1000-rpm ticks and numerals,
## segmented rpm arc, sweeping needle, gear numeral with a pop on every shift, speed readout.
## The driving HUDs (the stages' and the liaison's) each dock one with `dock_bottom_right()` and
## call `follow(car)` every frame, so the road between the stages shows the very same gauge.

const CarSim := preload("res://scripts/sim/car_sim.gd")
const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")

const ARC_SWEEP := deg_to_rad(250.0)
const ARC_START := PI * 0.5 + (TAU - ARC_SWEEP) * 0.5 ## symmetric gap at the bottom
const SEGMENTS := 44

var rpm := 900.0
var max_rpm := 7800.0
var revving := false ## on the grid: the dial reaches the limiter and shows the good revs
var gear := 1
var speed := 0.0
var unit_label := "km/h"
var shifting := false

var _needle := 0.0 ## displayed 0..1 (spring-smoothed)
var _needle_vel := 0.0
var _gear_shown := 1
var _gear_pop := 1.0
var _flash_t := 0.0
var _time := 0.0
var _speed_shown := 0.0
var _face := Control.new() ## everything that never moves: built once, kept by the renderer
var _face_max := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(400, 400)
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.show_behind_parent = true
	_face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_face.draw.connect(_draw_face)
	_face.resized.connect(_face.queue_redraw)
	add_child(_face)


## Places the dial in a holder anchored to the screen's bottom-right corner, `edge` in from the
## screen edges (tucked a little closer: the round face leaves its box's corner empty).
## `share`: of its one-player size.
func dock_bottom_right(edge: Vector2, share := 1.0) -> void:
	size = custom_minimum_size
	scale = Vector2.ONE * 0.68 * share
	position = -size * scale - edge + Vector2(6.0, 6.0) * share # the round face ends `edge` up


## Reads the car runtime API (rpm, max_rpm, gear, is_shifting, speed_kmh; a null or freed car
## idles in first) and the speed units setting.
func follow(car: Object) -> void:
	rpm = UIApi.num(car, &"rpm", 900.0)
	# on the grid the dial reaches the limiter and shows the revs to leave the line on
	revving = UIApi.num(car, &"revving") > 0.5
	max_rpm = CarSim.LIMITER_RPM if revving else maxf(UIApi.num(car, &"max_rpm", 7800.0), 1000.0)
	speed = UIApi.speed_in_units(UIApi.num(car, &"speed_kmh"))
	unit_label = UIApi.unit_label()
	shifting = UIApi.num(car, &"is_shifting") > 0.5
	var g := int(UIApi.num(car, &"gear", 1.0))
	if g != gear:
		gear = g
		_gear_pop = 0.0


func _redline_start() -> float:
	return max_rpm - 1000.0


func _scale_max() -> float:
	return ceilf((max_rpm + 150.0) / 1000.0) * 1000.0


func _process(delta: float) -> void:
	var d := minf(UIMotion.real_delta(delta), 0.05)
	_time += d
	var target := clampf(rpm / _scale_max(), 0.0, 1.0)
	# Needle: stiff spring with a hint of overshoot, like a real gauge. At this stiffness an
	# Euler step longer than ~1/30 s diverges (below 28 fps the needle went to NaN for good),
	# so the frame is integrated in steps of at most 1/120 s.
	var steps := ceili(d * 120.0)
	var h := d / maxi(steps, 1)
	for i in steps:
		_needle_vel += ((target - _needle) * 900.0 - _needle_vel * 42.0) * h
		_needle += _needle_vel * h
	_gear_pop = minf(_gear_pop + d * 3.2, 1.0)
	if _gear_pop > 0.18:
		_gear_shown = gear
	_speed_shown = lerpf(_speed_shown, absf(speed), UIMotion.damp(18.0, d))
	var near_limit := rpm >= max_rpm * 0.93
	_flash_t = _flash_t + d * 14.0 if near_limit else 0.0
	if _scale_max() + max_rpm != _face_max:
		_face_max = _scale_max() + max_rpm
		_face.queue_redraw()
	queue_redraw()


func _gear_text(g: int) -> String:
	if g < 0:
		return "R"
	if g == 0:
		return "N"
	return str(g)


func _ang(frac: float) -> float:
	return ARC_START + ARC_SWEEP * frac


func _draw_face() -> void:
	var c := size * 0.5
	var R := minf(size.x, size.y) * 0.5 - 8.0
	var sm := _scale_max()
	var red_frac := _redline_start() / sm

	# Dial: the panel disc; a rim only along the numbers, open at the bottom.
	_face.draw_circle(c, R, UITheme.PANEL)
	_face.draw_arc(c, R - 2.0, ARC_START, ARC_START + ARC_SWEEP, 128, Color(1, 1, 1, 0.55), 2.5, true)

	# Ticks and numerals.
	var font: Font = UITheme.FONT_TITLE
	var steps := int(sm / 500.0)
	var majors := PackedVector2Array()
	var minors := PackedVector2Array()
	for i in steps + 1:
		var frac := float(i) / steps
		var a := _ang(frac)
		var dir := Vector2(cos(a), sin(a))
		var major := i % 2 == 0
		var in_red := frac >= red_frac - 0.001
		var r0 := R - (36.0 if major else 31.0)
		var into := majors if major else minors
		into.append(c + dir * r0)
		into.append(c + dir * (R - 18.0))
		if major:
			var txt := str(i / 2)
			var fs := 33
			var tsz := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
			var p := c + dir * (R - 62.0)
			_face.draw_string(font, p + Vector2(-tsz.x * 0.5, fs * 0.36), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(UITheme.RED if in_red else UITheme.INK, 0.95))
	_face.draw_multiline(majors, Color(UITheme.INK, 0.9), 3.5, true)
	_face.draw_multiline(minors, Color(UITheme.INK, 0.45), 2.0, true)
	_segments(_face, 1.0, Color(UITheme.INK, 0.08))
	if revving:
		_face.draw_arc(c, R - 12.0, _ang(CarSim.GOOD_FROM / sm), _ang(CarSim.GOOD_TO / sm), 48, UITheme.GREEN, 12.0, true)


## The rpm arc up to `filled` (0..1), as one draw command: arc by arc it cost a split screen,
## with two dials, its 60 fps.
func _segments(on: Control, filled: float, col: Color) -> void:
	var c := size * 0.5
	var seg_r := minf(size.x, size.y) * 0.5 - 8.0 - 98.0
	var gap := 0.012
	var points := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	for s in SEGMENTS:
		var f0 := float(s) / SEGMENTS
		if f0 > filled:
			break
		var from := _ang(f0) + gap
		var to := _ang(minf(float(s + 1) / SEGMENTS, filled)) - gap
		if to <= from:
			continue
		for k in 4:
			var at := lerpf(from, to, k / 3.0)
			var dir := Vector2(cos(at), sin(at))
			if k > 0:
				var n := points.size()
				indices.append_array([n - 2, n - 1, n, n - 1, n + 1, n])
			points.append(c + dir * (seg_r - 7.0))
			points.append(c + dir * (seg_r + 7.0))
			colors.append(col)
			colors.append(col)
	if not indices.is_empty():
		RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), indices, points, colors)


func _draw() -> void:
	var c := size * 0.5
	var R := minf(size.x, size.y) * 0.5 - 8.0
	var seg_r := R - 98.0
	var near_limit := rpm >= max_rpm * 0.93
	var flash_on := near_limit and fmod(_flash_t, TAU) < PI
	if flash_on:
		draw_circle(c, R - 4.0, Color(UITheme.RED, 0.1))
	_segments(self, _needle, Color(UITheme.INK, 0.92))

	# Needle: a floating blade from just outside the rpm arc to the ticks (no hub, so the
	# gear numeral owns the centre).
	var na := _ang(clampf(_needle, -0.02, 1.02))
	var nd := Vector2(cos(na), sin(na))
	var perp := Vector2(-nd.y, nd.x)
	var tail := c + nd * (seg_r + 12.0)
	var tip := c + nd * (R - 8.0)
	var blade := PackedVector2Array([tail + perp * 8.5, tip + perp * 2.5, tip - perp * 2.5, tail - perp * 8.5])
	var sh := Vector2(0, 3)
	var blade_sh := PackedVector2Array()
	for p in blade:
		blade_sh.append(p + sh)
	draw_colored_polygon(blade_sh, Color(UITheme.INK, 0.2))
	draw_colored_polygon(blade, UITheme.RED)
	draw_circle(tail, 8.5, UITheme.RED)

	# Gear numeral with pop (old gear shrinks away, new one springs in).
	var gfont: Font = UITheme.FONT_TITLE
	var gfs := 76
	var gtxt := _gear_text(_gear_shown)
	var gp := _gear_pop
	var gscale := 1.0
	var galpha := 1.0
	if gp < 0.18:
		var k := gp / 0.18
		gscale = lerpf(1.0, 0.6, k)
		galpha = 1.0 - k
	else:
		var k2 := (gp - 0.18) / 0.82
		gscale = lerpf(1.3, 1.0, UIMotion.out_spring(k2)) if k2 < 1.0 else 1.0
		galpha = minf(k2 * 4.0, 1.0)
	var gsz := gfont.get_string_size(gtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, gfs)
	var gc := c + Vector2(0, 6)
	draw_set_transform(gc, 0.0, Vector2(gscale, gscale))
	var gcol := UITheme.RED if (_gear_shown < 0 or flash_on) else UITheme.INK
	if shifting:
		galpha *= 0.55
	draw_string(gfont, Vector2(-gsz.x * 0.5, gfs * 0.36), gtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, gfs, Color(gcol, galpha))
	draw_set_transform_matrix(Transform2D.IDENTITY)
