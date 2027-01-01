extends RefCounted
## Top speed and pull of each car, in the order of Game.CARS (a test keeps the two equal); the
## server has no Game autoload, and online messages name a car by its index here.

const CARS: Array = [
	["fido_cupola", 1.013, 1.025], ["elfa_gvt", 1.013, 1.017], ["fido_bravata", 0.971, 0.976],
	["lanza_cappa", 1.013, 1.006], ["fido_maretta", 0.989, 0.982], ["elfa_561", 0.96, 0.941],
	["rino_ginevra", 0.988, 0.984], ["mascherati_merat", 1.011, 1.013], ["elfa_gvt6", 0.974, 0.979],
	["mascherati_racer", 1.022, 1.035], ["elfa_zs", 1.005, 1.022],
	["lanza_256", 1.03, 1.02], ["mascherati_catorode", 1.04, 1.03], ["mascherati_nordi", 1.05, 1.05],
	["tomatti_tiger", 1.06, 1.045], ["cavallari_f535", 1.075, 1.06], ["bizarro_2000", 1.085, 1.065],
	["cavallari_f04", 1.095, 1.075],
]
const V8_FROM := 11 ## the faster class: the cars from here on
## The cars that start locked, in the order they open: one for every GEMS_EACH amethysts of the World Tour.
const LOCKED: Array[int] = [13, 14, 15, 16, 17]
const GEMS_EACH := 3
const ALL_GEMS := 255 ## more than there are: everything open


static func top(i: int) -> float:
	return CARS[i][1]


static func accel(i: int) -> float:
	return CARS[i][2]


## The amethysts that open car `i`: 0 for one that is never locked.
static func gems_for(i: int) -> int:
	return GEMS_EACH * (LOCKED.find(i) + 1)


## What the bots may drive against somebody with `gems` amethysts: every open car and the next one to open.
static func bot_cars(gems: int) -> Array:
	return range(CARS.size()).filter(func(i: int) -> bool: return gems_for(i) <= gems + GEMS_EACH)


## How much faster the rivals run against these cars of the players: as the average V8 once there is one.
static func rival_pace(players: Array) -> float:
	if players.all(func(i: int) -> bool: return i < V8_FROM):
		return 1.0
	var fast := CARS.slice(V8_FROM)
	return fast.reduce(func(sum: float, car: Array) -> float: return sum + car[1], 0.0) / fast.size()
