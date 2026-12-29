extends Node3D
## What only the High preset draws: tufts, pebbles and bushes along the verges.
## Built once from the loaded road, after its collision is in the world.

const TUFTS := 1.3 ## per metre of road and side
const CHUNK_M := 160.0
const VIEW_M := 130.0


func build(world: ThemeWorld, mat: ShaderMaterial) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(world.route_id)
	var meshes: Array[ArrayMesh] = []
	for c: String in world.ground_colours: # the blades have the colours of the land they stand on
		meshes.append(_tuft(Color(c).lightened(0.12), mat, rng))
	meshes.append(_stone(Color(world.stone_colour), mat, rng))
	var t := world.track
	var space := world.get_world_3d().direct_space_state
	var s := 0.0
	while s < t.length:
		var buckets: Array = [[], [], [], []]
		var centre := t.position_at_abs(s + CHUNK_M * 0.5)
		for i in int(CHUNK_M * TUFTS * 2.0):
			var at := s + rng.randf() * CHUNK_M
			var half := t.half_width(t.index_at_abs(at))
			var lat := (half + 1.1 + pow(rng.randf(), 1.4) * 7.5) * (1.0 if i % 2 == 0 else -1.0)
			var p := t.position_at_abs(at, lat)
			var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 6.0, p + Vector3.DOWN * 8.0, 1)
			var hit := space.intersect_ray(q)
			if hit.is_empty():
				continue
			var kind := 3 if rng.randf() < 0.16 else rng.randi() % 3
			var size := rng.randf_range(0.6, 1.5) * (1.7 if rng.randf() < 0.05 else 1.0)
			var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * size)
			(buckets[kind] as Array).append(Transform3D(basis, (hit["position"] as Vector3) - centre))
		for k in 4:
			var list: Array = buckets[k]
			if list.is_empty():
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = meshes[k]
			mm.instance_count = list.size()
			for i in list.size():
				mm.set_instance_transform(i, list[i])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.position = centre
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = VIEW_M + CHUNK_M * 0.5
			add_child(mi)
		s += CHUNK_M


## A clump of thin blades; colours go in as the baked chunks store them.
func _tuft(c: Color, mat: Material, rng: RandomNumberGenerator) -> ArrayMesh:
	var v := PackedVector3Array()
	var col := PackedColorArray()
	for b in 7:
		var a := rng.randf() * TAU
		var root := Vector3(cos(a), 0.0, sin(a)) * rng.randf_range(0.0, 0.16)
		var across := Vector3(-sin(a), 0.0, cos(a)) * 0.035
		var tip := root * 2.2 + Vector3(0.0, rng.randf_range(0.18, 0.42), 0.0)
		for pts: Array in [[root - across, tip, root + across], [root + across, tip, root - across]]:
			for i in 3:
				v.append(pts[i])
				col.append(_baked(c.lightened(0.18) if i == 1 else c.darkened(0.2)))
	return _mesh(v, col, mat)


## A small faceted stone.
func _stone(c: Color, mat: Material, rng: RandomNumberGenerator) -> ArrayMesh:
	var v := PackedVector3Array()
	var col := PackedColorArray()
	var ring: Array[Vector3] = []
	for i in 5:
		var a := i * TAU / 5.0
		ring.append(Vector3(cos(a), 0.02, sin(a)) * rng.randf_range(0.13, 0.24))
	var top := Vector3(0.02, 0.17, -0.01)
	for i in 5:
		var shade := c.lightened(0.14) if i < 2 else (c if i < 4 else c.darkened(0.25))
		for p: Vector3 in [ring[i], top, ring[(i + 1) % 5]]:
			v.append(p)
			col.append(_baked(shade))
	return _mesh(v, col, mat)


static func _baked(srgb: Color) -> Color:
	var l := srgb.srgb_to_linear()
	return Color(sqrt(l.r / 1.6), sqrt(l.g / 1.6), sqrt(l.b / 1.6))


static func _mesh(v: PackedVector3Array, col: PackedColorArray, mat: Material) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	var bytes := PackedByteArray()
	for c in col:
		bytes.append_array([c.r8, c.g8, c.b8, 255])
	a[Mesh.ARRAY_CUSTOM0] = bytes
	var up := PackedVector3Array()
	up.resize(v.size())
	up.fill(Vector3.UP)
	a[Mesh.ARRAY_NORMAL] = up
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	m.surface_set_material(0, mat)
	return m
