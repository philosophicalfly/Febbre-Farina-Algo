extends RefCounted
## The rivals that fill empty online seats, strongest first: [name, share of a car's top speed].
## They differ only in that, as the offline field does on Normal (Game.DIFFICULTY; a test keeps the numbers).
const ROSTER: Array = [
	["Jack Stone", 1.02],
	["Max Carter", 1.008],
	["Rex Walker", 0.997],
	["Cole Turner", 0.985],
	["Duke Mason", 0.973],
	["Ty Brooks", 0.962],
	["Nico Ferrara", 0.95],
	["Bruno Sala", 0.939],
	["Dan Fox", 0.927],
	["Leo Marchetti", 0.915],
	["Sam Carver", 0.904],
	["Aldo Greco", 0.892],
	["Vince Holt", 0.88],
	["Pietro Neri", 0.869],
	["Hank Doyle", 0.857],
]
const PULL := 1.04 ## as RivalBrain.PULL
const START_TOP := 1.02 ## the best one's cap, which they all ease down from
const FIGHTERS := 3 ## as Game.RIVAL_FIGHTERS: these fire a second turbo straight off the line
const NONE := 255


static func name_of(i: int) -> String:
	return ROSTER[i][0]


## A brain for the car `state` as roster entry `i`, with dice from `seed_value`. `brain_script` is
## rival_brain.gd (not preloaded here: it is not part of the rules both ends must share).
static func brain(brain_script: GDScript, i: int, state: RefCounted, seed_value: int, lane: float, laps: int) -> RefCounted:
	var b: RefCounted = brain_script.new()
	b.top = ROSTER[i][1]
	b.skill = brain_script.skill_for(b.top)
	b.start_top = START_TOP
	b.burst = 2 if i < FIGHTERS else 1
	b.laps = laps
	b.lane = lane
	b.dice.seed = seed_value
	b.setup(state)
	return b
