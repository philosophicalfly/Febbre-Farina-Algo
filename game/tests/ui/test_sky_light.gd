extends RefCounted
## The painted sky lights what is turned to it.

const SkyLight := preload("res://scripts/world/sky_light.gd")


func test_a_face_takes_the_light_of_what_it_sees(t: Object) -> void:
	var sh := SkyLight.of(Color(0.2, 0.4, 1.0), Color(0.8, 0.8, 0.9), Color(0.2, 0.15, 0.1), Color(1.0, 0.7, 0.3), Vector3(1, 0.3, 0).normalized())
	var up := SkyLight.irradiance(sh, Vector3.UP)
	var down := SkyLight.irradiance(sh, Vector3.DOWN)
	var sunward := SkyLight.irradiance(sh, Vector3.RIGHT)
	var away := SkyLight.irradiance(sh, Vector3.LEFT)
	t.ok(up.z > down.z * 2.0, "the sky is brighter and bluer than the ground")
	t.ok(sunward.x > away.x, "a wall towards the sun is warmer than one away from it")
