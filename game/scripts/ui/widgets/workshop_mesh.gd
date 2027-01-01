extends RefCounted
## Shapes and pictures the car workshop (garage_view.gd) is made with. A part is a MeshInstance3D whose
## meta "paint" holds its colour and, in the alpha, what it is made of.


enum Shape { BOX, CYLINDER, BALL, RING, CAPSULE }

## [shape, segments, rings, ratio] -> its mesh. A part's corners must be read back from the graphics card, a third of a
## millisecond each time, so the shop's thousand parts are a few shapes made once and stretched. Meta "arrays" has them.
static var _shapes: Dictionary = {}


## A shape of size 1 (radius 1 if it is round). `ratio`: a cylinder's top to its foot, a ring's hole to its rim, a
## capsule's height to its radius.
static func shape(kind: Shape, segments := 0, rings := 1, ratio := 1.0) -> Mesh:
	var key := [kind, segments, rings, ratio]
	if not _shapes.has(key):
		var mesh: PrimitiveMesh
		match kind:
			Shape.BOX:
				mesh = BoxMesh.new()
			Shape.CYLINDER:
				mesh = CylinderMesh.new()
				mesh.height = 1.0
				mesh.bottom_radius = 1.0
				mesh.top_radius = ratio
				mesh.radial_segments = segments
				mesh.rings = rings
			Shape.BALL:
				mesh = SphereMesh.new()
				mesh.radius = 1.0
				mesh.height = 2.0
				mesh.radial_segments = segments
				mesh.rings = rings
			Shape.RING:
				mesh = TorusMesh.new()
				mesh.inner_radius = ratio
				mesh.outer_radius = 1.0
				mesh.rings = segments
				mesh.ring_segments = rings
			Shape.CAPSULE:
				mesh = CapsuleMesh.new()
				mesh.radius = 1.0
				mesh.height = ratio
				mesh.radial_segments = segments
				mesh.rings = rings
		mesh.set_meta(&"arrays", mesh.get_mesh_arrays())
		_shapes[key] = mesh
	return _shapes[key]


## A box whose edges are worn round and so catch the light.
static func worn_box(size_m: Vector3) -> ArrayMesh:
	var by := minf(size_m[size_m.min_axis_index()] * 0.2, 0.03)
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var corner := func(k: int, axis: int) -> int: return k * 3 + axis # each corner once for each of its three faces
	for k in 8:
		var way := Vector3(1.0 if k & 1 else -1.0, 1.0 if k & 2 else -1.0, 1.0 if k & 4 else -1.0)
		for axis in 3:
			var at := size_m * 0.5 - Vector3.ONE * by
			at[axis] += by
			verts.append(at * way)
			var n := Vector3.ZERO
			n[axis] = way[axis]
			normals.append(n)
	var index := PackedInt32Array()
	var face := func(ring: Array) -> void: # a convex face, turned to look outwards
		var a: int = ring[0]
		for j in range(1, ring.size() - 1):
			var b: int = ring[j]
			var c: int = ring[j + 1]
			var out := (verts[b] - verts[a]).cross(verts[c] - verts[a]).dot(normals[a] + normals[b] + normals[c]) < 0.0
			index.append_array([a, b, c] if out else [a, c, b])
	for axis in 3:
		var u := 1 << (axis + 1) % 3
		var v := 1 << (axis + 2) % 3
		for side in [0, 1 << axis]:
			face.call([side, side + u, side + u + v, side + v].map(func(k: int) -> int: return corner.call(k, axis)))
		for along in [0, u, v, u + v]: # the edges that run along this axis
			var a1 := (axis + 1) % 3
			var a2 := (axis + 2) % 3
			var end: int = along + (1 << axis)
			face.call([corner.call(along, a1), corner.call(end, a1), corner.call(end, a2), corner.call(along, a2)])
	for k in 8:
		face.call([corner.call(k, 0), corner.call(k, 1), corner.call(k, 2)])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = index
	var out_mesh := ArrayMesh.new()
	out_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	out_mesh.set_meta(&"arrays", arrays)
	return out_mesh


## Joins `parts` into one mesh, seen from `into`, and frees them.
static func joined(parts: Array, into: Transform3D) -> ArrayMesh:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var index := PackedInt32Array()
	for part: MeshInstance3D in parts:
		var arrays: Array = part.mesh.get_meta(&"arrays")
		var place := into * part.global_transform
		var first := verts.size()
		verts.append_array(place * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array))
		normals.append_array(Transform3D(place.basis.inverse().transposed(), Vector3.ZERO) * (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array))
		var paint := PackedColorArray()
		paint.resize(verts.size() - first)
		paint.fill(part.get_meta(&"paint"))
		colours.append_array(paint)
		for i: int in arrays[Mesh.ARRAY_INDEX]:
			index.append(first + i)
		part.free()
	var all := []
	all.resize(Mesh.ARRAY_MAX)
	all[Mesh.ARRAY_VERTEX] = verts
	all[Mesh.ARRAY_NORMAL] = normals
	all[Mesh.ARRAY_COLOR] = colours
	all[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all)
	return mesh


## A soft picture of where `parts` stand in `area`. `place`: the box of a part -> what it covers there.
static func footprints(parts: Array, area: Rect2, place: Callable) -> ImageTexture:
	const FINE := 16.0 # pixels a metre
	var picture := Image.create(int(area.size.x * FINE), int(area.size.y * FINE), false, Image.FORMAT_L8)
	for part: MeshInstance3D in parts:
		var covers: Rect2 = place.call(part.global_transform * part.get_aabb())
		if covers.has_area():
			picture.fill_rect(Rect2i(Rect2((covers.position - area.position) * FINE, (covers.size * FINE).max(Vector2.ONE))), Color.WHITE)
	var full := picture.get_size()
	picture.resize(full.x / 5, full.y / 5, Image.INTERPOLATE_LANCZOS) # down and up again: soft edges
	picture.resize(full.x, full.y, Image.INTERPOLATE_CUBIC)
	return ImageTexture.create_from_image(picture)
