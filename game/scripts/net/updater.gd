extends Node
## Brings the newest version of the game: for a player's build its data from the release page, signed and checked
## before it counts (autoload/update.gd starts with it); for a copy from git a pull. Either way the game then restarts.

signal changed

const P := preload("res://scripts/net/protocol.gd")
const Update := preload("res://scripts/autoload/update.gd")

const ADDRESS := "https://github.com/philosophicalfly/Febbre-Farina-Algo/releases/latest/download/"
const PAGE := "https://github.com/philosophicalfly/Febbre-Farina-Algo/releases/latest"
enum State { LOOKING, READY, NOTHING, BY_HAND, WORKING, FAILED }

var state := State.LOOKING
var why := "" ## it failed
var share := 0.0 ## of the download
var megabytes := 0
var _news: Dictionary = {} ## update.json
var _told := PackedByteArray() ## its bytes, until the signature is here too
var _http := HTTPRequest.new()
var _then: Callable ## takes the bytes of the file being fetched
var _pull: Thread
@onready var _update: Update = get_node(^"/root/Update")


func _ready() -> void:
	_http.use_threads = true
	_http.download_chunk_size = 1 << 20
	_http.request_completed.connect(_on_fetched)
	add_child(_http)


func _set_state(new: State, reason := "") -> void:
	state = new
	why = reason
	changed.emit()


## Finds out what there is.
func look() -> void:
	if state == State.WORKING:
		return
	if not _update.is_build:
		_set_state(State.READY)
		return
	_set_state(State.LOOKING)
	_fetch("update.json", func(text: PackedByteArray) -> void:
		_told = text
		_fetch("update.json.sig", _on_signature))


func _on_signature(signature: PackedByteArray) -> void:
	_news = read(_told, signature, FileAccess.get_file_as_string("res://update.pub"))
	if _news.is_empty():
		_set_state(State.FAILED, "The release page sent something that is not ours")
		return
	megabytes = ceili(_news["size"] / 1e6)
	if _news["version"] <= P.release():
		_set_state(State.NOTHING)
	else:
		_set_state(State.READY if _news["base"] == _update.base else State.BY_HAND)


## What `text` says, if `signature` is by our key; else {}.
static func read(text: PackedByteArray, signature: PackedByteArray, pem: String) -> Dictionary:
	var key := CryptoKey.new()
	if key.load_from_string(pem, true) != OK or signature.is_empty() \
			or not Crypto.new().verify(HashingContext.HASH_SHA256, _hash(text), signature, key):
		return {}
	var news: Dictionary = JSON.parse_string(text.get_string_from_utf8())
	news["version"] = int(news["version"])
	return news


static func _hash(data: PackedByteArray) -> PackedByteArray:
	var context := HashingContext.new()
	context.start(HashingContext.HASH_SHA256)
	context.update(data)
	return context.finish()


func start() -> void:
	_set_state(State.WORKING)
	share = 0.0
	if _update.is_build:
		DirAccess.make_dir_recursive_absolute(Update.DIR)
		_fetch("game.pck", _on_pack, _part())
	else:
		_pull = Thread.new()
		_pull.start(_from_git)


func _part() -> String:
	return Update.DIR + "/part"


func _fetch(file: String, then: Callable, into := "") -> void:
	_then = then
	_http.download_file = into
	var address := OS.get_environment("FF_UPDATE_URL") # for tests; what comes from there must be signed all the same
	if _http.request((address if address != "" else ADDRESS) + file) != OK:
		_set_state(State.FAILED, "Cannot reach the release page")


func _on_fetched(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if result == HTTPRequest.RESULT_SUCCESS and code == 200:
		_then.call(body)
	else:
		DirAccess.remove_absolute(_part())
		_set_state(State.FAILED, "The download broke off" if state == State.WORKING else "Cannot reach the release page")


func _on_pack(_body: PackedByteArray) -> void:
	if FileAccess.get_sha256(_part()) != _news["sha256"]:
		DirAccess.remove_absolute(_part())
		_set_state(State.FAILED, "The download was damaged")
		return
	for file in DirAccess.get_files_at(Update.DIR):
		if Update.number(file) > 0:
			DirAccess.remove_absolute(Update.DIR + "/" + file)
	DirAccess.rename_absolute(_part(), Update.pack(_news["version"]))
	_restart()


## On a thread: pulls, and has the engine take in what is new. Returns what git said if it would not.
func _from_git() -> String:
	var game := ProjectSettings.globalize_path("res://")
	var said: Array = []
	if OS.execute("git", ["-C", game, "pull", "--ff-only"], said, true) != 0:
		return str(said[0]).strip_edges().get_slice("\n", 0) if not said.is_empty() else "git is not here"
	OS.execute(OS.get_executable_path(), ["--headless", "--path", game, "--import"])
	return ""


func _process(_delta: float) -> void:
	if state != State.WORKING:
		return
	if _pull == null:
		share = _http.get_downloaded_bytes() / maxf(_news["size"], 1.0)
	elif not _pull.is_alive():
		var said: String = _pull.wait_to_finish()
		_pull = null
		if said == "":
			_restart()
		else:
			_set_state(State.FAILED, said)


func _restart() -> void:
	var engine := PackedStringArray() if _update.is_build else PackedStringArray(["--path", ProjectSettings.globalize_path("res://")])
	OS.set_restart_on_exit(true, engine + OS.get_cmdline_args() + PackedStringArray(["--"]) + OS.get_cmdline_user_args())
	get_tree().quit()


func _exit_tree() -> void:
	if _pull != null:
		_pull.wait_to_finish()
