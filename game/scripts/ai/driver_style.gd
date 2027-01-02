extends RefCounted
## How a driver drives, apart from how fast: the same for the same name in every race. Shares are 0 to 1.

## When a driver takes a boost. Each has two of these habits; what is left at the end is used up before the flag.
enum Boost { LAUNCH, EXIT, PASS, ANSWER, SAVE }

var late := 0.5 ## how late it brakes; who brakes early is faster on the straights
var inside := 0.5 ## how far it goes to the inside of a bend
var turn_in := 30.0 ## metres before a bend at which it goes there
var lane := 0.0 ## where it drives on a straight: -1 left, 1 right
var bold := 0.5 ## passes at once and through small gaps, and follows closely; else waits for a straight
var guard := 0.0 ## how much it covers the side on which somebody comes
var nerves := 0.0 ## how often it gets a hard corner wrong, more so when followed
var slide := 0.5 ## how readily it drifts
var reaction := 0.2 ## seconds
var hot := 0.5 ## a quick starter (1), or one who takes a while to warm up
var habits: Array = [Boost.EXIT, Boost.PASS]

## The regulars (Bots.STARS): [late, inside, turn_in, lane, bold, guard, nerves, slide, reaction, hot, habits]
const KNOWN := {
	"Tony Zanella": [0.95, 0.6, 20.0, 0.2, 1.0, 0.6, 0.5, 0.7, 0.05, 0.9, [Boost.PASS, Boost.ANSWER]], # a hothead
	"Bella Tartari": [0.35, 0.95, 42.0, -0.5, 0.5, 0.1, 0.0, 0.4, 0.12, 0.5, [Boost.EXIT, Boost.SAVE]], # clean lines
	"Ma Antonio": [0.25, 0.5, 34.0, 0.0, 0.3, 1.0, 0.15, 0.2, 0.25, 0.3, [Boost.ANSWER, Boost.EXIT]], # a wall
	"Chico Ambrosini": [0.7, 0.2, 26.0, 0.8, 0.75, 0.0, 0.8, 1.0, 0.08, 0.8, [Boost.LAUNCH, Boost.EXIT]], # for the crowd
	"Judith Rosetta": [0.45, 0.75, 38.0, -0.9, 0.15, 0.3, 0.05, 0.3, 0.18, 0.1, [Boost.SAVE, Boost.PASS]], # waits for her hour
	"Valente Bardini": [0.8, 0.4, 24.0, 0.5, 0.85, 0.4, 0.35, 0.8, 0.02, 1.0, [Boost.LAUNCH, Boost.PASS]], # all at once
}


func _init(known: Array = []) -> void:
	if not known.is_empty():
		late = known[0]
		inside = known[1]
		turn_in = known[2]
		lane = known[3]
		bold = known[4]
		guard = known[5]
		nerves = known[6]
		slide = known[7]
		reaction = known[8]
		hot = known[9]
		habits = known[10]


static func of(full_name: String) -> RefCounted:
	if KNOWN.has(full_name):
		return new(KNOWN[full_name])
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(full_name)
	var first := dice.randi_range(0, Boost.size() - 1)
	return new([dice.randf(), dice.randf(), dice.randf_range(18.0, 46.0), dice.randf_range(-1.0, 1.0), dice.randf(),
			maxf(dice.randf_range(-1.0, 1.0), 0.0), dice.randf() * dice.randf(), dice.randf(), dice.randf_range(0.02, 0.35), dice.randf(),
			[first, (first + dice.randi_range(1, Boost.size() - 1)) % Boost.size()]])
