extends SubViewport
## The sunset coast road in real 3D with some of the game's own cars on it, for the opening and the race type cards.
## Whoever extends it places the cars (_put) and the camera (_look) anew every frame.
## The coast and its sky are built by tools/build/splash_art.gd.

const DIR := "res://assets/ui/splash/"
const SPEED := 75.0 ## m/s
const STREAKS := 260

var _grid: Array
var _cars: Array[Car] = []
var _camera := Camera3D.new()
var _shadow := _soft_shadow()
var _streaks := MultiMeshInstance3D.new()


## `grid`: [car id, paint] of every car.
func _init(grid: Array) -> void:
	_grid = grid
	own_world_3d = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF # placed anew every frame: smoothed, it lags and cuts smear
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _ready() -> void:
	var sky := Sky.new()
	var skin := ShaderMaterial.new()
	skin.shader = load("res://shaders/ui/splash_sky.gdshader")
	skin.set_shader_parameter("picture", load(DIR + "backdrop.png"))
	sky.sky_material = skin
	var around := WorldEnvironment.new()
	around.environment = Environment.new()
	around.environment.background_mode = Environment.BG_SKY
	around.environment.sky = sky
	around.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	around.environment.ambient_light_color = Color("e8b6c4")
	around.environment.ambient_light_energy = 0.6
	add_child(around)
	var light := DirectionalLight3D.new()
	light.light_color = Color("ffe0b8")
	light.light_energy = 1.3
	add_child(light)
	light.look_at_from_position(Vector3(-0.55, 0.55, 0.62), Vector3.ZERO)
	var coast := MeshInstance3D.new()
	coast.mesh = load(DIR + "coast.res")
	add_child(coast)
	seed(2) # the same seats and plates every time: the loading picture shows them too
	for entry: Array in _grid:
		_cars.append(_car(entry[0], entry[1]))
	randomize()
	_add_streaks()
	_camera.far = 1500.0
	_camera.near = 0.08
	add_child(_camera)
	_camera.make_current()


func _car(id: String, paint: int) -> Car:
	var data: Dictionary = Game.get_car(id)
	var car := (load(str(data["scene"])) as PackedScene).instantiate() as Car
	car.process_mode = Node.PROCESS_MODE_DISABLED
	car.freeze = true
	add_child(car)
	car.set_livery(data["paints"][paint], Game.TRIM)
	CarLook.apply(car)
	var shadow := MeshInstance3D.new()
	shadow.mesh = _shadow
	shadow.position = Vector3(0.0, 0.03, -0.25)
	car.add_child(shadow)
	return car


## A soft oval, long towards us: the sun is behind.
static func _soft_shadow() -> PlaneMesh:
	var dark := GradientTexture2D.new()
	dark.fill = GradientTexture2D.FILL_RADIAL
	dark.fill_from = Vector2(0.5, 0.5)
	dark.fill_to = Vector2(1.0, 0.5)
	dark.gradient = Gradient.new()
	dark.gradient.offsets = [0.68, 1.0]
	dark.gradient.colors = [Color(0.0, 0.0, 0.0, 0.82), Color(0.0, 0.0, 0.0, 0.0)]
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	skin.albedo_texture = dark
	var sheet := PlaneMesh.new()
	sheet.size = Vector2(2.6, 5.6)
	sheet.material = skin
	return sheet


## Pale lines low over the road that rush by in the moving shots.
func _add_streaks() -> void:
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	skin.albedo_color = Color(1.0, 0.86, 0.72, 0.4)
	var line := BoxMesh.new()
	line.size = Vector3(0.035, 0.01, 5.0)
	line.material = skin
	var lines := MultiMesh.new()
	lines.transform_format = MultiMesh.TRANSFORM_3D
	lines.mesh = line
	lines.instance_count = STREAKS
	for n in STREAKS:
		var right := lerpf(-7.0, 7.0, fposmod(n * 0.618, 1.0))
		lines.set_instance_transform(n, _place(right, 20.0 + 150.0 * n / STREAKS, 0.0).translated(Vector3.UP * 0.02))
	_streaks.multimesh = lines
	add_child(_streaks)


# ---------------------------------------------------------------- on the road

## How far the road has swung to the right this far ahead.
static func bend(ahead: float) -> float:
	return 0.0011 * ahead * ahead


static func _at(right: float, ahead: float, up: float) -> Vector3:
	return Vector3(right + bend(ahead), up, -ahead)


## A car at a place of the road, coming towards us along it and turned further by some degrees.
static func _place(right: float, ahead: float, turned: float) -> Transform3D:
	var along := _at(right, ahead - 0.5, 0.0) - _at(right, ahead + 0.5, 0.0)
	return Transform3D(Basis(Vector3.UP, deg_to_rad(turned)) * Basis.looking_at(along), _at(right, ahead, 0.0))


func _put(k: int, right: float, ahead: float, turned: float) -> void:
	_cars[k].transform = _place(right, ahead, turned)
	(_cars[k].get_node(^"Visuals") as CarVisuals).roll(-ahead * 0.7)


func _look(from: Vector3, to: Vector3, fov: float, roll: float, shake: float, since: float) -> void:
	var jolt := Vector3(sin(since * 97.0), sin(since * 131.0 + 1.0), 0.0) * shake
	_camera.look_at_from_position(from + jolt, to)
	_camera.rotate_object_local(Vector3.BACK, deg_to_rad(roll))
	_camera.fov = fov
