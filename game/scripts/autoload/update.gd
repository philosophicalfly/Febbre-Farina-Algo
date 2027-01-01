extends Node
## The first thing that runs. A player's build that has fetched a newer version (net/updater.gd) goes on with that
## one: its data takes the place of all that came with the build, before anything else is loaded. The build itself is
## never touched, so a version that does not start is thrown away and the built-in one plays.
## Nothing may be preloaded here: what this script loads stays as it came with the build.

const DIR := "user://update"
const TRIES := DIR + "/tries" ## as many bytes as starts in a row that did not get far
const TRIES_MAX := 3
const STEADY := 10.0 ## seconds after which a start counts as good

var base := "" ## of the build: the engine and the settings, which no update can change
var is_build := OS.has_feature("template")


func _init() -> void:
	base = FileAccess.get_file_as_string("res://base.txt") if is_build else ""
	var newest := 0
	for file in DirAccess.get_files_at(DIR) if DirAccess.dir_exists_absolute(DIR) else PackedStringArray():
		newest = maxi(newest, number(file))
	if not is_build or newest == 0:
		return
	var tries := FileAccess.get_file_as_bytes(TRIES).size() if FileAccess.file_exists(TRIES) else 0
	if newest <= FileAccess.get_file_as_string("res://version.txt").to_int() or tries >= TRIES_MAX:
		DirAccess.remove_absolute(pack(newest)) # the build is newer by now, or this one does not work
		_steady()
		return
	var mark := PackedByteArray()
	mark.resize(tries + 1)
	FileAccess.open(TRIES, FileAccess.WRITE).store_buffer(mark)
	ProjectSettings.load_resource_pack(pack(newest))


static func pack(version: int) -> String:
	return "%s/game-%d.pck" % [DIR, version]


## The version in a file's name; 0 for any other file.
static func number(file: String) -> int:
	return file.trim_prefix("game-").to_int() if file.begins_with("game-") and file.ends_with(".pck") else 0


func _ready() -> void:
	get_tree().create_timer(STEADY, true, false, true).timeout.connect(_steady)


func _steady() -> void:
	DirAccess.remove_absolute(TRIES)


func _exit_tree() -> void:
	_steady() # closed, not crashed
