extends RefCounted
## The stone set into the trophy when the players together hold the purple time in all three sectors: a
## bright cut amethyst, in one of several cuts, and its glow.

enum Cut { ROUND, EMERALD, PEAR, MARQUISE, CRYSTAL, HEART, TRILLION }
const DEEP := Color("5510b8")
const BODY := Color("9a35ff")
const LIT := Color("e2b4ff")
const GLOW := Color("a03cff")
const LIGHT := Vector2(-0.55, -0.83) ## towards the light, on the screen
const EVERY := 0b111 ## the three sectors, a bit each
const TABLE := 0.52 ## the flat top's share of the stone

static var _halo: GradientTexture2D


static func random() -> int:
	return randi() % Cut.size()


## Whether the players won it: between them they hold the purple time in every sector. `rows` as
## RaceField.classification.
static func won(rows: Array) -> bool:
	return rows.reduce(func(held: int, row: Dictionary) -> int: return held | (row["purple"] if row["human"] else 0), 0) == EVERY


## Who won it: one player alone, or who of them holds which sector.
static func credit(rows: Array) -> String:
	var players := rows.filter(func(row: Dictionary) -> bool: return row["human"])
	for row: Dictionary in players:
		if row["purple"] == EVERY:
			return "%sPURPLE IN EVERY SECTOR" % ("" if row["name"] == "You" else str(row["name"]).to_upper() + ": ")
	return "  ·  ".join(range(3).map(func(k: int) -> String:
		var holder: Dictionary = players[players.find_custom(func(row: Dictionary) -> bool: return row["purple"] & (1 << k) != 0)]
		return "S%d %s" % [k + 1, str(holder["name"]).to_upper()]))


## The stone's outline within a circle of radius 1, y down.
static func outline(cut: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	match cut:
		Cut.EMERALD:
			return PackedVector2Array([Vector2(-0.45, -1), Vector2(0.45, -1), Vector2(0.78, -0.68), Vector2(0.78, 0.68),
					Vector2(0.45, 1), Vector2(-0.45, 1), Vector2(-0.78, 0.68), Vector2(-0.78, -0.68)])
		Cut.PEAR:
			return PackedVector2Array([Vector2(0, -1.12), Vector2(0.34, -0.5), Vector2(0.68, 0.05), Vector2(0.72, 0.5), Vector2(0.42, 0.88),
					Vector2(0, 1), Vector2(-0.42, 0.88), Vector2(-0.72, 0.5), Vector2(-0.68, 0.05), Vector2(-0.34, -0.5)])
		Cut.MARQUISE:
			return PackedVector2Array([Vector2(0, -1.2), Vector2(0.42, -0.62), Vector2(0.62, 0), Vector2(0.42, 0.62),
					Vector2(0, 1.2), Vector2(-0.42, 0.62), Vector2(-0.62, 0), Vector2(-0.42, -0.62)])
		Cut.CRYSTAL:
			return PackedVector2Array([Vector2(0, -1.15), Vector2(0.62, -0.5), Vector2(0.62, 0.6), Vector2(0, 1.1),
					Vector2(-0.62, 0.6), Vector2(-0.62, -0.5)])
		Cut.HEART:
			return PackedVector2Array([Vector2(0, -0.55), Vector2(0.38, -0.92), Vector2(0.86, -0.72), Vector2(0.98, -0.18), Vector2(0.6, 0.42),
					Vector2(0, 1), Vector2(-0.6, 0.42), Vector2(-0.98, -0.18), Vector2(-0.86, -0.72), Vector2(-0.38, -0.92)])
		Cut.TRILLION:
			return PackedVector2Array([Vector2(0, 1.1), Vector2(-0.62, 0.3), Vector2(-1.02, -0.55), Vector2(-0.72, -0.82), Vector2(0, -0.88),
					Vector2(0.72, -0.82), Vector2(1.02, -0.55), Vector2(0.62, 0.3)])
	for i in 12:
		out.append(Vector2.from_angle(TAU * i / 12.0))
	return out


## A soft purple light round `at`, breathing with the time `t`.
static func paint_glow(on: CanvasItem, at: Vector2, radius: float, t: float) -> void:
	if _halo == null:
		_halo = GradientTexture2D.new()
		_halo.fill = GradientTexture2D.FILL_RADIAL
		_halo.fill_from = Vector2(0.5, 0.5)
		_halo.fill_to = Vector2(1.0, 0.5)
		_halo.gradient = Gradient.new()
		_halo.gradient.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
		_halo.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.95), Color(1, 1, 1, 0.5), Color(1, 1, 1, 0)])
	var r := radius * (1.0 + 0.06 * sin(t * 2.6))
	on.draw_texture_rect(_halo, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(GLOW, 0.85 + 0.15 * sin(t * 2.6)))


## The stone in its setting, `r` its radius; `t` moves the sparkle.
static func paint(on: CanvasItem, at: Vector2, r: float, cut: int, t: float) -> void:
	if r < 2.0:
		return
	var rim := outline(cut)
	var grown := func(k: float) -> PackedVector2Array:
		var out := PackedVector2Array()
		for p in rim:
			out.append(at + p * r * k)
		return out
	on.draw_colored_polygon(grown.call(1.24), Color("1b0a33"))
	on.draw_colored_polygon(grown.call(1.12), Color("ffe9a8"))
	var n := rim.size()
	for i in n:
		var a := rim[i]
		var b := rim[(i + 1) % n]
		var way := (a + b).normalized().dot(LIGHT)
		var shade := DEEP.lerp(BODY, clampf(way + 1.0, 0.0, 1.0)).lerp(LIT, clampf(way, 0.0, 1.0))
		on.draw_colored_polygon(PackedVector2Array([at + a * r, at + b * r, at + b * r * TABLE, at + a * r * TABLE]),
				shade.lightened(0.1 * (i % 2)))
	on.draw_colored_polygon(grown.call(TABLE), BODY.lerp(LIT, 0.45))
	# the light lies across the upper left half of the table
	var bright := PackedVector2Array()
	for i in n:
		if rim[i].dot(LIGHT) >= -0.05:
			bright.append(at + rim[i] * r * TABLE * 0.96)
	if bright.size() >= 3 and cut != Cut.HEART:
		on.draw_colored_polygon(bright, LIT)
	# two sparkles that take turns
	for k in 2:
		var s := pow(maxf(sin(t * 1.9 + k * PI), 0.0), 3.0) * r * 0.62
		if s > 0.8:
			_star(on, at + [Vector2(-0.42, -0.5), Vector2(0.46, 0.2)][k] * r, s)


## What a locked car costs, centred on `at`: a stone of radius `r` and how many are still missing.
static func paint_price(on: CanvasItem, font: Font, at: Vector2, r: float, missing: int, ink: Color) -> void:
	var px := int(r * 2.2)
	var wide := font.get_string_size(str(missing), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var left := at.x - (r * 2.9 + wide) * 0.5
	paint(on, Vector2(left + r * 1.24, at.y), r, Cut.ROUND, 0.0)
	on.draw_string(font, Vector2(left + r * 2.9, at.y + px * 0.36), str(missing), HORIZONTAL_ALIGNMENT_LEFT, -1, px, ink)


static func _star(on: CanvasItem, at: Vector2, s: float) -> void:
	for way: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
		var side := way.orthogonal() * s * 0.13
		on.draw_colored_polygon(PackedVector2Array([at - way * s, at + side, at + way * s, at - side]), Color.WHITE)
