shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix;
// The drawn clouds round the World Tour globe, dim on the night side and thin at its edge.

#include "res://shaders/inc/globe.gdshaderinc"

uniform sampler2D painted : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	vec2 dx;
	vec2 dy;
	vec2 at = map_at(dx, dy);
	vec4 cloud = textureGrad(painted, at, dx, dy);
	float day = daylight();
	ALBEDO = cloud.rgb * mix(vec3(0.42, 0.46, 0.72), vec3(1.0), day);
	ALPHA = cloud.a * smoothstep(0.1, 0.35, dot(NORMAL, VIEW));
}
