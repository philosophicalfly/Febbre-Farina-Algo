extends RefCounted
## What the wheels leave behind and throw up.

const Fx := preload("res://scripts/fx/car_fx.gd")


func test_tyre_marks_go_with_their_track(t) -> void:
	var world := ThemeWorld.new()
	world.map_id = "wt_br_1"
	world.build()
	CrashFX.of(world)
	world.select_route("wt_br_3")
	t.ok(world.get_node_or_null(^"CrashFX") == null, "marks of the last track hang over the next one")
	world.free()


## Everything a world knows and shows, as text.
func _all_of(world: ThemeWorld) -> Dictionary:
	var out := {}
	for p: Dictionary in world.get_property_list():
		if int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			var v: Variant = world.get(p["name"])
			if v is Object:
				out[p["name"]] = v.get_class()
				if v is ShaderMaterial:
					out[p["name"]] = _skin(v)
			elif p["name"] == "_road_mats":
				out[p["name"]] = v.map(_skin)
			elif p["name"] in ["_blocks", "obstacles", "routes", "_stretches", "_air", "cameras", "bottles"]:
				out[p["name"]] = v.size()
			else:
				out[p["name"]] = var_to_str(v)
	var nodes: Array = []
	for n: Node in world.find_children("*", "", true, false):
		if not n.is_queued_for_deletion():
			nodes.append("%s %s" % [n.get_class(), var_to_str(n.transform) if n is Node3D else ""])
	out["nodes"] = nodes
	return out


func _skin(m: ShaderMaterial) -> String:
	var out := m.shader.resource_path
	for u: Dictionary in m.shader.get_shader_uniform_list():
		var v: Variant = m.get_shader_parameter(u["name"])
		out += " %s=%s" % [u["name"], v.get_class() if v is Object else var_to_str(v)]
	return out


func test_nothing_of_the_last_track_is_in_the_new_one(t) -> void:
	for pair: Array in [["wt_no_1", "wt_bo_1"], ["wt_bo_1", "wt_br_3"], ["wt_br_2", "wt_no_1"]]:
		var used := ThemeWorld.new()
		used.map_id = pair[0]
		used.build()
		CrashFX.of(used)
		used.night = true
		used.ground_colours = ["ff00ff"]
		used.stone_colour = "ff00ff"
		used.set("_effect", "ff00ff")
		used.obstacles_near(10.0)
		used.select_route(pair[1])
		var fresh := ThemeWorld.new()
		fresh.map_id = pair[1]
		fresh.build()
		var a := _all_of(used)
		var b := _all_of(fresh)
		for key: String in b:
			t.ok(a[key] == b[key], "%s after %s: %s is not as on a fresh start" % [pair[1], pair[0], key])
		used.free()
		fresh.free()


func test_every_loose_road_throws_something(t) -> void:
	for surface: StringName in [&"gravel", &"dirt", &"sand", &"grass", &"snow", &"ice"]:
		t.ok(Fx.THROWN.has(surface), "%s throws nothing" % surface)
	t.ok(not Fx.THROWN.has(&"tarmac"), "tarmac throws dust")
	for surface: StringName in Fx.THROWN:
		var kind: Array = Fx.THROWN[surface]
		t.ok(kind[1] <= kind[2] and kind[5] <= kind[6], "%s: smallest above largest" % surface)


func test_a_track_saved_before_the_packed_blocks_still_loads(t) -> void:
	var rows := PackedFloat32Array([0, 0, 0, 1.0, 0.5, 0.0, 1, 0, 0, 0.0, 1.0, 0.5, 0, 0, 1, 0.5, 0.0, 1.0])
	var packed := rows.slice(0, 3).to_byte_array()
	packed.append_array(rows.slice(6, 9).to_byte_array())
	packed.append_array(rows.slice(12, 15).to_byte_array())
	packed.append_array([255, 128, 0, 255, 0, 255, 128, 255, 128, 0, 255, 255])
	var old := ThemeWorld._baked(rows.to_byte_array(), {"offset": 0, "bytes": rows.size() * 4}, null)
	var new := ThemeWorld._baked(packed, {"offset": 0, "n": 3}, null)
	for kind in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_CUSTOM0]:
		t.ok(old.surface_get_arrays(0)[kind] == new.surface_get_arrays(0)[kind], "array %d differs" % kind)


func test_the_coarse_search_finds_the_same_sample(t) -> void:
	for id: String in ["wt_br_2", "wt_br_1"]:
		var road: Track = preload("res://scripts/sim/track_data.gd").load_world(id).track
		var wrong := 0
		for i in range(0, road.count, 37):
			var pos: Vector3 = road.point(i) + road.right(i) * 9.0
			var best := 0
			for k in road.count:
				if road.point(k).distance_squared_to(pos) < road.point(best).distance_squared_to(pos):
					best = k
			wrong += int(absf(road.point(road.nearest(pos)).distance_to(pos) - road.point(best).distance_to(pos)) > 0.5)
		t.ok(wrong == 0, "%s: %d places found further off" % [id, wrong])
