extends RefCounted
## The sky of a track, for the race (theme_world.gd) and for the menu's preview (widgets/track_theatre.gd):
## sun or moon, stars, clouds and mountains, as the track's file describes them (tools/febbre/skies.py).

const SHADER := preload("res://shaders/painted_sky.gdshader")
const SunAir := preload("res://scripts/world/sun_air.gd")
const DIR := "res://assets/textures/sky/"
## The horizon and clouds of tracks from before a track brought its own (tools/febbre/skies.py): the strip
## and the sunlit rock of its mountains, near and far.
const OLD_LOOKS := {
	"thunder": ["hills", "5f8560", "7291ab"], "ember": ["cones", "6e3528", "8a4636"], "canyon": ["mesa", "b8693f", "c98d68"],
	"peak": ["alps", "5e7a86", "7f98b4"], "night": ["low", "6c8074", "8294a8"], "coast": ["low", "6f9c98", "9cb8cc"],
}
const OLD_CLOUDS := {"clear": "clear", "fair": "few", "cloudy": "broken", "night": "clear"}
const BODY := {"none": 0.0, "sun": 1.0, "moon": 2.0}
## How high the sun and the moon are drawn (radians): low enough to be seen from the road.
const SUN_UP := 0.28


## What a track says of its sky, or what an old one would have said.
static func described(meta: Dictionary, look: String, night: bool) -> Dictionary:
	if meta.has("sky"):
		return meta["sky"]
	var old: Array = OLD_LOOKS.get(look, OLD_LOOKS["thunder"])
	return {"range": old[0], "near": old[1], "far": old[2], "snow": "e2eaf2", "stars": 1.0 if night else 0.0,
			"clouds": "clear" if night else OLD_CLOUDS.get(str(meta.get("weather", "fair")), "few"),
			"body": "moon" if night else "sun", "aurora": 0.0}


## Towards the sun as drawn: the way the light comes from, at SUN_UP.
static func sun_at(dir: Vector3) -> Vector3:
	return Vector3(dir.x, 0.0, dir.z).normalized() * cos(SUN_UP) + Vector3.UP * sin(SUN_UP)


static func make(meta: Dictionary, look: String, night: bool) -> Sky:
	var says := described(meta, look, night)
	var clouds := str(says["clouds"])
	var top := Color(str(meta["top"]))
	var horizon := Color(str(meta["horizon"]))
	var sun_col := Color(str(meta["sun_col"]))
	var near := Color(str(says["near"]))
	var far := Color(str(says["far"]))
	var snow := Color(str(says["snow"]))
	var lit := sun_col.lerp(Color.WHITE, 0.55)
	var shade := top.lerp(horizon, 0.55).lerp(Color("aab4c4"), 0.35)
	if night: # shapes against the dark, a shade lighter than the sky
		top = top.lerp(Color("0c1d4e"), 0.7)
		near = top.lerp(near, 0.16)
		far = horizon.lerp(far, 0.14)
		snow = horizon.lerp(snow, 0.34)
		lit = Color("6f7fb0")
		shade = top.lerp(horizon, 0.5)
		sun_col = Color("dfe8ff")
	else:
		near = near.lerp(horizon, 0.12)
		far = far.lerp(horizon, 0.3)
		if clouds in ["overcast", "storm"]:
			top = top.lerp(Color("7c8a9c"), 0.45)
		else: # a clean deep sky, whatever its colour
			top.s = minf(top.s * 1.15, 1.0)
			top.v = minf(top.v * 1.12, 1.0)
	var toward := Vector3(meta["sun"][0], 0.0, meta["sun"][2])
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	for entry: Array in [["ranges", load(DIR + str(says["range"]) + ".png")],
			["clouds", load(DIR + "clouds_%s.png" % ("clear" if clouds == "none" else clouds))],
			["cover", 0.0 if clouds == "none" else 1.0], ["body", BODY[str(says["body"])]],
			["stars", float(says["stars"])], ["aurora", float(says["aurora"])],
			["top", top], ["horizon", horizon],
			["near_lit", near], ["near_shade", near.darkened(0.24)], ["far_lit", far], ["far_shade", far.darkened(0.16)],
			["snow", snow], ["cloud_lit", lit], ["cloud_shade", shade], ["sun_col", sun_col],
			["sun_at", sun_at(toward)], ["sun_round", atan2(toward.x, toward.z)], ["rays", 1.0 if float(meta["sun"][1]) < 0.5 and not night and clouds not in ["overcast", "storm"] else 0.0],
			["night", 1.0 if night else 0.0]]:
		mat.set_shader_parameter(entry[0], entry[1])
	SunAir.apply(meta, sun_at(toward), [mat])
	var sky := Sky.new()
	sky.sky_material = mat
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	return sky
