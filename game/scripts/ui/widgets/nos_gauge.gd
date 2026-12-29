extends Control
## Boost charges: one small red bottle each, leaning with the HUD cards, on a panel in the Coupé
## cut. Three are always there, full = ready, faint = spent; more than three add to the right and
## leave once used. The one being used glows; the start's free boost is one more beside them while it
## lasts. The node's origin is the panel's bottom LEFT corner.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const H := 96.0        ## panel height
const BOTTLE_H := 74.0
const SLOT := 46.0     ## per bottle
const PAD := 18.0

var count: int = 3
var boosting: bool = false
var shown := 1.0 ## of the bottle in use (ArcadeDriver.bottle_shown)
var _panel := StyleBoxFlat.new()


func _init() -> void:
	_panel.bg_color = UITheme.PANEL
	UITheme.cut(_panel, 20)


func show_nitro(n: int, active: bool, of_it := 1.0) -> void:
	if n != count or active != boosting or active:
		count = n
		boosting = active
		shown = of_it
		queue_redraw()


## How far the bottle leans, as the slanted HUD cards do (x per unit of height).
const LEAN := 0.26


## A red boost bottle standing on `foot` (its bottom centre), `h` tall, leaning to the right:
## steel neck and black valve wheel, no label.
## Where the foot goes so that a leaning bottle looks centred on x.
static func centred(x: float, h: float) -> float:
	return x - LEAN * h * 0.45


static func bottle(on: CanvasItem, foot: Vector2, h: float, lit: bool, flash := false) -> void:
	var a := 1.0 if lit else 0.22
	var w := h * 0.44
	# drawn upright about its foot, then sheared
	on.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(-LEAN, 1), foot))
	var x := -w * 0.5
	var y := -h
	var body := StyleBoxFlat.new()
	body.bg_color = Color("ff5a30", a) if flash else Color("e3141c", a)
	body.corner_radius_top_left = int(w * 0.5)
	body.corner_radius_top_right = int(w * 0.5)
	body.corner_radius_bottom_left = int(w * 0.18)
	body.corner_radius_bottom_right = int(w * 0.18)
	body.anti_aliasing = true
	on.draw_style_box(body, Rect2(x, y + h * 0.2, w, h * 0.8))
	on.draw_rect(Rect2(-w * 0.14, y + h * 0.11, w * 0.28, h * 0.11), Color("c9ccd2", a))
	on.draw_rect(Rect2(-w * 0.3, y, w * 0.6, h * 0.07), Color("8a8d94", a))
	on.draw_rect(Rect2(-w * 0.09, y + h * 0.05, w * 0.18, h * 0.07), Color("c9ccd2", a))
	# a darker flank and a band round the shoulder give it its shape
	on.draw_rect(Rect2(x + w * 0.72, y + h * 0.34, w * 0.18, h * 0.56), Color(0, 0, 0, 0.18 * a))
	on.draw_rect(Rect2(x, y + h * 0.36, w, h * 0.06), Color("8e0c12", a))
	on.draw_set_transform_matrix(Transform2D.IDENTITY)


## How many bottles stand in the row, `of_it` of the one in use.
static func slots(n: int, using: bool, of_it := 1.0) -> float:
	return maxf(n + (of_it if using else 0.0), 3.0)


## The bottles from `left`, one every `pitch`, standing on `foot_y`, `h` tall: `n` held, and with
## `using` the one just opened still there and glowing, `of_it` of its size.
static func row(on: CanvasItem, left: float, foot_y: float, h: float, pitch: float, n: int, using: bool, of_it := 1.0) -> void:
	for i in ceili(slots(n, using, of_it)):
		var x := left + (i + 0.5) * pitch
		var now := using and i == n
		var high := h * of_it if now else h
		if now:
			glow(on, Vector2(x, foot_y - high * 0.45), high)
		bottle(on, Vector2(centred(x, high), foot_y), high, i < n or now, now and Time.get_ticks_msec() % 200 < 100)


## A warm light round a bottle, breathing.
static func glow(on: CanvasItem, centre: Vector2, h: float) -> void:
	var breathe := 0.85 + 0.15 * sin(Time.get_ticks_msec() * 0.018)
	for k in 6:
		on.draw_set_transform(centre, 0.0, Vector2(0.62, 1.0))
		on.draw_circle(Vector2.ZERO, h * (0.92 - k * 0.09) * breathe, Color(1.0, 0.5 + k * 0.08, 0.12, 0.2))
	on.draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw() -> void:
	var total := slots(count, boosting, shown)
	draw_style_box(_panel, Rect2(0.0, -H, PAD * 2.0 + total * SLOT, H))
	row(self, PAD, -(H - BOTTLE_H) * 0.5, BOTTLE_H, SLOT, count, boosting, shown)
