extends Node
## Builds the World Tour's scenery on this machine (tools/febbre/world/build_world.py), one process a track, always
## ahead of the player: what somebody waits for, then every open country in the order it opened, then the three of
## the next one. The track forge drives it and says how many cores it may take.

signal changed

const AlgoLib := preload("res://scripts/world/algo_lib.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const POLL := 0.25
const TRIES := 2
const ROOM := 200_000_000 ## bytes of disk a build asks for

var urgent: Array = [] ## ids somebody waits for, at full speed
var failed := ""
var duty := 1.0 ## cores all the builders may use
var _queue: Array = [] ## ids not yet built, first one first
var _jobs: Dictionary = {} ## id -> process id
var _tries: Dictionary = {}
var _wait := 0.0


## Every track the player may enter or see, in the order to build them.
static func wanted(tour: WorldTour) -> Array:
	var codes: Array = tour.open.duplicate()
	var next: String = tour.next_to_open()
	if next != "":
		codes.append(next)
	if tour.all_open:
		codes.append_array(tour.countries.map(func(c: Dictionary) -> String: return c["code"]).filter(
				func(code: String) -> bool: return not code in codes))
	var ids: Array = []
	for code: String in codes:
		ids.append_array(tour.race_ids(code))
	return ids


## Somebody waits for these now.
func want(ids: Array) -> void:
	urgent = ids.filter(func(id: String) -> bool: return not AlgoLib.built(id))
	failed = ""
	_tries.clear()
	_wait = 0.0


func running() -> bool:
	return not _jobs.is_empty()


func busy() -> bool:
	return running() or not _queue.is_empty()


func left() -> int:
	return _queue.size()


## How far the tracks of `ids` are, 0 to 1.
func share(ids: Array) -> float:
	var sum := 0.0
	for id: String in ids:
		if AlgoLib.built(id):
			sum += 1.0
		elif id in _jobs:
			sum += FileAccess.get_file_as_string(_file(id, "progress")).to_float()
	return sum / maxi(ids.size(), 1)


func stop() -> void:
	for id: String in _jobs:
		if OS.is_process_running(_jobs[id]):
			OS.kill(_jobs[id])
	_jobs.clear()


func tick(delta: float) -> void:
	_wait -= delta / maxf(Engine.time_scale, 0.001)
	if _wait > 0.0:
		return
	_wait = POLL
	var had := _queue.size() + _jobs.size()
	_reap()
	urgent = urgent.filter(func(id: String) -> bool: return not AlgoLib.built(id))
	var ids := urgent.duplicate()
	if Game.persistent:
		ids.append_array(wanted(Game.world_tour).filter(func(id: String) -> bool: return not id in urgent))
	_queue = ids.filter(func(id: String) -> bool: return not AlgoLib.built(id) and _tries.get(id, 0) < TRIES)
	var most := AlgoLib.jobs() if not urgent.is_empty() else clampi(ceili(duty), 1, AlgoLib.jobs())
	for id: String in _queue:
		if _jobs.size() >= most:
			break
		if not id in _jobs:
			_start(id)
	_pace()
	if _queue.size() + _jobs.size() != had or running():
		changed.emit()


func _reap() -> void:
	for id: String in _jobs.keys():
		if OS.is_process_running(_jobs[id]):
			continue
		_jobs.erase(id)
		DirAccess.remove_absolute(_file(id, "progress"))
		DirAccess.remove_absolute(_file(id, "duty"))
		if not AlgoLib.built(id):
			_tries[id] = _tries.get(id, 0) + 1
			if _tries[id] >= TRIES:
				failed = "The track could not be built."


func _start(id: String) -> void:
	DirAccess.make_dir_recursive_absolute(AlgoLib.built_dir)
	if AlgoLib.python() == "":
		failed = "Building tracks needs Python 3 with numpy and Pillow."
		return
	if DirAccess.open(AlgoLib.built_dir).get_space_left() < ROOM:
		failed = "Not enough disk space to build tracks."
		return
	DirAccess.remove_absolute(_file(id, "progress"))
	var pid := OS.create_process(AlgoLib.python(), AlgoLib.world_args(id) + [
			"--progress", ProjectSettings.globalize_path(_file(id, "progress")),
			"--duty", ProjectSettings.globalize_path(_file(id, "duty"))])
	if pid > 0:
		_jobs[id] = pid


## A core for each builder in turn, as far as they go; full speed for what is waited for.
func _pace() -> void:
	var taken := 0.0
	for id: String in _queue:
		if not id in _jobs:
			continue
		var f := FileAccess.open(_file(id, "duty"), FileAccess.WRITE)
		if f != null:
			f.store_string("%.2f" % (1.0 if id in urgent else clampf(duty - taken, 0.0, 1.0)))
		taken += 1.0


static func _file(id: String, kind: String) -> String:
	return "%s/%s.%s" % [AlgoLib.built_dir, id, kind]


## The builds of an older version of the game.
static func drop_old() -> void:
	var home := AlgoLib.built_dir.get_base_dir()
	for name: String in DirAccess.get_directories_at(home):
		var old := home.path_join(name)
		if old != AlgoLib.built_dir:
			for file in DirAccess.get_files_at(old):
				DirAccess.remove_absolute(old.path_join(file))
			DirAccess.remove_absolute(old)


func _exit_tree() -> void:
	stop()
