extends RefCounted
## The geometry of the two-player screen: pure functions from a size to rects and polygons, used
## by the split view, the car screen's chooser and the layout check.

const MODES: Array[String] = ["horizontal", "vertical", "optimized"]
const NAMES: Array[String] = ["HORIZONTAL", "VERTICAL", "OPTIMIZED"]
## Gap between the two views of the straight splits.
const GAP := 4.0

## Margins from the screen edges, as the one-player HUD's.
const CARD_H := 92.0
const QUAD_MAP_SCALE := 0.52
const QUAD_EDGE := Vector2(26, 20)
const SplitLayout := preload("res://scripts/game/split_layout.gd")
const MAP_SIZE := 260.0 ## minimap.gd SIZE

## Optimized: the corner triangle's HUD rows, in pixels of the 1920x1080 design, measured from
## the triangle's corner: x from the side edge, y from the top (player 1) or bottom (player 2).
const ROW_MARGIN := 22.0
const TRI_W := 400.0
## The widest row sits where the triangle is widest: revs, speed, NOS from the top for player 1,
## and the same order from the bottom up for player 2.
const P1_ROWS := {"gear": Rect2(22, 18, 220, 66), "speed": Rect2(22, 92, 176, 70), "nos": Rect2(22, 170, 140, 36)}
## (distance from the bottom edge to each row's top, its width and height)
const P2_ROWS := {"gear": Rect2(22, 84, 220, 66), "speed": Rect2(22, 162, 176, 70), "nos": Rect2(22, 206, 140, 36)}

## Design sizes of the two info panels.
const INFO := Vector2(768, 360)


static func valid(mode: String) -> String:
	return mode if mode in MODES else MODES[0]


## The split screen's layout for `players`, two or more. `setting`: the chosen two-player layout.
static func mode_for(players: int, setting: String) -> String:
	return "quad" if players > 2 else valid(setting)


## The box of each player's view on a screen of `size`, player 1 first; the whole screen for one.
## `setting`: the chosen two-player layout.
static func views(size: Vector2, players: int, setting: String) -> Array[Rect2]:
	if players < 2:
		return [Rect2(Vector2.ZERO, size)]
	var mode := mode_for(players, setting)
	if mode == "optimized":
		var boxes: Array[Rect2] = []
		boxes.assign(optimized(size)["views"])
		return boxes
	return halves(size, mode).slice(0, players)


## The two views of a straight split, player 1 first.
static func halves(size: Vector2, mode: String) -> Array[Rect2]:
	if mode == "quad": # three or four players: two on top, two below
		var half_w := floorf((size.x - GAP) * 0.5)
		var half_h := floorf((size.y - GAP) * 0.5)
		var out: Array[Rect2] = []
		for k in 4:
			var at := Vector2((k % 2) * (half_w + GAP), (k / 2) * (half_h + GAP))
			out.append(Rect2(at, Vector2(size.x - at.x if k % 2 == 1 else half_w, size.y - at.y if k >= 2 else half_h)))
		return out
	if mode == "vertical":
		var w := floorf((size.x - GAP) * 0.5)
		return [Rect2(0, 0, w, size.y), Rect2(w + GAP, 0, size.x - w - GAP, size.y)]
	var h := floorf((size.y - GAP) * 0.5)
	return [Rect2(0, 0, size.x, h), Rect2(0, h + GAP, size.x, size.y - h - GAP)]


## The HUD cards of a quarter's view, in the view's own coordinates.
static func cards(view: Vector2) -> Dictionary:
	var map := MAP_SIZE * QUAD_MAP_SCALE
	return {
		"lap": Rect2(QUAD_EDGE.x, QUAD_EDGE.y, 176, CARD_H),
		"speed": Rect2(view.x * 0.5 - 76.0, QUAD_EDGE.y, 152, CARD_H),
		"gear": Rect2(view.x - QUAD_EDGE.x - 152.0, QUAD_EDGE.y, 152, CARD_H),
		"nos": Rect2(QUAD_EDGE.x, QUAD_EDGE.y + CARD_H + 10.0, 24 + 3 * 24, 36),
		"map": Rect2(QUAD_EDGE.x, view.y - QUAD_EDGE.y - map, map, map),
	}


## The diagonal layout. "views": each view's box (16:10 on a 16:9 screen). "polys": what is seen
## of it. "corners": the player HUD triangles. "info" / "map": the two shared rectangles. "rows":
## per player, the HUD rows inside the triangle. "lines": the dividers.
static func optimized(size: Vector2) -> Dictionary:
	var w := size.x
	var h := size.y
	var bw := roundf(w * 0.6)
	var bh := roundf(h * 2.0 / 3.0)
	var x1 := w - bw
	var y1 := h - bh
	# the corner cuts run parallel to the middle diagonal
	var a := roundf(w * TRI_W / 1920.0)
	var b := roundf(a * (bh - y1) / (bw - x1))
	var s := minf(w / 1920.0, h / 1080.0)
	var rows: Array[Dictionary] = [{}, {}]
	for key: String in P1_ROWS:
		var r: Rect2 = P1_ROWS[key]
		rows[0][key] = Rect2(r.position * s, r.size * s)
		var q: Rect2 = P2_ROWS[key]
		rows[1][key] = Rect2(w - (q.position.x + q.size.x) * s, h - q.position.y * s, q.size.x * s, q.size.y * s)
	return {
		"scale": s,
		"views": [Rect2(0, 0, bw, bh), Rect2(x1, y1, bw, bh)],
		"polys": [
			PackedVector2Array([Vector2(a, 0), Vector2(bw, 0), Vector2(bw, y1), Vector2(x1, bh), Vector2(0, bh), Vector2(0, b)]),
			PackedVector2Array([Vector2(bw, y1), Vector2(w, y1), Vector2(w, h - b), Vector2(w - a, h), Vector2(x1, h), Vector2(x1, bh)]),
		],
		"corners": [
			PackedVector2Array([Vector2.ZERO, Vector2(a, 0), Vector2(0, b)]),
			PackedVector2Array([size, Vector2(w - a, h), Vector2(w, h - b)]),
		],
		"info": Rect2(bw, 0, w - bw, y1),
		"map": Rect2(0, bh, x1, h - bh),
		"rows": rows,
		"lines": [
			PackedVector2Array([Vector2(bw, 0), Vector2(bw, y1), Vector2(w, y1)]),
			PackedVector2Array([Vector2(0, bh), Vector2(x1, bh), Vector2(x1, h)]),
			PackedVector2Array([Vector2(x1, bh), Vector2(bw, y1)]),
			PackedVector2Array([Vector2(a, 0), Vector2(0, b)]),
			PackedVector2Array([Vector2(w - a, h), Vector2(w, h - b)]),
		],
	}


## The info panel's text areas in its 768x360 design; scaled and centred by info_transform().
static func info_areas(players: int = 2) -> Dictionary:
	var rows: Array[Rect2] = []
	var top := 136 if players == 2 else 156
	var pitch := 27 if players == 2 else 25
	for k in 16:
		rows.append(Rect2(20 + 370 * (k / 8), top + pitch * (k % 8), 358, pitch))
	var lines: Array[Rect2] = []
	for k in players:
		lines.append(Rect2(20, 60 + k * (34 if players == 2 else 30), 728, 32 if players == 2 else 28))
	return {
		"title": Rect2(20, 8, 728, 46),
		"players": lines,
		"rows": rows,
		## columns of a player line: x of each, from the line's left
		"columns": {"name": 8.0, "place": 134.0, "lap": 226.0, "time": 350.0, "best": 550.0},
	}


## Offset and scale that fit the 768x360 design into the info rectangle.
static func info_transform(rect: Rect2) -> Transform2D:
	var s := minf(rect.size.x / INFO.x, rect.size.y / INFO.y)
	var at := rect.position + (rect.size - INFO * s) * 0.5
	return Transform2D(Vector2(s, 0), Vector2(0, s), at)
