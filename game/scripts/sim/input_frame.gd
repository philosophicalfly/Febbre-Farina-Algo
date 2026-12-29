extends RefCounted
## One tick of one driver's controls, in the three bytes they travel in. The client drives its own
## prediction with the unpacked bytes too, so both ends simulate the very same numbers.

const DRIFT := 1
const NITRO := 2 ## pressed this tick
const RESET := 4 ## pressed this tick
const STILL := 0x000000


static func pack(thr: float, brk: float, turn: float, drift: bool, nitro: bool, reset := false) -> int:
	var steer := int(roundf(clampf(turn, -1.0, 1.0) * 127.0)) & 0xFF
	var pedals := (int(roundf(clampf(thr, 0.0, 1.0) * 15.0)) << 4) | int(roundf(clampf(brk, 0.0, 1.0) * 15.0))
	var buttons := (DRIFT if drift else 0) | (NITRO if nitro else 0) | (RESET if reset else 0)
	return steer | (pedals << 8) | (buttons << 16)


static func turn(f: int) -> float:
	var v := f & 0xFF
	return clampf((v - 256 if v > 127 else v) / 127.0, -1.0, 1.0)


static func throttle(f: int) -> float:
	return ((f >> 12) & 0xF) / 15.0


static func brake(f: int) -> float:
	return ((f >> 8) & 0xF) / 15.0


static func drift(f: int) -> bool:
	return (f >> 16) & DRIFT != 0


static func nitro(f: int) -> bool:
	return (f >> 16) & NITRO != 0


static func reset(f: int) -> bool:
	return (f >> 16) & RESET != 0


## What to assume when a tick's controls never came: the same, without the one-shot buttons.
static func held(f: int) -> int:
	return f & ~((NITRO | RESET) << 16)
