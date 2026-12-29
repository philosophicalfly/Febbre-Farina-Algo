extends "res://scripts/ui/widgets/coast_stage.gd"
## One car alone against the clock on the coast road, in two shots that follow each other for ever.

const SHOT := 1.7 ## s


func _init() -> void:
	super([["fido_cupola", 1]])


func _ready() -> void:
	super()
	_camera.h_offset = 0.55 # the stopwatch hangs on the right


func show_at(time: float) -> void:
	var since := fposmod(time, SHOT)
	var run := since / SHOT
	var ahead := 155.0 - SPEED * since
	_put(0, 0.4 - 2.2 * run, ahead, 3.0 * sin(run * 4.0))
	if fposmod(time, 2.0 * SHOT) < SHOT: # across its nose, from one side to the other
		_look(_at(4.6 - 5.4 * run, ahead - 5.4, 0.75), _at(0.2 - 2.0 * run, ahead, 0.55), 42.0, 6.0 - 10.0 * run, 0.01, since)
	else: # low along its flank
		_look(_at(3.4 - 1.6 * run, ahead - 3.4 + 2.2 * run, 0.4), _at(0.0 - 2.0 * run, ahead + 0.4, 0.6), 56.0, -6.0, 0.01, since)
