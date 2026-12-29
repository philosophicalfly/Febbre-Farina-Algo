extends RefCounted
## Everything about one car that decides how it drives. No nodes: the same object is used by the
## offline game, the server and the client's prediction (docs/multiplayer/04-simulation.md).

var s := 0.0 ## metres along the road
var lat := 0.0 ## metres right of the middle
var v := 0.0 ## m/s, as the speedometer reads
var steer := 0.0
var yaw := 0.0
var drifting := false
var drift_dir := 0.0 ## the side the drift is locked to until the button is let go (0: none yet)
var drift_t := 0.0 ## how long the drift button has been held
var drift_from := 0.0 ## speed the drift started at (0: not drifting)
var slip := 0.0 ## how much the car is sliding (0..1)
var slip_side := 0.0 ## ... and towards which side
var can_skid := false ## a player's car: drift held with the wheel straight skids
var crash_t := -1.0 ## -1: not crashing; else 0..1 through a spin or a roll
var rolling := false
var crash_side := 1.0
var shove := 0.0 ## sideways speed left over from a knock (m/s)
var safe_until := 0 ## tick until which nothing can crash this car
var nitro := 3
var nitro_left := 0.0
var held := false ## on the grid, before GO
var launch_left := 0 ## ticks left of the extra pull off the line
var rev := 0.0 ## a player's engine on the grid (rpm); 0 once judged at GO
var spin_left := 0.0 ## s the tyres still spin off a start with too many revs
var top_mult := 1.0
var accel_mult := 1.0
var crashes := 0
var rolls := 0
var bottles_away: Array[float] = [0.0, 0.0] ## s until each of the road's bottles (CarSim.bottle_spots) is back for this driver


func copy_from(o: RefCounted) -> void:
	s = o.s
	lat = o.lat
	v = o.v
	steer = o.steer
	yaw = o.yaw
	drifting = o.drifting
	drift_dir = o.drift_dir
	drift_t = o.drift_t
	drift_from = o.drift_from
	slip = o.slip
	slip_side = o.slip_side
	can_skid = o.can_skid
	crash_t = o.crash_t
	rolling = o.rolling
	crash_side = o.crash_side
	shove = o.shove
	safe_until = o.safe_until
	nitro = o.nitro
	nitro_left = o.nitro_left
	held = o.held
	launch_left = o.launch_left
	rev = o.rev
	spin_left = o.spin_left
	top_mult = o.top_mult
	accel_mult = o.accel_mult
	crashes = o.crashes
	rolls = o.rolls
	bottles_away.assign(o.bottles_away)
