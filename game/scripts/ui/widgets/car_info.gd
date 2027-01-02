extends Control
## Garage car details (Game.CARS entry): name, tagline, spec line and four stat bars
## (speed, acceleration, grip, drift). Not a focus stop: the car strip picks, this shows. A new car
## slides its name in from the side the pick came from and runs the bars to the new values. A locked car says only
## how many amethysts it still takes.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")

const WIDTH := 548.0
const STATS := [["speed", "SPEED"], ["acceleration", "ACCELERATION"], ["grip", "GRIP"], ["drift", "DRIFT"]]
const BAR_W := 300.0
const BAR_H := 10.0
## A bar has STEPS steps; a car as built fills BUILT_STEPS of them at most, the rest are left
## empty for upgrades.
const STEPS := 15
const BUILT_STEPS := 10

var _info := VBoxContainer.new()
var _name: Label
var _tagline: Label
var _spec: Label
var _bars := Control.new()
var _car: Dictionary = {}
var _values := PackedFloat32Array([0, 0, 0, 0])
var _targets := PackedFloat32Array([0, 0, 0, 0])
var _starts := PackedFloat32Array([0, 0, 0, 0])
var _bar_t := 1.0
var _swap_t := 1.0
var _swap_dir := 1.0
var _label_font: Font = UITheme.tracked(UITheme.FONT_UI, 2)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_info.add_theme_constant_override("separation", 6)
	add_child(_info)
	_name = UITheme.make_label("", UITheme.FONT_TITLE, UITheme.TITLE, UITheme.INK)
	_info.add_child(_name)
	_tagline = UITheme.make_label("", UITheme.FONT_UI, UITheme.BODY, UITheme.INK_SOFT)
	_tagline.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tagline.custom_minimum_size = Vector2(WIDTH, 0)
	_info.add_child(_tagline)
	_spec = UITheme.make_label("", UITheme.tracked(UITheme.FONT_UI, 2), UITheme.CAPTION, Color(UITheme.INK, 0.72))
	_info.add_child(_spec)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 8)
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_info.add_child(gap)
	_bars.custom_minimum_size = Vector2(WIDTH, STATS.size() * 28.0)
	_bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bars.draw.connect(_draw_bars)
	_info.add_child(_bars)
	_info.minimum_size_changed.connect(func() -> void:
		custom_minimum_size = Vector2(WIDTH, _info.get_combined_minimum_size().y))
	_show(false)


## Shows `car`; `dir` (-1 / +1) animates the swap from that side, 0 shows it at once.
func show_car(car: Dictionary, dir: float = 0.0) -> void:
	_car = car
	_swap_dir = dir
	_show(dir != 0.0)


func _show(animate: bool) -> void:
	if _name == null or _car.is_empty():
		return
	_name.text = UIApi.game().shown_name(_car)
	# long names shrink to stay on the panel
	var px := 50
	while px > 24 and UITheme.FONT_TITLE.get_string_size(_name.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > WIDTH:
		px -= 1
	_name.label_settings.font_size = px
	var locked: String = UIApi.game().lock_text(_car)
	_tagline.text = str(_car.get("tagline", "")) if locked == "" else locked + " from the World Tour"
	_tagline.label_settings.font_color = UITheme.INK_SOFT if locked == "" else Amethyst.LIT
	var drive := str({"FWD": "FRONT-WHEEL DRIVE", "RWD": "REAR-WHEEL DRIVE", "AWD": "ALL-WHEEL DRIVE"}.get(_car.get("drive", ""), ""))
	_spec.text = "  ·  ".join([str(_car.get("spec", "")).to_upper(), drive].filter(func(t: String) -> bool: return t != "")) if locked == "" else ""
	_spec.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_spec.custom_minimum_size = Vector2(WIDTH, 0)
	var stats: Dictionary = _car.get("stats", {}) if locked == "" else {}
	for k in STATS.size():
		_starts[k] = _values[k]
		_targets[k] = float(stats.get(STATS[k][0], 0.0))
	_bar_t = 0.0 if animate else 1.0
	_swap_t = 0.0 if animate else 1.0
	if not animate:
		_values = _targets.duplicate()
		for l: Control in [_name, _tagline, _spec]:
			l.modulate.a = 1.0
		_name.position.x = 0.0
	_bars.queue_redraw()


func _process(delta: float) -> void:
	var d := minf(UIMotion.real_delta(delta), 0.05)
	if _swap_t < 1.0:
		# Name block: out-expo slide in from the side the pick came from.
		_swap_t = minf(_swap_t + d / 0.42, 1.0)
		var e := UIMotion.out_expo(_swap_t)
		for l: Control in [_name, _tagline, _spec]:
			l.modulate.a = e
		_name.position.x = 40.0 * _swap_dir * (1.0 - e)
	if _bar_t < 1.0:
		_bar_t = minf(_bar_t + d, 1.0)
		for k in STATS.size():
			var t := UIMotion.out_expo(clampf((_bar_t - k * 0.06) / 0.7, 0.0, 1.0))
			_values[k] = lerpf(_starts[k], _targets[k], t)
		_bars.queue_redraw()


func _draw_bars() -> void:
	var f := _label_font
	var label_w := WIDTH - BAR_W
	for k in STATS.size():
		var y := k * 28.0 + 14.0
		_bars.draw_string(f, Vector2(0, y + 5), STATS[k][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UITheme.INK_SOFT)
		bar(_bars, Rect2(label_w, y - BAR_H * 0.5, BAR_W, BAR_H), _values[k], UITheme.RED)


## One stat bar; `value` 0..1 is the car as built.
static func bar(on: CanvasItem, track: Rect2, value: float, colour: Color) -> void:
	on.draw_rect(track, Color(UITheme.INK, 0.13))
	var full := track.size.x * BUILT_STEPS / STEPS
	on.draw_rect(Rect2(track.position, Vector2(full * clampf(value, 0.0, 1.0), track.size.y)), colour)
	# one notch a step, cut in paper
	for n in range(1, STEPS):
		var x := track.position.x + track.size.x * n / STEPS
		on.draw_line(Vector2(x, track.position.y), Vector2(x, track.end.y), UITheme.PAPER, 2.0)
