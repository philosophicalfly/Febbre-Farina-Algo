extends RefCounted
## The resolution setting: "native" (the screen's own size, the default) or "WIDTHxHEIGHT".
## In a window it is the window's size; in fullscreen the whole picture, menus included, is drawn at it
## (and scaled up to the screen), since the desktop's video mode is left alone.

const NATIVE := "native"
const STANDARD: Array[Vector2i] = [
	Vector2i(960, 540), Vector2i(1024, 768), Vector2i(1280, 720), Vector2i(1280, 800), Vector2i(1366, 768), Vector2i(1440, 900),
	Vector2i(1600, 900), Vector2i(1680, 1050), Vector2i(1920, 1080), Vector2i(1920, 1200),
	Vector2i(2560, 1440), Vector2i(2560, 1600), Vector2i(2880, 1800), Vector2i(3440, 1440),
	Vector2i(3840, 2160),
]


static func screen_size() -> Vector2i:
	return DisplayServer.screen_get_size(DisplayServer.window_get_current_screen())


## Setting values offered on a screen of this size: native, then every smaller standard size.
static func available(screen: Vector2i) -> Array[String]:
	var out: Array[String] = [NATIVE]
	for s in STANDARD:
		if s.x <= screen.x and s.y <= screen.y and s != screen:
			out.append("%dx%d" % [s.x, s.y])
	return out


## The chosen size; zero for native, a bad value, or a size this screen cannot show.
static func parse(value: String, screen: Vector2i) -> Vector2i:
	var parts := value.split("x")
	if parts.size() != 2:
		return Vector2i.ZERO
	var s := Vector2i(int(parts[0]), int(parts[1]))
	if s.x <= 0 or s.y <= 0 or s.x > screen.x or s.y > screen.y:
		return Vector2i.ZERO
	return s


static func label(value: String, screen: Vector2i) -> String:
	if value == NATIVE:
		return "Native (%d x %d)" % [screen.x, screen.y]
	return value.replace("x", " x ")


## 3D render scale for a view of `drawn` pixels: never above 1.
static func scale_for(value: String, drawn: Vector2) -> float:
	var s := parse(value, screen_size())
	if s == Vector2i.ZERO:
		return 1.0
	return minf(sqrt(float(s.x * s.y) / maxf(drawn.x * drawn.y, 1.0)), 1.0)
