extends RefCounted
## What rises from the vents, geysers, volcanoes and waterfalls of a track (plume.gdshader): one draw for
## all of it, moved by the graphics chip alone.

const SHADER := preload("res://shaders/plume.gdshader")
const PICTURES := preload("res://assets/textures/fx/puffs.png")
const ROW := 9 ## numbers of a plume: x y z, height, radius, r g b, kind (tools/febbre/world/kit.py)
const PUFFS: Array[int] = [13, 16, 6] ## of each kind: steam or smoke, a jet, spray


## `rows`: the "plumes" of a track's file. Returns null when there are none.
static func make(rows: Array, fog: Dictionary) -> MultiMeshInstance3D:
	var count := 0
	for row: Array in rows:
		count += PUFFS[int(row[ROW - 1])]
	if count == 0:
		return null
	var quad := QuadMesh.new()
	var skin := ShaderMaterial.new()
	skin.shader = SHADER
	skin.render_priority = 1 # in front of the falls they rise from
	skin.set_shader_parameter("puffs", PICTURES)
	for key: String in fog:
		skin.set_shader_parameter(key, fog[key])
	quad.material = skin
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = quad
	mm.instance_count = count
	var at := 0
	var room := AABB()
	for row: Array in rows:
		var vent := Vector3(row[0], row[1], row[2])
		var reach := Vector3.ONE * (float(row[3]) + 4.0 * float(row[4]))
		var box := AABB(vent - reach, reach * 2.0)
		room = box if at == 0 else room.merge(box)
		var puffs := PUFFS[int(row[ROW - 1])]
		for k in puffs:
			mm.set_instance_transform(at, Transform3D(Basis(), vent))
			mm.set_instance_color(at, Color(row[5], row[6], row[7]))
			mm.set_instance_custom_data(at, Color(float(k) / puffs, row[3], row[4], row[ROW - 1]))
			at += 1
	var out := MultiMeshInstance3D.new()
	out.name = "Plumes"
	out.multimesh = mm
	out.custom_aabb = room
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out
