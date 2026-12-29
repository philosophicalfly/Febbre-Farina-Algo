// The light of a car's lamps on the road at night: one faint, wide, soft-edged pool.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled, fog_disabled;

void fragment() {
	float ahead = 1.0 - UV.y; // 0 at the bumper
	float x = (UV.x - 0.5) * 2.0;
	// each lamp a fan that spreads and fades; no edge anywhere
	float wide = 0.14 + ahead * 0.6;
	float left = (x + 0.2 + ahead * 0.1) / wide;
	float right = (x - 0.2 - ahead * 0.1) / wide;
	float beam = max(exp(-2.2 * left * left), exp(-2.2 * right * right));
	beam *= smoothstep(0.0, 0.3, ahead) * (1.0 - smoothstep(0.25, 1.0, ahead)) * (1.0 - smoothstep(0.75, 1.0, abs(x)));
	ALBEDO = vec3(1.0, 0.8, 0.5);
	ALPHA = 0.085 * beam;
}
