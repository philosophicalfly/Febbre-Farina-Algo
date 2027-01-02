extends SceneTree
## Drives tracks of the real game with the autopilot and films them, sound included. One take a run:
##
##   HOME=/tmp/febbre godot --path game --fixed-fps 60 --write-movie /tmp/febbre/sound.avi \
##       -s "$PWD/site/scripts/capture.gd" -- OUT 2560x1440 wt_it_3 fido_bravata race 1 film
##
## After --: the output folder, the size, track, car, mode (race, time_trial, split2 to split4), paint and camera. Cameras:
## "film" shows what the player sees, "cine" the same drive through the menu's film cameras; "tall" and "tallcine" are
## those two for an upright window (1080x1920), which has no room for the HUD. Then, in any order: "until=60" films
## up to there instead of 34 s (the take begins at 4 s), "let_go=9" lets go of the wheel that many seconds after the
## start, for a look at the grass, "ahead=1.2" makes the player that much faster than its rivals, "aside=14" turns the
## film cameras so many degrees away from the car, which leaves room for words beside it.
##
## Every car on the road is one the website shows (content/cars.ts); the others stay a secret.
## OUT gets TRACK_MODE_CAR_CAMERA.mp4, near lossless, the same name as .wav, and as .json what happens in it, each as
## [second, what]: "go", "boost", "drift", "grip", "crash", "bump", "grass", "road" or "place 7". The movie Godot writes
## is thrown away: it is there because Godot then mixes the sound in step with the pictures. Then run build-media.mjs or
## build-social.mjs on the folder. A separate HOME keeps the player's save out of it; it needs copies of the player's
## user folders: world, and algo under the name algo_test.
const Pointer := preload("res://scripts/ui/widgets/pointer.gd")
const RivalBrain := preload("res://scripts/ai/rival_brain.gd")
const CarState := preload("res://scripts/sim/car_state.gd")
const ShotRig := preload("res://scripts/camera/shot_rig.gd")
const FPS := 60
const FROM := FPS * 4 ## frames after the track is there; the lights go green at 7 s
const SHOT := FPS * 3 ## one after the other, every camera of the rig gets its turn
const TALL_CHASE := 11.0 ## degrees an upright view looks down: sky above for the words, the car above Instagram's buttons
const TALL_CINE := 3.0
const TALL_SPLIT := -4.0 ## a half or a quarter of it is low: a little up, for more sky
const TALL_WIDER := 14.0 ## degrees more lens for the film cameras there
const SHARP := 1.5 ## the 3D picture is drawn this much larger

var game: Node
var stage: Node
var rig: ShotRig
var heading := Vector3.ZERO
var shown: Array = [] ## the ids of the website's cars
var track := ""
var car_id := ""
var mode := ""
var paint := 0
var camera := ""
var out := ""
var let_go := INF
var until := 34.0
var ahead := 1.07 ## the player starts last and has half a minute
var aside := 0.0
var moments: Array = []
var last: Dictionary = {}
var frames := 0
var waited := 0
var asked := false
var size := Vector2i.ZERO
var encoder: Dictionary = {}
var ear := AudioEffectCapture.new()
var sound := PackedByteArray()


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	size = Vector2i(int(a[1].get_slice("x", 0)), int(a[1].get_slice("x", 1)))
	track = a[2]
	car_id = a[3]
	mode = a[4]
	paint = int(a[5])
	camera = a[6]
	for extra in a.slice(7):
		set(extra.get_slice("=", 0), float(extra.get_slice("=", 1)))
	out = "%s/%s_%s_%s_%s" % [a[0], track, mode, car_id, camera]
	var ids := RegEx.create_from_string('slug: "(\\w+)"')
	var site: String = (get_script() as Script).resource_path.get_base_dir().path_join("../content/cars.ts")
	for found in ids.search_all(FileAccess.get_file_as_string(site)):
		shown.append(found.get_string(1))
	assert(car_id in shown)
	seed(hash(a))
	RenderingServer.render_loop_enabled = false # _process draws: macOS would skip a window that others cover
	root.borderless = true
	_cast.call_deferred()


## Puts the website's cars on the grid instead of the game's own choice, then starts the game.
func _cast() -> void:
	game = root.get_node(^"Game")
	var casting := GDScript.new()
	casting.source_code = """extends "res://scripts/autoload/game.gd"
var shown: Array
func rival_field() -> Array:
	var field := super()
	for i in field.size():
		var entry := get_car(shown[i % shown.size()])
		var paint := i / shown.size() + 1
		if entry["id"] == current_car()["id"] and paint == int(get_setting("car_color")):
			paint = 0
		field[i]["car"] = entry["id"]
		field[i]["colors"] = paint_of(entry, paint).values()
	return field
"""
	casting.reload()
	var forge: Node = game.forge
	game.set_script(casting)
	game.forge = forge
	game.shown = shown
	stage = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(stage)


func _process(delta: float) -> bool:
	RenderingServer.force_draw()
	if stage == null or game.state == null:
		return false
	if not asked:
		if game.state == game.State.MENU:
			_ask()
		return false
	waited += 1
	if root.size != size: # the game has its own idea of a window
		root.size = size
		root.position = Vector2i.ZERO
	if waited > FPS * 90:
		push_error("the race did not start")
		quit(1)
		return true
	var drivers := get_nodes_in_group(&"arcade_drivers")
	if drivers.is_empty():
		return false
	frames += 1
	if frames == 30:
		_get_ready(drivers)
	if camera.ends_with("cine") and frames >= FROM - 1: # drawn after this, so it is in the next frame's picture
		_ride_rig(delta)
	if frames >= FROM:
		_film()
		_note()
	if frames < FPS * until:
		return false
	_finish()
	return true


func _ask() -> void:
	asked = true
	for child in stage.get_children():
		if child.get_script() == Pointer:
			child.queue_free() # the game draws its own mouse pointer
	game.set_setting("quality", "high")
	game.set_setting("car_id", car_id)
	game.set_setting("car_color", paint)
	root.scaling_3d_scale = SHARP
	AudioServer.set_bus_mute(AudioServer.get_bus_index(&"Music"), true) # the song is laid under the finished film
	ear.buffer_length = 1.0
	AudioServer.add_bus_effect(0, ear)
	if mode.begins_with("split"):
		for k in range(1, 4):
			game.set_setting(game.car_key(k), shown[(shown.find(car_id) + k) % shown.size()])
		game.set_setting("split_layout", "horizontal" if size.x < size.y else "vertical")
		game.request_split(track, int(mode.right(1)))
	else:
		game.request_start(track, mode)


func _get_ready(drivers: Array) -> void:
	for d in drivers:
		if d.brain == null:
			var b := Chauffeur.new()
			b.skill = 1.0
			b.top = ahead
			b.let_go = let_go
			b.setup(d.state)
			d.brain = b
	var scenes := root.find_children("*", "Car", true, false).map(func(c: Node) -> String: return c.scene_file_path)
	var strange := scenes.filter(func(path: String) -> bool: return not path.get_file().trim_prefix("car_").get_basename() in shown)
	if not strange.is_empty():
		push_error("a secret car is on the road: %s" % [strange])
		quit(1)
	print("take %s, %d cars, %s" % [out, scenes.size(), size])
	root.scaling_3d_scale = SHARP
	if camera == "tall":
		var views: Array = [stage.chase]
		if mode.begins_with("split"):
			views = stage._split._cameras
		else:
			_hide_hud()
		for view: Camera3D in views:
			var tilt := Tilt.new()
			tilt.degrees = TALL_CHASE if views.size() == 1 else TALL_SPLIT
			view.add_child(tilt)


func _hide_hud() -> void:
	stage.ui.set_ui_visible(false)
	stage.bubbles.get_child(0).visible = false # what the rivals shout
	for tag in root.find_children("NameTag", "Label3D", true, false):
		tag.visible = false


## The frame goes straight to the encoder: a take of them would fill the disk.
func _film() -> void:
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	if encoder.is_empty():
		encoder = OS.execute_with_pipe("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
				"%dx%d" % [picture.get_width(), picture.get_height()], "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
				"-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
				"-vf", "scale=out_color_matrix=bt709:out_range=tv", out + ".mp4"])
		ear.clear_buffer()
	(encoder["stdio"] as FileAccess).store_buffer(picture.get_data())
	for frame in ear.get_buffer(ear.get_frames_available()):
		var at := sound.size()
		sound.resize(at + 4)
		sound.encode_s16(at, int(clampf(frame.x, -1.0, 1.0) * 32767.0))
		sound.encode_s16(at + 2, int(clampf(frame.y, -1.0, 1.0) * 32767.0))


## Writes down what has changed for the player's car since the frame before.
func _note() -> void:
	var st: CarState = stage.car.get_node(^"ArcadeDriver").state
	var road: Track = stage.map.track
	var now := {
		"go": not st.held, "boost": st.nitro_left > 0.0, "drift": st.drifting, "crash": st.crash_t >= 0.0, "bump": absf(st.shove) > 2.0,
		"grass": absf(st.lat) > road.half_width(road.index_at_abs(st.s)) + 0.6,
	}
	for what: String in now:
		if now[what] != last.get(what, now[what]):
			if now[what] or what in ["drift", "grass"]:
				moments.append([snappedf(float(frames - FROM) / FPS, 0.001), what if now[what] else {"drift": "grip", "grass": "road"}[what]])
	now["place"] = stage.race.player_position()
	if now["place"] != last.get("place", 0):
		moments.append([snappedf(float(frames - FROM) / FPS, 0.001), "place %d" % now["place"]])
	last = now


func _finish() -> void:
	(encoder["stdio"] as FileAccess).close()
	while OS.is_process_running(encoder["pid"]):
		OS.delay_msec(50)
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = int(AudioServer.get_mix_rate())
	wav.stereo = true
	wav.data = sound
	wav.save_to_wav(out + ".wav")
	FileAccess.open(out + ".json", FileAccess.WRITE).store_string(JSON.stringify(moments))


## The menu's film cameras around the player's car.
func _ride_rig(delta: float) -> void:
	var car: Car = stage.car
	if rig == null:
		rig = ShotRig.new()
		rig.centred = true
		heading = -car.global_basis.z
		_hide_hud()
		stage.post.grade_layer.visible = false # the speed lines are drawn for the chase camera
		stage.cine.make_current()
	elif (frames - FROM) % SHOT == 0:
		rig.next()
	var way := car.linear_velocity if car.linear_velocity.length() > 3.0 else -car.global_basis.z
	heading = heading.slerp((way * Vector3(1, 0, 1)).normalized(), 1.0 - exp(-delta * 1.6)).normalized()
	var road: Track = stage.map.track
	var here := car.get_global_transform_interpolated().origin
	var s := road.abs_s(road.nearest(here), here)
	rig.advance(delta)
	rig.place(stage.cine, here, heading, func(on: float) -> float: return road.position_at_abs(s + on).y)
	stage.cine.rotate_object_local(Vector3.UP, deg_to_rad(aside))
	if camera == "tallcine":
		stage.cine.fov += TALL_WIDER
		stage.cine.rotate_object_local(Vector3.RIGHT, -deg_to_rad(TALL_CINE))


class Chauffeur extends RivalBrain:
	var let_go := INF
	var _driven := 0.0

	func think(dt: float, t: Track, cars: Array) -> void:
		super(dt, t, cars)
		_driven += dt
		if _driven > let_go:
			steer = 0.0
			drift = false
			throttle = 1.0
			brake = 0.0


## Looks further down after the chase camera has found its place for the frame.
class Tilt extends Node:
	var degrees := 0.0

	func _ready() -> void:
		process_priority = 1000

	func _process(_delta: float) -> void:
		var chase: Camera3D = get_parent()
		chase.rotate_object_local(Vector3.RIGHT, -deg_to_rad(degrees))
