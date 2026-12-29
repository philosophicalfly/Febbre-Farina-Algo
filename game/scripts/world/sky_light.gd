extends RefCounted
## The light of the painted sky as nine spherical harmonic numbers (Ramamoorthi & Hanrahan, "An
## Efficient Representation for Irradiance Environment Maps", 2001), so that a wall turned up to the
## blue, down to the ground or towards a low sun is lit by what it sees.

const SAMPLES := 200


## Irradiance coefficients (9) of a sky: already convolved with the cosine lobe.
static func of(top: Color, horizon: Color, ground: Color, sun_colour: Color, sun: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	out.resize(9)
	var zenith := top.srgb_to_linear()
	var low := horizon.srgb_to_linear()
	var earth := ground.srgb_to_linear()
	var glow := sun_colour.srgb_to_linear()
	var flat_sun := Vector3(sun.x, 0.0, sun.z).normalized()
	for i in SAMPLES:
		# a spiral of directions spread evenly over the sphere
		var y := 1.0 - 2.0 * (i + 0.5) / SAMPLES
		var r := sqrt(1.0 - y * y)
		var turn := i * 2.399963
		var d := Vector3(cos(turn) * r, y, sin(turn) * r)
		var light: Color
		if y >= 0.0:
			light = low.lerp(zenith, sqrt(y))
			# the bright side of the sky, above 1 (the high range of it)
			light += glow * (1.6 * pow(maxf(d.dot(flat_sun), 0.0), 4.0) * (1.0 - y))
		else:
			light = earth * 0.7
		var basis := _basis(d)
		for k in 9:
			out[k] += Vector3(light.r, light.g, light.b) * basis[k] * (4.0 * PI / SAMPLES)
	for k in 9:
		out[k] *= PI if k == 0 else (2.0 * PI / 3.0 if k < 4 else PI / 4.0)
	return out


## What falls on a face turned to `n`. The same sum as in inc/land.gdshaderinc.
static func irradiance(sh: PackedVector3Array, n: Vector3) -> Vector3:
	var basis := _basis(n)
	var sum := Vector3.ZERO
	for k in 9:
		sum += sh[k] * basis[k]
	return sum


static func _basis(n: Vector3) -> PackedFloat32Array:
	return PackedFloat32Array([0.282095, 0.488603 * n.y, 0.488603 * n.z, 0.488603 * n.x,
			1.092548 * n.x * n.y, 1.092548 * n.y * n.z, 0.315392 * (3.0 * n.z * n.z - 1.0),
			1.092548 * n.x * n.z, 0.546274 * (n.x * n.x - n.y * n.y)])


static func apply(meta: Dictionary, sun: Vector3, night: bool, materials: Array) -> void:
	var says: Array = meta.get("ground", ["4f8a3a"])
	var sh := of(Color(str(meta["top"])), Color(str(meta["horizon"])), Color(str(says[0])), Color(str(meta["sun_col"])), sun)
	# divided by what falls on level ground, so that the shader sums the light only once
	var up := irradiance(sh, Vector3.UP).max(Vector3.ONE * 0.01)
	for k in 9:
		sh[k] /= up
	for m: ShaderMaterial in materials:
		m.set_shader_parameter("sky_sh", sh)
		m.set_shader_parameter("sky_amount", 0.6)
		m.set_shader_parameter("through_amount", 0.35 if night else 1.0)
