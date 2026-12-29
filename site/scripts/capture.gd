extends SceneTree
## Drives tracks of the real game with the autopilot and saves pictures, and frames for the film.
##
##   HOME=/tmp/febbre godot --path game --disable-vsync --fixed-fps 60 \
##       -s "$PWD/site/scripts/capture.gd" -- OUT wt_it_3:fido_maretta:race:1:film wt_br_1:fido_cupola:split2:2
##
## After --: the output folder, then track:car:mode[:paint[:film]]. Mode: race, time_trial, split2 to split4.
## Then run build-media.mjs on the folder. A separate HOME keeps the player's save out of it.
const Pointer := preload("res://scripts/ui/widgets/pointer.gd")
const RivalBrain := preload("res://scripts/ai/rival_brain.gd")
const SIZE := Vector2i(1920, 1080)
var game: Node
var out := ""
var runs: Array = []
var at := -1
var frames := 0
var waited := 0

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	for r in a.slice(1):
		runs.append(r.split(":"))
	var main := (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	main.ready.connect(func() -> void:
		for child in main.get_children():
			if child.get_script() == Pointer:
				child.queue_free()) # the game draws its own mouse pointer

func _process(_d: float) -> bool:
	game = root.get_node(^"Game")
	if at < 0 and game.state != game.State.MENU:
		return false
	if at < 0 or frames >= 60 * 20 or waited > 60 * 90:
		at += 1
		if at >= runs.size():
			quit()
			return true
		frames = 0
		waited = 0
		game.set_setting("quality", "high")
		game.set_setting("fullscreen", false)
		game.set_setting("car_id", runs[at][1])
		game.set_setting("car_color", int(runs[at][3]) if runs[at].size() > 3 else 0)
		if runs[at][2].begins_with("split"):
			game.set_setting("split_layout", "optimized") # the diagonal
			game.request_split(runs[at][0], int(runs[at][2].right(1)))
		else:
			game.request_start(runs[at][0], runs[at][2])
		print("start ", runs[at])
		return false
	waited += 1
	if root.size != SIZE:
		root.size = SIZE
	var drivers := get_nodes_in_group(&"arcade_drivers")
	if drivers.is_empty():
		return false
	frames += 1
	if frames == 30:
		for d in drivers:
			if d.brain == null:
				var b := RivalBrain.new()
				b.skill = 1.0
				b.setup(d.state)
				d.brain = b
	var name := "%s_%s" % [runs[at][0], runs[at][2]]
	var film: bool = runs[at].size() > 4
	if frames > 60 * 8 and frames % 100 == 0:
		root.get_texture().get_image().save_jpg("%s/%s_%04d.jpg" % [out, name, frames], 0.93)
	if film and frames > 60 * 12 and frames <= 60 * 19 and frames % 2 == 0:
		root.get_texture().get_image().save_jpg("%s/film_%s_%04d.jpg" % [out, name, (frames - 720) / 2], 0.93)
	return false
