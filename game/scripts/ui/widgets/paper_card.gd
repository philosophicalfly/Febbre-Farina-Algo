extends PanelContainer

const UITheme := preload("res://scripts/ui/ui_theme.gd")
## Dark see-through card (see shaders/ui/paper_card.gdshader). Lays out children like a
## PanelContainer with `padding`; draws the card behind them.

const SHADER := preload("res://shaders/ui/paper_card.gdshader")
## Cards up to this tall lean; taller ones stand upright.
const SMALL_H := 210.0

@export var padding := Vector4(34, 30, 34, 30) ## left, top, right, bottom
@export var radius := 26.0
@export var mirror := false: ## leans the other way: the cards on the HUD's right side
	set(v):
		mirror = v
		_push("lean", _lean())
@export var reveal := 1.0:
	set(v):
		reveal = v
		_push("reveal", v)

var _mat: ShaderMaterial


func _init() -> void:
	_mat = ShaderMaterial.new()
	_mat.shader = SHADER
	material = _mat
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	var sb := StyleBoxEmpty.new()
	sb.content_margin_left = padding.x
	sb.content_margin_top = padding.y
	sb.content_margin_right = padding.z
	sb.content_margin_bottom = padding.w
	add_theme_stylebox_override("panel", sb)
	_push("radius", radius)
	_push("reveal", reveal)
	resized.connect(_on_resized)
	_on_resized()


func _push(param: String, value: Variant) -> void:
	if _mat != null:
		_mat.set_shader_parameter(param, value)


func _on_resized() -> void:
	_push("card_size", size)
	_push("lean", _lean())
	queue_redraw()


func _lean() -> float:
	if size.y > SMALL_H:
		return 0.0
	return -UITheme.LEAN if mirror else UITheme.LEAN


func _draw() -> void:
	# wide enough for the lean, which carries the corners past the sides
	draw_rect(Rect2(Vector2.ZERO, size).grow(1.0 + absf(_lean()) * size.y * 0.5), Color.WHITE)
