class_name ArcadeDriver
extends Node
## Every car on the road, player and rivals alike (a rival has a `brain` that works its controls). The car is frozen (no tyre simulation) and carried along the
## road. There is no driving help: hands off, the car runs straight on and goes wide in a bend, so
## the player has to turn into it. The car drifts only while the drift button is held: it turns
## tighter and loses a little speed. In the one or two hard corners of a track the tyres cannot
## hold the car flat out: brake, or drift. Speed builds along a logistic (S) curve.
## Roadside junk only costs speed. Nitro: START_NITRO charges plus the bottles on the road.

## The driving rules are CarSim's, shared with the server and online play; this node reads the
## controls, calls them and shows what happened.
const CarSim := preload("res://scripts/sim/car_sim.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const InputFrame := preload("res://scripts/sim/input_frame.gd")

const TOP := CarSim.TOP
const NITRO_TOP := CarSim.NITRO_TOP
const OFFROAD_TOP := CarSim.OFFROAD_TOP
const BRAKE := CarSim.BRAKE
const START_NITRO := CarSim.START_NITRO
const NITRO_TIME := CarSim.NITRO_TIME
const CAR_LEN := CarSim.CAR_LEN
const CAR_WIDE := CarSim.CAR_WIDE
const SIDE_SHOVE := CarSim.SIDE_SHOVE
const PUSHED := CarSim.PUSHED
const SLOWED := CarSim.SLOWED
const VERGE := CarSim.VERGE
const SIDE := CarSim.SIDE
const WIDE := CarSim.WIDE
const WIDE_MAX := CarSim.WIDE_MAX
const PACE := CarSim.PACE
const GAZE := 0.9 ## a driver looks this many seconds ahead into a bend (Land and Tatler 2001)
const GRIP_LIMIT := CarSim.GRIP_LIMIT
const DRIFT_LIMIT := CarSim.DRIFT_LIMIT
const HARD_FROM := CarSim.HARD_FROM
const HARD_FULL := CarSim.HARD_FULL
const DRIFT_BITE := CarSim.DRIFT_BITE
const DRIFT_ANGLE := CarSim.DRIFT_ANGLE
const DRIFT_WIDEST := CarSim.DRIFT_WIDEST
const DRIFT_LOSS := CarSim.DRIFT_LOSS
const SLIDE := CarSim.SLIDE
const SLIDE_DELAY := CarSim.SLIDE_DELAY
const SLIDE_IN := CarSim.SLIDE_IN
const SLIDE_OUT := CarSim.SLIDE_OUT
const CORNER_LOSS := CarSim.CORNER_LOSS
const CORNER_RATE := CarSim.CORNER_RATE
const SPIN_AT := CarSim.SPIN_AT
const ROLL_AT := CarSim.ROLL_AT
const SPIN_SOFT := CarSim.SPIN_SOFT
const ROLL_TIME := CarSim.ROLL_TIME
const SPIN_TIME := CarSim.SPIN_TIME
const MAX_YAW := CarSim.MAX_YAW
const RISE := CarSim.RISE
const RISE_FROM := CarSim.RISE_FROM
const GROUP := &"arcade_drivers"
## Top of each gear as a share of the car's top speed: 6th reaches SHIFT_RPM flat out.
const GEARS: PackedFloat32Array = [0.0, 0.17, 0.32, 0.47, 0.64, 0.82, 1.0]
const SHIFT_RPM := 7000.0
const SHIFT_PAUSE := 0.2
## Revs lost per unit of uphill grade (gained downhill), and the most a slope may move them.
const SLOPE_RPM := 4500.0
const SLOPE_RPM_MAX := 600.0

## This car's driving numbers. The names below read and write it.
var state := CarState.new()
var top_mult: float:
	get: return state.top_mult
	set(value): state.top_mult = value
var accel_mult: float:
	get: return state.accel_mult
	set(value): state.accel_mult = value
var nitro: int:
	get: return state.nitro
	set(value): state.nitro = value
var nitro_left: float:
	get: return state.nitro_left
	set(value): state.nitro_left = value
var rolls: int:
	get: return state.rolls
	set(value): state.rolls = value
var crashes: int:
	get: return state.crashes
	set(value): state.crashes = value
var _s: float:
	get: return state.s
	set(value): state.s = value
var _lat: float:
	get: return state.lat
	set(value): state.lat = value
var _v: float:
	get: return state.v
	set(value): state.v = value
var _steer: float:
	get: return state.steer
	set(value): state.steer = value
var _yaw: float:
	get: return state.yaw
	set(value): state.yaw = value
var _drifting: bool:
	get: return state.drifting
	set(value): state.drifting = value
var _crash_t: float:
	get: return state.crash_t
	set(value): state.crash_t = value
var _shove: float:
	get: return state.shove
	set(value): state.shove = value
var _rolling: bool:
	get: return state.rolling
	set(value): state.rolling = value
var _crash_side: float:
	get: return state.crash_side
	set(value): state.crash_side = value
var world: ThemeWorld
## END_ROOM metres short of the end of a road with two ends, well past its flag: time for `to_start`.
signal road_ending
const END_ROOM := 90.0
var _ending := false
var _moved_far := false ## put elsewhere since the last tick: it must not be drawn on the way
var _free_boost := false ## the boost burning is the start's, not one of the bottles
var _boost_was := [0.0, 0] ## nitro_left and nitro, a tick ago
## Online: the OnlineSession whose race this car is in, and its slot there; null offline.
var net: Node
var slot := -1
var _last_crash := -1.0
var _last_nitro := 0.0
var _shown_crash_at := 0
## A player's car, even once the AI drives it on after the flag.
var was_human := false
var car: Car
var _visuals: CarVisuals
## null: the player's controls.
var brain: RivalBrain
## Where this car model's tailpipes end (car space); the nitro flames come out of exactly these.
var exhausts: Array = []
## Where a human's controls come from: ACTIONS (player 1's input map), ARROWS (the arrow keys, for
## player 2 without a gamepad), NOBODY (let go), or a gamepad's device number (player 2).
const ACTIONS := -1
const ARROWS := -2
const NOBODY := -3
var pad: int = ACTIONS
var _back_was := false
var _fire_was := false

## How long the button has been held, how much the car is sliding (0..1) and towards which side.
var _drift_t: float:
	get: return state.drift_t
	set(value): state.drift_t = value
var _slip: float:
	get: return state.slip
	set(value): state.slip = value
var _slip_side: float:
	get: return state.slip_side
	set(value): state.slip_side = value
var _puffs: Array[ShaderMaterial] = []
var _last := Vector3.INF
var player := 0 ## 0 to 3 in split screen: whose view shows this driver's bottles
var _bottles: Array[Node3D] = [] ## the road's, as this player sees them
## Body rocking after a knock: how hard (0..1.5), its clock and which way it started.
var _wobble := 0.0
var _wobble_t := 0.0
var _wobble_side := 1.0
## Seconds the tyres go on marking the road, and where the rear wheels last marked it.
var _skid_t := 0.0
var _skid_from: Array = []
var _knock_sfx: AudioStreamPlayer3D
var _bumped_at: int = 0
var _shift_t: float = 0.0
var _down_t: float = 0.0
var _kicked := 0
var _flames: Node3D
var _smoke: Node3D
## How far the smoke has faded in (0..1), over SMOKE_FADE s, and the shade it has in a full slide.
const SMOKE_FADE := 0.3
const BOTTLE_POP := 0.3 ## s the start's bottle takes to come and to go
var _smoke_in := 0.0
var _smoke_shade := 0.0
var _nitro_sfx: AudioStreamPlayer
var _hit_sfx: AudioStreamPlayer
var _near_sfx: AudioStreamPlayer3D
var _crash_sfx: AudioStreamPlayer
var _mirror: CarMirror ## on a track with ice
var _merged: Array[GeometryInstance3D] = [] ## what is drawn of the merged mesh: its wheels turn in the shader


func _ready() -> void:
	add_to_group(GROUP)
	car = get_parent() as Car
	_visuals = car.get_node(^"Visuals")
	car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	car.freeze = true
	car.external_drive = true
	car.gear = 1
	_sync()
	var flat := car.get_node_or_null(^"Flat") as MeshInstance3D # a rival's merged mesh
	if flat != null:
		_merged.append(flat)
	if &"ice" in world.track.surface_names:
		_mirror = CarMirror.new(flat.mesh if flat != null else PaceBot.flat_meshes([car])[0])
		car.add_child(_mirror)
		_merged.append(_mirror)
	if _human():
		car.add_child(PaceBot.blob_shadow())
		_bottles = world.make_pickups(player)
		_nitro_sfx = _player("nitro")
		_hit_sfx = _player("hit")
		_crash_sfx = _player("crash")
	else:
		if brain != null:
			brain.dice.randomize()
			brain.setup(state)
		# a rival's turbo is heard when it goes off nearby
		_near_sfx = AudioStreamPlayer3D.new()
		_near_sfx.stream = load("res://assets/audio/fx/nitro.wav")
		_near_sfx.bus = &"World"
		_near_sfx.unit_size = 9.0
		_near_sfx.max_distance = 70.0
		car.add_child(_near_sfx)
	_knock_sfx = AudioStreamPlayer3D.new()
	_knock_sfx.bus = &"World"
	_knock_sfx.unit_size = 14.0
	_knock_sfx.max_distance = 110.0
	_knock_sfx.max_polyphony = 3
	car.add_child(_knock_sfx)
	was_human = _human()
	_build_flames()
	_build_smoke()


## A player at this screen (offline: the one without a brain; online: our own slot).
func _human() -> bool:
	return brain == null and (net == null or slot == net.race.slot)


## Online: show the slot's car as the prediction has it, with the picture's correction offset.
func _follow(dt: float) -> void:
	var race: RefCounted = net.race
	if race == null or slot < 0 or slot >= race.sim.cars.size():
		return
	var t := world.track
	var from_s := _s
	state.copy_from(race.sim.cars[slot])
	var seen: Vector3 = race.shown(slot)
	_s = seen.x
	_lat = seen.y
	_yaw = seen.z
	var controls: int = net.controls_of(slot)
	var thr := InputFrame.throttle(controls)
	var brk := InputFrame.brake(controls)
	var here_fwd := t.forward_at_abs(_s)
	var sharp := absf(here_fwd.signed_angle_to(t.forward_at_abs(_s + 24.0), Vector3.UP) / 24.0)
	var offroad := absf(_lat) > t.half_width(t.index_at_abs(_s)) + 0.6
	var recovered := _last_crash >= 0.0 and _crash_t < 0.0
	# a crash the server decided and we had not foreseen
	if _crash_t >= 0.0 and _last_crash < 0.0 and Time.get_ticks_msec() > _shown_crash_at + 800:
		_show_crash(1.4 if _rolling else 0.9, _crash_side)
		_shown_crash_at = Time.get_ticks_msec()
	if nitro_left > 0.0 and _last_nitro <= 0.0:
		if _human():
			_nitro_sfx.play()
		elif _near_sfx != null:
			_near_sfx.play()
	_last_crash = _crash_t
	_last_nitro = nitro_left
	_flames.visible = nitro_left > 0.0
	if _flames.visible:
		for pipe: Node3D in _flames.get_children():
			pipe.scale = Vector3(1.0, 1.0, randf_range(0.75, 1.25))
	_shift_t = maxf(_shift_t - dt, 0.0)
	if _slip > 0.15:
		_skid_t = maxf(_skid_t, 0.1)
	if state.held:
		car.rpm = maxf(state.rev, CarSim.IDLE_RPM)
	_show(dt, {"from_s": from_s, "offroad": offroad, "sharp": sharp, "cruise": TOP * top_mult, "recovered": recovered}, thr, brk, false)


## Online: what the prediction saw happen to this car in its newest ticks.
func happened(e: Array, others: Array) -> void:
	match e[0]:
		"knock":
			world.knock(world.obstacles[e[2]], car.linear_velocity)
		"pole":
			_show_pole()
		"crash":
			if Time.get_ticks_msec() > _shown_crash_at + 400:
				_shown_crash_at = Time.get_ticks_msec()
				_show_crash(e[2], e[3])
		"pickup":
			_picked_up()
		"bump":
			var other: ArcadeDriver = others[e[2]]
			if e[4] > 0.0 and other != null:
				jolt(e[3], e[4])
				other.jolt(-e[3], e[5])
				_knock_fx(other, e[6])


## Past the flag: the AI drives this car on, at an easy racing pace, while the results are up.
func take_over(flat_out := false) -> void:
	if brain != null:
		return
	pad = NOBODY
	brain = RivalBrain.new()
	brain.skill = 0.7
	brain.top = top_mult * 0.92
	brain.pull = accel_mult
	brain.lane = 0.0
	brain.dice.randomize()
	brain.setup(state)
	if flat_out: # off to the horizon on a long boost
		brain.top = top_mult * 1.15
		state.top_mult = brain.top
		state.nitro_left = 6.0
		state.v = maxf(state.v, TOP * 0.8)


func _player(sfx: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.stream = load("res://assets/audio/fx/%s.wav" % sfx)
	p.bus = &"World"
	add_child(p)
	return p


## A jet out of every tailpipe: an orange tongue around a blue-white core.
func _build_flames() -> void:
	_flames = Node3D.new()
	car.add_child(_flames)
	var slim := exhausts.size() > 1
	for at: Vector3 in exhausts:
		var pipe := Node3D.new()
		pipe.position = at
		_flames.add_child(pipe)
		for part: Array in [[0.11 if slim else 0.15, 1.5, Color(1.0, 0.38, 0.03, 0.85)], [0.06 if slim else 0.08, 0.85, Color(0.35, 0.7, 1.0, 1.0)]]:
			var mesh := CylinderMesh.new()
			mesh.top_radius = 0.0
			mesh.bottom_radius = part[0]
			mesh.height = part[1]
			mesh.radial_segments = 8
			mesh.rings = 1
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			m.albedo_color = part[2]
			mesh.material = m
			var mi := MeshInstance3D.new()
			mi.mesh = mesh
			mi.rotation.x = PI * 0.5
			mi.position.z = float(part[1]) * 0.5
			pipe.add_child(mi)
	_flames.visible = false


## Tyre smoke on tarmac: a stream of clouds boiling out of each rear wheel, growing, turning and thinning.
func _build_smoke() -> void:
	_smoke = Node3D.new()
	car.add_child(_smoke)
	for side: float in [-1.0, 1.0]:
		var skin := ShaderMaterial.new()
		skin.shader = CarFX.DUST_SHADER
		skin.set_shader_parameter("puffs", CarFX.PUFFS)
		var mesh := QuadMesh.new()
		mesh.material = skin
		var p := CPUParticles3D.new()
		p.mesh = mesh
		p.amount = 16
		p.lifetime = 0.7
		p.local_coords = false # it stays over the road where the tyre left it
		p.emitting = false
		p.position = Vector3(side * 0.62, 0.2, 1.7)
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		p.emission_sphere_radius = 0.18
		p.direction = Vector3(side * 0.08, 0.3, 1.0)
		p.spread = 20.0
		p.gravity = Vector3(0.0, 1.6, 0.0)
		p.angle_min = -180.0
		p.angle_max = 180.0
		p.angular_velocity_min = -90.0
		p.angular_velocity_max = 90.0
		p.scale_amount_min = 1.2
		p.scale_amount_max = 1.7
		p.color = Color(0.86, 0.86, 0.88)
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_smoke.add_child(p)
		_puffs.append(skin)


func _puff_smoke() -> void:
	# a loose road throws its own dust instead (CarFX)
	var sliding := _slip > 0.08 and not CarFX.THROWN.has(car.wheels[2].surface)
	_smoke_in = move_toward(_smoke_in, 1.0 if sliding else 0.0, get_physics_process_delta_time() / SMOKE_FADE)
	if sliding:
		_smoke_shade = clampf(_slip * 1.1, 0.0, 0.85)
	# the car's own velocity, in car space: the smoke starts with it
	var carried := car.global_transform.basis.inverse() * car.linear_velocity
	for i in 2:
		var p := _smoke.get_child(i) as CPUParticles3D
		p.emitting = _smoke_in > 0.0
		p.visible = p.emitting # a faded stream costs nothing: hidden particles are not simulated
		# thrown back off the tyre, and the slide carries the cloud to the outside of the bend
		var thrown := Vector3((-1.0 if i == 0 else 1.0) * 0.08 + _slip_side * 0.22, 0.3, 1.0).normalized()
		var start := carried + thrown * 6.75
		var speed := start.length()
		p.direction = start
		p.spread = rad_to_deg(atan(2.4 / maxf(speed, 6.75)))
		p.initial_velocity_min = speed * 0.9
		p.initial_velocity_max = speed
		# the air drags an eighth of its speed away by the time it has faded
		p.damping_min = speed * 0.9 * 0.125 / p.lifetime
		p.damping_max = speed * 0.125 / p.lifetime
		_puffs[i].set_shader_parameter("thick", _smoke_shade * _smoke_in)
		_puffs[i].set_shader_parameter("focus", car.get_global_transform_interpolated().origin + Vector3.UP * 0.7)


func _exit_tree() -> void:
	for bottle in _bottles:
		if is_instance_valid(bottle):
			bottle.queue_free()


func _sync() -> void:
	var t := world.track
	var i := t.nearest(car.global_position)
	_s = t.abs_s(i, car.global_position)
	_lat = t.lateral(i, car.global_position)
	_last = car.global_position


func _physics_process(dt: float) -> void:
	var t := world.track
	if t == null:
		return
	if net != null:
		_follow(dt)
		return
	# someone else moved the car (reset, respawn)
	if car.global_position.distance_to(_last) > 1.5:
		_sync()
		_v = 0.0
	var human := brain == null
	var player := (not human or car.controlled_by_player or pad >= 0 or pad == ARROWS) and _crash_t < 0.0
	var thr := 0.0
	var brk := 0.0
	var turn := 0.0
	var drift_button := false
	var fire := false
	if not human:
		state.held = car.launch_hold
		var others: Array = get_tree().get_nodes_in_group(GROUP).map(func(d: ArcadeDriver) -> CarState: return d.state)
		brain.think(dt, t, others)
		if player:
			thr = brain.throttle
			brk = brain.brake
			turn = brain.steer
			drift_button = brain.drift
			fire = brain.nitro
	elif player and pad >= 0:
		var x := Input.get_joy_axis(pad, JOY_AXIS_LEFT_X)
		thr = maxf(Input.get_joy_axis(pad, JOY_AXIS_TRIGGER_RIGHT), float(Input.is_joy_button_pressed(pad, JOY_BUTTON_A)))
		brk = float(Input.is_joy_button_pressed(pad, JOY_BUTTON_LEFT_SHOULDER)) # L1
		turn = clampf((x if absf(x) > 0.15 else 0.0) + float(Input.is_joy_button_pressed(pad, JOY_BUTTON_DPAD_RIGHT))
				- float(Input.is_joy_button_pressed(pad, JOY_BUTTON_DPAD_LEFT)), -1.0, 1.0)
		drift_button = Input.get_joy_axis(pad, JOY_AXIS_TRIGGER_LEFT) > 0.35 # L2
		var boost := Input.is_joy_button_pressed(pad, JOY_BUTTON_X) or Input.is_joy_button_pressed(pad, JOY_BUTTON_RIGHT_SHOULDER)
		fire = boost and not _fire_was
		_fire_was = boost
	elif player and pad == ARROWS:
		thr = float(Input.is_physical_key_pressed(KEY_UP))
		brk = float(Input.is_physical_key_pressed(KEY_DOWN))
		turn = float(Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_LEFT))
		drift_button = Input.is_physical_key_pressed(KEY_PERIOD)
		var boost := Input.is_physical_key_pressed(KEY_CTRL)
		fire = boost and not _fire_was
		_fire_was = boost
	elif player:
		thr = Input.get_action_strength(&"throttle")
		brk = Input.get_action_strength(&"brake")
		turn = Input.get_axis(&"steer_left", &"steer_right")
		drift_button = Input.is_action_pressed(&"handbrake")
		fire = Input.is_action_just_pressed(&"nitro")
	# select: the car stands still in the middle of the road again (either player)
	var back := _reset_down()
	if back and not _back_was and human and not car.launch_hold:
		_unstick()
	_back_was = back
	if car.launch_hold:
		if human:
			CarSim.rev(state, thr, dt)
			car.rpm = state.rev
		else:
			car.rpm = move_toward(car.rpm, 5200.0 if thr > 0.1 else CarSim.IDLE_RPM, 12000.0 * dt)
		car.throttle = thr
		car.input_throttle = thr
		car.gear = 1
		if _mirror != null:
			_reflect(dt)
		_publish(0.0, 0.0, false)
		return
	state.can_skid = human
	var did := CarSim.drive(state, thr, brk, turn, drift_button, fire, player, t, dt)
	if did["fired"]:
		if human:
			_nitro_sfx.play()
		elif _near_sfx != null:
			_near_sfx.play()
	_flames.visible = nitro_left > 0.0
	if _flames.visible:
		for pipe: Node3D in _flames.get_children():
			pipe.scale = Vector3(1.0, 1.0, randf_range(0.75, 1.25))
	_shift_t = maxf(_shift_t - dt, 0.0)
	if _slip > 0.15:
		_skid_t = maxf(_skid_t, 0.1)

	_show(dt, did, thr, brk, is_in_group(GROUP))
	if not _ending and not t.closed and _s >= t.built_s - END_ROOM:
		_ending = true
		road_ending.emit()


## Round again from the start line, for the cameras only: out of the group, no car meets it any more and
## it meets nothing. The next physics step moves the car itself (moved here, between two steps, the body
## would be put back and taken for a respawn).
func to_start() -> void:
	var t := world.track
	CarSim.unstick(state)
	_s = t.start_s
	_v = TOP * 0.8
	_ending = false
	_moved_far = true
	remove_from_group(GROUP)


## Puts the car, its effects and its dashboard where the state says. `did` is what CarSim.drive
## answered; `simulate` also meets the roadside, the other cars and the bottles (offline).
func _show(dt: float, did: Dictionary, thr: float, brk: float, simulate: bool) -> void:
	var t := world.track
	var human := _human()
	var offroad: bool = did["offroad"]
	var sharp: float = did["sharp"]
	var here := t.position_at_abs(_s, _lat)
	var dir := (t.position_at_abs(_s + 3.0, _lat) - here).normalized()
	var body := Basis.looking_at(dir, Vector3.UP).rotated(Vector3.UP, _yaw)
	var origin := here
	if did["recovered"]:
		car.remove_meta(&"cam_dir")
		car.impact.emit(0.5 if _rolling else 0.2, car.global_position)
		if _rolling and human:
			_hit_sfx.play()
	elif _crash_t >= 0.0:
		if _rolling:
			# a fast diagonal barrel roll towards the hit corner, landing back on the wheels
			var axis := (body.z * 0.85 + body.x * 0.3 * _crash_side + body.y * 0.45 * _crash_side).normalized()
			var spun := Basis(axis, -TAU * _crash_t * _crash_side) * body
			origin += body.y * 0.65 - spun.y * 0.65 + Vector3.UP * sin(_crash_t * PI) * 1.8
			body = spun
			car.set_meta(&"cam_dir", dir)
		else:
			# a flat spin, all four wheels on the road
			body = Basis(Vector3.UP, TAU * _crash_side * (1.0 - pow(1.0 - _crash_t, 2.0))) * body
			car.set_meta(&"cam_dir", dir)
	if _wobble > 0.0 and _crash_t < 0.0:
		_wobble_t += dt
		var k := _wobble * exp(-_wobble_t * 4.5) * _wobble_side
		body = body.rotated(body.z.normalized(), sin(_wobble_t * 21.0) * 0.11 * k)
		body = body.rotated(Vector3.UP, sin(_wobble_t * 14.0) * 0.17 * k)
		if _wobble_t > 0.9:
			_wobble = 0.0
	car.global_transform = Transform3D(body, origin)
	if _moved_far:
		_moved_far = false
		car.reset_physics_interpolation()
	car.linear_velocity = dir * _v * PACE
	_last = car.global_position
	if _mirror != null:
		_reflect(dt)
	_skid_marks(dt)
	_puff_smoke()

	if simulate:
		_obstacles()
		_bumps()
		if human:
			for k in CarSim.pick_up(state, did["from_s"], world.bottles, t, dt):
				_picked_up()
	for k in _bottles.size():
		_bottles[k].visible = state.bottles_away[k] <= 0.0
		_bottles[k].rotate_y(0.05)

	_gearbox(dt, did["cruise"], thr, brk, sharp, dir.y)
	car.throttle = 1.0 if nitro_left > 0.0 else thr
	car.input_throttle = thr
	car.input_brake = brk
	car.brake = brk
	_publish(_v, dt, offroad)


## How much of the start's free boost the gauge shows as a bottle beside the others: it pops up, and
## goes as it runs out. 1 for a boost out of a bottle.
func bottle_shown() -> float:
	if not _free_boost:
		return 1.0
	return clampf(minf(CarSim.NITRO_TIME - nitro_left, nitro_left) / BOTTLE_POP, 0.0, 1.0)


## The car's image in the ice under it.
func _reflect(dt: float) -> void:
	var t := world.track
	var i := t.index_at_abs(_s)
	var here := t.position_at_abs(_s, _lat)
	var road := Basis.looking_at(t.position_at_abs(_s + 3.0, _lat) - here, Vector3.UP)
	_mirror.lay(t.surface(i) == &"ice", here, road, _lat, t.half_width(i), dt)


static func pull_at(v: float, top: float) -> float:
	return CarSim.pull_at(v, top)


static func go_wide(v: float, sharp: float) -> float:
	return CarSim.go_wide(v, sharp)


static func understeer(v: float, sharp: float, drifting: bool) -> float:
	return CarSim.understeer(v, sharp, drifting)


## Six gears, climbed one at a time at SHIFT_RPM. Lifting or braking into a bend kicks down,
## two gears at most.
func _gearbox(dt: float, cruise: float, thr: float, brk: float, sharp: float, grade: float) -> void:
	var gear := clampi(car.gear, 1, 6)
	_down_t = maxf(_down_t - dt, 0.0)
	var lifted := brk > 0.05 or thr < 0.1
	if not lifted:
		_kicked = 0
	if gear < 6 and _v >= GEARS[gear] * cruise and _shift_t <= 0.0:
		gear += 1
		_shift_t = SHIFT_PAUSE
		_down_t = 0.35
	elif gear > 1 and _down_t <= 0.0:
		var below := GEARS[gear - 1] * cruise
		var kick := lifted and sharp > 0.0025 and _kicked < 2 and _v < below * 1.0 + (GEARS[gear] * cruise - below) * 0.75 \
				and SHIFT_RPM * _v / below < 7600.0
		if kick or _v < below * 0.9:
			gear -= 1
			_down_t = 0.3
			if kick:
				_kicked += 1
	car.gear = gear
	var target := maxf(SHIFT_RPM * _v / (GEARS[gear] * cruise), 1000.0)
	# the engine labours uphill and runs free downhill
	target += clampf(-grade * SLOPE_RPM, -SLOPE_RPM_MAX, SLOPE_RPM_MAX) * smoothstep(3.0, 15.0, _v)
	# spinning wheels run away from the road
	var goal := CarSim.LIMITER_CUT if state.spin_left > 0.0 else minf(target, 7800.0)
	car.rpm = lerpf(car.rpm, goal, 1.0 - exp(-14.0 * dt))


func _obstacles() -> void:
	var events: Array = []
	CarSim.obstacles(state, world.obstacles_near(_s), world.track, Engine.get_physics_frames(), events)
	for e: Array in events:
		match e[0]:
			"knock": world.knock(e[1], car.linear_velocity)
			"pole": _show_pole()
			"crash": _show_crash(e[1], e[2])


## Black marks under the rear wheels while the car is being thrown about.
func _skid_marks(dt: float) -> void:
	var on := (_skid_t > 0.0 or (_crash_t >= 0.0 and not _rolling)) and _v > 6.0
	_skid_t = maxf(_skid_t - dt, 0.0)
	if not on:
		_skid_from = []
		return
	var xf := car.global_transform
	var now := [xf * Vector3(-0.78, 0.0, 1.3), xf * Vector3(0.78, 0.0, 1.3)]
	if not _skid_from.is_empty():
		if (now[0] as Vector3).distance_to(_skid_from[0]) < 0.55:
			return
		var fx := CrashFX.of(world)
		for i in 2:
			fx.mark(_skid_from[i], now[i], 0.25 if CarFX.THROWN.has(car.wheels[2 + i].surface) else 0.82) # no rubber on loose ground
	_skid_from = now


## Car against car. Each pair is settled once, by the older of the two drivers.
func _bumps() -> void:
	for other: ArcadeDriver in get_tree().get_nodes_in_group(GROUP):
		if other.get_instance_id() <= get_instance_id():
			continue
		state.held = car.launch_hold
		other.state.held = other.car.launch_hold
		var hit := CarSim.bump(state, other.state, world.track, func() -> bool: return randf() < 0.5)
		if hit.is_empty():
			continue
		if hit["jolt_a"] > 0.0:
			jolt(hit["to"], hit["jolt_a"])
			other.jolt(-hit["to"], hit["jolt_b"])
			_knock_fx(other, hit["knock"])


## The body rocks and twitches, and the tyres scrub the road, after a knock towards `side`.
func jolt(side: float, force: float) -> void:
	if force < _wobble:
		return
	_wobble = minf(force, 1.5)
	_wobble_side = side
	_wobble_t = 0.0
	if _v > 35.0: # the jostle off the grid leaves no rubber
		_skid_t = 0.25 + _wobble * 0.45


func _knock_fx(other: ArcadeDriver, strength: float) -> void:
	var now := Time.get_ticks_msec()
	var force := clampf(strength / 24.0, 0.25, 1.3)
	var fresh := now >= _bumped_at + 350
	var point := (car.global_position + other.car.global_position) * 0.5 + Vector3.UP * 0.55
	for hit: ArcadeDriver in [self, other]:
		if now < hit._bumped_at + 350:
			continue
		hit._bumped_at = now
		if hit._human() or hit.was_human:
			hit.car.impact.emit(clampf(force * 1.1, 0.35, 1.4), hit.car.global_position)
	if fresh:
		var fx := CrashFX.of(world)
		fx.burst(point, car.linear_velocity, force, car.livery_primary)
		fx.burst(point, other.car.linear_velocity, force * 0.4, other.car.livery_primary)
		_sound_at(force)


## The crunch of metal where the cars met: every knock near a player is heard.
func _sound_at(force: float) -> void:
	_knock_sfx.stream = load("res://assets/audio/fx/%s.wav" % ("crash" if force > 0.85 else "hit"))
	_knock_sfx.volume_db = linear_to_db(clampf(0.45 + force * 0.6, 0.2, 1.0))
	_knock_sfx.pitch_scale = randf_range(0.88, 1.12)
	_knock_sfx.play()


## The reset button of this car's own controls.
func _reset_down() -> bool:
	if pad >= 0:
		return Input.is_joy_button_pressed(pad, JOY_BUTTON_BACK)
	if pad == ARROWS:
		return Input.is_physical_key_pressed(KEY_BACKSPACE)
	return pad == ACTIONS and car.controlled_by_player and Input.is_action_pressed(&"reset_car")


## Gets a stuck car out: stopped, pointing down the road, in its middle, out of any crash.
func _unstick() -> void:
	CarSim.unstick(state)
	_wobble = 0.0


## A sector pole gives way (CarSim has already taken the speed off).
func _show_pole() -> void:
	car.impact.emit(0.6, car.global_position)
	if _human():
		_crash_sfx.play()


## The picture and sound of a crash CarSim has decided.
func _show_crash(strength: float, side: float) -> void:
	car.impact.emit(strength, car.global_position)
	CrashFX.of(world).burst(car.global_position + Vector3.UP * 0.6, car.linear_velocity, strength, car.livery_primary)
	jolt(side, strength)
	if _human():
		_nitro_sfx.stop()
		(_crash_sfx if strength > 0.5 else _hit_sfx).play()
	else:
		_sound_at(strength)


func _picked_up() -> void:
	_sound(&"record")
	var game := get_node_or_null(^"/root/Game")
	if game != null:
		game.post_notice("BOOST +1")


func _sound(stinger: StringName) -> void:
	var sound := get_node_or_null(^"/root/Sound")
	if sound != null and sound.has_method(&"play_stinger"):
		sound.play_stinger(stinger)


## Everything the dashboard, the engine sound, the wheels and the dust read off the car.
func _publish(v: float, dt: float, offroad: bool) -> void:
	car.speed_kmh = v * 3.6
	car.steer = _steer
	car.input_steer = _steer
	var road_dir := world.track.forward_at_abs(_s + 4.0)
	car.gaze = road_dir.signed_angle_to(world.track.forward_at_abs(_s + 4.0 + v * PACE * GAZE), Vector3.UP) - _yaw
	car.revving = state.rev > 0.0 and _human()
	car.boost = 1.0 if nitro_left > 0.0 else 0.0
	if nitro_left > 0.0 and _boost_was[0] <= 0.0:
		_free_boost = nitro >= _boost_was[1]
	_boost_was = [nitro_left, nitro]
	car.grounded_wheels = 4
	car.airborne_time = 0.0
	car.local_velocity = Vector3(0.0, 0.0, -v * PACE)
	car.body_slip = _yaw
	car.drift_intent = _slip
	var t := world.track
	var road := &"gravel" if offroad else t.surface(t.index_at_abs(_s))
	var colour := world.ground_colour(_s, offroad)
	for w: WheelState in car.wheels:
		w.contact = _crash_t < 0.0 or not _rolling
		w.surface = road
		w.ground = colour
		w.contact_normal = Vector3.UP
		w.contact_point = car.global_transform * Vector3(w.rest_position.x, 0.0, w.rest_position.z)
		w.load = 3200.0
		w.suspension_length = car.bump_travel
		w.compression = 0.5
		w.offset_y = 0.0
		w.spin_speed = v * PACE / Car.WHEEL_RADIUS
		w.spin_angle = wrapf(w.spin_angle + w.spin_speed * dt, 0.0, TAU)
		w.steer_angle = _steer * 0.3 if w.is_front else 0.0
		w.slip_lat = _yaw
		w.slip_long = 0.0
		var rest := 0.9 if offroad else 0.2
		w.slip = rest if w.is_front else lerpf(rest, 1.3, _slip)
		w.slide_speed = v * 0.22 * _slip
		w.surface_mu = 1.2
	for mesh in _merged:
		if mesh.visible: # (the image in the ice comes and goes)
			mesh.set_instance_shader_parameter(&"wheels", Vector2(_visuals.shown_spin[0], car.wheels[0].steer_angle))
