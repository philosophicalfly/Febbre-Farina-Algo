extends RivalBrain
## A driver that follows a fixed script, so two builds of the driving code can be compared tick by
## tick. No dice. It weaves across the whole road (into the roadside junk), brakes, drifts and
## fires nitro at set times; cars with a higher pace catch and hit the ones ahead.

const DT := 1.0 / 90.0
const Frame := preload("res://scripts/sim/input_frame.gd")

var pace := 1.0
var phase := 0.0
var tick := 0


func setup(state: CarState) -> void:
	st = state
	st.top_mult = pace
	st.accel_mult = pace
	st.nitro = 3


func think(_dt: float, track: Road, _cars: Array) -> void:
	var t := tick * DT
	tick += 1
	var here := track.forward_at_abs(st.s).signed_angle_to(track.forward_at_abs(st.s + 24.0), Vector3.UP) / 24.0
	var half := track.half_width(track.index_at_abs(st.s))
	var line := sin(t * 0.9 + phase) * (half + 2.5)
	# in the steps of the wire, so the game and the server get the very same wheel
	steer = Frame.turn(Frame.pack(0.0, 0.0, clampf((line - st.lat) * 0.25 - here * 60.0, -1.0, 1.0), false, false))
	throttle = 1.0
	brake = 1.0 if fposmod(t + phase, 11.0) > 10.3 else 0.0
	drift = fposmod(t + phase, 7.0) > 5.5
	nitro = tick == 220 or tick == 900
