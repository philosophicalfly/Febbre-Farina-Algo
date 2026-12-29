extends SceneTree
## What the game costs on this machine: the time to load a track and the longest freeze while it does,
## then frame times, draw calls and memory while the car drives. Needs a window, and a HOME of its own
## so that no player's save is touched:
##   HOME=$(mktemp -d) godot --path game -s res://tests/bench_perf.gd -- [quality] [mode:track ...]

const RUNS := ["race:wt_br_1", "race:wt_cn_1", "time_trial:wt_it_1", "split:wt_jp_1"]
const DRIVE := 4.0 ## s measured in each run
const SETTLE := 1.0 ## s after the cars appear that are not measured
const LOAD_LIMIT := 60.0 ## s
const MENU_WAIT := 2.0 ## s: a request made while the menu is still arriving is dropped

var _runs := PackedStringArray()
var _quality := "medium"
var _game: Node
var _at := -1
var _last := 0
var _asked := 0
var _started := 0 ## when the cars appeared; 0 while loading
var _covered := false ## the request was taken: before that the cars seen are the last run's
var _load_s := 0.0
var _freeze := 0.0
var _frames := PackedFloat32Array()
var _menu := 0 ## when the menu appeared


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		_quality = args[0]
	_runs = args.slice(1) if args.size() > 1 else PackedStringArray(RUNS)
	if not OS.get_user_data_dir().begins_with(OS.get_temp_dir()) and not OS.get_environment("HOME").contains("tmp"):
		push_error("bench_perf: run with a temporary HOME, this one holds a player's save")
		quit(1)
		return
	_asked = Time.get_ticks_usec()
	_last = _asked
	root.add_child((load("res://scenes/main.tscn") as PackedScene).instantiate())


func _process(_delta: float) -> bool:
	var now := Time.get_ticks_usec()
	var frame := (now - _last) / 1000.0
	_last = now
	_game = root.get_node(^"Game")
	if _at < 0:
		if _game.state == _game.State.MENU and _menu == 0:
			_menu = now
			print("boot to menu %.2f s" % ((now - _asked) / 1e6))
			_game.set_setting("quality", _quality)
			# a signal, not a look each frame: a slow load starts and ends inside one frame
			_game.state_changed.connect(func(now_state: int, _was: int) -> void:
				_covered = _covered or now_state == _game.State.LOADING)
		if _menu > 0 and now - _menu > MENU_WAIT * 1e6:
			return _next(now)
		return false
	if _started == 0:
		_freeze = maxf(_freeze, frame)
		if _covered and _game.state != _game.State.LOADING and not get_nodes_in_group(&"arcade_drivers").is_empty():
			_started = now
			_load_s = (now - _asked) / 1e6
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
			Engine.max_fps = 0
		elif now - _asked > LOAD_LIMIT * 1e6:
			push_error("bench_perf: %s did not load" % _runs[_at])
			return _next(now)
		return false
	var driven := (now - _started) / 1e6
	if driven > SETTLE:
		_frames.append(frame)
	if driven > SETTLE + DRIVE:
		_report()
		return _next(now)
	return false


func _next(now: int) -> bool:
	_at += 1
	if _at >= _runs.size():
		quit()
		return true
	_asked = now
	_started = 0
	_covered = false
	_freeze = 0.0
	_frames.clear()
	var mode := _runs[_at].get_slice(":", 0)
	var track := _runs[_at].get_slice(":", 1)
	Input.action_press(&"throttle")
	if mode == "split":
		_game.request_split(track)
	else:
		_game.request_start(track, mode)
	return false


func _report() -> void:
	var sorted := _frames.duplicate()
	sorted.sort()
	var worst := sorted.slice(int(sorted.size() * 0.99))
	var sum := 0.0
	for ms in worst:
		sum += ms
	print("%-22s load %5.2f s, freeze %6.0f ms | frame median %5.1f ms, worst 1%% %5.1f ms | draws %d, triangles %d | video %d MB, memory %d MB" % [
			_runs[_at], _load_s, _freeze, sorted[sorted.size() >> 1], sum / worst.size(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0])
