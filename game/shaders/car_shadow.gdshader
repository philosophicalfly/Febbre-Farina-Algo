// The ground under a car: the soft shadow of its body as a rounded box, cast away from the sun, and a
// dark patch under each wheel (box occlusion worked out per pixel, no shadow map).
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

global uniform vec3 sr_sun;

const vec2 SIZE = vec2(3.6, 5.8); // of the quad, metres
const vec2 BODY = vec2(0.86, 1.95); // half width and length of the car
const vec2 WHEEL = vec2(0.78, 1.27);

varying vec2 v_at; // metres from the car's middle, x right, y back
varying flat vec2 v_cast; // how far the sun throws the shadow

void vertex() {
	v_at = VERTEX.xz;
	vec3 sun = inverse(mat3(MODEL_MATRIX)) * sr_sun;
	v_cast = clamp(-sun.xz / max(sun.y, 0.35) * 0.55, vec2(-0.8), vec2(0.8));
}

float box(vec2 p, vec2 half_size, float round_by) {
	vec2 q = abs(p) - half_size + round_by;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - round_by;
}

void fragment() {
	float body = 0.4 * (1.0 - smoothstep(-0.25, 0.45, box(v_at, BODY, 0.55)));
	float thrown = 0.3 * (1.0 - smoothstep(-0.2, 0.5, box(v_at - v_cast, BODY, 0.55)));
	vec2 near_wheel = abs(v_at) - WHEEL;
	float contact = 0.45 * (1.0 - smoothstep(0.1, 0.55, length(near_wheel * vec2(1.6, 1.0))));
	// drawn: two flat depths with soft edges
	float dark = 1.0 - (1.0 - body) * (1.0 - thrown) * (1.0 - contact);
	dark = mix(dark, 0.34 * smoothstep(0.08, 0.2, dark) + 0.34 * smoothstep(0.42, 0.56, dark), 0.6);
	ALBEDO = vec3(0.012, 0.008, 0.03);
	ALPHA = dark;
}
