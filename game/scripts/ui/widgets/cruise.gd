extends "res://scripts/ui/widgets/coast_stage.gd"
## Cars rolling along the coast road for the race type cards: one alone against the clock, or a pack. Made to be looked
## at for long: from far away through a long lens, level and steady, the camera gliding slowly from side to side.

const SHOT := 5.0 ## s
const FADE := 0.45 ## s, out of each shot and into the next
const PACE := 21.0 ## m/s
const LENS := 19.0 ## degrees
const ALONE := [["fido_cupola", 1, 0.0, 0.0]]
## [car id, paint, metres right, metres behind the first]
const PACK := [["fido_cupola", 2, 0.6, 0.0], ["elfa_gvt", 4, -2.5, 4.6], ["elfa_561", 2, 2.9, 7.4], ["lanza_cappa", 2, -0.9, 11.5]]

var _places: Array
var _back: float ## m from the camera to the first car


func _init(alone: bool) -> void:
	_places = ALONE if alone else PACK
	_back = 11.0 if alone else 13.0
	_camera.h_offset = 0.55 if alone else 0.0 # the stopwatch hangs on the right
	super(_places)


func _ready() -> void:
	super()
	_streaks.hide()


func show_at(time: float) -> void:
	var run := fposmod(time, SHOT) / SHOT
	var side := -1.0 if fposmod(time, 2.0 * SHOT) < SHOT else 1.0
	var ahead := 150.0 - PACE * SHOT * run
	for k in _places.size():
		var sway := 0.35 * sin(time * 0.9 + k * 2.0) # they feel for the line, never near each other
		_put(k, _places[k][2] + sway, ahead + _places[k][3], 0.0)
	_look(_at(side * lerpf(4.6, 2.6, run), ahead - _back, 1.15), _at(0.0, ahead + 1.0, 0.85), LENS, 0.0, 0.0, 0.0)


## How much of the picture is there: it goes and comes back between two shots.
static func shown(time: float) -> float:
	var since := fposmod(time, SHOT)
	return smoothstep(0.0, FADE, since) * smoothstep(0.0, FADE, SHOT - since)
