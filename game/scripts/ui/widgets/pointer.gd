extends CanvasLayer
## The mouse pointer, drawn by the game (some systems show none over it, WSLg among them).
## It appears when the mouse moves or clicks, and goes after IDLE_HIDE seconds of stillness or
## as soon as the keyboard or a pad is used.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const IDLE_HIDE := 3.0
const SIZE := 0.7 ## times the outline below
const SHAPE: PackedVector2Array = [Vector2(0, 0), Vector2(0, 34), Vector2(8.5, 26), Vector2(14, 39),
		Vector2(20.5, 36), Vector2(15, 24), Vector2(26, 24)]

var arrow := Node2D.new()
var _still_since := 0


func _ready() -> void:
	layer = 110 # above the menus and the transition ink
	process_mode = Node.PROCESS_MODE_ALWAYS
	arrow.visible = false
	arrow.draw.connect(func() -> void:
		arrow.draw_colored_polygon(SHAPE, Color.WHITE)
		var outline := SHAPE.duplicate()
		outline.append(SHAPE[0])
		arrow.draw_polyline(outline, UITheme.RED, 3.0, true))
	arrow.scale = Vector2.ONE * SIZE
	add_child(arrow)
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN # never two pointers


func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		arrow.position = (event as InputEventMouse).position
		arrow.visible = true
		_still_since = Time.get_ticks_msec()
	elif event is InputEventKey or event is InputEventJoypadButton \
			or (event is InputEventJoypadMotion and absf((event as InputEventJoypadMotion).axis_value) > 0.5):
		arrow.visible = false


func _process(_delta: float) -> void:
	# wall-clock time, so pause and slow motion do not change the wait
	if arrow.visible and Time.get_ticks_msec() - _still_since > IDLE_HIDE * 1000.0:
		arrow.visible = false
