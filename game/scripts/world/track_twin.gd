extends Node
## Builds the tracks of online races here: a track's id holds its seed, and the same seed gives the same files as on
## the server. track_fetch.gd compares them with the server's hashes, and downloads only what differs.
## One at a time; the first one wanted may be waited for, the others are built ahead while nobody drives.

const AlgoLib := preload("res://scripts/world/algo_lib.gd")

var share := 0.0 ## of the track being built
var _queue: Array = []
var _id := ""
var _pid := -1


## Builds these, in this order, unless they are here. Any other is given up.
func want(ids: Array) -> void:
	_queue = ids.filter(func(id: String) -> bool: return id.begins_with(AlgoLib.PREFIX) and not _here(id))
	if _pid > 0 and (_queue.is_empty() or _queue[0] != _id):
		_stop()


func busy(id: String) -> bool:
	return id in _queue


func _here(id: String) -> bool:
	return AlgoLib.SUFFIXES.all(func(suffix: String) -> bool: return FileAccess.file_exists("%s/%s%s" % [AlgoLib.NET_DIR, id, suffix]))


## Its own for each running game: two on one machine may build the same track.
func _work() -> String:
	return "%s/build-%d" % [AlgoLib.NET_DIR, OS.get_process_id()]


## Call every frame once the search for a Python is over. Whether it is at work.
func tick(driving: bool) -> bool:
	if _pid > 0:
		var text := FileAccess.get_file_as_string(_work() + "/progress") if FileAccess.file_exists(_work() + "/progress") else ""
		var told: Variant = JSON.parse_string(text) if text != "" else null
		if told is Dictionary:
			share = float((told["shares"] as Dictionary).get(_id, share))
		if not OS.is_process_running(_pid):
			_deliver()
	elif not _queue.is_empty() and not driving:
		_start(_queue[0])
	return _pid > 0


func _start(id: String) -> void:
	_id = id
	share = 0.0
	if AlgoLib.python() == "":
		_queue.clear()
		return
	DirAccess.make_dir_recursive_absolute(_work())
	var out := ProjectSettings.globalize_path(_work())
	_pid = OS.create_process(AlgoLib.python(), [AlgoLib.tool_path("algo_tracks.py"), "--out", out, "--count", "1", "--kind", "any",
			"--seed", str(id.trim_prefix(AlgoLib.PREFIX).to_int() / 10), "--progress", out + "/progress"])
	if _pid < 0:
		_queue.clear()


## The track goes where the online races look for it; half a track, from a generator that failed, does not.
func _deliver() -> void:
	_pid = -1
	_queue.erase(_id)
	var files := DirAccess.get_files_at(_work())
	if AlgoLib.SUFFIXES.all(func(suffix: String) -> bool: return _id + suffix in files):
		for file in files:
			if file.begins_with(_id):
				DirAccess.rename_absolute("%s/%s" % [_work(), file], "%s/%s" % [AlgoLib.NET_DIR, file])
	_sweep()


func _sweep() -> void:
	for file in DirAccess.get_files_at(_work()):
		DirAccess.remove_absolute("%s/%s" % [_work(), file])
	DirAccess.remove_absolute(_work())


func _stop() -> void:
	OS.kill(_pid)
	_pid = -1
	_sweep()


func _exit_tree() -> void:
	if _pid > 0:
		_stop()
