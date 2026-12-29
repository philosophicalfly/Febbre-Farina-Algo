extends RefCounted
## Where the public game server is. The file is written by net-lab/build_game.py from the DOMAIN in
## net-lab/settings.env; `--server host:port` on the command line goes elsewhere, for tests.

const FILE := "res://server_address.txt"


## "dtls://play.example.com", or "" while there is no server.
static func public() -> String:
	return FileAccess.get_file_as_string(FILE).strip_edges() if FileAccess.file_exists(FILE) else ""
