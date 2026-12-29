extends SceneTree
## Drives tracks of the real game with the autopilot and saves pictures, and frames for the film.
##
##   HOME=/tmp/febbre godot --path game --disable-vsync --fixed-fps 60 \
##       -s "$PWD/site/scripts/capture.gd" -- OUT wt_it_3:fido_maretta:race:1:film wt_br_1:fido_cupola:split2:2
##
## After --: the output folder, then track:car:mode[:paint[:film or cine]]. Mode: race, time_trial, split2 to split4.
## "film" saves what the player sees; "cine" the same drive through the menu's film cameras, without the HUD.
## Then run build-media.mjs on the folder. A separate HOME keeps the player's save out of it; it needs
## copies of the player's user folders: world, and algo under the name algo_test.
const Pointer := preload("res://scripts/ui/widgets/pointer.gd")
const RivalBrain := preload("res://scripts/ai/rival_brain.gd")
const ShotRig := preload("res://scripts/camera/shot_rig.gd")
const SIZE := Vector2i(1920, 1080)
const STILLS_FROM := 60 * 8 ## frames, 60 a second
const FILM_FROM := 60 * 7 ## the lights go green
const FILM_TO := 60 * 31
const SHOT := 60 * 3 ## one after the other, every camera of the rig gets its turn
var game: Node
var stage: Node
var rig: ShotRig
var heading := Vector3.ZERO
var out := ""
var runs: Array = []
var at := -1
var old_car: Car ## of the take before, still there until the screen is covered
var frames := 0
var waited := 0

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	for r in a.slice(1):
		runs.append(r.split(":"))
	root.always_on_top = true # macOS does not draw a window that others cover
	stage = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(stage)
	stage.ready.connect(func() -> void:
		for child in stage.get_children():
			if child.get_script() == Pointer:
				child.queue_free()) # the game draws its own mouse pointer

func _process(delta: float) -> bool:
	game = root.get_node(^"Game")
	if at < 0 and game.state != game.State.MENU:
		return false
	if at < 0 or frames >= FILM_TO or waited > 60 * 90:
		at += 1
		if at >= runs.size():
			quit()
			return true
		frames = 0
		waited = 0
		_leave_rig()
		old_car = stage.car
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
	if drivers.is_empty() or (is_instance_valid(old_car) and stage.car == old_car):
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
	var take: String = runs[at][4] if runs[at].size() > 4 else ""
	if take != "cine" and frames > STILLS_FROM and frames % 100 == 0:
		root.get_texture().get_image().save_jpg("%s/%s_%04d.jpg" % [out, name, frames], 0.93)
	if take != "" and frames >= FILM_FROM and frames % 2 == 0:
		root.get_texture().get_image().save_jpg("%s/%s_%s_%04d.jpg" % [out, take, name, (frames - FILM_FROM) / 2], 0.93)
	if take == "cine" and frames >= FILM_FROM - 1: # drawn after this, so it is in the next frame's picture
		_ride_rig(delta)
	return false

## The menu's film cameras around the player's car.
func _ride_rig(delta: float) -> void:
	var car: Car = stage.car
	if rig == null:
		rig = ShotRig.new()
		rig.centred = true
		heading = -car.global_basis.z
		stage.ui.set_ui_visible(false)
		stage.post.grade_layer.visible = false # the speed lines are drawn for the chase camera
		stage.bubbles.get_child(0).visible = false # what the rivals shout
		stage.cine.make_current()
		for tag in root.find_children("NameTag", "Label3D", true, false):
			tag.visible = false
	elif (frames - FILM_FROM) % SHOT == 0:
		rig.next()
	var way := car.linear_velocity if car.linear_velocity.length() > 3.0 else -car.global_basis.z
	heading = heading.slerp((way * Vector3(1, 0, 1)).normalized(), 1.0 - exp(-delta * 1.6)).normalized()
	var track: Track = stage.map.track
	var here := car.get_global_transform_interpolated().origin
	var s := track.abs_s(track.nearest(here), here)
	rig.advance(delta)
	rig.place(stage.cine, here, heading, func(on: float) -> float: return track.position_at_abs(s + on).y)

func _leave_rig() -> void:
	rig = null
	stage.ui.set_ui_visible(true)
	stage.post.grade_layer.visible = true
