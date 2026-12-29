class_name CarPlates
## The number plates: FEBBRE or FARINA, drawn once per car. The models carry a blank "Plate"
## face at each end; a textured skin is laid over it here, so it follows the body exactly.

const DIR := "res://assets/textures/plates/"
const WORDS := ["febbre", "farina"]
const LIFT := 0.004 ## metres in front of the blank face

static var _meshes: Dictionary = {} ## model key -> ArrayMesh
static var _mats: Dictionary = {}


static func add(car: Node3D) -> void:
	if car.find_child("Plates", true, false) != null:
		return
	var parts: Array[MeshInstance3D] = []
	var key := car.scene_file_path
	for node in car.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.name != &"Flat":
			parts.append(mi)
			key += "|" + mi.mesh.resource_path
	if not _meshes.has(key):
		_meshes[key] = _skin(car, parts)
	var mesh: ArrayMesh = _meshes[key]
	if mesh == null:
		return
	var out := MeshInstance3D.new()
	out.name = "Plates"
	out.mesh = mesh
	out.material_override = _material(WORDS[randi() % WORDS.size()])
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# on the body itself, which rolls and dips on the springs: stuck to the car's root they would
	# float against it
	var body := car.find_child("Body", true, false) as Node3D
	if body == null:
		car.add_child(out)
		return
	var rel := Transform3D.IDENTITY
	var n := body
	while n != null and n != car:
		rel = n.transform * rel
		n = n.get_parent_node_3d()
	out.transform = rel.affine_inverse()
	body.add_child(out)


static func _material(word: String) -> StandardMaterial3D:
	if not _mats.has(word):
		var m := StandardMaterial3D.new()
		m.albedo_texture = load(DIR + word + ".png")
		m.roughness = 1.0
		m.metallic_specular = 0.0
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		# a little of its own light, so that the word reads in the shade and at night
		m.emission_enabled = true
		m.emission_texture = m.albedo_texture
		m.emission_energy_multiplier = 0.35
		m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		m.emission = Color.WHITE
		_mats[word] = m
	return _mats[word]


## The outward faces of the blank plates, front and rear, unwrapped flat to the texture.
static func _skin(car: Node3D, parts: Array[MeshInstance3D]) -> ArrayMesh:
	var tris := [PackedVector3Array(), PackedVector3Array()] # front (-z), rear (+z)
	var inverse := car.global_transform.affine_inverse()
	for mi in parts:
		for s in mi.mesh.get_surface_count():
			var mat := mi.mesh.surface_get_material(s)
			if mat == null or not mat.resource_name.begins_with("Plate"):
				continue
			var arr := mi.mesh.surface_get_arrays(s)
			var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var norms: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			var index: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			var xf := inverse * mi.global_transform
			for i in range(0, index.size(), 3):
				var p := [xf * verts[index[i]], xf * verts[index[i + 1]], xf * verts[index[i + 2]]]
				var n := (xf.basis * (norms[index[i]] + norms[index[i + 1]] + norms[index[i + 2]])).normalized()
				var end := 0 if p[0].z < 0.0 else 1
				if n.z * (-1.0 if end == 0 else 1.0) > 0.6:
					for v: Vector3 in p:
						tris[end].append(v)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var any := false
	for end in 2:
		var pts: PackedVector3Array = tris[end]
		if pts.is_empty():
			continue
		any = true
		var lo := pts[0]
		var hi := pts[0]
		for v in pts:
			lo = lo.min(v)
			hi = hi.max(v)
		var out := Vector3(0.0, 0.0, -1.0 if end == 0 else 1.0)
		for v in pts:
			# read left to right from outside: the front is seen facing backwards
			var u := (hi.x - v.x) / (hi.x - lo.x) if end == 0 else (v.x - lo.x) / (hi.x - lo.x)
			st.set_normal(out)
			st.set_uv(Vector2(u, (hi.y - v.y) / (hi.y - lo.y)))
			st.add_vertex(v + out * LIFT)
	return st.commit() if any else null
