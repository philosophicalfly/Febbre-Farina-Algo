class_name PilotPose
extends RefCounted
## How somebody sits in a car and moves there. The spine leans until head and hips are where the car has them, the
## hands hold its steering wheel and turn it, and the elbows and knees follow. None of the bones has a parent: each is
## put where it belongs.

const LOCK := 1.05 ## how far the wheel is turned at full steering (rad)
const TURN := 9.0 ## how soon the hands follow the steering, and the head the road (1/s)
const LOOK := 4.5
const LOOK_MAX := 0.62
const STRETCH := 0.12 ## how far a shoulder goes along when the wheel is out of reach
const KNEES := 0.225 ## the least from the hub of the wheel down to the knees
const UPRIGHT := 0.985 ## the straightest a back gets, as the cosine of its lean

var turned := 0.0 ## the head, to the left (rad)

var _rig: Skeleton3D
var _head: Node3D
var _wheel: Node3D
var _wheel_rest: Transform3D
var _hub: Transform3D ## the wheel, and the one the hands were sculpted on, seen from the rig
var _own_hub: Transform3D
var _neck: Vector3
var _hips: Vector3 ## as sculpted
var _lean: Basis ## what the back leans more than that
var _held := 0.0 ## how far the wheel is turned
var _rest: Dictionary = {} ## bone -> Transform3D
var _bone: Dictionary = {} ## bone -> its number in the rig


func _init(rig: Skeleton3D, head: Node3D, wheel: Node3D, head_at: Transform3D, hips_at: Transform3D, feet_at: Transform3D, hub: Transform3D, neck: Transform3D) -> void:
	_rig = rig
	_head = head
	_wheel = wheel
	_neck = neck.origin
	rig.position = head_at.origin - _neck
	for i in rig.get_bone_count():
		_rest[rig.get_bone_name(i)] = rig.get_bone_rest(i)
		_bone[rig.get_bone_name(i)] = i
	_hips = _at("Hips")
	_wheel_rest = wheel.transform
	_own_hub = hub.affine_inverse()
	_hub = Transform3D(Basis.IDENTITY, -rig.position) * _wheel_rest
	var drop := rig.position.y - hips_at.origin.y
	_lean = Basis(Vector3.RIGHT, acos(clampf(drop / _hips.length(), 0.5, UPRIGHT)) - atan2(-_hips.z, -_hips.y))
	var hips := _lean * _hips
	_rig.set_bone_pose(_bone["Hips"], Transform3D(_lean * _rest["Hips"].basis, hips))
	for side: String in ["R", "L"]:
		var out := 1.0 if side == "R" else -1.0
		var root := hips + _at("Leg" + side) - _hips
		_bend("Leg" + side, "Shin" + side, root, feet_at.origin - rig.position + Vector3(out * 0.085, 0.0, 0.0), Vector3(out * 0.3, 1.0, -0.1), _hub.origin.y - KNEES)
	move(0.0, 0.0, Vector3.ZERO, 0.0)


## Puts the wheel back as the car had it.
func let_go() -> void:
	_wheel.transform = _wheel_rest


## `steer` -1 (left) to 1, `push` which way the car's moves throw the body, `road` how far to the left the road goes (rad).
func move(step: float, steer: float, push: Vector3, road: float) -> void:
	_held = lerpf(_held, -steer * LOCK, 1.0 - exp(-TURN * step))
	turned = lerpf(turned, clampf(road, -LOOK_MAX, LOOK_MAX), 1.0 - exp(-LOOK * step))
	var spin := Transform3D(Basis(Vector3.UP, _held), Vector3.ZERO)
	_wheel.transform = _wheel_rest * spin
	# the seat holds the hips: the chest goes along with the turns and the pedals
	var sway := Basis(Vector3.BACK, clampf(-push.x * 0.22, -0.07, 0.07)) * Basis(Vector3.RIGHT, clampf(push.z * 0.3, -0.09, 0.015))
	var hips := _lean * _hips
	var chest := Transform3D(sway * _lean, hips) * Transform3D(Basis.IDENTITY, -_hips)
	_rig.set_bone_pose(_bone["Chest"], chest * (_rest["Chest"] as Transform3D))
	var held := _hub * spin * _own_hub
	for side: String in ["R", "L"]:
		var hand: Transform3D = held * (_rest["Hand" + side] as Transform3D)
		_rig.set_bone_pose(_bone["Hand" + side], hand)
		_bend("Arm" + side, "Fore" + side, chest * _at("Arm" + side), hand.origin, Vector3(0.75 if side == "R" else -0.75, -1.0, 0.05))
	# the head turns to where the road goes, leans into the bend and stays level when the body does not
	var nod := clampf(-push.z, -0.3, 0.3) * 0.12
	_head.transform = Transform3D(Basis(Vector3.BACK, turned * 0.22) * Basis(Vector3.UP, turned) * Basis(Vector3.RIGHT, nod), _rig.position + chest * _neck)


func _at(bone: String) -> Vector3:
	return (_rest[bone] as Transform3D).origin


## Lays a limb of two bones from `from` to `to`, its joint towards `hint` and no higher than `top`.
func _bend(upper: String, lower: String, from: Vector3, to: Vector3, hint: Vector3, top := INF) -> void:
	var joint := _at(lower)
	var long := _at(upper).distance_to(joint)
	var short := joint.distance_to(_at("Hand" + lower.right(1))) if lower.begins_with("Fore") else long # a shin is as long as a thigh
	var way := to - from
	from += way.normalized() * clampf(way.length() - (long + short) * 0.99, 0.0, STRETCH)
	way = to - from
	var d := clampf(way.length(), absf(long - short) + 0.01, (long + short) * 0.998)
	way = way.normalized()
	var x := (long * long - short * short + d * d) / (2.0 * d)
	var bent := from + way * x + (hint - way * hint.dot(way)).normalized() * sqrt(maxf(long * long - x * x, 0.0))
	bent.y = minf(bent.y, top)
	_lay(upper, joint - _at(upper), from, bent - from)
	_lay(lower, (_rest[lower] as Transform3D).basis.y, to - (to - bent).normalized() * short, to - bent)


## Turns a bone that pointed along `was` to point along `now`.
func _lay(bone: String, was: Vector3, from: Vector3, now: Vector3) -> void:
	_rig.set_bone_pose(_bone[bone], Transform3D(Basis(Quaternion(was.normalized(), now.normalized())) * (_rest[bone] as Transform3D).basis, from))
