class_name Pilot
extends Node3D
## Somebody at the wheel of a car: a man or a woman, with their own skin, hair and clothes, whose hair moves with the
## wind and the turns. The bodies are made to measure, one for each car (tools/febbre/build_drivers.py).

const MODELS := "res://assets/models/drivers.glb"
const SHADER := preload("res://shaders/pilot.gdshader")
const NAMES_PATH := "res://assets/names_it.json"
const WOMEN: Array[String] = ["Bella", "Judith"] ## of the regulars, whose names are in no list
const OPEN_CARS: Array[String] = ["bizarro_2000"]
## Nobody further away than this is drawn: the windows of the other cars are solid by then (ai/pace_bot.gd).
const SEEN := 45.0

const LIGHT_SKIN: Array[Color] = [Color("f0c3a0"), Color("e3ab84"), Color("cf9468")]
const DARK_SKIN: Array[Color] = [Color("9a6240"), Color("774529"), Color("57301d")]
const LIGHT_HAIR: Array[Color] = [Color("1c1410"), Color("3d2415"), Color("6b3f1f"), Color("a8763a"), Color("d2a95c"), Color("7c2f16")]
const DARK_HAIR: Array[Color] = [Color("120d0b"), Color("1e1410"), Color("32201a")]
const LIGHT_EYES: Array[Color] = [Color("3c6f8f"), Color("4b6b3a"), Color("5a3a1e")]
const TOPS: Array[Color] = [Color("a5201f"), Color("1f3f7a"), Color("20242c"), Color("e4dcc8"), Color("2f6a4a"), Color("d79a1e"), Color("6d7480")]
const SHIRTS: Array[Color] = [Color("f1ece0"), Color("23262e"), Color("8fb0cc")]
const TROUSERS: Array[Color] = [Color("26334f"), Color("2a2a2e"), Color("8a7a5c")]
const STYLES := {
	false: ["man_crop", "man_side", "man_curls", "man_long"],
	true: ["woman_bob", "woman_long", "woman_curls"],
}
const TAIL := "woman_tail" ## for women in open cars only: it stands out too far for a headrest under a roof

## The hair swings like a pendulum: how fast (1/s), how soon it rests, and how far each m/s^2 throws it.
const SWING := 9.0
const DAMPING := 0.32
const THROW := 0.011
const INSIDE := 0.22 ## the furthest it is thrown in a closed car...
const OUTSIDE := 1.0 ## ... and in an open one, over what the wind does
const WIND := 0.042 ## what each m/s of the wind adds in an open car
const WIND_MAX := 2.6

static var _models: Dictionary = {} ## name -> Mesh, or the Transform3D of a body's head

var _car: Car
var _skin := ShaderMaterial.new()
var _head := Node3D.new()
var _open := false
var _was := Vector3.ZERO ## the car's velocity a moment ago
var _push := Vector3.ZERO ## what the car's moves do to the hair, smoothed
var _pull := Vector3.ZERO
var _rate := Vector3.ZERO


## Seats somebody in `car`, in place of whoever was there. The same `who` is the same person.
static func seat(car: Car, who: int, woman: bool) -> Pilot:
	var body := (car.get_node(^"Visuals") as CarVisuals).body
	for before: Node in car.find_children("Pilot", "Pilot", true, false):
		before.free()
	var pilot := Pilot.new()
	pilot.name = "Pilot"
	pilot._car = car
	pilot._dress(car.scene_file_path.get_file().trim_prefix("car_").trim_suffix(".tscn"), who, woman)
	if body.visible:
		body.add_child(pilot)
	else: # a rival's, hidden under its merged mesh (PaceBot.flatten)
		pilot.transform = car.global_transform.affine_inverse() * body.global_transform
		car.add_child(pilot)
	return pilot


## Anybody, always the same one for the same `who`.
static func seat_any(car: Car, who: int) -> Pilot:
	return seat(car, who, hash(who) % 2 == 0)


## The driver called `full_name`.
static func seat_named(car: Car, full_name: String) -> Pilot:
	var first := full_name.get_slice(" ", 0)
	var lists: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NAMES_PATH))
	return seat(car, hash(full_name), first in WOMEN or (first in lists["female"] and not first in lists["male"]))


func _dress(car_id: String, who: int, woman: bool) -> void:
	_open = car_id in OPEN_CARS
	var dice := RandomNumberGenerator.new()
	dice.seed = who
	var pick := func(list: Array) -> Variant: return list[dice.randi_range(0, list.size() - 1)]
	var dark := dice.randf() < 0.5
	var skin: Color = pick.call(DARK_SKIN if dark else LIGHT_SKIN)
	var hair: Color = pick.call(DARK_HAIR if dark else LIGHT_HAIR)
	var iris: Color = Color("2c1a10") if dark else pick.call(LIGHT_EYES)
	var top: Color = pick.call(TOPS)
	var lips := skin.lerp(Color("a02a30"), 0.5 if woman else 0.22)
	# in the order of PALETTE in build_drivers.py
	_skin.shader = SHADER
	_skin.set_shader_parameter(&"palette", PackedColorArray([skin, lips, hair, Color("f2efe8"), iris, top, pick.call(SHIRTS), pick.call(TROUSERS),
			Color("1d1917"), Color("0c0a09")]))
	_skin.set_shader_parameter(&"lift", 0.0 if _open else 0.6)
	var kind := "woman" if woman else "man"
	_add(self, "%s_%s" % [car_id, kind])
	_head.transform = _model("%s_%s_head" % [car_id, kind])
	add_child(_head)
	_add(_head, "Head_" + kind)
	_add(_head, "Hair_" + str(pick.call(styles(woman, _open))))


static func styles(woman: bool, open: bool) -> Array:
	return STYLES[woman] + ([TAIL] if woman and open else [])


func _add(to: Node3D, model: String) -> void:
	var part := MeshInstance3D.new()
	part.mesh = _model(model)
	part.material_override = _skin
	part.visibility_range_end = SEEN
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(part)


static func _model(model: String) -> Variant:
	if _models.is_empty():
		var all := (load(MODELS) as PackedScene).instantiate()
		for n: Node3D in all.get_children():
			_models[String(n.name)] = (n as MeshInstance3D).mesh if n is MeshInstance3D else n.transform
		all.free()
	return _models[model]


func _process(delta: float) -> void:
	if delta <= 0.0 or not is_visible_in_tree():
		return
	var step := minf(delta, 0.05)
	var into := _car.global_basis.inverse()
	var velocity := _car.linear_velocity
	_push = _push.lerp(into * (velocity - _was) / delta * -THROW, 1.0 - exp(-12.0 * step))
	_was = velocity
	var most := OUTSIDE if _open else INSIDE
	var goal := _push.limit_length(most)
	if _open:
		var wind := into * -velocity * WIND
		goal += wind.limit_length(WIND_MAX) + Vector3.UP * 0.28 * minf(wind.length(), WIND_MAX)
	goal.z = maxf(goal.z, -0.12) # never through the face
	_rate += ((goal - _pull) * SWING * SWING - _rate * 2.0 * DAMPING * SWING) * step
	_pull += _rate * step
	_skin.set_shader_parameter(&"pull", _pull)
	_skin.set_shader_parameter(&"flutter", clampf(velocity.length() / 55.0, 0.0, 1.0) * (1.0 if _open else 0.05))
	# the head goes along a little: into the turn, and back and forth with the pedals
	_head.rotation = Vector3(clampf(_push.z, -0.3, 0.3) * 0.2, 0.0, clampf(_push.x, -0.3, 0.3) * 0.35)
