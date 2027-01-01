extends Control
## One focus indicator for the whole UI: a steady red outline, parallel to the control it surrounds,
## that glides from the previously focused control to the new one.
## The glide is an offset from the focused control that decays to zero, so once it lands the
## ring follows the control exactly (lift, scale, parallax) with no lag.
## Controls may set meta "focus_radius" (float) and "focus_grow" (float) to shape the ring,
## or meta "no_focus_ring" = true to hide it (controls that draw their own focus, like map cards).

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const UIMotion := preload("res://scripts/ui/ui_motion.gd")

var _rect := Rect2()
var _radius := 30.0
var _lean := 0.0
var _alpha := 0.0
var _has_rect := false
var _owner: Control
## Glide state: where the ring still is relative to the focused control's rect.
var _off_pos := Vector2.ZERO
var _off_size := Vector2.ZERO
var _off_radius := 0.0
var _line := StyleBoxFlat.new()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 10 # over the dialogs, which stand over their page
	_line.draw_center = false
	_line.corner_detail = 12
	_line.anti_aliasing_size = 1.0
	_line.set_border_width_all(UITheme.FOCUS_LINE)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(delta: float) -> void:
	var d := UIMotion.real_delta(delta)
	var owner_ctrl := get_viewport().gui_get_focus_owner()
	var show := owner_ctrl != null and owner_ctrl.is_visible_in_tree() and not bool(owner_ctrl.get_meta(&"no_focus_ring", false))
	if show:
		var xf := owner_ctrl.get_global_transform_with_canvas()
		var inv := get_global_transform_with_canvas().affine_inverse()
		var a := inv * (xf * Vector2.ZERO)
		var b := inv * (xf * owner_ctrl.size)
		var grow := float(owner_ctrl.get_meta(&"focus_grow", 6.0))
		var target := Rect2(a, b - a).abs().grow(grow)
		# the ring runs parallel to the thing it surrounds: its own corner plus the gap
		var r := float(owner_ctrl.get_meta(&"focus_radius", _corner_of(owner_ctrl) + grow))
		if owner_ctrl != _owner:
			_owner = owner_ctrl
			if _has_rect and _alpha >= 0.02:
				_off_pos = _rect.position - target.position
				_off_size = _rect.size - target.size
				_off_radius = _radius - r
			else:
				_off_pos = Vector2.ZERO
				_off_size = Vector2.ZERO
				_off_radius = 0.0
		var k := 1.0 - UIMotion.damp(20.0, d)
		_off_pos *= k
		_off_size *= k
		_off_radius *= k
		_rect = Rect2(target.position + _off_pos, target.size + _off_size)
		_radius = r + _off_radius
		_has_rect = true
		_lean = _lean_of(owner_ctrl, _rect.size.y)
	var target_a := _effective_alpha(owner_ctrl) if show else 0.0
	_alpha = lerpf(_alpha, target_a, UIMotion.damp(16.0, d))
	queue_redraw()


static func _corner_of(c: Control) -> float:
	if c is Button:
		var sb := c.get_theme_stylebox("normal") as StyleBoxFlat
		if sb != null:
			return minf(sb.corner_radius_top_left, c.size.y * 0.5)
	return minf(UITheme.CUT_ROUND, c.size.y * 0.5)


## The ring leans as the thing it surrounds does.
static func _lean_of(c: Control, ring_height: float) -> float:
	if c is Button:
		var sb := c.get_theme_stylebox("normal") as StyleBoxFlat
		if sb != null:
			return sb.skew.x
	return UITheme.LEAN if ring_height < 90.0 else 0.0


## Product of modulate alphas up the tree, so the ring fades with its screen.
static func _effective_alpha(c: CanvasItem) -> float:
	var a := 1.0
	var n: Node = c
	while n != null:
		var ci := n as CanvasItem
		if ci != null:
			a *= ci.modulate.a
		if n is CanvasLayer:
			break
		n = n.get_parent()
	return a * c.self_modulate.a


func _draw() -> void:
	if _alpha < 0.01 or not _has_rect:
		return
	UITheme.cut(_line, int(minf(_radius, minf(_rect.size.x, _rect.size.y) * 0.5)), _lean)
	_line.border_color = Color(UITheme.RED, _alpha)
	draw_style_box(_line, _rect)
