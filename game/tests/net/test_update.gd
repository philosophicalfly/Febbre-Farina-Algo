extends RefCounted
## The news of a new version counts only with our signature on exactly those bytes, and only the newest version is let in.

const Updater := preload("res://scripts/net/updater.gd")
const Update := preload("res://scripts/autoload/update.gd")
const P := preload("res://scripts/net/protocol.gd")


func test_signature(t) -> void:
	var crypto := Crypto.new()
	var ours := crypto.generate_rsa(2048)
	var news := '{"version": 7, "base": "b", "size": 3, "sha256": "x"}'.to_utf8_buffer()
	var signature := crypto.sign(HashingContext.HASH_SHA256, Updater._hash(news), ours)
	var pem := ours.save_to_string(true)
	t.ok(Updater.read(news, signature, pem).get("version") == 7, "ours is read")
	var changed := news.duplicate()
	changed[12] = "8".unicode_at(0)
	t.ok(Updater.read(changed, signature, pem) == {}, "changed on the way")
	t.ok(Updater.read(news, crypto.sign(HashingContext.HASH_SHA256, Updater._hash(news), crypto.generate_rsa(2048)), pem) == {}, "signed by another")
	t.ok(Updater.read(news, PackedByteArray(), pem) == {}, "not signed")
	t.ok(CryptoKey.new().load_from_string(FileAccess.get_file_as_string("res://update.pub"), true) == OK, "the game has the key")


func test_packs(t) -> void:
	t.ok(Update.number(Update.pack(12).get_file()) == 12, "its own names")
	t.ok(Update.number("part") == 0, "half a download is no version")
	t.ok(P.release() > 0, "this version has a number")
