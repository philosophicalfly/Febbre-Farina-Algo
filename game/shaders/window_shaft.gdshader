// The evening sun in the dusty air between a workshop window and the floor: a slanting sheet, soft at its
// edges and thinning out on its way.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

global uniform sampler2D sr_grain : filter_linear_mipmap, repeat_enable;

uniform vec3 color : source_color = vec3(1.0, 0.45, 0.16);
uniform float strength = 0.16;

void fragment() {
	float across = 1.0 - abs(UV.x * 2.0 - 1.0);
	float smoke = texture(sr_grain, vec2(UV.x * 0.4 + TIME * 0.006, UV.y * 0.5 - TIME * 0.01)).r;
	ALBEDO = color;
	ALPHA = strength * smoothstep(0.0, 0.5, across) * smoothstep(0.0, 0.08, UV.y) * (1.0 - smoothstep(0.25, 1.0, UV.y)) * (0.4 + 1.2 * smoke);
}
