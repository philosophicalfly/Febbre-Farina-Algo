extends SceneTree
## Track download against a real web server: fetched, checked, found again, and a damaged copy
## or a wrong file refused.
##   python3 -m http.server 8099 -d POOL &
##   godot --headless --path game -s res://tests/fetch_test.gd -- http://127.0.0.1:8099/ POOL

const TrackFetch := preload("res://scripts/net/track_fetch.gd")

var failures := 0


func _initialize() -> void:
	_run.call_deferred()


func _ok(cond: bool, what: String) -> void:
	print("%s %s" % ["ok  " if cond else "FAIL", what])
	failures += 0 if cond else 1


func _download(track: Dictionary) -> Array:
	var fetch := TrackFetch.new()
	root.add_child(fetch)
	fetch.fetch.call_deferred(track)
	var good: bool = await fetch.done
	var bytes := fetch.fetched_bytes
	fetch.queue_free()
	return [good, bytes]


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var row: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[1] + "/pool.json"))[0]
	var track := row.merged({"url": args[0]}, true)
	var files := TrackFetch.files(row["id"])
	for s in TrackFetch.FILES:
		DirAccess.remove_absolute("%s/%s%s" % [TrackFetch.DIR, row["id"], s])
	var first := await _download(track)
	_ok(first[0] and first[1] > 1000000, "fetched %.1f MB" % (first[1] / 1048576.0))
	_ok(TrackFetch.read(row["id"]) != null, "it loads")
	var again := await _download(track)
	_ok(again[0] and again[1] == 0, "found in the cache")
	var f := FileAccess.open(files[1], FileAccess.READ_WRITE)
	f.seek(100)
	f.store_32(0x12345678)
	f.close()
	var repaired := await _download(track)
	_ok(repaired[0] and repaired[1] > 1000000, "a damaged copy is fetched again")
	var lie := track.duplicate()
	lie["bin_sha"] = "0".repeat(64)
	_ok(not (await _download(lie))[0], "a file that does not match is refused")
	_ok(not (await _download({"id": "algo_../../x", "url": args[0]}))[0], "a bad id is refused")
	for s in TrackFetch.FILES:
		DirAccess.remove_absolute("%s/%s%s" % [TrackFetch.DIR, row["id"], s])
	print("fetch: %d failures" % failures)
	quit(1 if failures > 0 else 0)
