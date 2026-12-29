extends RefCounted
## The camera of the track scenes in the menus: eight film shots of a running car, one eased into
## the next. It holds a pose relative to the car, so a change of track underneath does not move it;
## and it moves on springs, from wherever it is and however fast it goes, so asking for the next
## shot in the middle of a move never makes it jump.

## Where a shot stands and how it frames the car:
## [name, angle round the car (degrees: 0 behind it, 90 its right, 180 ahead), distance, height,
##  height of the point aimed at, lens (degrees), the car's place on screen (-1..1 across, up)]
const SHOTS := [
	["shoulder", 18.0, 8.4, 2.1, 0.8, 46.0, Vector2(0.24, 0.24)],
	["wheel", 38.0, 3.7, 0.5, 0.5, 60.0, Vector2(0.3, 0.3)],
	["hero", 168.0, 6.8, 0.75, 0.7, 44.0, Vector2(-0.12, 0.34)],
	["drone", 26.0, 21.0, 8.5, 0.5, 46.0, Vector2(0.1, 0.12)],
	["profile", 92.0, 7.0, 0.95, 0.6, 46.0, Vector2(0.0, 0.34)],
	["chase", -9.0, 5.8, 0.6, 0.8, 58.0, Vector2(-0.2, 0.3)],
	["front quarter", -138.0, 7.6, 1.5, 0.6, 44.0, Vector2(0.22, 0.36)],
	["crane", 204.0, 15.0, 4.6, 0.4, 44.0, Vector2(0.0, 0.16)],
]
const RATE := 4.2 ## of the springs, 1/s: 99.5 % of the way in 1.8 s
const CLEAR := 3.2 ## metres from the middle of the car to the lens, at least
const DRIFT := 3.0 ## degrees the shot sways once it stands

## Keep the car in the middle: for a small picture of its own instead of one behind the cards.
var centred := false

var _shot := -1
var _at := PackedFloat32Array() ## angle, distance, height, aim, lens, across, up
var _speed := PackedFloat32Array()
var _goal := PackedFloat32Array()
var _time := 0.0


func _init() -> void:
	next()
	_at = _goal.duplicate()
	_speed.resize(_at.size())


## Off to the next shot.
func next() -> void:
	_shot = (_shot + 1) % SHOTS.size()
	var s: Array = SHOTS[_shot]
	var angle := float(s[1])
	if not _at.is_empty(): # the short way round
		angle = _at[0] + wrapf(angle - _at[0], -180.0, 180.0)
	var place: Vector2 = Vector2.ZERO if centred else s[6]
	_goal = PackedFloat32Array([angle, s[2], s[3], s[4], s[5], place.x, place.y])


func advance(delta: float) -> void:
	_time += delta
	# critically damped, solved exactly: the same at any frame rate
	var fall := exp(-RATE * delta)
	for i in _at.size():
		var off := _at[i] - _goal[i]
		var push := (_speed[i] + RATE * off) * delta
		_at[i] = _goal[i] + (off + push) * fall
		_speed[i] = (_speed[i] - RATE * push) * fall


## Puts `cam` in its pose round a car at `here` heading along `heading` (level, unit length).
## `ground` gives the road's height so many metres ahead of the car.
func place(cam: Camera3D, here: Vector3, heading: Vector3, ground: Callable) -> void:
	var angle := deg_to_rad(_at[0] + DRIFT * sin(_time * 0.35))
	var far := maxf(_at[1], CLEAR)
	var right := heading.cross(Vector3.UP)
	var ahead := -cos(angle) * far
	var eye := here + right * sin(angle) * far + heading * ahead
	eye.y = maxf(ground.call(ahead), here.y - 4.0) + maxf(_at[2], 0.4)
	cam.fov = _at[4]
	cam.look_at_from_position(eye, here + Vector3.UP * _at[3], Vector3.UP)
	# turned off the car a little, which puts the car at its place on the screen
	var half := tan(deg_to_rad(cam.fov) * 0.5)
	var wide := cam.get_viewport().get_visible_rect().size.aspect() if cam.is_inside_tree() else 16.0 / 9.0
	cam.rotate_object_local(Vector3.RIGHT, -atan(_at[6] * half))
	cam.rotate_y(atan(_at[5] * half * wide))
