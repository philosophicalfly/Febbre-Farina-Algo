extends SceneTree
## Golden runs of the offline driving, on the six designed tracks with three scripted cars.
##   godot --headless --path game -s res://tests/golden/record.gd               record
##   godot --headless --path game -s res://tests/golden/record.gd -- --check    compare
## Runs in real time: the driver before the shared simulation timed its rules by the wall clock.
## The work is in recorder.gd, compiled only once the game's autoloads exist.

var _started := false


func _process(_delta: float) -> bool:
	if not _started:
		_started = true
		root.add_child((load("res://tests/golden/recorder.gd") as GDScript).new())
	return false
