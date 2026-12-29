extends RefCounted
## Sunlight in the air: only under a clear sky by day, and shafts only with a shade map to cut them.

const SunAir := preload("res://scripts/world/sun_air.gd")
const SunShafts := preload("res://scripts/world/sun_shafts.gd")
const ViewFeed := preload("res://scripts/world/view_feed.gd")


func test_only_a_clear_day_holds_light(t: Object) -> void:
	var strength := func(time: String, clouds: String, effect: String) -> float:
		return SunAir.of({"sky": {"time": time, "clouds": clouds}, "effect": effect})[0]
	t.ok(strength.call("golden", "few", "") > strength.call("noon", "clear", ""), "most at the golden hour")
	t.ok(strength.call("noon", "clear", "") > 0.0, "some at noon")
	for dull: Array in [["night", "clear", ""], ["neon", "few", ""], ["golden", "overcast", ""], ["noon", "storm", ""], ["dawn", "few", "rain"]]:
		t.ok(strength.call(dull[0], dull[1], dull[2]) == 0.0, "none for %s" % [dull])
	t.ok(SunAir.of({})[0] == 0.0, "none for a track from before there were skies")


func test_shafts_need_light_and_shadows(t: Object) -> void:
	var golden := {"sky": {"time": "golden", "clouds": "few"}}
	var grey := ImageTexture.create_from_image(Image.create(4, 4, false, Image.FORMAT_RGB8))
	var shade := {"open": grey, "floors": grey, "area": Vector4(0, 0, 1, 1), "base": 3.0}
	t.ok(SunShafts.make(golden, {}) == null, "none without a shade map")
	t.ok(SunShafts.make({"sky": {"time": "night"}}, shade) == null, "none at night")
	var shafts := SunShafts.make(golden, shade)
	t.ok(shafts.mesh.surface_get_material(0).get_shader_parameter("shade_base") == 3.0, "the shafts know the track's shadows")
	for q: String in ["low", "high"]:
		SunShafts.set_quality(shafts, q, t.root)
		t.ok(shafts.visible == (q == "high"), "shafts on %s" % q)
	shafts.free()


func _road(tunnel_from: int) -> Track: # 200 m straight along z
	var samples := PackedFloat32Array()
	for i in 100:
		samples.append_array([0.0, 0.0, i * 2.0, 0.0, 1.0, 5.0, 0.0, ViewFeed.FLAG_TUNNEL if i >= tunnel_from else 0, i * 2.0, 0.0])
	var track := Track.new()
	track.setup(samples, {"length": 200.0, "total": 200.0, "start_s": 0.0, "verge": 5.0, "surfaces": ["tarmac"]}, false)
	return track


func test_a_camera_knows_a_tunnel(t: Object) -> void:
	var skin := ShaderMaterial.new()
	var feed := ViewFeed.new(_road(50), [skin] as Array[ShaderMaterial])
	var camera := Camera3D.new()
	t.root.add_child(camera)
	var views: Array[Camera3D] = [camera]
	feed.update(views, 0.1)
	t.ok(skin.get_shader_parameter("eyes")[0].w == 1.0 and skin.get_shader_parameter("speeds")[0] == Vector3.ZERO, "starts in the open, standing")
	camera.position.z = 4.0
	feed.update(views, 0.1)
	t.ok(skin.get_shader_parameter("speeds")[0].is_equal_approx(Vector3(0, 0, 40)), "knows its speed")
	camera.position.z = 150.0
	feed.update(views, 0.1)
	t.ok(skin.get_shader_parameter("eyes")[0].w == 0.0 and not feed.in_the_open(camera.position), "put into a tunnel: under a roof at once")
	camera.free()
