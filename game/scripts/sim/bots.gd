extends RefCounted
## The rivals of every race, offline and online: their names, how strong they are and how they think.

## How good they are, by the difficulty: the best and the last of them, as shares of a car's top speed; the
## rest fall in a straight line between, and drive as well as their share (RivalBrain.skill_for). The slowest
## start in front and the fastest at the back: they have to pass each other to finish in their order.
const DIFFICULTY := {"easy": [0.952, 0.788], "normal": [1.002, 0.835], "hard": [1.087, 0.945]}
const LEVELS: Array[String] = ["", "easy", "normal", "hard"] ## of an online room; "": no bots
const COUNT := 15
const ORDINARY := {"top": 1.0, "pull": 1.0} ## CarSpecs.rival_pace of an ordinary car
const NONE := 255 ## instead of a rank: a player
## Online a rival thinks this often and holds its controls in between; its first seconds it thinks every tick.
const THINK_EVERY := 6 ## ticks
const WIDE_AWAKE := 360 ## ticks after GO
const NAMES_PATH := "res://assets/names_it.json"
## Always on the grid, and always the six fastest, in an order drawn for each championship or race.
const STARS: Array[String] = ["Tony Zanella", "Bella Tartari", "Ma Antonio", "Chico Ambrosini",
		"Judith Rosetta", "Valente Bardini"]
const STAR_WOMEN: Array[String] = ["Bella Tartari", "Judith Rosetta"]

static var _names: Dictionary = {} ## "male", "female", "surnames"


static func shuffled(list: Array, dice: RandomNumberGenerator) -> Array:
	var out := list.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var j := dice.randi_range(0, i)
		var swap: Variant = out[i]
		out[i] = out[j]
		out[j] = swap
	return out


static func _lists() -> Dictionary:
	if _names.is_empty():
		_names = JSON.parse_string(FileAccess.get_file_as_string(NAMES_PATH))
	return _names


## Some first names are in both lists: those are men.
static func is_woman(full_name: String) -> bool:
	var first := full_name.get_slice(" ", 0)
	return full_name in STAR_WOMEN or (first in _lists()["female"] and not first in _lists()["male"])


## The names of all of them, strongest first: the six regulars in a fresh order, then "First Surname", a man
## or a woman with a matching first name.
static func names(dice: RandomNumberGenerator) -> Array:
	var lists := _lists()
	var out := shuffled(STARS, dice)
	var taken := STARS.map(func(star: String) -> String: return star.get_slice(" ", 1))
	for surname: String in shuffled(lists["surnames"], dice):
		if out.size() == COUNT:
			break
		if not surname in taken:
			var first: Array = lists["male" if dice.randf() < 0.5 else "female"]
			out.append("%s %s" % [first[dice.randi_range(0, first.size() - 1)], surname])
	return out


## The share of a car's top speed of the rival of `rank` (0: the strongest).
static func share(level: String, rank: int) -> float:
	return lerpf(DIFFICULTY[level][0], DIFFICULTY[level][1], rank / float(COUNT - 1))


## Where across the road grid slot `slot` is (m right of the middle).
static func lane(slot: int) -> float:
	return (slot % 3 - 1) * 4.5


## The brain of the driver `full_name` for the car `state`, with dice from `seed_value`. `brain_script` is rival_brain.gd (not
## preloaded here: it is not part of the rules both ends must share).
## `pace`: CarSpecs.rival_pace of the players' cars.
static func brain(brain_script: GDScript, full_name: String, level: String, rank: int, state: RefCounted, seed_value: int, lane: float, laps: int, pace := ORDINARY) -> RefCounted:
	var b := driver(brain_script, full_name, level, share(level, rank), lane, laps, pace)
	b.dice.seed = seed_value
	b.setup(state)
	return b


## The same not yet at the wheel, going `top` of the cap. They all start at the pace of the
## strongest; the weaker a driver, the sooner it drops off.
static func driver(brain_script: GDScript, full_name: String, level: String, top: float, lane: float, laps: int, pace: Dictionary) -> RefCounted:
	var b: RefCounted = brain_script.new()
	b.style = brain_script.Style.of(full_name)
	b.top = top
	b.even = share(level, 0)
	b.turn = lerpf(0.2, 0.0, clampf(inverse_lerp(b.even, share(level, COUNT - 1), top), 0.0, 1.0))
	b.field_pace = pace["top"]
	b.pull *= pace["pull"]
	b.laps = laps
	b.lane = lane
	return b
