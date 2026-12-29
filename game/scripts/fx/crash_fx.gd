class_name CrashFX
extends Node3D
## What a knock leaves behind, one pool shared by every car: chips of bodywork and glass that fly
## and tumble, sparks, and black tyre marks on the road where a car was thrown sideways.

const CHIPS := 220
const SPARKS := 160
const MARKS := 700
const GRAVITY := 16.0
const SKID_SHADER := preload("res://shaders/skid.gdshader")

var _chips: MultiMesh
var _sparks: MultiMesh
var _marks: MultiMeshInstance3D
## Per chip and spark: [position, velocity, spin axis, angle, life, floor height, size].
var _c: Array = []
var _s: Array = []
var _next_c := 0
var _next_s := 0
var _next_m := 0
var _nodes: Dictionary = {} ## of the chips and sparks: their MultiMesh -> its node


## The pool of this world, made on first use.
static func of(world: Node) -> CrashFX:
	var fx := world.get_node_or_null(^"CrashFX") as CrashFX
	if fx == null:
		fx = CrashFX.new()
		fx.name = "CrashFX"
		world.add_child(fx)
	return fx


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF # moved per frame, not per tick
	var chip := BoxMesh.new()
	chip.size = Vector3(0.14, 0.035, 0.1)
	_chips = _pool(chip, CHIPS, false)
	var spark := BoxMesh.new()
	spark.size = Vector3(0.025, 0.025, 0.32)
	_sparks = _pool(spark, SPARKS, true)
	_c.resize(CHIPS)
	_s.resize(SPARKS)
	var quad := PlaneMesh.new()
	quad.size = Vector2(0.34, 1.0)
	var mat := ShaderMaterial.new()
	mat.shader = SKID_SHADER
	mat.render_priority = -1 # on the road, under every cloud of smoke
	quad.material = mat
	_marks = mark_pool(quad, MARKS)
	add_child(_marks)


## A ring of marks laid on the ground: only those laid are drawn, and only where they lie.
static func mark_pool(mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = count
	mm.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF # a mark used again must not sweep across the sky
	return mi


## Puts mark `k` of a `mark_pool` down.
static func lay(pool: MultiMeshInstance3D, k: int, at: Transform3D, colour: Color) -> void:
	var mm := pool.multimesh
	mm.set_instance_transform(k, at)
	mm.set_instance_color(k, colour)
	var box := AABB(at.origin, Vector3.ZERO).grow(4.0)
	if mm.visible_instance_count == 0:
		pool.custom_aabb = box
	elif not pool.custom_aabb.encloses(box):
		pool.custom_aabb = pool.custom_aabb.merge(box)
	mm.visible_instance_count = maxi(mm.visible_instance_count, k + 1)


func _pool(mesh: PrimitiveMesh, count: int, glow: bool) -> MultiMesh:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	if glow:
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = count
	for k in count:
		mm.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-4000, -500, -4000), Vector3(8000, 1000, 8000)) # they fly anywhere
	mi.visible = false # until something flies
	add_child(mi)
	_nodes[mm] = mi
	return mm


## Sparks and pieces off a hit at `at`, carried along with `along` (the car's velocity).
## `force` 0..1.5; `paint` colours some of the pieces.
func burst(at: Vector3, along: Vector3, force: float, paint: Color) -> void:
	var floor_y := at.y - 0.55
	for node: MultiMeshInstance3D in _nodes.values():
		node.visible = true
	for k in int(10 + 26 * force):
		var v := along * randf_range(0.5, 0.95) + Vector3(randf_range(-5, 5), randf_range(2.0, 7.0), randf_range(-5, 5)) * (0.6 + force * 0.5)
		_c[_next_c] = [at, v, Vector3(randf(), randf(), randf()).normalized(), randf() * TAU, randf_range(0.8, 1.6), floor_y, randf_range(0.5, 1.5)]
		var tint: Color = [paint, paint, Color(0.08, 0.08, 0.09), Color(0.75, 0.85, 0.95), Color(0.6, 0.6, 0.62)].pick_random()
		_chips.set_instance_color(_next_c, tint)
		_next_c = (_next_c + 1) % CHIPS
	for k in int(8 + 30 * force):
		var v := along * randf_range(0.7, 1.0) + Vector3(randf_range(-9, 9), randf_range(0.5, 6.0), randf_range(-9, 9))
		_s[_next_s] = [at, v, Vector3.UP, 0.0, randf_range(0.15, 0.45), floor_y, randf_range(0.6, 1.4)]
		_sparks.set_instance_color(_next_s, Color(1.0, randf_range(0.55, 0.9), 0.2, 1.0))
		_next_s = (_next_s + 1) % SPARKS


## One stretch of tyre mark from `a` to `b` on the road, `dark` 0..1.
func mark(a: Vector3, b: Vector3, dark := 0.82) -> void:
	var d := b - a
	var len_m := d.length()
	if len_m < 0.05 or len_m > 4.0:
		return
	var z := d / len_m
	var x := Vector3.UP.cross(z).normalized()
	var basis := Basis(x, z.cross(x), z * len_m * 1.08)
	lay(_marks, _next_m, Transform3D(basis, (a + b) * 0.5 + Vector3.UP * 0.05), Color(0.0, 0.0, 0.0, dark))
	_next_m = (_next_m + 1) % MARKS


func _process(delta: float) -> void:
	_step(_c, _chips, delta, false)
	_step(_s, _sparks, delta, true)


func _step(list: Array, mm: MultiMesh, dt: float, streak: bool) -> void:
	if not (_nodes[mm] as MultiMeshInstance3D).visible:
		return
	var alive := false
	for k in list.size():
		var p: Variant = list[k]
		if p == null:
			continue
		p[4] -= dt
		if p[4] <= 0.0:
			list[k] = null
			mm.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))
			continue
		alive = true
		p[1].y -= GRAVITY * dt
		p[0] += p[1] * dt
		if p[0].y < p[5]:
			p[0].y = p[5]
			p[1] *= 0.55
			p[1].y = absf(p[1].y) * 0.5
		var basis: Basis
		if streak and (p[1] as Vector3).length_squared() > 1.0:
			basis = Basis.looking_at((p[1] as Vector3).normalized(), Vector3.UP if absf(p[1].normalized().y) < 0.98 else Vector3.RIGHT)
			# drawn out by its speed, cooling from yellow to red as it dies
			basis = basis.scaled_local(Vector3(1.0, 1.0, clampf((p[1] as Vector3).length() / 18.0, 0.5, 2.6)))
			mm.set_instance_color(k, Color("ff3a08").lerp(Color("ffd23a"), clampf(p[4] * 3.0, 0.0, 1.0)))
		else:
			p[3] += dt * 11.0
			basis = Basis(p[2], p[3])
		mm.set_instance_transform(k, Transform3D(basis.scaled_local(Vector3.ONE * p[6]), p[0]))
	(_nodes[mm] as MultiMeshInstance3D).visible = alive
