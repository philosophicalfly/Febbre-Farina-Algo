// Running water (scripts/world/falls.gd). CUSTOM0: metres across the sheet, seconds the water has taken
// from its spring to here, foam, and the share of the way across. The pattern is laid out by those seconds,
// so taking TIME from them moves it down the rock, stretched where the water falls fast. Two layers of
// ripples at different speeds give the normals; the light on them is drawn in flat steps.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_opaque, shadows_disabled, fog_disabled;

#include "res://shaders/inc/toon.gdshaderinc"

global uniform vec3 sr_sun; // towards it

uniform vec3 deep : source_color = vec3(0.24, 0.52, 0.62);
uniform vec3 thin : source_color = vec3(0.62, 0.84, 0.9);
uniform vec3 foam : source_color = vec3(0.95, 0.98, 1.0);
uniform vec3 fog_color : source_color = vec3(0.6, 0.7, 0.8);
uniform float fog_near = 150.0;
uniform float fog_far = 750.0;

varying vec4 v_flow;
varying vec3 v_world;
varying float v_fog;

void vertex() {
	v_flow = CUSTOM0;
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_fog = smoothstep(fog_near, fog_far, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz));
}

// How far the water stands out here: strands and, over them, quicker ripples.
float swell(vec2 at) {
	return 0.6 * texture(sr_grain, vec2(at.x * 0.085, (at.y - TIME) * 0.13)).r
			+ 0.4 * texture(sr_grain, vec2(at.x * 0.19 + 0.4, (at.y - TIME * 1.35) * 0.27)).r;
}

void fragment() {
	vec2 at = v_flow.xy;
	float high = swell(at);
	vec2 slope = vec2(swell(at + vec2(0.22, 0.0)) - high, swell(at + vec2(0.0, 0.05)) - high);
	// the face of the sheet, and which way it runs across and down on it
	vec3 n = normalize(cross(dFdx(v_world), dFdy(v_world)));
	n *= sign(dot(n, CAMERA_POSITION_WORLD - v_world));
	vec3 across = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-4, 0.0, 0.0));
	n = normalize(n - 2.6 * (across * slope.x - cross(n, across) * slope.y));

	float white = v_flow.z + (high - 0.5) * 1.5;
	vec3 c = mix(deep, thin, smoothstep(0.4, 0.46, high) * 0.6 + smoothstep(0.55, 0.6, high) * 0.4);
	c = mix(c, foam, smoothstep(0.5, 0.58, white));
	// the light of the baked land, in steps
	float facing = dot(n, sr_sun);
	float tone = mix(mix(0.3, 0.5, smoothstep(-0.05, 0.05, facing)), 0.72, smoothstep(0.35, 0.45, facing));
	c *= sr_shade_tint.rgb + sr_rim_color.rgb * tone;
	vec3 half_way = normalize(sr_sun + normalize(CAMERA_POSITION_WORLD - v_world));
	c += sr_rim_color.rgb * 0.22 * smoothstep(0.9, 0.93, dot(n, half_way));

	// ragged edges: strands that part from the sheet
	float inside = 1.0 - abs(v_flow.w * 2.0 - 1.0);
	float cut = 0.04 + 0.5 * (texture(sr_grain, vec2(at.x * 0.05, (at.y - TIME) * 0.07)).r - 0.3);
	ALBEDO = mix(c, fog_color, v_fog);
	ALPHA = smoothstep(cut - 0.05, cut + 0.05, inside) * mix(0.9, 1.0, smoothstep(0.5, 0.58, white));
}
