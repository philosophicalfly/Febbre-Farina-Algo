extends RefCounted
## The driving rules, as plain functions over a CarState. ArcadeDriver (offline), RaceSim (server
## and client) call these in the same order: drive, obstacles, bumps, pickups. Nothing here reads a
## device, a clock or a node, and nothing plays a sound or draws: callers do that from what these
## functions return. tests/golden/ proves the numbers are those of the driver they came from.

const CarState := preload("res://scripts/sim/car_state.gd")
const Road := preload("res://scripts/world/track.gd")

const RATE := 90 ## ticks a second
const LAUNCH := 1.35 ## the extra pull off the line: a rival's, and a player's after a good start
## A player's engine on the grid: the throttle climbs it to the limiter, which cuts back and forth.
## Let go on the lamps between GOOD_FROM and GOOD_TO for a free boost, as long as any other; over that the tyres spin.
const IDLE_RPM := 900.0
const LIMITER_RPM := 9200.0
const LIMITER_CUT := 8800.0
const REV_UP := 5000.0 ## rpm a second
const REV_DOWN := 6000.0
const GOOD_FROM := 5000.0
const GOOD_TO := 8000.0
const GOOD_PULL := 2.5 ## s of LAUNCH with it
const SPIN_OFF := 1.8 ## s of spinning tyres
const SPIN_PULL := 0.3 ## of the usual pull while they spin
const TOP := 66.0 # m/s (238 km/h)
const NITRO_TOP := 87.0
const OFFROAD_TOP := 46.0
const BRAKE := 34.0
const START_NITRO := 3
const NITRO_TIME := 3.0
const NITRO_PUSH := 30.0 ## m/s^2 at full speed; a slow car gets less of it (boost_at)
const BOTTLES_AT: Array[Vector2] = [Vector2(0.15, 0.4), Vector2(0.6, 0.85)] ## the part of the lap each bottle lies in
const BOTTLE_AWAY := 6.0 ## s until a bottle is back for the driver who took it
const CAR_LEN := 4.2       # m, centre to centre when nose touches tail
const CAR_WIDE := 1.9      # m, centre to centre when doors touch
const SIDE_SHOVE := 9.0    # m/s sideways after a side knock
const PUSHED := 0.65       # share of the closing speed the car in front gains
const SLOWED := 0.85       # ... and the car behind loses
## Metres past the road edge the car may go (four car widths).
const VERGE := 6.9
## How fast the wheel moves the car across the road (m/s).
const SIDE := 11.0
## Running straight on in a bend: how fast the car goes wide per unit of v^2 x curvature, and the
## most it can. Kept under SIDE, and fully cancelled by holding the wheel into the bend.
const WIDE := 0.35
const WIDE_MAX := 9.35
## Road covered per unit of speed: the cars move a fifth quicker than the speedometer reads.
const PACE := 1.2
## The tyres' cornering limit (road speed^2 x curvature, m/s^2), alone and while drifting. It only
## bites in the hard corners (radius under HARD_FROM, fully under HARD_FULL metres).
const GRIP_LIMIT := 64.0
const DRIFT_LIMIT := 120.0
const HARD_FROM := 80.0
const HARD_FULL := 68.0
## Share of SIDE the wheel does with grip, how much more it does while drifting and how far the tail
## steps out.
const GRIP_STEER := 0.85
const DRIFT_BITE := 1.48
const DRIFT_ANGLE := deg_to_rad(34.0)
## How long a drift takes to steer fully, and the rate (1/s) at which the tail follows it out.
const DRIFT_IN := 0.4
const DRIFT_SWING := 5.5
## A locked drift turns this share of the full arc with the wheel held against it (1: held into it).
const DRIFT_WIDEST := 0.45
## The slide: it starts SLIDE_DELAY after the button, once the tail is already out, builds over
## SLIDE_IN and carries the car SLIDE m/s outwards. In all the car turns about as hard as with grip
## (SIDE x DRIFT_BITE - SLIDE), sideways. Tyre marks and smoke follow the slide, not the button.
const SLIDE := 5.4
const SLIDE_DELAY := 0.12
const SLIDE_IN := 0.28
const SLIDE_OUT := 0.18
## Any drift, turning or straight, bleeds speed progressively and never more than DRIFT_LOSS of the
## speed it started at. DRIFT_EASE: share of what is left to lose that goes each second.
const DRIFT_LOSS := 0.15
const DRIFT_EASE := 0.9
## Share of top speed lost cornering flat out, and how fast it goes (m/s^2).
const CORNER_LOSS := 0.04
const CORNER_RATE := 3.0
## Posts and signs above SPIN_AT throw the car into a spin; hit square above ROLL_AT they roll
## it. Loose junk only spins a car clipped by a corner above SPIN_SOFT.
const SPIN_AT := 24.0
const ROLL_AT := 50.0
const SPIN_SOFT := 70.0
const ROLL_TIME := 0.55
const SPIN_TIME := 0.65
## The most the nose may ever turn away from the road's direction.
const MAX_YAW := deg_to_rad(42.0)
## The logistic curve of speed over time: how steep it is (1/s) and where on the S a standing car
## starts (0..1; the middle, 0.5, is where it pulls hardest). About 11 s to flat out.
const RISE := 0.55
const RISE_FROM := 0.15
## Obstacle kind of the sector poles (ThemeWorld.POLE_KIND; a test keeps the two equal).
const POLE_KIND := 7
## Roads that are not paved. On them the car handles LOOSE_HOLD as well: it answers the wheel less,
## goes wide more, and slides in the hard corners sooner; and its tail steps out LOOSE_ANGLE as far.
const LOOSE: Array[StringName] = [&"gravel", &"dirt", &"sand", &"grass", &"snow", &"ice"]
const LOOSE_HOLD := 0.85
const LOOSE_ANGLE := 0.78
## How long a knocked-over thing stays down.
const DOWN_TICKS := 9 * RATE


## A stuck car got out: stopped, pointing down the road, in its middle, out of any crash.
static func unstick(st: CarState) -> void:
	st.lat = 0.0
	st.v = 0.0
	st.yaw = 0.0
	st.steer = 0.0
	st.nitro_left = 0.0
	st.crash_t = -1.0
	st.drift_dir = 0.0
	st.drift_from = 0.0


## The curvature (1/m) of the road just ahead of `s`, + to the left.
static func bend_at(t: Road, s: float) -> float:
	return t.forward_at_abs(s).signed_angle_to(t.forward_at_abs(s + 24.0), Vector3.UP) / 24.0


## 1 in a hard corner, 0 in one that is taken flat out.
static func hardness(sharp: float) -> float:
	return smoothstep(1.0 / HARD_FROM, 1.0 / HARD_FULL, sharp)


## How well a car handles on the road at `s`: 1 on a paved one.
static func hold_at(t: Road, s: float) -> float:
	return LOOSE_HOLD if t.surface(t.index_at_abs(s)) in LOOSE else 1.0


## How far out a drift is that has been held for `held` seconds: 0 at its start, 1 from DRIFT_IN on.
static func drift_out(held: float) -> float:
	return smoothstep(0.0, DRIFT_IN, held)


## The wheel's sideways speed at full lock and full pace (m/s), in a drift held for `held` seconds or with grip.
static func side_speed(drifting: bool, held: float) -> float:
	return SIDE * lerpf(GRIP_STEER, DRIFT_BITE, drift_out(held) if drifting else 0.0)


## One tick of a player's engine on the grid (rivals are always in the green).
static func rev(st: CarState, thr: float, dt: float) -> void:
	st.rev = maxf(st.rev, IDLE_RPM)
	if thr > 0.1:
		st.rev += REV_UP * dt
		if st.rev >= LIMITER_RPM:
			st.rev = LIMITER_CUT
	else:
		st.rev = maxf(st.rev - REV_DOWN * dt, IDLE_RPM)


## GO: what the revs are worth, judged on the first tick the car is driven. Whether they fire a turbo.
static func _leave_line(st: CarState) -> bool:
	var good := st.rev >= GOOD_FROM and st.rev <= GOOD_TO
	if st.rev > GOOD_TO:
		st.spin_left = SPIN_OFF
	elif good:
		st.nitro_left = NITRO_TIME
		st.launch_left = int(GOOD_PULL * RATE)
	st.rev = 0.0
	return good


## One tick of one car from its controls. `player` is false while nothing drives it (a crash).
## Returns what the caller needs to show: "fired", "recovered" (a spin or roll just ended),
## "offroad", "sharp", "cruise" and "from_s".
static func drive(st: CarState, thr: float, brk: float, turn: float, drift_button: bool, fire: bool,
		player: bool, t: Road, dt: float) -> Dictionary:
	var fired := st.rev > 0.0 and _leave_line(st)
	var spinning := st.spin_left > 0.0
	st.spin_left = maxf(st.spin_left - dt, 0.0)
	if player and fire and st.nitro > 0 and st.nitro_left <= 0.0 and not spinning:
		st.nitro -= 1
		st.nitro_left = NITRO_TIME
		fired = true
	st.nitro_left = maxf(st.nitro_left - dt, 0.0)
	# a rival that brakes gives its boost up, or the boost would carry it off the corner
	if brk > 0.05 and not st.can_skid:
		st.nitro_left = 0.0

	var half := t.half_width(t.index_at_abs(st.s))
	var offroad := absf(st.lat) > half + 0.6
	# the road's bend just ahead: + turns left
	var bend := bend_at(t, st.s)
	var sharp := absf(bend)
	var hold := hold_at(t, st.s)
	st.steer = move_toward(st.steer, turn, (9.0 if absf(turn) > absf(st.steer) else 12.0) * dt)

	# speed
	var cruise := TOP * st.top_mult
	var top := (NITRO_TOP if st.nitro_left > 0.0 else TOP) * st.top_mult
	# the drift locks to the first side pushed and keeps it until the button is let go
	if not drift_button:
		st.drift_dir = 0.0
	elif st.drift_dir == 0.0 and absf(turn) > 0.25 and st.v > 12.0 and st.crash_t < 0.0:
		st.drift_dir = signf(turn)
	# (a drift under way goes on down to the speed it may bleed to)
	var fast := st.v > (12.0 * (1.0 - DRIFT_LOSS) if st.drift_from > 0.0 else 12.0)
	st.drifting = drift_button and st.drift_dir != 0.0 and fast and st.crash_t < 0.0
	# no side chosen yet: a slide straight ahead, smoke and marks but no move across the road
	var skidding := st.can_skid and drift_button and st.drift_dir == 0.0 and fast and st.crash_t < 0.0
	# what the front wheels do: in a player's drift the wheel only tightens or widens the locked arc
	var wheel := st.steer
	if st.drifting and st.can_skid:
		wheel = st.drift_dir * lerpf(DRIFT_WIDEST, 1.0, clampf((st.steer * st.drift_dir + 1.0) * 0.5, 0.0, 1.0))
	elif skidding:
		wheel = 0.0
	var cornering := clampf(sharp / 0.006, 0.0, 1.0) * clampf(absf(wheel), 0.0, 1.0)
	st.drift_t = st.drift_t + dt if st.drifting or skidding else 0.0
	if st.drifting:
		st.slip_side = st.drift_dir
	elif skidding:
		st.slip_side = 0.0
	var sliding := (st.drifting or skidding) and st.drift_t > SLIDE_DELAY
	st.slip = move_toward(st.slip, 1.0 if sliding else 0.0, dt / (SLIDE_IN if sliding else SLIDE_OUT))
	if st.crash_t >= 0.0:
		st.slip = 0.0
	if not (st.drifting or skidding):
		st.drift_from = 0.0
	elif st.drift_from <= 0.0 or st.nitro_left > 0.0:
		st.drift_from = st.v
	var loss := CORNER_LOSS * cornering
	var pull := pull_at(st.v, cruise) * st.accel_mult * (LAUNCH if st.launch_left > 0 else SPIN_PULL if spinning else 1.0)
	if st.crash_t >= 0.0:
		st.v = move_toward(st.v, 12.0, 14.0 * dt)
	elif st.nitro_left > 0.0:
		st.v = move_toward(st.v, top, boost_at(st.v, cruise, pull) * dt)
	elif not player:
		st.v = move_toward(st.v, 0.0, 14.0 * dt)
	elif brk > 0.05:
		st.v = move_toward(st.v, 0.0, BRAKE * brk * dt)
	elif st.drifting or skidding:
		var floor_v := st.drift_from * (1.0 - DRIFT_LOSS)
		if st.v > floor_v:
			st.v = maxf(st.v - maxf((st.v - floor_v) * DRIFT_EASE, 0.8) * dt, floor_v)
		elif thr > 0.05: # braked below it: the throttle brings it back that far, no further
			st.v = move_toward(st.v, floor_v, pull_at(st.v, cruise) * dt)
	elif thr > 0.05:
		var goal := top * thr * (1.0 - loss)
		if st.v > goal:
			# a corner takes a little; coming down from nitro takes more
			st.v = move_toward(st.v, goal, (CORNER_RATE if st.v < cruise * 1.01 else 12.0) * dt)
		else:
			st.v = move_toward(st.v, goal, pull * dt)
	else:
		st.v = move_toward(st.v, 0.0, 6.0 * dt)
	if offroad and st.v > OFFROAD_TOP and st.nitro_left <= 0.0:
		st.v = move_toward(st.v, OFFROAD_TOP, 20.0 * dt)

	# across the road: the wheel, the car running straight on in a bend, and knocks
	var side := wheel * smoothstep(0.0, 30.0, st.v) * side_speed(st.drifting, st.drift_t) * hold
	var into := clampf(-wheel * signf(bend), 0.0, 1.0)
	var wide := (go_wide(st.v * PACE, sharp) / hold * (1.0 - into) + understeer(st.v * PACE, sharp, st.drifting, hold)) * signf(bend)
	if st.crash_t >= 0.0:
		# a roll throws the car towards the corner that was hit, a spin away from it
		st.lat += st.crash_side * (6.0 if st.rolling else -4.0) * (1.0 - st.crash_t) * dt
	else:
		# the tail has gone: the car washes a little towards the outside
		st.lat += (side + wide - st.slip_side * SLIDE * smoothstep(0.0, 1.0, st.slip)) * dt
	st.lat += st.shove * dt
	st.shove = move_toward(st.shove, 0.0, 12.0 * dt)
	st.lat = clampf(st.lat, -(half + VERGE), half + VERGE)

	# nose angle: a little with the wheel, the tail out while drifting
	var slide := DRIFT_ANGLE * (1.0 if hold == 1.0 else LOOSE_ANGLE) * -st.drift_dir if st.drifting else 0.0
	var want := clampf(-wheel * deg_to_rad(10.0) + slide, -MAX_YAW, MAX_YAW)
	# the tail swings out over a moment, so the slide is seen to follow it
	st.yaw = lerpf(st.yaw, want, 1.0 - exp(-(DRIFT_SWING if st.drifting else 10.0) * dt))

	if spinning: # smoke and marks off the line, and the tail hunting; the car keeps to its line
		st.slip = 1.0
		st.slip_side = 0.0
		st.yaw = sin(st.spin_left * 15.0) * 0.1 * minf(st.spin_left, 1.0)
	st.launch_left = maxi(st.launch_left - 1, 0)
	var from_s := st.s
	st.s = t.wrap_s(st.s + st.v * PACE * dt)
	if not t.closed and st.s >= t.last_s - 4.0:
		st.s = t.last_s - 4.0 # the road ends here
		st.v = 0.0
	var recovered := false
	if st.crash_t >= 0.0:
		st.crash_t += dt / (ROLL_TIME if st.rolling else SPIN_TIME)
		if st.crash_t >= 1.0:
			st.crash_t = -1.0
			recovered = true
	return {"fired": fired, "recovered": recovered, "offroad": offroad, "sharp": sharp, "cruise": cruise, "from_s": from_s}


## Acceleration (m/s^2) at speed `v` on the logistic curve that tops out at `top`: the slope of the
## S, so it builds from a standing start, pulls hardest a third of the way up and eases off.
static func pull_at(v: float, top: float) -> float:
	var p := RISE_FROM + (1.0 - RISE_FROM) * clampf(v / top, 0.0, 1.0)
	return maxf(RISE * p * (1.0 - p) * top / (1.0 - RISE_FROM), 0.6)


## Acceleration (m/s^2) on a boost: it makes a fast car faster, but a car that hardly moves has only its engine's `pull`.
static func boost_at(v: float, top: float, pull: float) -> float:
	return lerpf(pull, NITRO_PUSH, smoothstep(0.75, 1.0, v / top))


## How fast (m/s) a car running straight on goes wide in a bend of curvature `sharp`.
static func go_wide(v: float, sharp: float) -> float:
	return clampf(v * v * sharp * WIDE, 0.0, WIDE_MAX)


## The extra a hard corner throws a car wide that is taken too fast; holding the wheel does not
## stop it, slowing down or drifting does.
static func understeer(v: float, sharp: float, drifting: bool, hold: float = 1.0) -> float:
	return clampf((v * v * sharp - (DRIFT_LIMIT if drifting else GRIP_LIMIT) * hold) * 0.9, 0.0, 28.0) * hardness(sharp)


## Roadside things near the car. `near` holds {"s", "lat", "kind", "down_until" (tick)}. Appends to
## `events`: ["knock", thing], ["pole"], ["crash", strength, side].
static func obstacles(st: CarState, near: Array, t: Road, tick: int, events: Array) -> void:
	if st.v < 4.0 or st.crash_t >= 0.0:
		return
	for o: Dictionary in near:
		if tick < int(o["down_until"]):
			continue
		var kind: int = o["kind"]
		var ds: float = t.delta_s(st.s, float(o["s"]))
		if ds < -1.0 or ds > 1.6 + st.v / 90.0 or absf(float(o["lat"]) - st.lat) > (1.15 if kind == POLE_KIND else (1.9 if kind >= 5 else 1.4)):
			continue
		o["down_until"] = tick + DOWN_TICKS
		events.append(["knock", o])
		if tick < st.safe_until:
			continue
		if kind == POLE_KIND:
			# a sector pole gives way: a knock and a little speed, never a spin
			st.v *= 0.9
			events.append(["pole"])
		else:
			crash(st, kind >= 4, float(o["lat"]) - st.lat, tick, events)


## Never stops the car. `off` is how far right of the car's middle the thing was: it picks the
## corner, and with the speed and the kind of thing, a bump, a spin or a roll.
static func crash(st: CarState, hard: bool, off: float, tick: int, events: Array) -> void:
	st.crashes += 1
	st.nitro_left = 0.0
	st.crash_side = 1.0 if off >= 0.0 else -1.0
	var clipped := absf(off) > 0.8
	var roll := hard and st.v > ROLL_AT and (not clipped or st.v > 62.0)
	var spin := not roll and ((hard and st.v > SPIN_AT) or (clipped and st.v > SPIN_SOFT))
	var strength := 0.45
	if roll or spin:
		st.rolling = roll
		st.crash_t = 0.0
		if roll:
			st.rolls += 1
		st.v = maxf(st.v * (0.5 if roll else 0.62), 14.0)
		st.safe_until = tick + ceili(((ROLL_TIME if roll else SPIN_TIME) + 0.9) * RATE)
		strength = 1.4 if roll else 0.9
	else:
		st.v = maxf(st.v * (0.55 if hard else 0.68), minf(st.v, 14.0))
		if hard:
			st.safe_until = tick + RATE / 2
			strength = 0.9
	events.append(["crash", strength, st.crash_side])


## Two cars touching: the earlier one in the running list is `a`. `coin` decides which way a dead
## centre rear hit throws them. Returns {} if they do not touch, else "side" (bool), "to" (which
## way `a` is thrown), "jolt_a", "jolt_b" (0: none) and "knock" (how loud, 0: silent).
static func bump(a: CarState, b: CarState, t: Road, coin: Callable) -> Dictionary:
	if a.held or b.held or (a.rolling and a.crash_t >= 0.0) or (b.rolling and b.crash_t >= 0.0):
		return {}
	var ds := t.delta_s(a.s, b.s) # + : b is ahead
	var dl := b.lat - a.lat
	if absf(ds) >= CAR_LEN or absf(dl) >= CAR_WIDE:
		return {}
	var hit := {"side": false, "to": 0.0, "jolt_a": 0.0, "jolt_b": 0.0, "knock": 0.0}
	if (CAR_WIDE - absf(dl)) / CAR_WIDE < (CAR_LEN - absf(ds)) / CAR_LEN:
		# side to side: both slide apart
		var away := signf(dl) if dl != 0.0 else 1.0
		var overlap := CAR_WIDE - absf(dl)
		a.lat -= away * overlap * 0.5
		b.lat += away * overlap * 0.5
		a.shove = -away * SIDE_SHOVE
		b.shove = away * SIDE_SHOVE
		a.v *= 0.975
		b.v *= 0.975
		hit["side"] = true
		hit["to"] = away
		hit["jolt_a"] = 0.55 + absf(a.v - b.v) / 30.0
		hit["jolt_b"] = hit["jolt_a"]
		hit["knock"] = 8.0 + absf(a.v - b.v)
	else:
		# nose to tail: the one in front is pushed on, the one behind loses speed
		var front := b if ds > 0.0 else a
		var back := a if ds > 0.0 else b
		var closing := back.v - front.v
		if closing > 0.0:
			front.v += closing * PUSHED
			back.v = maxf(back.v - closing * SLOWED, 0.0)
			# caught off centre, both are also thrown sideways
			var across := clampf((front.lat - back.lat) / CAR_WIDE, -1.0, 1.0)
			var side := signf(across) if absf(across) > 0.05 else (1.0 if coin.call() else -1.0)
			front.shove += side * minf(2.0 + closing * 0.3, 8.0)
			back.shove -= side * minf(1.0 + closing * 0.15, 5.0)
			if closing > 1.0:
				var for_front := 0.35 + closing / 22.0
				var for_back := 0.25 + closing / 30.0
				hit["to"] = side if front == a else -side
				hit["jolt_a"] = for_front if front == a else for_back
				hit["jolt_b"] = for_front if front == b else for_back
				hit["knock"] = 5.0 + closing
		back.s = t.wrap_s(front.s - CAR_LEN)
	return hit


## The places {"s", "lat"} of the bottles of one race, well apart, the same for every player.
static func bottle_spots(t: Road, dice: RandomNumberGenerator) -> Array:
	return BOTTLES_AT.map(func(part: Vector2) -> Dictionary:
		return {"s": t.wrap_s(t.start_s + dice.randf_range(part.x, part.y) * t.length),
				"lat": dice.randf_range(-1.0, 1.0) * (t.half_width(0) - 1.6)})


## Gives a player the bottles they drove over since `from_s`; answers how many. A bottle is then away
## for them alone.
static func pick_up(st: CarState, from_s: float, bottles: Array, t: Road, dt: float) -> int:
	var got := 0
	for k in bottles.size():
		st.bottles_away[k] = maxf(st.bottles_away[k] - dt, 0.0)
		if st.bottles_away[k] <= 0.0 and takes(st, from_s, bottles[k], t):
			st.bottles_away[k] = BOTTLE_AWAY
			st.nitro += 1
			got += 1
	return got


## Whether a car that just came from `from_s` drove over the bottle at {"s", "lat"}. The whole
## stretch of the tick counts, so speed cannot skip over it.
static func takes(st: CarState, from_s: float, bottle: Dictionary, t: Road) -> bool:
	var moved := maxf(t.delta_s(from_s, st.s), 0.0)
	var ahead := t.delta_s(from_s, float(bottle["s"]))
	return ahead >= -2.5 and ahead <= moved + 2.5 and absf(float(bottle["lat"]) - st.lat) <= 3.2
