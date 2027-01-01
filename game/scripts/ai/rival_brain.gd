class_name RivalBrain
extends RefCounted
## Works a rival's controls over the car's CarState, so it runs offline (under an ArcadeDriver) and
## on the online server (under RaceSim) alike. The car is the same as the player's: same
## launch, pull, gears, drifting, nitro and crashes. `skill` (0..1) sets how late it brakes, how
## hard it takes bends and how soon it reacts; nothing depends on where the player is.

var throttle := 0.0
var brake := 0.0
var steer := 0.0
var drift := false
var nitro := false
## Past the flag: roll to a stop.
var stopping := false
## How well it drives. The same for every rival of a race: only `top` separates them.
var skill := 0.95
## Its cap, as a share of a car's top speed (Game.rival_field).
var top := 1.0
var pull := PULL
## How much faster the whole field runs (CarSpecs.rival_pace); `skill` does not follow it.
var field_pace := 1.0
## Boosts fired one straight after another off the line, the first on the tick it moves, and the race's laps.
var burst := 1
var laps := 3
## Seconds since the flag.
var _raced := 0.0

## Everyone's pull, the extra off the line and for how long (CarSim.LAUNCH).
const PULL := 1.04
## The least skill at which a rival drifts the hard corners instead of braking for them.
const DRIFTER := 0.6
const LAUNCH_TIME := 3.0
## Turbo charges at the start and more each lap.
const CHARGES := 2
const PER_LAP := 1
## Where it likes to sit (m right of the middle) on a straight.
var lane := 0.0

const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const Road := preload("res://scripts/world/track.gd")

## The car it drives.
var st: CarState
## Its dice: seeded by the server, so a race can be run again.
var dice := RandomNumberGenerator.new()
## What sets it apart from the others, from its dice: how long it rests between two turbos, whether it
## saves them for the last lap, and how careful it is in the corners (0..1), which it makes up for on the straights.
var _rest := 1.0
var _saver := false
var _care := 0.0
var _wait := 0.0
var _cool := 0.0
var _lap := 0
## The car it is passing, and on which side: both stay until it is by.
var _prey: CarState
var _side := 1.0
## What all the care costs of its speed in a hard corner, and gives of its cap.
const EARLY := 0.06
const SLIM := 0.014


## How well a rival drives that has this share of a car's top speed.
static func skill_for(share: float) -> float:
	return remap(clampf(share, 0.76, 1.0), 0.76, 1.0, DRIFTER, 1.0)


func setup(state: CarState) -> void:
	st = state
	_wait = lerpf(0.1, 0.0, skill) + dice.randf() * 0.08
	_cool = 0.0
	_saver = dice.randf() < 0.25
	_rest = dice.randf_range(0.6, 1.6)
	_care = dice.randf()
	_prey = null
	lane += dice.randf_range(-1.4, 1.4)
	st.top_mult = top * field_pace * (1.0 + _care * SLIM)
	st.accel_mult = pull
	st.nitro = CHARGES


## It takes over a car that has left the line long ago.
func under_way() -> void:
	_wait = 0.0
	_raced = maxf(_raced, LAUNCH_TIME)


## A new lap: more turbo.
func lap() -> void:
	_lap += 1
	st.nitro += PER_LAP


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
	if _raced == 0.0:
		st.launch_left = int(LAUNCH_TIME * CarSim.RATE)
	_raced += dt
	var s := st.s
	var v := st.v
	throttle = 1.0
	brake = 0.0
	# the hard corners: the better drivers take them on the drift, the others brake for them
	var road := v * CarSim.PACE
	var drifter := skill >= DRIFTER
	var limit := CarSim.DRIFT_LIMIT if drifter else CarSim.GRIP_LIMIT
	for k in 8:
		var ahead := k * 16.0
		var tight := absf(t.forward_at_abs(s + ahead).signed_angle_to(t.forward_at_abs(s + ahead + 24.0), Vector3.UP)) / 24.0
		if tight > 1.0 / CarSim.HARD_FROM:
			var safe := sqrt(limit * CarSim.hold_at(t, s + ahead) / tight) * (lerpf(0.93, 1.02, skill) - _care * EARLY)
			if road > sqrt(safe * safe + 2.0 * CarSim.BRAKE * 0.7 * ahead):
				throttle = 0.0
				brake = 1.0
	var here := CarSim.bend_at(t, s)
	var coming := t.forward_at_abs(s + 30.0).signed_angle_to(t.forward_at_abs(s + 90.0), Vector3.UP) / 60.0
	var half := t.half_width(t.index_at_abs(s))
	# towards the inside of the bend, else its own lane
	var line := lane
	if absf(coming) > 0.002:
		line = -signf(coming) * (half - 3.0) * (lerpf(0.4, 0.85, skill) - _care * 0.25) + lane * 0.25
	line = clampf(line, -(half - 1.6), half - 1.6)
	# pass the slower car ahead on the side with more room, and keep clear of the others; lift if there is no way yet
	if _prey != null and (t.delta_s(s, _prey.s) < -4.5 or t.delta_s(s, _prey.s) > 60.0 or _prey.v > v + 3.0):
		_prey = null
	if brake > 0.0 or absf(here) > 1.0 / CarSim.HARD_FROM:
		_prey = null # no passing round a hard corner
	elif _prey == null:
		_hunt(t, s, v, half, cars)
	if _prey != null:
		line = _prey.lat + _side * 3.0
		if absf(line) > half - 1.0: # it closed the door
			_side = -_side
			line = _prey.lat + _side * 3.0
	var blocked := 0.0
	for o: CarState in cars:
		if o == st or o == _prey and absf(o.lat - st.lat) > 2.0:
			continue
		var ds := t.delta_s(s, o.s)
		var closing := v - o.v
		if ds < -4.0 or ds > 9.0 + maxf(closing, 0.0) * 1.4:
			continue
		if absf(o.lat - line) < 2.6 or (absf(ds) < 5.0 and signf(o.lat - st.lat) == signf(line - st.lat)):
			var side := signf(st.lat - o.lat) if st.lat != o.lat else 1.0
			if absf(o.lat + side * 3.0) > half - 1.0:
				side = -side
			line = o.lat + side * 3.0
		if ds > 0.0 and ds < 5.0 + maxf(closing, 0.0) * 0.5 and absf(o.lat - st.lat) < 2.0:
			blocked = maxf(blocked, closing + 0.1)
	if blocked > 0.0:
		throttle = 0.0
		brake = 1.0 if blocked > 6.0 else brake
	# going wide is cancelled by holding into the bend, so solve for the wheel that gives `rate`
	var bend_side := signf(here)
	var hold := CarSim.hold_at(t, s)
	var wide := CarSim.go_wide(road, absf(here)) / hold
	var rate := clampf((line - st.lat) * 0.9, -4.0, 4.0)
	drift = drifter and absf(here) > 1.0 / CarSim.HARD_FROM and road * road * absf(here) > CarSim.GRIP_LIMIT * hold * 0.9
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
	_cool -= dt
	var off_line := burst > 0
	# a saver keeps all but one for the last lap
	var spare := not _saver or _lap >= laps - 1 or st.nitro >= CHARGES
	if _cool <= 0.0 and st.nitro > 0 and st.nitro_left <= 0.0 \
			and (off_line or (spare and v > 24.0 and absf(here) < 0.003 and absf(coming) < 0.0045)):
		nitro = true
		burst -= 1
		_cool = CarSim.NITRO_TIME + 0.05 if off_line and burst > 0 else (lerpf(12.0, 7.0, skill) + dice.randf() * 6.0) * _rest


## Picks the nearest car ahead that it will soon have caught, and the side of it with more room.
func _hunt(t: Road, s: float, v: float, half: float, cars: Array) -> void:
	var nearest := INF
	for o: CarState in cars:
		var ds := t.delta_s(s, o.s)
		if o != st and ds > 0.0 and ds < minf(10.0 + maxf(v - o.v, 0.0) * 2.0, nearest) and v > o.v - 1.0 and absf(o.lat - st.lat) < 3.5:
			nearest = ds
			_prey = o
	if _prey == null:
		return
	var room := [half + _prey.lat, half - _prey.lat] # left and right of it, less what its neighbours take
	for o: CarState in cars:
		if o != st and o != _prey and absf(t.delta_s(_prey.s, o.s)) < 9.0:
			var beside := int(o.lat > _prey.lat)
			room[beside] = minf(room[beside], absf(o.lat - _prey.lat) - 1.0)
	var near_side := signf(st.lat - _prey.lat) * 1.5
	_side = 1.0 if room[1] + near_side > room[0] - near_side else -1.0
