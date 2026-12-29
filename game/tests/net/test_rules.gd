extends RefCounted
## P.RULES names what client and server must compute alike: the simulation's sources, the road, and the
## World Tour tracks a server may race. When one of them changes on purpose, so must the number.

const P := preload("res://scripts/net/protocol.gd")
const TOUR := "res://assets/world/tracks"


## The first 4 bytes of the SHA-256 over all of it, the same whatever the line endings of a checkout.
static func fingerprint() -> int:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	var paths: Array[String] = ["res://scripts/world/track.gd"]
	for name in DirAccess.get_files_at("res://scripts/sim"):
		if name.ends_with(".gd"):
			paths.append("res://scripts/sim/" + name)
	for name in DirAccess.get_files_at(TOUR):
		if name.ends_with(".road.gz") or name.ends_with(".json") and not name.ends_with("_route.json"):
			paths.append(TOUR + "/" + name)
	paths.sort()
	for path in paths:
		ctx.update(FileAccess.get_file_as_bytes(path) if path.ends_with(".gz") else \
				FileAccess.get_file_as_string(path).replace("\r\n", "\n").to_utf8_buffer())
	return ctx.finish().decode_u32(0)


func test_rules_number(t) -> void:
	if not DirAccess.dir_exists_absolute("res://scripts/ui"):
		t.ok(P.RULES != 0, "set") # a server tree: its tracks are cut down
		return
	t.ok(P.RULES == fingerprint(), "the shared rules changed: set P.RULES to 0x%08X" % fingerprint())
