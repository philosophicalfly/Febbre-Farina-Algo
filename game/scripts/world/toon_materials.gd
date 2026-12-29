class_name ToonMaterials
extends RefCounted
## Toon material factory: the cel shader with a ramp and a few options, and the ink outline.

const TOON_SHADER := preload("res://shaders/toon.gdshader")
const OUTLINE_SHADER := preload("res://shaders/outline_hull.gdshader")

## Ramp presets: [edges (x, y), values (x, y, z)] in half-lambert space.
const RAMPS := {
	"cel": [Vector3(0.47, 0.62, 2.0), Vector3(0.50, 0.78, 1.0)],
	"soft": [Vector3(0.46, 0.63, 2.0), Vector3(0.60, 0.82, 1.0)],
	"hero": [Vector3(0.49, 0.72, 2.0), Vector3(0.55, 0.88, 1.0)],
}

static var _cache: Dictionary = {}


## Build (or fetch from cache) a toon material.
## opts: ramp (String), vertex_color (bool), sway (float), sway_start, sway_end,
## receive_shadow (float), emission (Color), emission_energy (float), rim (float),
## spec (float), spec_size (float), grain (float), instance_tint (bool), gloss (float),
## wrap (float), shade_tint_amount (float), texture (Texture2D), cull (String: back/disabled)
static func make(color: Color, opts: Dictionary = {}) -> ShaderMaterial:
	var key := "%s|%s" % [color.to_html(), str(opts)]
	if _cache.has(key):
		return _cache[key]
	var m := ShaderMaterial.new()
	m.shader = TOON_SHADER
	var ramp: Array = RAMPS.get(opts.get("ramp", "cel"), RAMPS["cel"])
	m.set_shader_parameter("ramp_edges", ramp[0])
	m.set_shader_parameter("ramp_values", ramp[1])
	m.set_shader_parameter("albedo", color)
	m.set_shader_parameter("use_vertex_color", opts.get("vertex_color", false))
	m.set_shader_parameter("sway_amount", opts.get("sway", 0.0))
	m.set_shader_parameter("sway_start", opts.get("sway_start", 0.5))
	m.set_shader_parameter("sway_end", opts.get("sway_end", 4.0))
	m.set_shader_parameter("receive_shadow", opts.get("receive_shadow", 1.0))
	m.set_shader_parameter("rim_strength", opts.get("rim", 0.0))
	m.set_shader_parameter("spec_strength", opts.get("spec", 0.0))
	m.set_shader_parameter("spec_size", opts.get("spec_size", 0.965))
	m.set_shader_parameter("grain_amount", opts.get("grain", 0.1))
	m.set_shader_parameter("use_instance_tint", opts.get("instance_tint", false))
	m.set_shader_parameter("gloss_band", opts.get("gloss", 0.0))
	m.set_shader_parameter("sheen", opts.get("sheen", 0.0))
	m.set_shader_parameter("wrap_light", opts.get("wrap", 0.0))
	m.set_shader_parameter("shade_tint_amount", opts.get("shade_tint_amount", 1.0))
	if opts.has("emission"):
		m.set_shader_parameter("emission", opts["emission"])
		m.set_shader_parameter("emission_energy", opts.get("emission_energy", 1.0))
	if opts.has("texture"):
		m.set_shader_parameter("albedo_texture", opts["texture"])
		m.set_shader_parameter("use_texture", true)
	_cache[key] = m
	return m


## Inverted-hull outline pass appended to a material (hero objects: the car).
## width is in pixels at 1080p (see shaders/outline_hull.gdshader).
static func with_outline(mat: Material, width: float = 1.6, color: Color = Color("2a2235")) -> Material:
	var o := ShaderMaterial.new()
	o.shader = OUTLINE_SHADER
	o.set_shader_parameter("width", width)
	o.set_shader_parameter("ink", color)
	var dup := mat.duplicate()
	dup.next_pass = o
	return dup
