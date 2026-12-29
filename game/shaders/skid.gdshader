// Tyre marks: instanced road-aligned quads (MultiMesh ring buffers in CarFX and CrashFX).
// Instance colour: red how deep the rut is (0 rubber on tarmac, 1 fresh snow), alpha its strength.
// A rut is shaped in the pixel (a normal across it, lit by the track's sun, in cels): a shaded trough
// with tread blocks, and a ridge heaped up beside it that catches the light.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;

global uniform vec3 sr_sun;
global uniform vec3 sr_shade_tint : source_color;
global uniform vec3 sr_rim_color : source_color;

varying flat float v_side; // how much the sun comes from the mark's right

void vertex() {
	v_side = dot(normalize(MODEL_MATRIX[0].xyz), sr_sun);
}

void fragment() {
	float x = (UV.x - 0.5) * 2.0;
	float depth = COLOR.r;
	float edge = 1.0 - smoothstep(0.6, 1.0, abs(x));
	ALBEDO = vec3(0.0);
	ALPHA = COLOR.a * edge;
	if (depth > 0.0) {
		float trough = 1.0 - smoothstep(0.45, 0.62, abs(x));
		float tread = step(0.45, fract(UV.y * 3.0 + abs(x) * 0.8));
		// the slope across: the trough's wall on the sun's side lies in shade, the far one is lit
		float slope = -x / 0.6 * trough + (abs(x) - 0.8) * 5.0 * sign(x) * (1.0 - trough);
		float facing = slope * v_side * depth;
		float lit = smoothstep(0.12, 0.22, facing);
		float shade = smoothstep(0.12, 0.22, -facing);
		float dark = trough * (0.35 + 0.25 * tread) * depth + shade * 0.35;
		ALBEDO = mix(sr_shade_tint.rgb * 0.12, sr_rim_color.rgb, step(dark, lit * 0.4));
		ALPHA = max(COLOR.a * edge, max(dark, lit * 0.4) * (1.0 - smoothstep(0.85, 1.0, abs(x))));
	}
}
