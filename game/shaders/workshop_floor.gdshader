// The floor of the car workshop: worn concrete, sealed and polished, through which the reflection of the
// room (its copy hung upside down below) shows, more at a low angle.
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_opaque, cull_back, ambient_light_disabled, specular_disabled;

#include "res://shaders/inc/workshop.gdshaderinc"

uniform vec3 concrete : source_color = vec3(0.3, 0.29, 0.3);
uniform float mirror = 0.0; // 1: there is a room below to be seen

varying vec3 v_at;

void vertex() {
	v_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = v_at.xz;
	float wide = texture(sr_grain, uv * 0.045).r - 0.5;
	float blot = texture(sr_grain, uv * 0.17 + 0.3).g - 0.5;
	float fine = texture(sr_grain, uv * 1.9).r - 0.5;
	vec3 c = concrete * (1.0 + 0.9 * wide + 0.6 * blot + 0.5 * fine);
	// cracks: where two slow noises are equal, only here and there
	float crack = abs(texture(sr_grain, uv * 0.11 + 0.7).r - texture(sr_grain, uv * 0.13 + 0.1).g);
	crack = (1.0 - smoothstep(0.0, 0.012, crack)) * smoothstep(0.02, 0.12, wide);
	c *= 1.0 - 0.55 * crack;
	float oil = smoothstep(0.1, 0.2, blot + 0.4 * wide); // soaked in, and shining more
	c *= 1.0 - 0.4 * oil;
	vec3 n = vec3(0.0, 1.0, 0.0);
	if (rich > 0.0) {
		n = bumped(v_at, n, fine * 0.0022 - crack * 0.004);
	}
	float open = contact(v_at, vec3(0.0, 1.0, 0.0));
	vec3 lit = c * room_light(v_at, n) * open;
	if (rich > 0.0) {
		lit += glint(v_at, n, CAMERA_POSITION_WORLD, 90.0) * 0.12 * (0.5 + oil) * open;
	}
	float slant = 1.0 - clamp(dot(normalize(CAMERA_POSITION_WORLD - v_at), vec3(0.0, 1.0, 0.0)), 0.0, 1.0);
	float seen = mirror * clamp(0.2 + 0.6 * slant * slant * slant + 0.15 * oil - 0.5 * max(fine + blot, 0.0), 0.0, 0.7);
	ALBEDO = c;
	EMISSION = lit;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ROUGHNESS = 1.0;
	ALPHA = 1.0 - seen; // of the room below: its light comes on top of the floor's own
}

void light() { // only the lamp over the car reaches this layer
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
}
