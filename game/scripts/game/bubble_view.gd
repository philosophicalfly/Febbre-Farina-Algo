class_name BubbleView
extends Control
## The speech bubble of the car now talking, in one camera's picture: a slanted white panel with a
## red edge behind it, as in the menus, and black lettering, smaller the further away the car is, stuck to the car as it moves.

const UITheme := preload("res://scripts/ui/ui_theme.gd")
const INK := Color("101010")
const NEAR := 8.0 ## metres: at this distance and closer the balloon is full size
const PX := 27
const LEAN := 0.32 ## of the panel's height: how far its top is ahead of its foot
const RED := UITheme.RED
const FLANK := 1.15 ## metres out from the middle of the car: where the tail points

var bubbles: Bubbles
var camera: Camera3D ## null: whichever camera the viewport is using
var scale_text := 1.0
var _shown := false
var _side := 1.0 ## which way this balloon leans, chosen when it first shows and kept
var _sided := -1 ## the line that side was chosen for


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	process_priority = 1000 # after the cameras have moved


func _process(_delta: float) -> void:
	var talking := bubbles != null and is_instance_valid(bubbles) and is_instance_valid(bubbles.speaker)
	if talking or _shown:
		queue_redraw()
	_shown = talking


func _draw() -> void:
	if bubbles == null or not is_instance_valid(bubbles) or not is_instance_valid(bubbles.speaker):
		return
	var cam := camera if camera != null else get_viewport().get_camera_3d()
	if cam == null:
		return
	# where the car is drawn this frame, not where the last physics tick left it
	var head := bubbles.speaker.get_global_transform_interpolated().origin + Vector3.UP * 1.15
	var dist := cam.global_position.distance_to(head)
	if cam.is_position_behind(head) or dist > 70.0:
		return
	# (a split view lays its overlay out in screen units on a layer that is scaled up)
	var layer := get_canvas_layer_node()
	var scaled: Vector2 = layer.scale if layer != null else Vector2.ONE
	var at := cam.unproject_position(head) / scaled
	var area := size if size.x > 1.0 else get_viewport_rect().size
	if at.x < 0.0 or at.x > area.x:
		return
	var font: Font = UITheme.FONT_TITLE
	var words := font.get_string_size(bubbles.text, HORIZONTAL_ALIGNMENT_LEFT, -1, PX)
	var card := Vector2(words.x + 52.0, PX + 26.0)
	var pop := minf(1.0, 0.6 + bubbles.age * 4.0) # it pops up
	var k := clampf(NEAR / dist, 0.3, 1.0) * scale_text * pop
	# beside the car, level with its roof so it stays off the horizon, towards the middle of the
	# picture: a car on the left speaks to the right, one on the right to the left
	if _sided != bubbles.said:
		_sided = bubbles.said
		_side = 1.0 if at.x < area.x * 0.5 else -1.0
	var side := _side
	# drawn about the tip of the tail, then scaled: the whole balloon keeps the car's perspective
	var flank := cam.unproject_position(head + cam.global_basis.x * FLANK * side) / scaled
	draw_set_transform(Vector2(flank.x, at.y), 0.0, Vector2(k, k))
	var box := Rect2(Vector2(36.0 if side > 0.0 else -36.0 - card.x, -card.y * 0.5 - 28.0), card)
	var near := box.position.x if side > 0.0 else box.end.x # the balloon's edge by the car
	var lean := card.y * LEAN
	var panel := PackedVector2Array([Vector2(box.position.x + lean, box.position.y), Vector2(box.end.x + lean, box.position.y),
			Vector2(box.end.x - lean, box.end.y), Vector2(box.position.x - lean, box.end.y)])
	var foot := near + side * 16.0
	var tail := PackedVector2Array([Vector2(foot, box.end.y - 24.0), Vector2(foot, box.end.y - 5.0), Vector2.ZERO])
	draw_colored_polygon(Transform2D(0.0, Vector2(7.0, 7.0)) * panel, RED)
	draw_polyline(PackedVector2Array([tail[0], tail[2], tail[1]]), INK, 8.0, true)
	draw_polyline(panel + PackedVector2Array([panel[0], panel[1]]), INK, 8.0, true)
	draw_colored_polygon(panel, Color.WHITE)
	draw_colored_polygon(tail, Color.WHITE)
	draw_string(font, box.position + Vector2(26.0, 13.0 + PX * 0.84), bubbles.text, HORIZONTAL_ALIGNMENT_LEFT, -1, PX, INK)
