extends CanvasLayer
## The first thing the game shows: the maker's logo on black, swinging slowly while lightning leaves it, as on
## daleo.tech. Behind it the rest is loaded in threads, and the opening (splash.gd) gets ready under it: it is this
## scene's curtain() that lets it start. The engine's boot picture is this scene at its first moment, so the logo is
## there from the start (tools/build/daleo_boot.gd).

const MAIN := "res://scenes/main.tscn"
const LENGTH := 3.0 ## s, at least; longer while the game still loads
const FADE := 0.35 ## s, to black at the end
const AMBER := Color("fab520")
const PAGE := Vector2(16.0, 9.0)
## The logo's measures, in heights of its mark.
const MARK_AT := Vector3(-1.07, 0.0, 0.0)
const WORD_AT := Vector3(0.368, 0.026, 0.0)
const PIXEL := 1.0 / 546.0 ## of the wordmark
const MARK_SIZE := 4.203 ## the model's height is 0.238
const LEAN := Vector3(-PI / 20.0, PI / 20.0, 0.0)
const SWING := PI / 9.0
const FIRST_BOLT := 0.45 ## s
const BOLT_LIFE := Vector2(0.2, 0.35)
const BOLT_REST := Vector2(0.18, 0.75) ## s between two of them
const JOINTS := 8

var _view := SubViewport.new()
var _mark: Node3D
var _flash := OmniLight3D.new()
var _dark := ColorRect.new()
var _bolts: Array = [] ## [mesh, born (s), life (s)]
var _nudge := Vector3.ZERO
var _next := FIRST_BOLT
var _time := 0.0
var _wanted: Array[String] = [] ## files on their way
var _held: Array[Resource] = [] ## loaded ones, kept until the game has them
var _ready_to_leave := false


func _ready() -> void:
	layer = 100
	_build()
	if OS.get_cmdline_user_args().has("--join"): # straight into a room: no openings
		get_tree().change_scene_to_file.call_deferred(MAIN)
		set_process(false)
		return
	_want(MAIN)


func _build() -> void:
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_view)
	var picture := TextureRect.new()
	picture.texture = _view.get_texture()
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(picture)
	_dark.color = Color(0.0, 0.0, 0.0, 0.0)
	_dark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_dark)

	var around := WorldEnvironment.new()
	around.environment = Environment.new()
	around.environment.background_mode = Environment.BG_COLOR
	around.environment.background_color = Color.BLACK
	around.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	around.environment.ambient_light_color = Color.WHITE
	around.environment.ambient_light_energy = 0.45
	_view.add_child(around)
	var light := DirectionalLight3D.new()
	light.light_energy = 0.62
	light.light_specular = 0.0
	_view.add_child(light)
	light.look_at_from_position(Vector3(1.2, 2.0, 3.0), Vector3.ZERO)
	var camera := Camera3D.new()
	camera.fov = 30.0
	camera.position.z = 5.95
	_view.add_child(camera)

	_mark = (load("res://assets/ui/daleo/mark.glb") as PackedScene).instantiate()
	var skin := StandardMaterial3D.new()
	skin.albedo_color = AMBER
	skin.roughness = 0.4
	var model := _mark.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	model.material_override = skin
	model.scale = Vector3.ONE * MARK_SIZE
	_mark.position = MARK_AT
	_view.add_child(_mark)
	var word := Sprite3D.new()
	word.texture = load("res://assets/ui/daleo/wordmark.png")
	word.pixel_size = PIXEL
	word.position = WORD_AT
	word.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_view.add_child(word)
	_flash.light_color = Color("ff9a3c") # redder than the mark, which would go yellow
	_flash.light_energy = 0.0
	_flash.omni_range = 4.0
	_flash.position = MARK_AT + Vector3(0.0, 0.0, 1.2)
	_view.add_child(_flash)
	get_window().size_changed.connect(_fit)
	_fit()
	show_at(0.0)


func _fit() -> void:
	var window := Vector2(get_window().size)
	_view.size = PAGE * minf(window.x / PAGE.x, window.y / PAGE.y)


# ---------------------------------------------------------------- the logo

## The mark at a moment. It sets off slowly: the heaviest loading is at the start.
func show_at(at: float) -> void:
	var time := at * at / (at + 0.8)
	_mark.rotation = LEAN + Vector3(0.05 * sin(time * 1.3), SWING * sin(time * 1.1), 0.0) + _nudge


func _storm() -> void:
	if _time >= _next:
		_next = _time + randf_range(BOLT_REST.x, BOLT_REST.y)
		_strike()
	_bolts = _bolts.filter(func(bolt: Array) -> bool:
		var left: float = 1.0 - (_time - bolt[1]) / bolt[2]
		if left <= 0.0:
			(bolt[0] as Node).queue_free()
			return false
		((bolt[0] as MeshInstance3D).material_override as StandardMaterial3D).albedo_color.a = left
		return true)
	_flash.light_energy *= 0.86
	_nudge *= 0.86


## A bolt out of the mark, with a branch or two.
func _strike() -> void:
	var mesh := ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var way := Vector3.RIGHT.rotated(Vector3.BACK, randf() * TAU)
	var main := _path(MARK_AT, way, randf_range(1.1, 2.6))
	_tube(mesh, main, 0.016)
	for k in randi_range(1, 2):
		var from := main[randi_range(2, JOINTS - 3)]
		_tube(mesh, _path(from, way.rotated(Vector3.BACK, randf_range(-1.0, 1.0)), randf_range(0.4, 0.9)), 0.008)
	mesh.surface_end()
	var bolt := MeshInstance3D.new()
	bolt.mesh = mesh
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	skin.albedo_color = AMBER.lightened(0.35)
	bolt.material_override = skin
	_view.add_child(bolt)
	_bolts.append([bolt, _time, randf_range(BOLT_LIFE.x, BOLT_LIFE.y)])
	_flash.light_energy = 0.8
	_nudge = Vector3(randf_range(-0.05, 0.05), randf_range(-0.05, 0.05), 0.0)


static func _path(from: Vector3, way: Vector3, long: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	var across := way.rotated(Vector3.BACK, PI * 0.5)
	for k in JOINTS + 1:
		var off := randf_range(-0.09, 0.09) if k > 0 else 0.0
		out.append(from + way * long * k / JOINTS + across * off + Vector3.FORWARD * 0.25) # behind the letters
	return out


## A ribbon along `path`, `half` wide to either side, running out to a point.
static func _tube(mesh: ImmediateMesh, path: PackedVector3Array, half: float) -> void:
	for k in path.size() - 1:
		var across := (path[k + 1] - path[k]).cross(Vector3.BACK).normalized() * half
		var a := across * (1.0 - float(k) / (path.size() - 1))
		var b := across * (1.0 - float(k + 1) / (path.size() - 1))
		for corner: Vector3 in [path[k] - a, path[k] + a, path[k + 1] + b, path[k] - a, path[k + 1] + b, path[k + 1] - b]:
			mesh.surface_add_vertex(corner)


# ---------------------------------------------------------------- what goes on behind it

func _want(file: String) -> void:
	ResourceLoader.load_threaded_request(file)
	_wanted.append(file)


func _process(delta: float) -> void:
	_time += minf(delta, 0.05)
	_storm()
	show_at(_time)
	if _wanted.is_empty() or _wanted.any(func(file: String) -> bool:
			return ResourceLoader.load_threaded_get_status(file) == ResourceLoader.THREAD_LOAD_IN_PROGRESS):
		return
	for file in _wanted:
		_held.append(ResourceLoader.load_threaded_get(file))
	var first := _held.size() == 1
	_wanted.clear()
	if first: # its scripts are there now, which say what the opening needs
		for file: String in load("res://scripts/ui/screens/splash.gd").files():
			_want(file)
	else:
		_start()


func _start() -> void:
	var main: Node = (_held[0] as PackedScene).instantiate()
	main.curtain = self
	get_tree().root.add_child(main)
	get_tree().current_scene = main


func _input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo():
		get_viewport().set_input_as_handled()
		if _ready_to_leave:
			_time = maxf(_time, LENGTH)


## The opening is ready: waits until the logo has been seen long enough, and goes. Returns on black.
func leave() -> void:
	_ready_to_leave = true
	while _time < LENGTH:
		await get_tree().process_frame
	var tween := create_tween()
	tween.tween_property(_dark, "color:a", 1.0, FADE)
	await tween.finished
	queue_free()
