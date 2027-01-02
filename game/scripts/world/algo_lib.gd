extends RefCounted
## The Algo Tracks on disk (tools/febbre/algo_tracks.py writes them): each is <id>.json + .bin.gz
## + _top.png + _route.json in DIR; saved.json lists the ones the player kept, with their names.
## A track raced to the finish and not saved is deleted at once (vanish()); prune() clears what is left over.
## Every list of them runs from the oldest to the latest.

const PREFIX := "algo_"
## The World Tour's tracks (tools/febbre/world/build_world.py): the road and what stands on it ship in
## WORLD_DIR, the scenery is built on the player's machine into `built_dir` (world_forge.gd).
const WORLD := "wt_"
const WORLD_DIR := "res://assets/world/tracks"
const WORLD_BUILD := 5 ## up when the builder's output changes: what was built before is built again
const BUILT: Array[String] = [".scene.json", ".bin.gz", "_shade.gz", ".view"]
const SUFFIXES: Array[String] = [".json", ".bin.gz", "_top.png", "_route.json"]
const NAME_MAX := 22
## The five styles a track is drawn in (algo_tracks.py CHARACTERS). The game keeps
## PER_STYLE of each ready, and a championship is one of each.
const STYLES: Array[String] = ["power", "flowing", "technical", "speedway", "grand prix"]
const PER_STYLE := 2
const VERSION := 12 ## of the generator (algo_tracks.py VERSION)

static var _cards: Dictionary = {}
static var _roads: Dictionary = {} ## World Tour track -> the checksum of its road
## Tool runs set this so that they never touch the player's tracks.
static var dir := "user://algo"
static var built_dir := "user://world/v%d" % WORLD_BUILD
const NET_DIR := "user://net_tracks"


## Whether `id` is a track in the generator's format (drawn here, or one of the World Tour).
static func is_algo(id: String) -> bool:
	return id.begins_with(PREFIX) or is_world(id)


## A track of the World Tour: it is part of the game, so it is never saved, raced out or pruned.
static func is_world(id: String) -> bool:
	return id.begins_with(WORLD)


## Whether a track's scenery is here to be driven through.
static func built(id: String) -> bool:
	return FileAccess.file_exists(path(id, ".scene.json")) if is_world(id) else exists(id)


static func path(id: String, suffix: String) -> String:
	var home := (built_dir if suffix in BUILT else WORLD_DIR) if is_world(id) else dir
	if is_world(id) and suffix in BUILT: # what was built for another road has another name: it is never shown
		suffix = "-%s%s" % [_road_sum(id), suffix]
	var own := "%s/%s%s" % [home, id, suffix]
	# a track fetched for an online race lives apart: it is never saved, listed or pruned
	var fetched := "%s/%s%s" % [NET_DIR, id, suffix]
	return fetched if not FileAccess.file_exists(own) and FileAccess.file_exists(fetched) else own


## The CRC-32 of a shipped road, which gzip keeps before the last four bytes (build_world.py `keep`).
static func _road_sum(id: String) -> String:
	if not _roads.has(id):
		var road := FileAccess.open(path(id, ".road.gz"), FileAccess.READ)
		if road == null:
			return ""
		road.seek_end(-8)
		_roads[id] = "%08x" % road.get_32()
	return _roads[id]


static func exists(id: String) -> bool:
	if not is_algo(id):
		return false
	for s in SUFFIXES:
		var file := path(id, ".road.gz" if is_world(id) and s == ".bin.gz" else s)
		if not FileAccess.file_exists(file) and not ResourceLoader.exists(file): # in a player's build a picture is only a resource
			return false
	return true


## The map dictionary of a track (id, name, chip, laps, medals ...); {} when it is gone.
## A saved track carries the name the player gave it.
static func card(id: String) -> Dictionary:
	if not _cards.has(id):
		if not exists(id):
			return {}
		var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(path(id, ".json")))
		if not meta is Dictionary or not (meta as Dictionary).has("card"):
			return {}
		var c: Dictionary = meta["card"]
		c["look"] = str(meta.get("look", "thunder"))
		c["night"] = bool(meta.get("night", false))
		c["style"] = str((meta.get("algo", {}) as Dictionary).get("character", ""))
		c["vibe"] = str((meta.get("algo", {}) as Dictionary).get("vibe", ""))
		c["version"] = int((meta.get("algo", {}) as Dictionary).get("version", 0))
		var given := saved_name(id)
		if given != "":
			c["name"] = given
		_cards[id] = c
	return _cards[id]


# ---------------------------------------------------------------- kept tracks

## [{"id", "name"}], oldest first; entries whose files are gone are left out.
static func saved() -> Array:
	var p := dir + "/saved.json"
	if not FileAccess.file_exists(p):
		return []
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
	if not data is Array:
		return []
	var kept := (data as Array).filter(func(e: Variant) -> bool:
		return e is Dictionary and exists(str((e as Dictionary).get("id", ""))))
	kept.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return older(str(a["id"]), str(b["id"])))
	return kept


static func saved_name(id: String) -> String:
	for e: Dictionary in saved():
		if str(e["id"]) == id:
			return str(e["name"])
	return ""


static func is_saved(id: String) -> bool:
	return saved_name(id) != ""


## Keeps a track under a name (saving again renames it). False when it could not be written.
static func keep(id: String, name: String) -> bool:
	if not exists(id):
		return false
	name = name.strip_edges().left(NAME_MAX)
	if name == "":
		name = str(card(id).get("name", "Algo Track"))
	var list := saved().filter(func(e: Dictionary) -> bool: return str(e["id"]) != id)
	list.append({"id": id, "name": name})
	var tmp := dir + "/saved.json.tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(list))
	f.close()
	if DirAccess.rename_absolute(tmp, dir + "/saved.json") != OK:
		return false
	_cards.erase(id)
	return true


## Whether track `a` was generated before `b` (tracks of one batch are numbered in the order they are built).
static func older(a: String, b: String) -> bool:
	var made_a := FileAccess.get_modified_time(path(a, ".json"))
	var made_b := FileAccess.get_modified_time(path(b, ".json"))
	return made_a < made_b if made_a != made_b else a.trim_prefix(PREFIX).to_int() < b.trim_prefix(PREFIX).to_int()


## Deletes a generated track for good, unless it is saved. True when it is gone.
static func vanish(id: String) -> bool:
	if not id.begins_with(PREFIX) or is_saved(id):
		return false
	_remember_vibe(str(card(id).get("vibe", "")))
	for file in DirAccess.get_files_at(dir):
		if file.begins_with(PREFIX) and _id_of(file) == id:
			DirAccess.remove_absolute(dir + "/" + file)
	_cards.erase(id)
	return true


## Deletes every track that is neither saved, nor on the shelf, nor among `also`,
## and what is left of tracks half gone or half built. Not while the generator runs.
static func prune(also: Array) -> void:
	if not DirAccess.dir_exists_absolute(dir):
		return
	var kept := {}
	for e: Dictionary in saved():
		kept[str(e["id"])] = true
	for id in also:
		kept[str(id)] = true
	for id: Variant in raced():
		if not is_saved(str(id)):
			kept.erase(str(id))
	for id: String in shelf():
		kept[id] = true
	for file in DirAccess.get_files_at(dir):
		if not file.begins_with(PREFIX):
			continue
		var id := _id_of(file)
		if not kept.has(id):
			DirAccess.remove_absolute(dir + "/" + file)
			_cards.erase(id)


## Deletes every generated track the player has not saved, whole or half built.
static func wipe() -> void:
	if not DirAccess.dir_exists_absolute(dir):
		return
	var kept := saved().map(func(e: Dictionary) -> String: return str(e["id"]))
	for file in DirAccess.get_files_at(dir):
		if file.begins_with(PREFIX) and not _id_of(file) in kept:
			DirAccess.remove_absolute(dir + "/" + file)
	DirAccess.remove_absolute(dir + "/raced.json")
	_cards.clear()


## The track a file in `dir` belongs to.
static func _id_of(file: String) -> String:
	return PREFIX + file.trim_prefix(PREFIX).get_slice(".", 0).get_slice("_", 0)


static func style(id: String) -> String:
	return str(card(id).get("style", ""))


## The generated tracks on offer, the latest last: up to PER_STYLE of each style. One from an older
## generator stays only until its replacement is built.
static func shelf() -> Array:
	var fresh := unplayed()
	fresh = fresh.filter(up_to_date) + fresh.filter(func(id: String) -> bool: return not up_to_date(id))
	var out: Array = []
	for wanted: String in STYLES:
		out.append_array(fresh.filter(func(id: String) -> bool: return style(id) == wanted).slice(0, PER_STYLE))
	out.sort_custom(older)
	return out


## Whether a track is from the present generator; before it, buildings stood sunk into every slope.
static func up_to_date(id: String) -> bool:
	return int(card(id).get("version", 0)) >= VERSION


static func _last_vibes() -> Array:
	var p := dir + "/vibes.json"
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else null
	return data if data is Array else []


static func _remember_vibe(vibe: String) -> void:
	var list := (_last_vibes() + [vibe]).slice(-20) # read before the file is opened for writing, which empties it
	var f := FileAccess.open(dir + "/vibes.json", FileAccess.WRITE)
	if vibe != "" and f != null:
		f.store_string(JSON.stringify(list))


## The vibes of the last tracks raced and of those on the disk: new tracks take others first.
static func recent_vibes() -> Array:
	var out := _last_vibes()
	for id: String in unplayed() + saved().map(func(e: Dictionary) -> String: return str(e["id"])):
		var vibe := str(card(id).get("vibe", ""))
		if vibe != "" and vibe not in out:
			out.append(vibe)
	return out


## The styles the stock of undriven tracks is short of, one entry per missing track.
static func missing_styles() -> Array:
	var fresh := unplayed().filter(up_to_date)
	var out: Array = []
	for wanted: String in STYLES:
		var have := fresh.filter(func(id: String) -> bool: return style(id) == wanted).size()
		for i in maxi(PER_STYLE - have, 0):
			out.append(wanted)
	return out


# ---------------------------------------------------------------- not raced yet

## The tracks raced to the finish, or given up with a championship: never offered again.
static func raced() -> Array:
	var p := dir + "/raced.json"
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else []
	return data if data is Array else []


static func mark_raced(id: String) -> void:
	if not id.begins_with(PREFIX) or not exists(id):
		return
	var list := raced()
	if id in list:
		return
	list.append(id)
	var f := FileAccess.open(dir + "/raced.json", FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(list.slice(-200)))


## Generated tracks nobody has finished yet (and that are not saved), oldest first.
static func unplayed() -> Array:
	if not DirAccess.dir_exists_absolute(dir):
		return []
	# both lists read once, not once a file
	var taken := raced() + saved().map(func(e: Dictionary) -> String: return str(e["id"]))
	var out: Array = []
	for file in DirAccess.get_files_at(dir):
		if file.begins_with(PREFIX) and file.ends_with(".bin.gz"):
			var id := file.trim_suffix(".bin.gz")
			if not id in taken and exists(id):
				out.append(id)
	out.sort_custom(older)
	return out


# ---------------------------------------------------------------- the generator

static func duty_path() -> String:
	return dir + "/duty"


static func progress_path() -> String:
	return dir + "/progress.json"


const PACKED := "res://generator.zip"
static var _python := "" ## "none" when no Python here will do


## What a player's build brings along to run the generator with (net-lab/build_game.py).
static func _shipped() -> String:
	return OS.get_executable_path().get_base_dir().path_join("../Resources/generator" if OS.get_name() == "macOS" else "generator").simplify_path()


## The path of one of the generator's scripts for Python.
static func tool_path(script: String) -> String:
	return ProjectSettings.globalize_path(("user://generator/" if FileAccess.file_exists(PACKED) else "res://tools/febbre/") + script)


## A build carries the generator in the game's pack, where no Python can read: it is unpacked whenever it is not the one
## unpacked last, and nothing of that one stays.
static func _unpack(packed := PACKED, home := "user://generator") -> void:
	if not FileAccess.file_exists(packed):
		return
	var mark := home + "/version" # the checksum of the one unpacked last
	var checksum := FileAccess.get_md5(packed)
	if FileAccess.file_exists(mark) and FileAccess.get_file_as_string(mark) == checksum:
		return
	DirAccess.make_dir_recursive_absolute(home)
	empty_folder(home)
	var zip := ZIPReader.new()
	zip.open(packed)
	for file in zip.get_files():
		DirAccess.make_dir_recursive_absolute(home.path_join(file.get_base_dir()))
		FileAccess.open(home.path_join(file), FileAccess.WRITE).store_buffer(zip.read_file(file))
	FileAccess.open(mark, FileAccess.WRITE).store_string(checksum)


static func empty_folder(folder: String) -> void:
	for inner in DirAccess.get_directories_at(folder):
		empty_folder(folder.path_join(inner))
		DirAccess.remove_absolute(folder.path_join(inner))
	for file in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder.path_join(file))


## The Python that runs the generator: one with numpy and Pillow, shipped with the game, from an environment
## beside the engine or the system's own; "" when there is none. The first call tries them all, which takes a moment.
static func python() -> String:
	if _python == "":
		_unpack()
		var shipped := _shipped().path_join("python-" + Engine.get_architecture_name())
		var choices: Array[String] = [shipped + "/bin/python3", shipped + "/python.exe"]
		var folder := OS.get_executable_path().get_base_dir()
		while folder.get_base_dir() != folder:
			choices.append(folder + "/venv/bin/python")
			folder = folder.get_base_dir()
		choices = choices.filter(func(path: String) -> bool: return FileAccess.file_exists(path))
		choices.append_array(["python3", "/usr/bin/python3", "python"])
		var able := choices.find_custom(func(choice: String) -> bool: return OS.execute(choice, ["-c", "import numpy, PIL"]) == 0)
		_python = choices[able] if able >= 0 else "none"
	return "" if _python == "none" else _python


## How many tracks may be built at once: one core stays free for the game, and each takes up to 1 GB of memory,
## of which it may have a third.
static func jobs() -> int:
	var memory := int(OS.get_memory_info()["physical"]) / 3_000_000_000
	return clampi(mini(OS.get_processor_count() - 1, memory), 1, 10)


## What builds the scenery of World Tour track `id`.
static func world_args(id: String) -> Array:
	return [tool_path("world/build_world.py"), "--out", ProjectSettings.globalize_path(built_dir), "--only", id]


## Builds it here and now, holding the caller up: for tools, tests, and a track asked for that nobody queued.
static func build_now(id: String) -> bool:
	return python() != "" and OS.execute(python(), world_args(id)) == 0


## Starts the generator; returns its process id, or -1.
static func start_generator(seed_value: int, styles: Array) -> int:
	DirAccess.make_dir_recursive_absolute(dir)
	DirAccess.remove_absolute(progress_path())
	var args := [tool_path("algo_tracks.py"), "--out", ProjectSettings.globalize_path(dir),
			"--seed", str(seed_value), "--count", str(styles.size()), "--character", ",".join(PackedStringArray(styles)),
			"--recent", ",".join(PackedStringArray(recent_vibes())),
			"--progress", ProjectSettings.globalize_path(progress_path()),
			"--duty", ProjectSettings.globalize_path(duty_path()), "--jobs", str(jobs())]
	return OS.create_process(python(), args) if python() != "" else -1


## The generator's last report, {} before the first one.
static func progress() -> Dictionary:
	if not FileAccess.file_exists(progress_path()):
		return {}
	var text := FileAccess.get_file_as_string(progress_path())
	var data: Variant = JSON.parse_string(text) if text != "" else null
	return data if data is Dictionary else {}
