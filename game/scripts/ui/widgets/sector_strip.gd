extends Control
## A lap's three sector times in Formula 1 colours: purple the best anyone has done it, green your
## own best, yellow neither. The first lap is one row of cards. A finished lap stays LINGER seconds;
## then the next lap's empty cards drop in over it while it shrinks to a slim band under them, which
## keeps its colours, and keeps changing them as the others set their times.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const PURPLE := Color("8a2be2")
const GREEN := Color("1faa46")
const YELLOW := Color("f2c200")
const LINGER := 8.0
const TURN := 0.7 ## s a finished lap takes to shrink to its band
const CELL := Vector2(150, 58)
const GAP := 8.0
const BAND := 11.0 ## height of a finished lap
const BAND_GAP := 4.0
const NOTHING := {"laps": [], "turn": 1.0}

## "laps": oldest first, the last one in cards and the others as bands, each [[time or NAN, Color] x 3];
## "turn": how far (0 to 1) the last but one has come from cards to band.
var shown: Dictionary = NOTHING
var scale_by := 1.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


static func tint(time: float, own_best: float, best: float) -> Color:
	if time <= best + 0.0005:
		return PURPLE
	return GREEN if time <= own_best + 0.0005 else YELLOW


## What the strip shows (see `shown`) of a race: `done`, the times of the finished laps; `current`,
## those of the lap being driven; `since`, the seconds since it began.
static func view(done: Array, current: Array, since: float, over: bool, own_best: Array, best: Array) -> Dictionary:
	var laps: Array = done.duplicate()
	var turn := 1.0
	if done.is_empty():
		if current.is_empty():
			return NOTHING
		laps.append(current)
	elif not over and since > LINGER:
		laps.append(current)
		turn = minf((since - LINGER) / TURN, 1.0)
	var out: Array = laps.map(func(times: Array) -> Array:
		var cells: Array = []
		for i in 3:
			cells.append([times[i], tint(times[i], own_best[i], best[i])] if i < times.size() else [NAN, Color.BLACK])
		return cells)
	return {"laps": out, "turn": turn}


## The height the strip takes, bands included.
static func height(what: Dictionary, k: float = 1.0) -> float:
	return (CELL.y + maxf(what["laps"].size() - 2 + float(what["turn"]), 0.0) * (BAND + BAND_GAP)) * k


## The width the strip takes, its lean included.
static func width() -> float:
	return CELL.x * 3.0 + GAP * 2.0 + CELL.y * UITheme.LEAN


## Draws the strip centred on `x`, its top at `y`, on any canvas.
static func paint(on: CanvasItem, x: float, y: float, what: Dictionary, k: float = 1.0) -> void:
	var laps: Array = what["laps"]
	if laps.is_empty():
		return
	var turn := smoothstep(0.0, 1.0, float(what["turn"]))
	var last := laps.size() - 1
	for i in last:
		# how many bands down it stands; the newest one is still on its way there
		var down: float = last - 1 - i - (1.0 - turn if i < last - 1 else 0.0)
		var from := CELL.y + BAND_GAP + down * (BAND + BAND_GAP)
		var shrink := turn if i == last - 1 else 1.0
		_row(on, x, y, laps[i], k, lerpf(0.0, from, shrink), lerpf(CELL.y, BAND, shrink), 1.0 - shrink * 3.0, 1.0)
	_row(on, x, y, laps[last], k, -18.0 * (1.0 - turn), CELL.y, turn, turn)


## One lap: `top` and `high` before the scale `k`, its figures and its cards this opaque.
static func _row(on: CanvasItem, x: float, y: float, cells: Array, k: float, top: float, high: float, ink_a: float, a: float) -> void:
	var box := StyleBoxFlat.new()
	UITheme.cut(box, int(minf(14.0, high * 0.4) * k))
	var cell := Vector2(CELL.x, high) * k
	# the strip leans as one: what stands lower stands further left
	var at := x - (cell.x * 3.0 + GAP * k * 2.0) * 0.5 - (top + (high - CELL.y) * 0.5) * UITheme.LEAN * k
	var font: Font = UITheme.FONT_TITLE
	for i in 3:
		var time: float = cells[i][0]
		var r := Rect2(Vector2(at + i * (cell.x + GAP * k), y + top * k), cell)
		box.bg_color = UITheme.PANEL if is_nan(time) else cells[i][1]
		box.bg_color.a *= a
		on.draw_style_box(box, r)
		if ink_a <= 0.0:
			continue
		var ink := Color.BLACK if not is_nan(time) and cells[i][1] == YELLOW else Color.WHITE
		ink.a = minf(ink_a, 1.0)
		var head := "S%d" % (i + 1)
		var body := "--.---" if is_nan(time) else "%.3f" % time
		for part: Array in [[head, roundi(15 * k), 20.0], [body, roundi(27 * k), 48.0]]:
			var wide := font.get_string_size(part[0], HORIZONTAL_ALIGNMENT_LEFT, -1, part[1]).x
			# (the card leans: its top is further right than its foot)
			var lean: float = (CELL.y * 0.5 - float(part[2]) + 8.0) * UITheme.LEAN * k
			on.draw_string(font, Vector2(r.get_center().x - wide * 0.5 + lean, r.position.y + float(part[2]) * k), part[0],
					HORIZONTAL_ALIGNMENT_LEFT, -1, part[1], ink)


func show_view(what: Dictionary) -> void:
	if what != shown:
		shown = what
		queue_redraw()


func _draw() -> void:
	paint(self, size.x * 0.5, 0.0, shown, scale_by)
