// Light in the night air round each lamp beside the road: one quad per lamp that turns to face the eye,
// down to the road. Its strength is the light scattered towards the eye along the ray past a point
// source, which has a closed form (Sun et al., "A Practical Analytic Single Scattering Model for Real
// Time Rendering", 2005): atan(half chord / miss) / miss. Faint and soft, in the lamp's own colour.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled, fog_disabled;

const float HALO = 1.6; // metres

varying vec2 v_at; // metres from the lamp, x across, y down
varying flat float v_fade;

void vertex() {
	vec3 lamp = MODEL_MATRIX[3].xyz;
	vec3 to_eye = CAMERA_POSITION_WORLD - lamp;
	vec3 across = normalize(cross(vec3(0.0, 1.0, 0.0), to_eye));
	float far = length(to_eye);
	v_fade = smoothstep(3.0, 10.0, far) * (1.0 - smoothstep(120.0, 220.0, far));
	v_at = vec2(VERTEX.x * 5.0, VERTEX.y > 0.0 ? -HALO : 5.2);
	vec3 world = lamp + across * v_at.x - vec3(0.0, v_at.y, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	float miss = length(v_at);
	float round_ = max(1.0 - miss / HALO, 0.0);
	float halo = atan(sqrt(max(HALO * HALO - miss * miss, 0.0)) / max(miss, 0.35)) / 1.35 * round_ * round_;
	// the cone under it, widening and thinning towards the road
	float down = max(v_at.y, 0.0);
	float wide = 0.25 + down * 0.42;
	float aside = v_at.x / wide;
	float cone = exp(-3.0 * aside * aside) * smoothstep(0.0, 0.8, down) * (1.0 - smoothstep(1.0, 5.0, down));
	ALBEDO = COLOR.rgb;
	ALPHA = (halo * 0.3 + cone * 0.075) * v_fade;
}
