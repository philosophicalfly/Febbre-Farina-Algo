extends Node
## The track generator at work in the background (tools/febbre/algo_tracks.py). It belongs to the
## Game autoload, so it carries on while the player races the tracks already built. A generator
## that dies is started again on the same seed, which keeps what it had: the player is never told.

signal changed

const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const WorldForge := preload("res://scripts/world/world_forge.gd")
const TrackTwin := preload("res://scripts/world/track_twin.gd")
const RESTARTS := 3

var seed_value := -1
var ids: Array = []
var styles: Array = [] ## the style of each track of the batch
var done: Array = []
var shares: Dictionary = {} ## id -> 0..1 of every track being built (several at once in the menu)
var failed := ""
var _pid := -1
var _poll := 0.0
var _tries := 0
const MAX_DUTY := 0.8
const MIN_DUTY := 0.35 ## nothing ready to race: keeps building even if it costs frames
const REST_DUTY := 0.05 ## something is ready: nobody is waiting, the frame rate comes first
var duty := 0.4
var _pace_wait := 0.0
var _idle_wait := 6.0
var _starved := true ## no track is ready to race; looked up when the batch changes, not on every pace
var _search := Thread.new() ## for a Python, so that the menu does not wait for it
var world := WorldForge.new() ## the World Tour's tracks, which go first
var twin := TrackTwin.new() ## those of online races, which go before all


func _ready() -> void:
	_search.start(AlgoLib.python)
	add_child(world)
	add_child(twin)
	Game.state_changed.connect(func(_new: int, _old: int) -> void: wake())
	if Game.persistent:
		WorldForge.drop_old()


static func ids_of(set_seed: int, count: int) -> Array:
	return range(count).map(func(i: int) -> String: return "%s%d" % [AlgoLib.PREFIX, set_seed * 10 + i])


func begin(set_seed: int, batch: Array) -> void:
	stop()
	seed_value = set_seed
	styles = batch.duplicate()
	ids = ids_of(set_seed, styles.size())
	_tries = 0
	_start()


func running() -> bool:
	return _pid > 0


func ready_track(id: String) -> bool:
	return AlgoLib.exists(id) and (not running() or id in done or not id in ids)


## The cores the generator may use. While nobody drives, one for each track it may build at once: it runs at idle
## priority, so the game still goes first. In a race at most MAX_DUTY; there it gives way at once whenever the game's
## frames drop, and creeps back up. With no unraced track ready it never gives up more than down to MIN_DUTY.
func _pace(delta: float) -> void:
	_pace_wait -= delta / maxf(Engine.time_scale, 0.001)
	if _pace_wait > 0.0:
		return
	_pace_wait = 1.0
	if Game.driving():
		var floor_fps := 28.0 if str(Game.get_setting("quality")) == "high" else 58.0
		var fps := Engine.get_frames_per_second()
		# one dropped frame or two in a second is not a reason to stop building
		if fps < floor_fps - 1.0:
			duty *= 0.6
		elif fps >= floor_fps:
			duty += MAX_DUTY / 8.0
		duty = clampf(duty, MIN_DUTY if _starved else REST_DUTY, MAX_DUTY)
	else:
		duty = AlgoLib.jobs()
	var f := FileAccess.open(AlgoLib.duty_path(), FileAccess.WRITE)
	if f != null:
		f.store_string("%.2f" % duty)


func stop() -> void:
	if _pid > 0 and OS.is_process_running(_pid):
		OS.kill(_pid)
	_pid = -1


## Looks the shelf over and sets the pace on the next frame, not seconds later.
func wake() -> void:
	_idle_wait = 0.0
	_pace_wait = 0.0


## Drops the batch being built and any failure: _top_up fills the shelf again at once.
func restart() -> void:
	stop()
	failed = ""
	wake()


func _start() -> void:
	done = []
	shares = {}
	failed = ""
	_starved = AlgoLib.unplayed().is_empty()
	_pid = AlgoLib.start_generator(seed_value, styles)
	if _pid < 0:
		failed = "Building tracks needs Python 3 with numpy and Pillow."
	changed.emit()


func _exit_tree() -> void:
	_search.wait_to_finish()
	stop()


func _process(delta: float) -> void:
	if _search.is_alive():
		return
	if twin.tick(Game.driving()):
		stop() # as below
		return
	world.duty = duty
	world.tick(delta)
	if _pid > 0 and not world.urgent.is_empty():
		stop() # somebody is waiting for a World Tour track: the random ones come again later
	if _pid > 0 or world.running():
		_pace(delta)
	if _pid <= 0:
		if not world.busy():
			_top_up(delta)
		return
	_poll -= delta / maxf(Engine.time_scale, 0.001)
	if _poll > 0.0:
		return
	_poll = 0.25
	var alive := OS.is_process_running(_pid)
	var p := AlgoLib.progress()
	if not p.is_empty() and int(p.get("seed", -1)) == seed_value:
		var had := done.size()
		done = p.get("done", [])
		if done.size() != had:
			_starved = AlgoLib.unplayed().is_empty()
		shares = p.get("shares", {})
		if bool(p.get("finished", false)):
			_pid = -1
			if ids.any(func(id: String) -> bool: return AlgoLib.exists(id) and not AlgoLib.up_to_date(id)):
				failed = "The track generator is not this game's." # building on would never fill the shelf
			changed.emit()
			return
	if not alive:
		_pid = -1
		_tries += 1
		if _tries <= RESTARTS:
			_start()
			return
		failed = "The tracks could not be built."
	changed.emit()


## With nothing being built: fill the shelf back up, style by style, and drop what is left over.
func _top_up(delta: float) -> void:
	_idle_wait -= delta / maxf(Engine.time_scale, 0.001)
	# looking the shelf over reads files: not while somebody drives
	if _idle_wait > 0.0 or not Game.persistent or failed != "" or Game.driving():
		return
	_idle_wait = 4.0
	if Game.state == Game.State.MENU:
		AlgoLib.prune((Game.championship["tracks"] as Array) + [Game.map_id])
	var short := AlgoLib.missing_styles()
	if not short.is_empty():
		begin(randi_range(1, 9_000_000), short)


## How far the furthest track of `style` now being built has got (0 when none is).
func style_share(style: String) -> float:
	var out := 0.0
	for i in styles.size() if running() else 0:
		if styles[i] == style:
			out = maxf(out, float(shares.get(ids[i], 0.0)))
	return out
