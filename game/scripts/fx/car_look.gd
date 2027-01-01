class_name CarLook
extends RefCounted
## Converts a car's imported model to the cel look: per-material toon options
## (hero ramp on paint and decals so they band together), an inked hull on the
## body shell and tyres, and per-car brake/head light materials that CarFX drives.

const OUTLINED := ["paint", "trim", "rubber", "accent"]
const WINDOW := Color("17191d") ## windows of a car seen from afar, in one piece with its body
const GLASS_SHADER := preload("res://shaders/car_glass.gdshader")
## Seat colours, one picked at random per car (the same list as tools/febbre/italian_interior.py).
const UPHOLSTERY: Array[Color] = [Color("9a6a3c"), Color("c2b08a"), Color("7d1f22"), Color("5d6470"),
		Color("2f4668"), Color("3a3a40")]

static var _window: ShaderMaterial


## `who` sits at its wheel (Pilot.seat_any). Returns {"tail": Array[ShaderMaterial], "head": Array[ShaderMaterial]} for CarFX.
static func apply(car: Car, who := randi()) -> Dictionary:
	var lights := {"tail": [], "head": []}
	var visuals := car.get_node_or_null(^"Visuals") as CarVisuals
	if visuals == null or visuals.model == null:
		return lights
	for node in visuals.model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var src: Material = mi.get_surface_override_material(s)
			if src == null:
				src = mi.mesh.surface_get_material(s)
			if src == null or src is ShaderMaterial:
				continue
			var base := src as BaseMaterial3D
			var n := src.resource_name.to_lower()
			var color := base.albedo_color if base else Color.WHITE
			var mat := surface(n, color, base)
			# make() returns a shared cached material; lights and outlined parts get their own copy.
			var own := false
			if n.contains("taillight") or n.contains("headlight"):
				mat = mat.duplicate()
				own = true
				lights["tail" if n.contains("taillight") else "head"].append(mat)
			for key in OUTLINED:
				if n.contains(key):
					mat = ToonMaterials.with_outline(mat, 1.5 if key != "rubber" else 1.3)
					own = true
					break
			# Keep the glTF name on the car's own copies: CarVisuals.apply_livery finds Paint /
			# Paint2 by name, so later livery changes recolour the converted toon paint.
			if own:
				mat.resource_name = src.resource_name
			mi.set_surface_override_material(s, mat)
	# re-apply the livery on top of the converted paint (duplicates per car)
	visuals.apply_livery(car.livery_primary, car.livery_secondary)
	CarPlates.add(car)
	Pilot.seat_any(car, who)
	return lights


## Whether a surface is a window, on a model as it was imported or already in the game's materials.
static func is_window(mat: Material) -> bool:
	return mat != null and (mat == _window or mat.resource_name.to_lower().contains("window"))


## The game material for a model's surface, by its lower-case material name.
static func surface(n: String, color: Color, base: BaseMaterial3D) -> Material:
	if n.contains("window"):
		if _window == null:
			_window = ShaderMaterial.new()
			_window.shader = GLASS_SHADER
		return _window
	if n.contains("seat"):
		color = UPHOLSTERY.pick_random()
	return ToonMaterials.make(color, _opts(n, base))


static func _opts(n: String, base: BaseMaterial3D) -> Dictionary:
	if n.contains("paint") or n.contains("accent"):
		return {"ramp": "hero", "rim": 0.1, "sheen": 0.28, "grain": 0.0} # no white spot: the paint keeps its colour
	if n.contains("decal") or n.contains("number"):
		return {"ramp": "hero", "rim": 0.5, "grain": 0.0}
	if n.contains("glass"):
		return {"ramp": "hero", "grain": 0.0} # smoked lamp covers and badges; windows: surface()
	if n.contains("chrome"):
		return {"ramp": "hero", "spec": 1.4, "spec_size": 0.94, "grain": 0.0}
	if n.contains("trim"): # before "rim", which it contains: the black lines never catch the light
		return {"ramp": "cel", "grain": 0.0}
	if n.contains("rim"):
		return {"ramp": "hero", "spec": 1.0, "spec_size": 0.95, "rim": 0.3, "grain": 0.0}
	if n.contains("taillight"):
		var c := base.emission if base and base.emission_enabled else Color("ff3b3b")
		return {"ramp": "soft", "emission": c, "emission_energy": 0.35, "grain": 0.0}
	if n.contains("headlight"):
		var c := base.emission if base and base.emission_enabled else Color("fff4dc")
		return {"ramp": "soft", "emission": c, "emission_energy": 0.5, "grain": 0.0}
	if n.contains("rubber"):
		return {"ramp": "cel", "grain": 0.05}
	return {"ramp": "cel", "grain": 0.04}
