extends RefCounted
## Top speed and pull of each car, in the order of Game.CARS (a test keeps the two equal); the
## server has no Game autoload, and online messages name a car by its index here.

const CARS: Array = [
	["fido_cupola", 1.013, 1.025], ["elfa_gvt", 1.013, 1.017], ["fido_bravata", 0.971, 0.976],
	["lanza_cappa", 1.013, 1.006], ["fido_maretta", 0.989, 0.982], ["elfa_561", 0.96, 0.941],
	["rino_ginevra", 0.988, 0.984], ["mascherati_merat", 1.011, 1.013], ["elfa_gvt6", 0.974, 0.979],
	["mascherati_racer", 1.05, 1.08], ["elfa_zs", 1.005, 1.022],
]


static func top(i: int) -> float:
	return CARS[i][1]


static func accel(i: int) -> float:
	return CARS[i][2]
