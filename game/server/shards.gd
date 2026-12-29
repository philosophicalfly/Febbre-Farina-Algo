extends RefCounted
## The server processes of one machine (one a core) and what they tell each other through files in
## `run_dir`: shard-N.json says how busy each is, and is the heartbeat run-server.sh watches; a file
## named "drain" asks them all to finish their races and stop.

const FRESH := 5.0 ## seconds: a shard that has not written for longer does not count

var _dir := ""
var _mine := 0


func _init(run_dir: String, shard: int) -> void:
	_dir = run_dir
	_mine = shard


func _file(shard: int) -> String:
	return "%s/shard-%d.json" % [_dir, shard]


func publish(load: int, open: bool) -> void:
	var tmp := _file(_mine) + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({"load": load, "open": open, "at": Time.get_unix_time_from_system()}))
	f.close()
	DirAccess.rename_absolute(tmp, _file(_mine))


## The open shard with the least to do, if that is less than `load` (this one's own; -1: it takes nobody); else -1.
func quieter_than(load: int) -> int:
	var best := -1
	var least := load if load >= 0 else 1 << 30
	for shard in 10:
		if shard == _mine or not FileAccess.file_exists(_file(shard)):
			continue
		var row: Variant = JSON.parse_string(FileAccess.get_file_as_string(_file(shard)))
		if row is Dictionary and row.get("open", false) and row["load"] < least \
				and Time.get_unix_time_from_system() - float(row.get("at", 0.0)) < FRESH:
			best = shard
			least = int(row["load"])
	return best


func draining() -> bool:
	return FileAccess.file_exists(_dir + "/drain")
