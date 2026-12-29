shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, blend_mix;
// Round the World Tour globe: the inked outline of the planet and two clean rings of air, drawn on a
// larger shell whose far side is all that shows past the earth.

void fragment() {
	vec3 centre = (VIEW_MATRIX * vec4(NODE_POSITION_WORLD, 1.0)).xyz;
	float out_at = length(cross(normalize(VERTEX), centre)); // how far from the centre the eye passes: 1 is the edge
	float px = fwidth(out_at);
	float ink = 1.0 - smoothstep(1.022 - px, 1.022 + px, out_at);
	float bright = 1.0 - smoothstep(1.05 - px, 1.05 + px, out_at);
	float thin = 1.0 - smoothstep(1.085 - px, 1.085 + px, out_at);
	vec3 colour = mix(vec3(0.24, 0.55, 1.0), vec3(0.62, 0.92, 1.0), bright);
	ALBEDO = mix(colour, vec3(0.006, 0.012, 0.045), ink);
	ALPHA = max(max(ink, bright * 0.85), thin * 0.3);
}
