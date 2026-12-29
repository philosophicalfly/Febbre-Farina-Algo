extends Control
## Speed streaks for one half of the split screen: thin wedges drawn from the edges towards the
## middle. Only the wedges are filled, so two halves cost next to nothing.

var car: Car

var _rng := RandomNumberGenerator.new()
var _frame := 0


func _process(_delta: float) -> void:
	_frame += 1
	if _frame % 3 == 0:
		queue_redraw()


func _draw() -> void:
	if not is_instance_valid(car):
		return
	var speed := PostFX.streaks(car)
	if speed <= 0.02:
		return
	var mid := size * Vector2(0.5, 0.54)
	var reach := mid.length()
	var colour := PackedColorArray([Color(1, 1, 1, 0.0), Color(1, 1, 1, 0.8 * speed), Color(1, 1, 1, 0.8 * speed)])
	for i in int(12 + 30 * speed):
		var a := _rng.randf() * TAU
		var dir := Vector2(cos(a), sin(a))
		var from := mid + dir * reach * _rng.randf_range(0.5, 0.8) * (1.15 - 0.2 * speed)
		var side := dir.orthogonal() * _rng.randf_range(1.4, 3.2)
		var far := mid + dir * reach * 1.15
		draw_primitive(PackedVector2Array([from, far + side, far - side]), colour, PackedVector2Array())
