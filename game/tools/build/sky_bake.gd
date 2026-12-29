extends SceneTree
## Draws the skies' cel clouds into assets/textures/sky/clouds_<weather>.png: flat-bottomed bunches
## of round lumps in flat tones with a dim edge. Red is the tone (1 lit, 0.5 underside, 0 edge),
## alpha the cover. Across: the way round, the sun in the middle; down: CLOUD_HIGH to the horizon
## (shaders/painted_sky.gdshader). No window needed; import afterwards:
##   godot --headless --path game -s res://tools/build/sky_bake.gd

const SIZE := Vector2i(4096, 512)
## How many clouds, their smallest and largest half width in pixels.
const WEATHER := {
	"clear": {"count": 4, "small": 50.0, "big": 90.0, "seed": 3},
	"few": {"count": 9, "small": 60.0, "big": 120.0, "seed": 19},
	"broken": {"count": 15, "small": 90.0, "big": 180.0, "seed": 23},
	"overcast": {"count": 40, "small": 130.0, "big": 250.0, "seed": 29, "gap": 0.0},
	"storm": {"count": 52, "small": 170.0, "big": 300.0, "seed": 31, "gap": 0.0, "high": 150.0},
}
const EDGE := 4.0
const SUN_GAP := 200.0 ## pixels either side of the middle left open, so the sun or moon shows ("gap")


func _initialize() -> void:
	for weather: String in WEATHER:
		_paint(WEATHER[weather]).save_png("res://assets/textures/sky/clouds_%s.png" % weather)
		print("painted ", weather)
	quit()


static func _paint(sky: Dictionary) -> Image:
	var rng := RandomNumberGenerator.new()
	rng.seed = sky["seed"]
	var img := Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	var step := float(SIZE.x) / int(sky["count"])
	for i in int(sky["count"]):
		var half := rng.randf_range(sky["small"], sky["big"])
		var x := (i + rng.randf_range(0.2, 0.8)) * step
		var base := rng.randf_range(float(sky.get("high", 230.0)), 410.0) # the flat underside, in rows from the top
		var off := x - SIZE.x * 0.5
		var gap: float = sky.get("gap", SUN_GAP)
		if gap > 0.0 and absf(off) < gap + half:
			x = SIZE.x * 0.5 + signf(off) * (gap + half)
		_cloud(img, rng, Vector2(x, base), half)
	return img


## One cloud standing on `foot`, `half` pixels to each side; it wraps round the panorama.
static func _cloud(img: Image, rng: RandomNumberGenerator, foot: Vector2, half: float) -> void:
	var lumps: Array[Vector3] = []
	for k in 6:
		var along := k / 5.0 * 2.0 - 1.0
		var r := half * rng.randf_range(0.24, 0.32) * (1.6 - absf(along)) # tallest in the middle
		lumps.append(Vector3(foot.x + along * (half - r), foot.y - r * 0.45, r))
	for y in range(maxi(int(foot.y - half), 0), int(foot.y) + 1):
		for x in range(int(foot.x - half) - 2, int(foot.x + half) + 3):
			var p := Vector2(x, y)
			var inside := -1.0 # pixels in from the outline
			var lit := -1.0
			for c in lumps:
				inside = maxf(inside, c.z - p.distance_to(Vector2(c.x, c.y)))
				lit = maxf(lit, c.z * 0.85 - p.distance_to(Vector2(c.x - c.z * 0.1, c.y - c.z * 0.25)))
			inside = minf(inside, foot.y - y)
			if inside <= -1.0:
				continue
			var tone := 0.0 if inside < EDGE else (1.0 if lit > 0.0 and foot.y - y > half * 0.12 else 0.5)
			img.set_pixel(posmod(x, SIZE.x), y, Color(tone, tone, tone, clampf(inside + 0.5, 0.0, 1.0)))
