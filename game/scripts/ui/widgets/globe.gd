extends SubViewportContainer
## The World Tour's globe (tools/febbre/world/build_globe.py): a toy planet under drawn clouds, on each open
## race country a map pin with the cup of the track cards, on each locked one a padlock. The screen says which
## country is selected; the globe turns to it and the country is lit in gold.

const UIMotion := preload("res://scripts/ui/ui_motion.gd")
const Trophy := preload("res://scripts/ui/widgets/trophy.gd")
const WorldTour := preload("res://scripts/world_tour/world_tour.gd")
const EARTH_SHADER := preload("res://shaders/globe_earth.gdshader")
const CLOUD_SHADER := preload("res://shaders/globe_clouds.gdshader")
const AIR_SHADER := preload("res://shaders/globe_air.gdshader")

const TURN_TIME := 0.55
const FAR := 4.0 ## camera distance from the centre: the whole globe
const NEAR := 2.35 ## zoomed on a country
const TRAIL := Color("ffd31a") ## the dotted flight from one opened country to the next
const INK := Color("101c38") ## the line round everything drawn on the globe
const DOT := 0.011 ## radius of a dot of the flight
const FLIGHT := 4.0 ## seconds the plane takes along the newest flight
const PLANE: PackedVector2Array = [ # seen from above, nose to +x
	Vector2(22, 0), Vector2(14, -4), Vector2(4, -4), Vector2(-6, -20), Vector2(-12, -20), Vector2(-7, -4),
	Vector2(-15, -3), Vector2(-19, -10), Vector2(-23, -10), Vector2(-20, 0), Vector2(-23, 10), Vector2(-19, 10),
	Vector2(-15, 3), Vector2(-7, 4), Vector2(-12, 20), Vector2(-6, 20), Vector2(4, 4), Vector2(14, 4)]
const LOCKED := 0 ## the look of a locked country: no cup
const PIN := 0.082 ## of a pin's height in the screen's, seen whole; the selected one is SELECTED times that
const SELECTED := 1.55
const SMALL := 8.0 ## degrees: a country reaching less far than this would hide under its own pin
const HORIZON := 0.3 ## cosine of the angle from the camera at which a pin goes behind the earth

var countries: Array = [] ## {code, name, lat, lon, reach}
var selected := ""

var _view := SubViewport.new()
var _camera := Camera3D.new()
var _world := Node3D.new()
var _clouds: MeshInstance3D
var _skin := ShaderMaterial.new()
var _sky := ShaderMaterial.new()
var _marks := Control.new() ## the pins and the plane, drawn over the picture of the globe
var _looks: Dictionary = {} ## code -> [Trophy place, gem]
var _risen: Dictionary = {} ## code -> 0..1
var _trail := MeshInstance3D.new()
var _leg: Array = [] ## the ends of the newest flight, none before a second country opens
var _turn: Tween
var _zoom: Tween
var _shake: Tween
var _wobble := 0.0 ## radians the selected cup leans while it says no


func _init(list: Array) -> void:
	countries = list
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_2X
	add_child(_view)
	_camera.fov = 36.0
	_camera.position = Vector3(0, -0.18, FAR)
	_view.add_child(_camera)
	_view.add_child(_world)
	_skin.shader = EARTH_SHADER
	_ball(1.0, _skin)
	_sky.shader = CLOUD_SHADER
	_clouds = _ball(1.012, _sky)
	var air := ShaderMaterial.new()
	air.shader = AIR_SHADER
	_ball(1.1, air)
	_world.add_child(_trail)
	_marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_marks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_marks.draw.connect(_draw_marks)
	add_child(_marks)
	for c: Dictionary in countries:
		_looks[c["code"]] = [LOCKED, Trophy.NO_GEM]


func _ball(radius: float, material: Material) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 128
	mesh.rings = 64
	mesh.material = material
	var node := MeshInstance3D.new()
	node.mesh = mesh
	_world.add_child(node)
	return node


## The country a press towards `direction` (screen axes, y down) goes to from `from`: judged by
## compass bearing and distance over the globe, so the far side is reached too.
static func neighbour(list: Array, from: String, direction: Vector2) -> String:
	var here: Dictionary = {}
	for c: Dictionary in list:
		if c["code"] == from:
			here = c
	var wanted := atan2(direction.x, -direction.y)
	var a := deg_to_rad(float(here["lat"]))
	for cone: float in [80.0, 135.0]:
		var best := ""
		var best_score := INF
		for c: Dictionary in list:
			if c["code"] == from:
				continue
			var b := deg_to_rad(float(c["lat"]))
			var d := deg_to_rad(float(c["lon"]) - float(here["lon"]))
			var bearing := atan2(sin(d) * cos(b), cos(a) * sin(b) - sin(a) * cos(b) * cos(d))
			var off := absf(rad_to_deg(angle_difference(wanted, bearing)))
			if off > cone:
				continue
			var distance := WorldTour.direction(here).angle_to(WorldTour.direction(c))
			var score := distance * (1.0 + 2.5 * pow(off / 90.0, 2.0))
			if score < best_score:
				best_score = score
				best = c["code"]
		if best != "":
			return best
	return from


## Turns the globe to a country and washes it in white.
func select(code: String, instant := false) -> void:
	selected = code
	if _skin.get_shader_parameter("painted") == null: # loaded on first use: the title screen does not pay for them
		_skin.set_shader_parameter("painted", load("res://assets/world/earth.png"))
		_skin.set_shader_parameter("ids", load("res://assets/world/ids.png"))
		var clouds: Texture2D = load("res://assets/world/clouds.png")
		_sky.set_shader_parameter("painted", clouds)
		_skin.set_shader_parameter("cloud_map", clouds)
	var c := country(code)
	_skin.set_shader_parameter("selected", float(countries.find(c) + 1))
	# north stays up: longitude is brought round first, then latitude tipped towards the camera
	var goal := (Basis(Vector3.RIGHT, deg_to_rad(float(c["lat"]))) * Basis(Vector3.UP, -deg_to_rad(float(c["lon"])))) \
			.get_rotation_quaternion()
	UIMotion.kill(_turn)
	if instant:
		_world.quaternion = goal
		return
	_turn = UIMotion.tween(self)
	_turn.tween_property(_world, "quaternion", goal, TURN_TIME).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func zoom(near: bool) -> void:
	UIMotion.kill(_zoom)
	_zoom = UIMotion.tween(self)
	_zoom.tween_property(_camera, "position", Vector3(0, -0.22 if near else -0.18, NEAR if near else FAR), 0.6) \
			.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)


## Dragging with the mouse turns the globe freely; the next selection brings it back.
func drag(by: Vector2) -> void:
	UIMotion.kill(_turn)
	_world.basis = Basis(Vector3.RIGHT, by.y * 0.005) * Basis(Vector3.UP, by.x * 0.005) * _world.basis


## A locked trophy says no.
func shake() -> void:
	UIMotion.kill(_shake)
	_shake = UIMotion.tween(self)
	for turn: float in [0.4, -0.4, 0.25, -0.25, 0.0]:
		_shake.tween_property(self, "_wobble", turn, 0.06)


## The look of a country's trophy; gem: the cut of its amethyst (Trophy.NO_GEM: none).
func paint(code: String, state: String, gem := Trophy.NO_GEM) -> void:
	_looks[code] = [{"gold": 1, "silver": 2, "bronze": 3, "open": Trophy.OPEN, "locked": LOCKED}[state], gem]


## Dots along the great circles between the opened countries, in the order they were opened.
func show_trail(codes: Array) -> void:
	_leg = []
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(1, codes.size()):
		var from := WorldTour.direction(country(codes[k - 1]))
		var to := WorldTour.direction(country(codes[k]))
		_leg = [from, to]
		var dots := maxi(int(from.angle_to(to) / 0.05), 3)
		for n in range(1, dots):
			var at := _flight(from, to, float(n) / dots)
			_dot(tool, at, DOT * 1.6, INK)
			_dot(tool, at * 1.002, DOT, TRAIL if k == codes.size() - 1 else Color.WHITE)
	_trail.mesh = tool.commit() if codes.size() > 1 else null
	if _trail.mesh != null:
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.vertex_color_use_as_albedo = true
		mat.vertex_color_is_srgb = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		_trail.material_override = mat


## A point of the flight between two places: highest half way.
func _flight(from: Vector3, to: Vector3, share: float) -> Vector3:
	return from.slerp(to, share) * (1.035 + sin(share * PI) * from.angle_to(to) * 0.07)


func _dot(tool: SurfaceTool, at: Vector3, radius: float, color: Color) -> void:
	var side := at.cross(Vector3.UP).normalized() * radius
	var on := at.cross(side).normalized() * radius
	tool.set_color(color)
	for k in 16:
		tool.add_vertex(at)
		for turn: float in [k * TAU / 16.0, (k + 1) * TAU / 16.0]:
			tool.add_vertex(at + side * cos(turn) + on * sin(turn))


## How the globe is turned, for the sky behind it.
func turning() -> Vector2:
	var toward := _world.basis.inverse() * Vector3.BACK
	return Vector2(atan2(toward.x, toward.z), asin(clampf(toward.y, -1.0, 1.0)))


## The country whose pin is under `at` (container coordinates), "" when none is.
func country_at(at: Vector2) -> String:
	var nearest := ""
	var best := size.y * PIN * 0.8
	for c: Dictionary in countries:
		var mark := _mark_of(c)
		if mark.is_empty():
			continue
		var d := (mark["foot"] - Vector2(0, mark["high"] * 0.65)).distance_to(at) as float
		if d < best:
			best = d
			nearest = c["code"]
	return nearest


## Where a country's pin stands on the screen and how high it is; empty while it is round the back.
func _mark_of(c: Dictionary) -> Dictionary:
	var up := WorldTour.direction(c)
	var out := _world.basis * up
	var facing := out.dot(_camera.position.normalized())
	if facing <= HORIZON:
		return {}
	var rise := ease(float(_risen.get(c["code"], 0.0)), -2.2)
	var near := (FAR - 1.0) / (_camera.position.length() - 1.0) # how much larger than seen whole
	var high := size.y * PIN * lerpf(1.0, SELECTED, rise) * sqrt(near) * smoothstep(HORIZON, HORIZON + 0.14, facing)
	var foot := _camera.unproject_position(out)
	if float(c["reach"]) < SMALL: # it points at a small country from just above, not from on top of it
		var edge := _world.basis * up.rotated(_camera.basis.x.normalized(), deg_to_rad(float(c["reach"])))
		foot.y -= foot.distance_to(_camera.unproject_position(edge)) * rise
	return {"foot": foot, "high": high, "out": out, "rise": rise}


func _draw_marks() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var list: Array = []
	for c: Dictionary in countries:
		var mark := _mark_of(c)
		if not mark.is_empty():
			mark["code"] = c["code"]
			list.append(mark)
	# the nearer in front, the selected one in front of all
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return (a["out"] as Vector3).z + float(a["rise"]) * 2.0 < (b["out"] as Vector3).z + float(b["rise"]) * 2.0)
	_draw_plane(t)
	for mark: Dictionary in list:
		var look: Array = _looks[mark["code"]]
		var high: float = mark["high"]
		var rise: float = mark["rise"]
		var foot: Vector2 = mark["foot"]
		_marks.draw_set_transform(foot, 0.0, Vector2(1.0, 0.36))
		_marks.draw_circle(Vector2.ZERO, high * 0.3, Color(0, 0, 0, 0.3), true, -1.0, true)
		if rise > 0.0: # rings running out from under the selected one
			for k in 2:
				var out := fmod(t * 0.8 + k * 0.5, 1.0)
				_marks.draw_circle(Vector2.ZERO, high * (0.3 + out * 0.6), Color(1, 1, 1, (1.0 - out) * rise), false, high * 0.07, true)
		var hop := (8.0 + sin(t * 3.5) * 6.0) * rise * high / 100.0
		_marks.draw_set_transform(foot - Vector2(0, hop), _wobble * rise, Vector2.ONE)
		if look[0] == LOCKED:
			_draw_lock(high)
		else:
			_draw_pin(high, look[0], look[1], t)
	_marks.draw_set_transform(Vector2.ZERO)


## An open country's marker: a round pin in the colour of its trophy, the cup in it; the point is at the origin.
func _draw_pin(high: float, place: int, gem: int, t: float) -> void:
	var head := Vector2(0, -high * 0.68)
	var r := high * 0.48
	var ring: Color = Trophy.METALS[place - 1][0]
	var line := maxf(high * 0.055, 2.0)
	var tip := PackedVector2Array([Vector2.ZERO, head + Vector2(-r * 0.72, r * 0.66), head + Vector2(r * 0.72, r * 0.66)])
	_marks.draw_polyline(tip + PackedVector2Array([Vector2.ZERO]), INK, line * 2.0, true)
	_marks.draw_circle(head, r + line, INK, true, -1.0, true)
	_marks.draw_colored_polygon(tip, ring)
	_marks.draw_circle(head, r, ring, true, -1.0, true)
	_marks.draw_circle(head, r * 0.77, Color("fff6dc"), true, -1.0, true)
	_marks.draw_arc(head, r * 0.88, PI * 1.1, PI * 1.45, 12, Color(1, 1, 1, 0.8), line, true) # a shine
	Trophy.paint(_marks, head + Vector2(0, r * 0.55), r * 1.12, place, gem, t)


## A locked country's marker: a small padlock, so the open ones stand out.
func _draw_lock(high: float) -> void:
	var middle := Vector2(0, -high * 0.27)
	var r := high * 0.25
	var u := r / 10.0
	_marks.draw_circle(middle, r + maxf(high * 0.04, 1.5), INK, true, -1.0, true)
	_marks.draw_circle(middle, r, Color("8d9ab5"), true, -1.0, true)
	_marks.draw_arc(middle + Vector2(0, -1.5) * u, 3.2 * u, PI, TAU, 12, INK, 2.0 * u, true)
	_marks.draw_rect(Rect2(middle + Vector2(-5, -1.5) * u, Vector2(10, 7.5) * u), INK)


## A little plane flying the newest flight, over and over.
func _draw_plane(t: float) -> void:
	if _leg.is_empty():
		return
	var share := fmod(t / FLIGHT, 1.0)
	var here: Vector3 = _world.basis * _flight(_leg[0], _leg[1], share)
	if here.normalized().dot(_camera.position.normalized()) <= HORIZON:
		return
	var ahead: Vector3 = _world.basis * _flight(_leg[0], _leg[1], share + 0.01)
	var at := _camera.unproject_position(here)
	var u := size.y * 0.0011 * smoothstep(0.0, 0.12, minf(share, 1.0 - share))
	if u <= 0.0:
		return
	_marks.draw_set_transform(at, (_camera.unproject_position(ahead) - at).angle(), Vector2(u, u))
	_marks.draw_polyline(PLANE + PackedVector2Array([PLANE[0]]), INK, 6.0, true)
	_marks.draw_colored_polygon(PLANE, Color.WHITE)
	_marks.draw_set_transform(Vector2.ZERO)


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_clouds.rotate_y(delta * 0.012)
	_skin.set_shader_parameter("drift", _clouds.rotation.y / TAU)
	for c: Dictionary in countries:
		var code: String = c["code"]
		_risen[code] = move_toward(float(_risen.get(code, 0.0)), 1.0 if code == selected else 0.0, delta * 2.6)
	_skin.set_shader_parameter("wash", float(_risen.get(selected, 0.0)) * (0.8 + 0.2 * sin(Time.get_ticks_msec() / 320.0)))
	_marks.queue_redraw()


func country(code: String) -> Dictionary:
	for c: Dictionary in countries:
		if c["code"] == code:
			return c
	return {}
