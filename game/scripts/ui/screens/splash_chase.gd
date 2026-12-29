extends "res://scripts/ui/widgets/coast_stage.gd"
## The race of the opening: the grid on the sunset coast road, seen in four shots. show_at()
## sets everything for a moment of it; the last shot comes to rest as the title picture, which
## tools/build/splash_art.gd takes from here.

const PUFFS := preload("res://assets/textures/fx/puffs.png")
const CUTS := [0.0, 0.55, 1.15, 1.75] ## s, when each shot starts
const REST_AT := 2.45 ## s, when the cars stand
const RUN_IN := 19.0 ## m the cars still have to go when the last shot starts
const EYE := Vector3(0.0, 1.35, 0.0) ## of the title picture's camera
const FOV := 40.0
const HORIZON := 0.52 ## of the picture's height, from the top
const WIDEST := 2560.0 / 1080.0 ## the title picture; what is wider sees less of its height
## [car id, paint, metres right, metres ahead, turned (degrees)] in the title picture. The first is the hero.
const CARS := [["fiat_coupe", 2, 0.75, 5.9, -24.0], ["alfa_gtv", 4, -3.0, 9.4, 17.0],
		["alfa_156", 2, 4.9, 13.2, -14.0], ["lancia_kappa", 2, -1.7, 15.0, 6.0]]
const SMOKE := 56 ## puffs
const SMOKE_LIFE := 0.55 ## s

var _smoke := MultiMesh.new()
var _smoke_skin := ShaderMaterial.new()


func _init() -> void:
	super(CARS)


func _ready() -> void:
	super()
	_add_smoke()


func _add_smoke() -> void:
	_smoke_skin.shader = load("res://shaders/dust.gdshader")
	_smoke_skin.set_shader_parameter("puffs", PUFFS)
	var quad := QuadMesh.new()
	quad.material = _smoke_skin
	_smoke.transform_format = MultiMesh.TRANSFORM_3D
	_smoke.use_colors = true
	_smoke.use_custom_data = true
	_smoke.mesh = quad
	_smoke.instance_count = SMOKE
	var node := MultiMeshInstance3D.new()
	node.multimesh = _smoke
	node.custom_aabb = AABB(Vector3(-100.0, -10.0, -200.0), Vector3(200.0, 50.0, 210.0))
	add_child(node)


# ---------------------------------------------------------------- the four shots

static func shot(time: float) -> int:
	return CUTS.rfind_custom(func(at: float) -> bool: return at <= time)


## How strong the speed blur is.
static func blur(time: float) -> float:
	return 1.8 * (1.0 - _settled(time)) if time >= CUTS[-1] else 1.8


## 0 to 1: how far the cars have come to their places in the last shot.
static func _settled(time: float) -> float:
	var left := 1.0 - clampf((time - CUTS[-1]) / (REST_AT - CUTS[-1]), 0.0, 1.0)
	return 1.0 - left * left


func show_at(time: float) -> void:
	var now := shot(time)
	var since: float = time - CUTS[now]
	_smoke.visible_instance_count = 0
	_streaks.visible = now < 3
	match now:
		0: _beside_the_wheel(since)
		1: _blast_past(since)
		2: _nose_to_nose(since)
		3: _slide_in(time)


## Low beside the hero's front wheel, the village rushing by behind it.
func _beside_the_wheel(since: float) -> void:
	var ahead := 128.0 - SPEED * since
	_put(0, -4.6, ahead, 0.0)
	_put(1, -0.9, ahead + 9.0 - 5.0 * since, 0.0)
	_put(2, 3.4, ahead + 13.0, 0.0)
	_put(3, -4.4, ahead + 19.0, 0.0)
	_look(_at(-2.6 + 0.5 * since, ahead - 3.1 - 1.4 * since, 0.34), _at(-3.9, ahead + 0.6, 0.42), 62.0, -7.0, 0.012, since)


## Down on the kerb while the pack goes by, turning after it.
func _blast_past(since: float) -> void:
	var ahead := 52.0 - SPEED * since
	_put(1, -3.4, ahead - 8.0, 0.0)
	_put(3, 1.6, ahead + 2.0, 0.0)
	_put(0, -3.8, ahead + 9.0, 0.0)
	_put(2, -0.4, ahead + 20.0, 0.0)
	_look(_at(-6.4, 28.0, 0.34), _at(-3.0 + 3.0 * since, 38.0, 0.75), lerpf(44.0, 58.0, since / 0.6), 6.0, 0.03 * smoothstep(0.0, 0.2, since), since)


## Racing backwards in front of the hero, who leaves the yellow one behind and comes for the lens.
func _nose_to_nose(since: float) -> void:
	var ahead := 120.0 - SPEED * since
	var run := since / 0.6
	_put(0, 0.3, ahead + 3.4 - 3.9 * run * run, 4.0 * sin(run * 5.0))
	_put(1, -2.4, ahead + 1.6 + 6.0 * run, 0.0)
	_put(2, 3.2, ahead + 7.0 + 2.0 * run, 0.0)
	_put(3, -0.8, ahead + 15.0, 0.0)
	_look(_at(0.9, ahead - 3.2, 0.42), _at(0.0, ahead + 2.0, 0.6), lerpf(48.0, 60.0, run), 9.0 - 6.0 * run, 0.016, since)


## The title picture's camera: they brake into their places, the hero sideways and smoking.
func _slide_in(time: float) -> void:
	var left := 1.0 - _settled(time)
	for k in CARS.size():
		_put(k, CARS[k][2], CARS[k][3] + RUN_IN * left, _slide(k, time))
	var hero := _cars[0].position
	_smoke_skin.set_shader_parameter("focus", hero + Vector3.UP * 0.6)
	for n in SMOKE:
		var born: float = CUTS[-1] + (REST_AT - CUTS[-1]) * 0.9 * n / SMOKE
		var age := (time - born) / SMOKE_LIFE
		var size := 0.0
		if age > 0.0 and age < 1.0:
			size = 1.7 + 1.1 * fposmod(n * 0.618, 1.0)
		var side := -0.8 if n % 2 == 0 else 0.8
		var from := _place(CARS[0][2], CARS[0][3] + RUN_IN * (1.0 - _settled(born)), _slide(0, born)) * Vector3(side, 0.35, 1.5)
		_smoke.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * size), from + Vector3(0.0, 0.9 * maxf(age, 0.0), 0.0)))
		_smoke.set_instance_color(n, Color(0.74, 0.64, 0.68))
		_smoke.set_instance_custom_data(n, Color(n * 2.4, clampf(age, 0.0, 1.0), 0.0, 0.0))
	_smoke.visible_instance_count = SMOKE
	_camera.position = EYE
	_camera.rotation = Vector3(atan((HORIZON - 0.5) * 2.0 * tan(deg_to_rad(FOV * 0.5))), 0.0, 0.0)
	var high := tan(deg_to_rad(FOV * 0.5)) * minf(1.0, WIDEST * size.y / size.x)
	_camera.fov = rad_to_deg(atan(high * (1.0 + 0.35 * left))) * 2.0


## How far a car is turned in the last shot: the hero comes in sideways and swings through to its place.
func _slide(k: int, time: float) -> float:
	var left := 1.0 - _settled(time)
	return CARS[k][4] * (1.0 - left) + (78.0 * sin(PI * pow(left, 0.6)) if k == 0 else 0.0)
