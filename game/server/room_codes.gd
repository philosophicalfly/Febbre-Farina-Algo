extends RefCounted
## 6-character room codes: region, shard, 4 random. No 0/O, 1/I/L or U.

const ALPHABET := "23456789ABCDEFGHJKMNPQRSTVWXYZ"
const LENGTH := 6


static func make(region: String, shard: int, taken: Dictionary, crypto: Crypto) -> String:
	while true:
		var code := region + str(shard)
		for b in crypto.generate_random_bytes(LENGTH - 2):
			code += ALPHABET[b % ALPHABET.length()]
		if not taken.has(code):
			return code
	return ""


## Upper case and trimmed; "" when it cannot be a code.
static func clean(text: String) -> String:
	var code := text.strip_edges().to_upper()
	if code.length() != LENGTH:
		return ""
	# the first two characters are the region letter and the shard digit
	for i in range(2, LENGTH):
		if ALPHABET.find(code[i]) < 0:
			return ""
	return code
