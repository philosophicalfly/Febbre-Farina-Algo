shader_type canvas_item;
// Behind the World Tour globe: a painted dusk in space, drawn stars, and the glow of a sun behind the planet.

uniform vec2 turn = vec2(0.0); // the globe's own turning, for a little depth
uniform float ratio = 1.7778;

float dice(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float stars(vec2 at, float cells, float share) {
	vec2 cell = floor(at * cells);
	vec2 in_cell = fract(at * cells) - 0.5;
	float luck = dice(cell);
	vec2 off = (vec2(dice(cell + 3.1), dice(cell + 7.7)) - 0.5) * 0.7;
	vec2 d = abs(in_cell - off);
	float size = 0.05 + 0.09 * dice(cell + 1.3);
	float four = smoothstep(size, size * 0.4, d.x + d.y + 6.0 * d.x * d.y); // a drawn, four pointed star
	return luck < share ? four * (0.45 + 0.55 * sin(TIME * (0.6 + luck * 9.0) + luck * 400.0) * 0.4 + 0.3) : 0.0;
}

void fragment() {
	vec2 p = (UV - 0.5) * vec2(ratio, 1.0);
	vec2 far = p + turn * 0.05;
	vec3 night = vec3(0.022, 0.016, 0.052);
	vec3 violet = vec3(0.105, 0.035, 0.19);
	vec3 ember = vec3(0.52, 0.14, 0.09);
	// bands of colour with drawn, wavy edges
	float wave = 0.05 * sin(far.x * 5.0 + 1.0) + 0.03 * sin(far.x * 11.0 - far.y * 7.0);
	float height = far.y + 0.42 * far.x + wave;
	vec3 colour = night;
	colour = mix(colour, violet * 0.55, smoothstep(-0.34, -0.325, height));
	colour = mix(colour, violet, smoothstep(0.02, 0.035, height));
	colour = mix(colour, mix(violet, ember, 0.35), smoothstep(0.36, 0.375, height));
	colour = mix(colour, mix(violet, ember, 0.65), smoothstep(0.62, 0.635, height));
	float d = length(p - vec2(-0.02, -0.03));
	colour += vec3(0.12, 0.3, 0.62) * exp(-max(d - 0.36, 0.0) * 9.0) * 0.55; // the air of the planet
	float s = length(p - vec2(-0.33, -0.27)); // the sun behind its shoulder
	colour += vec3(1.0, 0.52, 0.2) * exp(-s * 5.5) * 0.7;
	colour += vec3(1.0, 0.86, 0.6) * (stars(far, 13.0, 0.35) + 0.7 * stars(p + turn * 0.09 + 4.0, 27.0, 0.3));
	COLOR = vec4(colour, 1.0);
}
