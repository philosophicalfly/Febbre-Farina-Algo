// The backfire: a drawn flame, its tongue redrawn twelve times a second in three flat colours.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled, fog_disabled;

varying float v_along; // 0 at the pipe, 1 at the tip

void vertex() {
	v_along = VERTEX.y / 0.55 + 0.5;
	float frame = floor(TIME * 12.0);
	float lick = fract(sin(frame * 91.7 + atan(VERTEX.x, VERTEX.z) * 3.0) * 43758.5);
	VERTEX.xz *= 0.75 + 0.7 * lick * sin(v_along * PI);
	VERTEX.y += max(v_along - 0.6, 0.0) * lick * 0.45;
}

void fragment() {
	vec3 c = v_along < 0.18 ? vec3(0.25, 0.45, 1.0) : (v_along < 0.55 ? vec3(1.0, 0.72, 0.18) : vec3(1.0, 0.32, 0.06));
	ALBEDO = c;
	ALPHA = 0.95;
}
