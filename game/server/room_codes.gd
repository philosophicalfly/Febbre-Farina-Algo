extends RefCounted
## Room codes, digits only so that they are easy to read out and type: the shard, then five drawn ones.

const LENGTH := preload("res://scripts/net/protocol.gd").CODE_LENGTH
const DRAWN := 100000 ## how many codes a shard has


static func make(shard: int, taken: Dictionary, crypto: Crypto) -> String:
	while true:
		var code := "%d%05d" % [shard, crypto.generate_random_bytes(4).decode_u32(0) % DRAWN]
		if not taken.has(code):
			return code
	return ""


## Without the spaces and dashes people write; "" when it cannot be a code.
static func clean(text: String) -> String:
	var code := text.replace(" ", "").replace("-", "")
	for c in code:
		if c < "0" or c > "9":
			return ""
	return code if code.length() == LENGTH else ""
