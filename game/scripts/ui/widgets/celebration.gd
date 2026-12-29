extends Control
## Over the finish line, while the car runs off to the horizon: a red band drops in with the
## trophy on it, and the place and time slam in beside it. At COVER_AT the screen
## is swept shut (the camera changes behind it) and opens again on the cinematic.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const COVER_AT := 3.8 ## s
const SWEEP := 0.35 ## s to shut, and again to open
const ALL_IN := 2.0 ## s after which the band and its words are in place

signal done

var sweeps := true ## false: the band stays until the node goes (one player's view of a split screen)

var _t := -1.0
var _place := 1
var _time := ""
var _over := ""
var _record := false
var _banded := true


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	visible = false
	set_process(false)


func play(place: int, time: String, over: String, record := false) -> void:
	_record = record
	_place = place
	_time = time
	_over = over.to_upper()
	_banded = true
	_t = 0.0
	visible = true
	set_process(true)


## Only the sweep: the players' own bands are in their views.
func play_sweep() -> void:
	play(0, "", "")
	_banded = false


func stop() -> void:
	_t = -1.0
	visible = false
	set_process(false)


static func ordinal(n: int) -> String:
	if n % 100 in [11, 12, 13]:
		return "%dTH" % n
	return "%d%s" % [n, ["TH", "ST", "ND", "RD", "TH", "TH", "TH", "TH", "TH", "TH"][n % 10]]


func _process(delta: float) -> void:
	_t += delta / maxf(Engine.time_scale, 0.001)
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
		# the band, leaning like the HUD cards, drops from the top
		var drop := _back(_t / 0.55)
		var x := w * 0.22
		var band := 250.0 * s
		var lean := h * 0.2
		var y := -h * (1.0 - drop)
		for part: Array in [[-band * 0.62, 36.0 * s, Color("8e0c12")], [-band * 0.44, band, UITheme.RED], [band * 0.66, 18.0 * s, UITheme.GOLD]]:
			var left: float = x + part[0]
			draw_colored_polygon(PackedVector2Array([Vector2(left + lean, y), Vector2(left + lean + part[1], y),
					Vector2(left + part[1], y + h), Vector2(left, y + h)]), part[2])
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
	# the sweep: three slanted bars shut the picture and go on their way
	var k := (_t - (COVER_AT - SWEEP)) / SWEEP
	if sweeps and k > 0.0:
		var span := w + h * 0.4
		for i in 3:
			var from := -span * (1.0 - clampf(k * 1.3 - i * 0.12, 0.0, 1.0)) if k < 1.0 else span * clampf((k - 1.0) * 1.3 - i * 0.12, 0.0, 1.0)
			var y0 := h / 3.0 * i
			var y1 := h / 3.0 * (i + 1) + 1.0
			draw_colored_polygon(PackedVector2Array([Vector2(from - h * 0.4 + h * 0.4 * (1.0 - y0 / h), y0), Vector2(from + span, y0),
					Vector2(from + span, y1), Vector2(from - h * 0.4 + h * 0.4 * (1.0 - y1 / h), y1)]), [UITheme.RED, Color("101115"), UITheme.RED][i])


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
