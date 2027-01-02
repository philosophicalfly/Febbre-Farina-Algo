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
	["cavallari_256", 1.1, 1.078], ["lataura_devil", 1.108, 1.083], ["dermoro_16", 1.115, 1.087],
	["zago_rexo", 1.122, 1.091], ["pago_vento", 1.13, 1.096], ["buggio_100", 1.138, 1.102],
]
const V8_FROM := 11 ## the faster class: the cars from here on
const V12_FROM := 18 ## the fastest: twelve and sixteen cylinders
## The cars that start locked, in the order they open: one for every GEMS_EACH amethysts of the World Tour.
const LOCKED: Array[int] = [13, 14, 15, 16, 17, 19, 20, 21, 22, 23]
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


## The cars of `count` bots, strongest first: the better the driver the faster the car, give or take a few places
## that `dice` decides.
static func bot_grid(gems: int, count: int, dice: RandomNumberGenerator) -> Array:
	var worth := {}
	for i: int in bot_cars(gems):
		worth[i] = top(i) + dice.randf_range(-0.012, 0.012)
	var cars: Array = worth.keys()
	cars.sort_custom(func(a: int, b: int) -> bool: return worth[a] > worth[b])
	return range(count).map(func(rank: int) -> int: return cars[rank * cars.size() / count])


## How much of a car's lead over another the rivals make up. Whatever the players drive, they have the same race: a little
## over 1, because a fast car gains more from the same driving.
const FOLLOW := 1.05


## How fast the rivals run against the best of these cars of the players: {"top", "pull"}, 1 for an ordinary car.
static func rival_pace(players: Array) -> Dictionary:
	return {"top": 1.0 + FOLLOW * (players.map(top).max() - 1.0), "pull": 1.0 + FOLLOW * (players.map(accel).max() - 1.0)}
