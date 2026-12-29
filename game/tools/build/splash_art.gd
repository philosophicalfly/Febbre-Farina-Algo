extends SceneTree
## The title scene in layers: a sunset on the coast road, with the cars of the grid coming at you. Built from the
## game's own cars and roadside models. Writes assets/ui/splash/<layer>.png, where each lies in layers.json, and
## all of them together as assets/ui/splash.png (loading picture; scripts/ui/screens/splash.gd plays the layers).
## Needs a window (headless has no pixels), then re-import:
##   godot --path game -s res://tools/build/splash_art.gd

const OUT := "res://assets/ui/splash/"
const KIT := "res://tools/febbre/models/kit/%s.npz"
const SIZE := Vector2i(2560, 1080) ## the widest screens; others see its middle
const FINE := 2 ## drawn this much larger, then scaled down
const FOV := 40.0
const EYE := Vector3(0.0, 1.35, 0.0)
const HORIZON := 0.52 ## of the height, from the top
const SUN := Vector3(-0.55, 0.55, 0.62) ## towards the light on what faces us
const SUN_LIGHT := Vector3(1.25, 0.86, 0.6)
const SHADE := Vector3(0.62, 0.42, 0.6)
const AIR := Color("f0865c") ## far things fade into it
const ROAD := 7.4 ## m, half its width

## [model, metres from the middle, metres ahead, turned (degrees), size]
const VILLAGE := [["medit_rose", -21.0, 34.0, 65.0, 1.25], ["medit_cream", -23.0, 58.0, 80.0, 1.25], ["medit_ochre", -23.0, 84.0, 80.0, 1.25],
		["medit_rose", -23.0, 112.0, 80.0, 1.25], ["medit_cream", -23.0, 142.0, 80.0, 1.25], ["medit_ochre", -24.0, 175.0, 80.0, 1.25]]
const GARDEN := [["stone_pine", -14.5, 24.0, 20.0, 0.85], ["cypress", -13.0, 37.0, 0.0, 0.9], ["cypress", -13.0, 47.0, 40.0, 0.8], ["stone_pine", -15.0, 66.0, 90.0, 0.9],
		["cypress", -13.0, 80.0, 0.0, 0.9], ["cypress", -13.0, 96.0, 0.0, 0.9], ["stone_pine", -15.0, 118.0, 200.0, 0.9], ["cypress", -13.0, 140.0, 0.0, 0.9],
		["iron_lamps", -10.2, 17.0, 0.0, 1.0], ["iron_lamps", -10.2, 52.0, 0.0, 1.0], ["iron_lamps", -10.2, 88.0, 0.0, 1.0],
		["bougainvillea", -10.6, 14.0, 0.0, 1.0], ["bougainvillea", -10.8, 21.0, 80.0, 1.1], ["bougainvillea", -10.8, 29.0, 10.0, 1.1], ["bougainvillea", -10.8, 41.0, 60.0, 1.1],
		["bougainvillea", -10.8, 60.0, 0.0, 1.1], ["bougainvillea", -10.8, 74.0, 0.0, 1.1]]
const SHORE := [["coconut_palm", 12.5, 19.0, 150.0, 0.95], ["coconut_palm", 12.5, 36.0, 190.0, 0.9], ["coconut_palm", 12.5, 56.0, 130.0, 0.95], ["coconut_palm", 12.5, 80.0, 170.0, 0.9],
		["coconut_palm", 12.5, 108.0, 150.0, 0.95], ["iron_lamps", 11.0, 27.0, 0.0, 1.0], ["iron_lamps", 11.0, 66.0, 0.0, 1.0]]
const SAILS := [["yacht", 74.0, 150.0, 40.0, 1.5], ["white_sails", 58.0, 230.0, 20.0, 2.0], ["sea_rocks", 38.0, 190.0, 60.0, 1.3], ["white_sails", 118.0, 260.0, 0.0, 2.0]]
## Layer -> [car id, paint, metres right, metres ahead, turned (degrees)], the rearmost first.
const CARS := {
	"car_3": ["lancia_kappa", 2, -1.7, 15.0, 6.0], "car_2": ["alfa_156", 2, 4.9, 13.2, -14.0],
	"car_1": ["alfa_gtv", 4, -3.0, 9.4, 17.0], "hero": ["fiat_coupe", 2, 0.75, 5.9, -24.0]}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var layers := {}
	for part: String in ["sky", "sun", "clouds", "hills"]:
		layers[part] = await _painted(part)
	layers["sea"] = await _seen(func(view: Node) -> void: _sea(view))
	layers["land"] = await _seen(func(view: Node) -> void: _land(view))
	for part: Array in [["village", VILLAGE], ["garden", GARDEN], ["shore", SHORE]]:
		layers[part[0]] = await _seen(func(view: Node) -> void: _stand(view, part[1]))
	for part: String in CARS:
		layers[part] = await _seen(func(view: Node) -> void: _car(view, CARS[part]))
	layers["logo"] = _logo()
	var whole: Image = layers["sky"].duplicate()
	var places := {}
	for part: String in layers:
		var img: Image = layers[part]
		if part != "sky":
			whole.blend_rect(img, Rect2i(Vector2i.ZERO, SIZE), Vector2i.ZERO)
		var used := img.get_used_rect()
		img.get_region(used).save_png(ProjectSettings.globalize_path(OUT + part + ".png"))
		places[part] = [used.position.x, used.position.y]
	var file := FileAccess.open(OUT + "layers.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(places, "\t", false) + "\n")
	whole.convert(Image.FORMAT_RGB8)
	whole.save_png(ProjectSettings.globalize_path("res://assets/ui/splash.png"))
	print("SPLASH ", layers.keys())
	quit()


func _logo() -> Image:
	var mark := (load("res://assets/ui/logo.png") as Texture2D).get_image()
	mark.convert(Image.FORMAT_RGBA8)
	var wide := 900
	mark.resize(wide, wide * mark.get_height() / mark.get_width(), Image.INTERPOLATE_LANCZOS)
	var out := Image.create(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	out.blit_rect(mark, Rect2i(Vector2i.ZERO, mark.get_size()), Vector2i((SIZE.x - wide) / 2, 24))
	return out


# ------------------------------------------------------------------ painted on a flat sheet

func _painted(part: String) -> Image:
	var view := _view()
	var sheet := ColorRect.new()
	sheet.size = SIZE * FINE
	var skin := ShaderMaterial.new()
	skin.shader = Shader.new()
	skin.shader.code = """
shader_type canvas_item;
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform sampler2D range : repeat_enable, filter_linear_mipmap;
uniform int part;
float disc(float off, float r) { float px = fwidth(off); return 1.0 - smoothstep(r - px, r + px, off); }
void fragment() {
	vec2 at = vec2((UV.x - 0.5) * %f, %f - UV.y); // in heights of the picture, up from the horizon
	vec2 sun = vec2(-0.5, 0.155);
	float off = distance(at, sun);
	vec4 c = vec4(1.0, 0.66, 0.38, 0.0);
	if (part == 0) {
		float deep = 1.0 - pow(1.0 - clamp(at.y / 0.62, 0.0, 1.0), 2.0);
		deep = mix(deep, floor(deep * 9.0) / 9.0, 0.75);
		c = vec4(mix(vec3(1.0, 0.56, 0.34), vec3(0.37, 0.22, 0.52), deep), 1.0);
		float turn = atan(at.y - sun.y, at.x - sun.x);
		float ray = smoothstep(0.55, 0.62, 0.5 + 0.3 * sin(turn * 11.0) + 0.2 * sin(turn * 17.0 + 2.0));
		c.rgb = mix(c.rgb, vec3(1.0, 0.66, 0.38), ray * 0.2 * (1.0 - smoothstep(0.15, 1.1, off)));
	} else if (part == 1) {
		c = mix(c, vec4(1.0, 0.66, 0.38, 0.22), disc(off, 0.27));
		c = mix(c, vec4(1.0, 0.68, 0.36, 0.5), disc(off, 0.2));
		c = mix(c, vec4(1.0, 0.74, 0.36, 1.0), disc(off, 0.146));
		c = mix(c, vec4(1.0, 0.92, 0.66, 1.0), disc(off, 0.126));
	} else if (part == 2) {
		vec4 cloud = texture(clouds, vec2(at.x * 0.2 + 0.36, 1.0 - at.y / 0.62));
		c = vec4(mix(vec3(0.84, 0.5, 0.56), vec3(1.0, 0.87, 0.7), step(0.5, cloud.r)), smoothstep(0.4, 0.6, cloud.a) * step(0.0, at.y) * step(at.y, 0.62));
	} else {
		float up = at.y / 0.2;
		if (up > 0.0 && up < 1.0) {
			vec3 far = texture(range, vec2(at.x * 0.22 + 0.37, 0.5 - up * 0.5)).rgb;
			c = mix(c, vec4(mix(vec3(0.72, 0.4, 0.5), vec3(0.86, 0.48, 0.46), step(0.5, far.g)), 1.0), step(0.5, far.r));
			vec3 near = texture(range, vec2(at.x * 0.22 + 0.02, 1.0 - up * 0.5)).rgb;
			c = mix(c, vec4(mix(vec3(0.5, 0.28, 0.46), vec3(0.64, 0.34, 0.44), step(0.5, near.g)), 1.0), step(0.5, near.r));
		}
	}
	COLOR = c;
}""" % [float(SIZE.x) / SIZE.y, HORIZON]
	skin.set_shader_parameter("clouds", load("res://assets/textures/sky/clouds_few.png"))
	skin.set_shader_parameter("range", load("res://assets/textures/sky/hills.png"))
	skin.set_shader_parameter("part", ["sky", "sun", "clouds", "hills"].find(part))
	sheet.material = skin
	view.add_child(sheet)
	return await _shot(view)


# ------------------------------------------------------------------ seen by the camera on the road

func _view() -> SubViewport:
	var view := SubViewport.new()
	view.size = SIZE * FINE
	view.transparent_bg = true
	view.msaa_3d = Viewport.MSAA_4X
	view.own_world_3d = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	return view


func _seen(fill: Callable) -> Image:
	var view := _view()
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e8b6c4")
	env.ambient_light_energy = 0.6
	var we := WorldEnvironment.new()
	we.environment = env
	view.add_child(we)
	var light := DirectionalLight3D.new()
	light.light_color = Color("ffe0b8")
	light.light_energy = 1.3
	view.add_child(light)
	light.look_at_from_position(SUN, Vector3.ZERO)
	fill.call(view)
	var cam := Camera3D.new()
	cam.fov = FOV
	cam.far = 1500.0
	view.add_child(cam)
	cam.position = EYE
	cam.rotation.x = atan((HORIZON - 0.5) * 2.0 * tan(deg_to_rad(FOV * 0.5)))
	cam.make_current()
	return await _shot(view)


func _shot(view: SubViewport) -> Image:
	for f in 8:
		await process_frame
	# what is drawn on nothing comes out darkened by its own alpha: undo that while scaling down
	var small := SubViewport.new()
	small.size = SIZE
	small.transparent_bg = true
	small.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(small)
	var sheet := TextureRect.new()
	sheet.texture = view.get_texture()
	sheet.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sheet.size = SIZE
	var straight := ShaderMaterial.new()
	straight.shader = Shader.new()
	straight.shader.code = """
shader_type canvas_item;
render_mode blend_disabled;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	COLOR = vec4(c.rgb / max(c.a, 0.001), c.a);
}"""
	sheet.material = straight
	small.add_child(sheet)
	for f in 8:
		await process_frame
	RenderingServer.force_draw()
	var img := small.get_texture().get_image()
	small.queue_free()
	view.queue_free()
	await process_frame
	img.convert(Image.FORMAT_RGBA8)
	return img


func _car(view: Node, entry: Array) -> void:
	var game: Node = root.get_node("Game")
	var data: Dictionary = game.get_car(entry[0])
	var car := (load(str(data["scene"])) as PackedScene).instantiate() as Car
	car.process_mode = Node.PROCESS_MODE_DISABLED
	car.freeze = true
	view.add_child(car)
	car.set_livery(data["paints"][entry[1]], game.TRIM)
	CarLook.apply(car)
	car.position = Vector3(entry[2], 0.0, -entry[3])
	car.rotation_degrees.y = 180.0 + entry[4]
	for k in 6: # a soft shadow, long towards us: the sun is behind
		var oval := CylinderMesh.new()
		oval.height = 0.002
		oval.top_radius = 1.0
		oval.bottom_radius = 1.0
		oval.material = _flat(Color(0.0, 0.0, 0.0, 0.29)) # the picture keeps the square of this
		var shadow := MeshInstance3D.new()
		shadow.mesh = oval
		shadow.scale = Vector3(1.28 - k * 0.07, 1.0, 2.7 - k * 0.11)
		shadow.position = Vector3(0.0, 0.004 + k * 0.003, -0.25)
		car.add_child(shadow)


## How far the road has swung to the right this far ahead.
func _bend(ahead: float) -> float:
	return 0.0011 * ahead * ahead


func _flat(colour: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.vertex_color_use_as_albedo = true
	m.albedo_color = colour
	if colour.a < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m


func _airy(colour: Color, ahead: float) -> Color:
	return colour.lerp(AIR.srgb_to_linear(), 0.75 * smoothstep(40.0, 330.0, ahead))


## Roadside models of the kit, lit and with the evening's air before them.
func _stand(view: Node, things: Array) -> void:
	for thing: Array in things:
		var zip := ZIPReader.new()
		zip.open(ProjectSettings.globalize_path(KIT % thing[0]))
		var unit := _numbers(zip, "0.unit").decode_float(0)
		var pos := _numbers(zip, "0.pos")
		var col := _numbers(zip, "0.col")
		zip.close()
		var ahead: float = thing[2]
		var place := Transform3D(Basis(Vector3.UP, deg_to_rad(thing[3])).scaled(Vector3.ONE * thing[4]), Vector3(float(thing[1]) + _bend(ahead), 0.0, -ahead))
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for t in col.size() / 9:
			var corner: Array[Vector3] = []
			for c in 3:
				var o := (t * 3 + c) * 6
				corner.append(place * (Vector3(pos.decode_s16(o), pos.decode_s16(o + 2), pos.decode_s16(o + 4)) * unit))
			var n := (corner[1] - corner[0]).cross(corner[2] - corner[0]).normalized()
			var light := SHADE + SUN_LIGHT * maxf(n.dot(SUN.normalized()), 0.0)
			for c in 3:
				var o := (t * 3 + c) * 3
				var tint := Vector3(col[o], col[o + 1], col[o + 2]) / 255.0
				tint = (tint * tint).min(Vector3.ONE * 0.6) * light # white walls keep their shading
				st.set_color(_airy(Color(tint.x, tint.y, tint.z), ahead))
				st.add_vertex(corner[c])
		var node := MeshInstance3D.new()
		node.mesh = st.commit()
		node.material_override = _flat(Color.WHITE)
		view.add_child(node)


## The bytes of one array of a numpy archive, without its header.
func _numbers(zip: ZIPReader, name: String) -> PackedByteArray:
	var raw := zip.read_file(name + ".npy")
	return raw.slice(10 + raw.decode_u16(8))


## Strips that follow the bend: [from, to (metres right), colour, height, metres to a piece, share of it drawn,
## (colour of every other piece)].
func _strips(view: Node, list: Array, far: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for strip: Array in list:
		var piece: float = strip[4]
		for k in int(far / piece):
			var a := 1.0 + k * piece
			var b := a + piece * float(strip[5])
			var colour := (strip[2] as Color).srgb_to_linear()
			if strip.size() > 6 and k % 2 == 1:
				colour = (strip[6] as Color).srgb_to_linear()
			for p: Vector2 in [Vector2(strip[0], a), Vector2(strip[1], a), Vector2(strip[1], b), Vector2(strip[0], a), Vector2(strip[1], b), Vector2(strip[0], b)]:
				st.set_color(_airy(colour, p.y))
				st.add_vertex(Vector3(p.x + _bend(p.y), strip[3], -p.y))
	var node := MeshInstance3D.new()
	node.mesh = st.commit()
	node.material_override = _flat(Color.WHITE)
	view.add_child(node)


func _land(view: Node) -> void:
	var cream := Color("ffe6cf")
	_strips(view, [
		[-240.0, -ROAD, Color("a77b4f"), -0.03, 4.0, 1.0], [-ROAD - 6.0, -ROAD, Color("c0905c"), -0.02, 4.0, 1.0],
		[ROAD, 14.6, Color("c0905c"), -0.02, 4.0, 1.0],
		[-ROAD, ROAD, Color("473a4c"), 0.0, 4.0, 1.0],
		[-ROAD - 0.9, -ROAD, Color("e2202a"), 0.02, 2.6, 1.0, cream], [ROAD, ROAD + 0.9, Color("e2202a"), 0.02, 2.6, 1.0, cream],
		[-ROAD + 0.35, -ROAD + 0.6, cream, 0.01, 4.0, 1.0], [ROAD - 0.6, ROAD - 0.35, cream, 0.01, 4.0, 1.0],
		[-0.16, 0.16, cream, 0.01, 9.0, 0.45]], 420.0)
	var wall: Array = []
	for k in 26:
		wall.append(["white_wall", 14.2, 8.0 + k * 11.8, -90.0, 1.0])
	_stand(view, wall)


func _sea(view: Node) -> void:
	var node := MeshInstance3D.new()
	var sheet := PlaneMesh.new()
	sheet.size = Vector2(6000.0, 1400.0)
	sheet.material = _flat(Color("8a5a94").lerp(AIR, 0.25))
	node.mesh = sheet
	node.position = Vector3(0.0, -2.0, -700.0)
	view.add_child(node)
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 420: # glints, thickest under the sun
		var ahead := 30.0 * pow(28.0, dice.randf())
		var right := dice.randfn(-0.36, 0.09) * ahead if k % 2 == 0 else dice.randf_range(0.1, 1.0) * ahead
		var wide := ahead * dice.randf_range(0.008, 0.035)
		var deep := ahead * ahead * dice.randf_range(0.0004, 0.0010)
		st.set_color(Color("ffd9a0").srgb_to_linear())
		for p: Vector2 in [Vector2(-wide, 0), Vector2(0, -deep), Vector2(wide, 0), Vector2(-wide, 0), Vector2(wide, 0), Vector2(0, deep)]:
			st.add_vertex(Vector3(right + p.x, -1.9, -ahead + p.y))
	var glints := MeshInstance3D.new()
	glints.mesh = st.commit()
	glints.material_override = _flat(Color(1, 1, 1, 0.75))
	view.add_child(glints)
	_stand(view, SAILS)
