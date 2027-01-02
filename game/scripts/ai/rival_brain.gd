class_name RivalBrain
extends RefCounted
## Works a rival's controls over the car's CarState, so it runs offline (under an ArcadeDriver) and
## on the online server (under RaceSim) alike. The car is the same as the player's: same
## launch, pull, gears, drifting, nitro and crashes. `skill` (0..1) sets how hard it takes bends and whether it
## drifts them, `style` the rest; nothing depends on where the player is.

var throttle := 0.0
var brake := 0.0
var steer := 0.0
var drift := false
var nitro := false
## Past the flag: roll to a stop.
var stopping := false
const Style := preload("res://scripts/ai/driver_style.gd")
const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Road := preload("res://scripts/world/track.gd")

const PULL := 1.04 ## everyone's
const OFF_THE_LINE := 9.0 ## s of the start: everybody boosts; most keep one boost for later
const DRIFTER := 0.6 ## the least skill to drift the hard corners instead of braking for them
## A player finds two bottles on every lap, so the shorter the lap the faster the field: by LAP_WORTH for each time the lap
## goes into a race of RACE metres, more or less than the usual three. Beyond FEW and MANY it makes no more difference.
const LAP_WORTH := 0.04
const RACE := 8100.0
const FEW := 1.7
const MANY := 3.7
const USUAL := 76.0 ## m/s on average over a race, for a `top` of 1
## What the early brakers lose of their speed in a hard corner, and gain on the straights.
const EARLY := 0.06
const SLIM := 0.014
## How long a driver takes to drop off the pace, as a share of the race.
const FADE := 0.5
const WARM := 0.035 ## how much faster or slower than the field a hot or a cold starter is at first
const SPELL := 0.007 ## how much better or worse a good or a bad spell is

## How well it drives; it follows the pace of a rival that has an `even` one.
var skill := 0.95
## Its cap, as a share of a car's top speed (Game.rival_field), on average over the race. It starts on `even`, the pace
## of the strongest, and drops off it from the share `turn` of the race on (Bots.driver); -1: always `top`.
var top := 1.0
var even := -1.0
var turn := 0.0
var pull := PULL
## How much faster the whole field runs (CarSpecs.rival_pace); `skill` does not follow it.
var field_pace := 1.0
var laps := 3
## Where it is on the grid (m right of the middle); under way it moves to the lane of its style.
var lane := 0.0
## How it drives, apart from how fast.
var style := Style.new()
## The car it drives.
var st: CarState
## Its dice: seeded by the server, so a race can be run again. Thrown once, for `_salt`: what it decides under way
## depends on the place on the road (_luck), so that a player's machine and the server decide the same.
var dice := RandomNumberGenerator.new()
var _salt := 0
var _raced := 0.0 ## seconds since it left the line
var _starting := true ## off the line with the others, not put at the wheel under way
var _gone := 0.0 ## ... and metres
var _last_s := 0.0
var _wait := 0.0
var _refills := 0
var _cool := 0.0
var _urge := 0.0 ## seconds it has had a reason to boost
var _behind := 0.0 ## ... has been held up
var _cornered := INF ## ... since the last hard corner
var _beaten := INF ## ... since somebody went by
var _slip := 0.0 ## ... left of a mistake, and which
var _lifts := false
## The car it is passing, and on which side: both stay until it is by.
var _prey: CarState
var _side := 1.0


## How well a rival drives that has this share of a car's top speed.
static func skill_for(share: float) -> float:
	return remap(clampf(share, 0.76, 1.0), 0.76, 1.0, DRIFTER, 1.0)


func setup(state: CarState) -> void:
	st = state
	_salt = dice.randi()
	_wait = style.reaction * 0.5 + _luck(0) * 0.05
	_starting = st.v < 1.0
	_last_s = st.s
	_prey = null
	st.top_mult = _pace(0.0)
	st.accel_mult = pull
	st.nitro = CarSim.START_NITRO


## It takes over a car that left the line `seconds` ago. How many laps that is follows from its usual speed.
func under_way(seconds: float, t: Road) -> void:
	if _raced > 0.0:
		return
	_wait = 0.0
	_starting = false
	_raced = seconds
	_gone = t.delta_s(t.start_s, st.s)
	if t.closed:
		_gone += roundf((seconds * USUAL * top * field_pace - _gone) / t.length) * t.length
	_refills = int(_gone / t.length)


## 0 to 1, for this driver in this race the same for the same `key`.
func _luck(key: int) -> float:
	return (hash([_salt, key]) & 0xffff) / 65535.0


## Its cap after this share of the race. The field leaves the line together at the pace of the strongest; then the others
## drop off it one by one, the weakest first. Sets `skill` too.
func _pace(share: float) -> float:
	var now := top
	if even >= 0.0:
		# who changes late has to change more for the same race
		now = even + (top - even) * smoothstep(turn, turn + FADE, share) / (1.0 - turn - FADE * 0.5)
		now += (style.hot - 0.5) * 2.0 * WARM * (1.0 - smoothstep(0.1, 0.5, share))
		now *= 1.0 + SPELL * sin(TAU * (share * (1.5 + 2.5 * _luck(1)) + _luck(2))) * smoothstep(0.0, 0.1, share)
		skill = skill_for(now)
	return now * field_pace * (1.0 + (0.5 - style.late) * SLIM)


## `cars` holds the CarState of every car on the road, this one included.
func think(dt: float, t: Road, cars: Array) -> void:
	nitro = false
	if st.held:
		throttle = 1.0
		return
	if stopping:
		throttle = 0.0
		brake = 0.6
		steer = clampf(-st.lat * 0.1, -0.5, 0.5)
		drift = false
		return
	if _wait > 0.0:
		_wait -= dt
		throttle = 0.0
		return
	if _raced == 0.0 and _starting:
		st.rev = CarSim.GOOD_FROM # everyone has a good start
	_raced += dt
	_starting = _starting and _raced < OFF_THE_LINE
	var s := st.s
	_gone += t.delta_s(_last_s, s)
	_last_s = s
	var share := clampf(_gone / (t.length * (laps if t.closed else 1)), 0.0, 1.0)
	st.top_mult = _pace(share) * (1.0 + LAP_WORTH * (clampf(RACE / t.length, FEW, MANY) - 3.0) if even >= 0.0 else 1.0)
	if _gone / t.length > _refills + 0.1 + _luck(3) * 0.8: # each at a place of its own, or all would boost there
		_refills += 1
		st.nitro += 1
	var v := st.v
	throttle = 1.0
	brake = 0.0
	# the hard corners: the better drivers take them on the drift, the others brake for them
	var road := v * CarSim.PACE
	var drifter := skill >= DRIFTER
	var limit := CarSim.DRIFT_LIMIT if drifter else CarSim.GRIP_LIMIT
	for k in 8:
		var ahead := k * 16.0
		var tight := absf(CarSim.bend_at(t, s + ahead))
		if tight > 1.0 / CarSim.HARD_FROM:
			var safe := sqrt(limit * CarSim.hold_at(t, s + ahead) / tight) * (lerpf(0.93, 1.02, skill) - (1.0 - style.late) * EARLY)
			if road > sqrt(safe * safe + 2.0 * CarSim.BRAKE * lerpf(0.5, 0.72, style.late) * ahead):
				throttle = 0.0
				brake = 1.0
				break
	var here := CarSim.bend_at(t, s)
	var coming := t.forward_at_abs(s + style.turn_in).signed_angle_to(t.forward_at_abs(s + style.turn_in + 60.0), Vector3.UP) / 60.0
	var half := t.half_width(t.index_at_abs(s))
	var hard := absf(here) > 1.0 / CarSim.HARD_FROM
	# towards the inside of the bend, else its own lane
	var line := lerpf(lane, style.lane * (half - 2.5), smoothstep(3.0, 12.0, _raced))
	if absf(coming) > 0.002:
		line = -signf(coming) * (half - 3.0) * lerpf(0.25, 0.9, style.inside) + line * 0.25
	line = clampf(line, -(half - 1.6), half - 1.6)
	# pass the slower car ahead on the side with more room, and keep clear of the others; lift if there is no way yet
	if _prey != null and (t.delta_s(s, _prey.s) < -4.5 or t.delta_s(s, _prey.s) > 60.0 or _prey.v > v + 3.0):
		_prey = null
	if brake > 0.0 or hard:
		_prey = null # no passing round a hard corner
	elif _prey == null and (style.bold > 0.3 or absf(coming) < 0.004):
		_hunt(t, s, v, half, cars, dt)
	if _prey != null:
		line = _prey.lat + _side * 3.0
		if absf(line) > half - 1.0: # it closed the door
			_side = -_side
			line = _prey.lat + _side * 3.0
	elif style.guard > 0.0 and not hard:
		line += _cover(t, s, cars) * style.guard
	_err(dt, t, hard, cars)
	if _slip > 0.0 and not _lifts:
		line += signf(here) * 3.5 # it runs wide
	line = clampf(line, -(half - 1.2), half - 1.2)
	var blocked := 0.0
	_beaten += dt
	for o: CarState in cars:
		if o == st or o == _prey and absf(o.lat - st.lat) > 2.0:
			continue
		var ds := t.delta_s(s, o.s)
		var closing := v - o.v
		if ds > 0.0 and ds < 8.0 and closing < -1.0:
			_beaten = 0.0
		if ds < -4.0 or ds > 9.0 + maxf(closing, 0.0) * 1.4:
			continue
		if absf(o.lat - line) < 2.6 or (absf(ds) < 5.0 and signf(o.lat - st.lat) == signf(line - st.lat)):
			var side := signf(st.lat - o.lat) if st.lat != o.lat else 1.0
			if absf(o.lat + side * 3.0) > half - 1.0:
				side = -side
			line = o.lat + side * 3.0
		var room := 5.0 if _prey != null else 4.0 + v * lerpf(0.3, 0.06, _keen(o))
		if ds > 0.0 and ds < room + maxf(closing, 0.0) * 0.5 and absf(o.lat - st.lat) < 2.0:
			blocked = maxf(blocked, closing + 0.1)
	if blocked > 0.0:
		throttle = 0.0
		brake = 1.0 if blocked > 6.0 else brake
	if _slip > 0.0 and _lifts:
		throttle = 0.0
	drift = drifter and hard and road * road * absf(here) > CarSim.GRIP_LIMIT * CarSim.hold_at(t, s) * lerpf(1.0, 0.7, style.slide)
	_steer_to(line, t, here)
	_cornered = 0.0 if hard else _cornered + dt
	_boost(dt, share, absf(here) < 0.003 and absf(coming) < 0.0045)


## The wheel that takes the car to `line`, in the bend `here`.
func _steer_to(line: float, t: Road, here: float) -> void:
	# going wide is cancelled by holding into the bend, so solve for the wheel that gives `rate`
	var road := st.v * CarSim.PACE
	var bend_side := signf(here)
	var hold := CarSim.hold_at(t, st.s)
	var wide := CarSim.go_wide(road, absf(here)) / hold
	var rate := clampf((line - st.lat) * 0.9, -4.0, 4.0)
	var bite := CarSim.side_speed(drift, st.drift_t) * hold
	var under := CarSim.understeer(road, absf(here), drift, hold)
	var into := (wide + under - rate * bend_side) / (bite + wide)
	var want := rate / bite
	if wide > 0.0:
		want = -bend_side * into if into >= 0.0 else bend_side * (rate * bend_side - wide - under) / bite
	steer = clampf(want, -1.0, 1.0)
	# (the drift locks to the side first pushed: make that the inside of this bend)
	if drift and st.drift_dir != -bend_side:
		drift = st.drift_dir == 0.0
		if drift:
			steer = -bend_side * maxf(absf(steer), 0.3)


## Fires a boost on a `straight` once it has had a reason for as long as it takes to react.
func _boost(dt: float, share: float, straight: bool) -> void:
	_cool -= dt
	var can := straight and st.v > 24.0 and _cool <= 0.0 and st.nitro > 0 and st.nitro_left <= 0.0
	_urge = _urge + dt if can and _wants_boost(share) else 0.0
	if _urge > style.reaction and _urge > style.reaction + _luck(100 + st.nitro + _refills * 10) * (0.4 if _starting else 1.2):
		nitro = true
		_urge = 0.0
		_cool = 0.0 if _starting else CarSim.NITRO_TIME + 8.0 + 9.0 * _luck(200 + _refills)


## Whether there is a reason to boost that this driver goes by.
func _wants_boost(share: float) -> bool:
	if _starting:
		return st.nitro > (0 if Style.Boost.LAUNCH in style.habits else 1)
	if share > 0.72 + 0.2 * _luck(4):
		return true # the flag is near: a boost left over is worth nothing (SAVE waits for this)
	return Style.Boost.EXIT in style.habits and _cornered < 2.5 \
			or Style.Boost.PASS in style.habits and _prey != null \
			or Style.Boost.ANSWER in style.habits and _beaten < 3.0


## Now and then a nervous driver gets a hard corner wrong: runs wide in it or lifts too long.
func _err(dt: float, t: Road, hard: bool, cars: Array) -> void:
	_slip -= dt
	if not hard or _cornered == 0.0: # once a corner, as it begins
		return
	var followed := cars.any(func(o: CarState) -> bool: return o != st and absf(t.delta_s(st.s, o.s) + 8.0) < 7.0)
	var corner := 1000 + int(_gone / 50.0)
	if _luck(corner) < style.nerves * (0.3 if followed else 0.15):
		_lifts = _luck(corner + 100_000) < 0.5
		_slip = 0.7 if _lifts else 1.6


## How far it moves over to be in the way of a faster car coming up behind; not once that car is close.
func _cover(t: Road, s: float, cars: Array) -> float:
	for o: CarState in cars:
		if o.v <= st.v:
			continue
		var ds := t.delta_s(s, o.s)
		if ds < -7.0 and ds > -20.0:
			return clampf(o.lat - st.lat, -2.5, 2.5)
	return 0.0


## How eager it is to get by `o`: bold, or a good deal faster.
func _keen(o: CarState) -> float:
	return clampf(style.bold + (st.top_mult - o.top_mult) * 15.0, 0.0, 1.0)


## Picks the nearest car ahead that it will soon have caught, and the side of it with more room.
func _hunt(t: Road, s: float, v: float, half: float, cars: Array, dt: float) -> void:
	var nearest := INF
	for o: CarState in cars:
		if o == st or v <= o.v - 1.0 or absf(o.lat - st.lat) >= 3.5:
			continue
		var ds := t.delta_s(s, o.s)
		if ds <= 0.0 or ds >= nearest:
			continue
		var reach := 8.0 + v * lerpf(0.34, 0.15, _keen(o)) # the patient keep their distance
		if ds < reach + maxf(v - o.v, 0.0) * 2.0:
			nearest = ds
			_prey = o
	if _prey == null:
		_behind = 0.0
		return
	_behind += dt
	if _behind < style.reaction + (1.0 - _keen(_prey)) * 1.5: # it looks for a while first
		_prey = null
		return
	_behind = 0.0
	var room := [half + _prey.lat, half - _prey.lat] # left and right of it, less what its neighbours take
	for o: CarState in cars:
		if o != st and o != _prey and absf(t.delta_s(_prey.s, o.s)) < 9.0:
			var beside := int(o.lat > _prey.lat)
			room[beside] = minf(room[beside], absf(o.lat - _prey.lat) - 1.0)
	var near_side := signf(st.lat - _prey.lat) * 1.5
	_side = 1.0 if room[1] + near_side > room[0] - near_side else -1.0
