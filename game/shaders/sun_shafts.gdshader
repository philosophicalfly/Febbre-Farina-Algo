// Sunlight scattered by the air between the eye and what it looks at. Every line of sight is followed in a few
// steps (Tóth & Umenhoffer, "Real-time Volumetric Lighting in Participating Media", 2009). Instead of a
// shadow map it asks the track's shade map: a point in the air is lit when the ground is, where the sun's ray
// through that point comes down. So shafts stand only where a house or a tree cuts the light.
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, blend_mix, shadows_disabled;

#include "res://shaders/inc/shade_map.gdshaderinc"

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec3 color : source_color = vec3(1.0, 0.6, 0.25);
uniform float strength = 0.0;
uniform int steps = 12;

const float REACH = 110.0; // metres
const float THIN = 0.02; // of the light, lost to each metre of air

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float lit(vec3 at) {
	float above = at.y - shade_base - textureLod(shade_floor, (at.xz - shade_area.xy) * shade_area.zw, 0.0).r;
	vec2 foot = at.xz - sr_sun.xz * (max(above, 0.0) / max(sr_sun.y, 0.2));
	return textureLod(shade_map, (foot - shade_area.xy) * shade_area.zw, 0.0).g * smoothstep(-2.5, -1.0, above); // none in a tunnel
}

void fragment() {
	vec4 seen = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, max(texture(depth_tex, SCREEN_UV).r, 1e-6), 1.0);
	vec3 sight = mat3(INV_VIEW_MATRIX) * (seen.xyz / seen.w);
	float far = length(sight);
	vec3 ray = sight / far;
	float toward = max(dot(ray, sr_sun), 0.0);
	float phase = 0.12 + 0.88 * toward * toward; // air scatters mostly forward
	far = min(far, REACH);
	// closer steps near the eye, each pixel's a little further on than its neighbour's (Jimenez, 2014)
	float start = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	float light = 0.0;
	float before = 0.0;
	for (int i = 0; i < steps; i++) {
		float share = (float(i) + 1.0) / float(steps);
		float after = far * share * share;
		light += lit(CAMERA_POSITION_WORLD + ray * mix(before, after, start)) * (exp(-before * THIN) - exp(-after * THIN));
		before = after;
	}
	ALBEDO = color;
	ALPHA = 0.36 * strength * phase * light;
}
