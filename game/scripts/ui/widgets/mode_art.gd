extends TextureRect
## The moving picture on a race type card: a pack of cars for a race, one car and a running stopwatch for a time trial.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const Cruise := preload("res://scripts/ui/widgets/cruise.gd")
const SHADER := preload("res://shaders/ui/mode_art.gdshader")
const INK := Color("14121a")
const LAP := 6.0 ## s, once round the watch

var _timed: bool
var _stage: Cruise
var _watch := Control.new()
var _time := 0.0


func _init(timed: bool) -> void:
	_timed = timed
	_stage = Cruise.new(timed)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	_stage.size = Vector2i(size * 2.0)
	add_child(_stage)
	texture = _stage.get_texture()
	material = ShaderMaterial.new()
	(material as ShaderMaterial).shader = SHADER
	(material as ShaderMaterial).set_shader_parameter("size", size)
	(material as ShaderMaterial).set_shader_parameter("blur", 0.25)
	if _timed:
		_watch.position = Vector2(size.x - 84.0, 82.0)
		_watch.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_watch.draw.connect(_draw_watch)
		add_child(_watch)
	visibility_changed.connect(_rest)
	_rest()


## Out of sight, nothing is drawn.
func _rest() -> void:
	var seen := is_visible_in_tree()
	set_process(seen)
	_stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS if seen else SubViewport.UPDATE_DISABLED


func _process(delta: float) -> void:
	_time += delta
	_stage.show_at(_time)
	(material as ShaderMaterial).set_shader_parameter("shown", Cruise.shown(_time))
	_watch.queue_redraw()


## A stopwatch, inked like the cars, drawn about its middle.
func _draw_watch() -> void:
	const R := 58.0
	for knob: Array in [[-PI * 0.5, 20.0, 15.0, UITheme.GOLD], [-PI * 0.24, 16.0, 10.0, UITheme.RED]]:
		var out := Vector2.from_angle(knob[0])
		_watch.draw_line(out * R, out * (R + knob[1]), INK, knob[2] + 7.0, true)
		_watch.draw_line(out * R, out * (R + knob[1] - 3.5), knob[3], knob[2], true)
	for ring: Array in [[R + 4.5, INK], [R, UITheme.RED], [R - 10.0, INK], [R - 13.5, Color("fdf6e3")]]:
		_watch.draw_circle(Vector2.ZERO, ring[0], ring[1], true, -1.0, true)
	var turned := TAU * fposmod(_time / LAP, 1.0)
	_watch.draw_arc(Vector2.ZERO, (R - 20.0) * 0.5, -PI * 0.5, turned - PI * 0.5, 48, Color("ffb51f"), R - 20.0)
	for k in 12:
		var out := Vector2.from_angle(TAU * k / 12.0)
		var quarter := k % 3 == 0
		_watch.draw_line(out * (R - (28.0 if quarter else 23.0)), out * (R - 18.0), INK, 4.5 if quarter else 2.5, true)
	var hand := Vector2.from_angle(turned - PI * 0.5)
	_watch.draw_line(-hand * 10.0, hand * (R - 20.0), INK, 5.5, true)
	_watch.draw_circle(Vector2.ZERO, 7.5, INK, true, -1.0, true)
	_watch.draw_circle(Vector2.ZERO, 3.0, UITheme.RED, true, -1.0, true)
