extends RefCounted
## The winner's cup, drawn: a chequered chalice with a speed wing on each side, in gold, silver or
## bronze, or plain gray off the podium (blue: OPEN). `foot` is the bottom centre of its base, `h` its height.

const Amethyst := preload("res://scripts/ui/widgets/amethyst.gd")
const NO_GEM := -1
const OPEN := 5 ## a country open and not yet won: a blue cup

const METALS: Array = [
	[Color("ffb000"), Color("ffd94a"), Color("c97a00")],
	[Color("b9c2cf"), Color("eef2f7"), Color("7f8a99")],
	[Color("e07a4f"), Color("ffb28a"), Color("a2492b")],
	[Color("5d626d"), Color("858b97"), Color("41454f")],
	[Color("2f7fe0"), Color("7fbcff"), Color("1a4f99")],
]


## `gem`: the cut of the amethyst set into it (amethyst.gd), glowing with the time `t`.
static func paint(on: CanvasItem, foot: Vector2, h: float, place: int, gem := NO_GEM, t := 0.0) -> void:
	var tone: Array = METALS[place - 1 if place in [1, 2, 3, OPEN] else 3]
	if h < 4.0: # still popping up: too small to be cut into triangles
		return
	var u := h / 100.0
	var at := func(x: float, y: float) -> Vector2: return foot + Vector2(x, -y) * u
	var poly := func(points: Array, color: Color) -> void:
		var out := PackedVector2Array()
		for p: Array in points:
			out.append(at.call(p[0], p[1]))
		on.draw_colored_polygon(out, color)
	if gem != NO_GEM:
		Amethyst.paint_glow(on, at.call(0.0, 62.0), h * 1.05, t)
	# wings: three blades a side
	for side: float in [-1.0, 1.0]:
		for k in 3:
			var y := 84.0 - k * 13.0
			var reach := 68.0 - k * 9.0
			poly.call([[side * 24, y], [side * reach, y + 8], [side * (reach - 10), y - 2], [side * 24, y - 9]], tone[k % 2])
	# bowl, stem, base
	poly.call([[-32, 96], [32, 96], [27, 62], [12, 42], [-12, 42], [-27, 62]], tone[0])
	poly.call([[-32, 96], [-12, 96], [-12, 42], [-27, 62]], tone[1])
	poly.call([[20, 96], [32, 96], [27, 62], [12, 42]], tone[2])
	poly.call([[-36, 100], [36, 100], [34, 94], [-34, 94]], tone[1])
	poly.call([[-8, 44], [8, 44], [6, 22], [-6, 22]], tone[2])
	poly.call([[-20, 24], [20, 24], [24, 14], [-24, 14]], tone[0])
	poly.call([[-30, 15], [30, 15], [30, 0], [-30, 0]], Color("23252e"))
	if gem != NO_GEM:
		Amethyst.paint(on, at.call(0.0, 72.0), 21.0 * u, gem, t)
		return
	# the chequered flag on the bowl
	for row in 3:
		for col in 4:
			if (row + col) % 2 == 0:
				var x := -14.0 + col * 7.0
				var y := 84.0 - row * 7.0
				poly.call([[x, y], [x + 7, y], [x + 7, y - 7], [x, y - 7]], tone[2])
