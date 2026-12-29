extends RefCounted
## Top speed and pull of each car, in the order of Game.CARS (a test keeps the two equal); the
## server has no Game autoload, and online messages name a car by its index here.

const CARS: Array = [
	["fiat_coupe", 1.013, 1.025], ["alfa_gtv", 1.013, 1.017], ["fiat_bravo", 0.971, 0.976],
	["lancia_kappa", 1.013, 1.006], ["fiat_marea", 0.989, 0.982], ["alfa_156", 0.96, 0.941],
	["fiat_dino", 0.988, 0.984], ["maserati_merak", 1.011, 1.013], ["alfa_gtv6", 0.974, 0.979],
	["maserati_racing", 1.05, 1.08], ["alfa_sz", 1.005, 1.022],
]


static func top(i: int) -> float:
	return CARS[i][1]


static func accel(i: int) -> float:
	return CARS[i][2]
