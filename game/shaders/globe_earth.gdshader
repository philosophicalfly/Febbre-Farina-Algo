shader_type spatial;
render_mode unshaded;
// The World Tour globe: the painted map in the flat light of a cartoon (day, night, a sharp step between
// them and a glint), the clouds' shadows, and the selected country lit in gold with a white line round it.

#include "res://shaders/inc/globe.gdshaderinc"

uniform sampler2D painted : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ids : filter_nearest, repeat_enable;
uniform sampler2D cloud_map : filter_linear_mipmap, repeat_enable, hint_default_transparent;
uniform float drift = 0.0; // how far the clouds have turned, in turns
uniform float selected = 0.0; // the country's number in ids, 0: none
uniform float wash = 0.0; // 0..1, fading in

const float LINE = 6.0; // texels of the id picture, the width of the selected country's outline

// How much of the selected country lies at `at`, smooth between the texels of the id picture.
float covered(vec2 at) {
	ivec2 size = textureSize(ids, 0);
	vec2 p = at * vec2(size) - 0.5;
	vec2 f = fract(p);
	ivec2 i = ivec2(floor(p));
	float c[4];
	for (int k = 0; k < 4; k++) {
		ivec2 t = i + ivec2(k % 2, k / 2);
		t = ivec2((t.x + size.x) % size.x, clamp(t.y, 0, size.y - 1));
		c[k] = abs(texelFetch(ids, t, 0).r * 255.0 - selected) < 0.5 ? 1.0 : 0.0;
	}
	return mix(mix(c[0], c[1], f.x), mix(c[2], c[3], f.x), f.y);
}

void fragment() {
	vec2 dx;
	vec2 dy;
	vec2 at = map_at(dx, dy);
	vec3 colour = textureGrad(painted, at, dx, dy).rgb;
	// the shadow falls a little below and east of its cloud
	float shade = textureGrad(cloud_map, at - vec2(drift + 0.006, 0.012), dx, dy).a;
	colour *= 1.0 - 0.24 * shade;
	float inside = selected > 0.5 ? smoothstep(0.35, 0.65, covered(at)) : 0.0;
	if (inside > 0.0) { // the outline is the inside's rim: nothing to look round for elsewhere
		float deep = inside;
		vec2 step = LINE / vec2(textureSize(ids, 0));
		for (int k = 0; k < 8; k++) {
			float turn = float(k) * TAU / 8.0;
			deep = min(deep, covered(at + vec2(cos(turn), sin(turn)) * step));
		}
		colour = mix(colour, vec3(1.0, 0.62, 0.05), inside * 0.42 * wash);
		colour = mix(colour, vec3(1.0), (inside - deep) * min(wash * 1.4, 1.0));
	}
	float day = daylight();
	colour *= mix(vec3(0.34, 0.36, 0.7), vec3(1.0), day);
	// round as a toy: darker towards the edge, and a glint where the sun catches it
	float facing = max(dot(NORMAL, VIEW), 0.0);
	colour *= mix(vec3(0.62, 0.66, 0.9), vec3(1.0), smoothstep(0.34, 0.38, facing));
	vec3 glint = normalize(vec3(-0.5, 0.55, 0.67));
	float shine = dot(NORMAL, glint);
	colour += vec3(1.0, 0.98, 0.92) * (0.045 * smoothstep(0.93, 0.936, shine) + 0.22 * smoothstep(0.988, 0.99, shine));
	ALBEDO = colour;
}
