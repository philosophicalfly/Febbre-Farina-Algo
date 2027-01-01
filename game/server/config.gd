extends RefCounted
## Server settings, from `--name value` after `--` on the command line, else FF_NAME in the environment.

var port := 7400 ## of shard 0; shard n listens on port + n
var shard := 0
var max_peers := 256
var per_address := 20 ## connections; an IPv6 network of 64 bits counts as one address
var races_per_address := 2
var rooms_per_minute := 5
var bad_joins_per_minute := 10
var max_bad_messages := 10
var hello_seconds := 5.0 ## a connection must introduce itself...
var roomless_seconds := 60.0 ## ...and be in a room within this long
var quiet_seconds := 10.0 ## a racing player who sends nothing for this long is away
var away_seconds := 30.0
var empty_seconds := 60.0
var idle_seconds := 1800.0
var stats_seconds := 10.0
var laps := 2
var tracks := "wt_br_1,wt_it_1,wt_jp_1,wt_is_2,wt_us_2" ## World Tour tracks: raced when there is no pool
var pool := "" ## directory trackpool.py fills with generated tracks
var raced_dir := "" ## where trackpool.py is told which tracks were raced: it puts new ones in their place
var track_url := "" ## where players fetch them from, e.g. https://host/tracks/
var max_racing := 5 ## rooms racing at once: what one core carries (tests/capacity.gd)
var max_rooms := 200
var tls_cert := "" ## with tls_key: serve DTLS
var tls_key := ""
var run_dir := "" ## where the shards tell each other, and run-server.sh, how they are; "" for a server on its own


func load_from(args: PackedStringArray) -> void:
	for p: Dictionary in get_property_list():
		if not p["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			continue
		var key: String = p["name"]
		var text := OS.get_environment("FF_" + key.to_upper())
		var i := args.find("--" + key.replace("_", "-"))
		if i >= 0 and i + 1 < args.size():
			text = args[i + 1]
		if text != "":
			set(key, type_convert(text, p["type"]))
