// The sky of the opening: the painted backdrop (tools/build/splash_art.gd) hung round the horizon. Straight ahead it
// lies exactly as in the title picture; past its edges it goes on mirrored.
shader_type sky;

uniform sampler2D picture : source_color, filter_linear, repeat_disable;

const float HALF_HIGH = 0.36397; // tangent of half the title camera's view (40 degrees)
const float WIDE = 2560.0 / 1080.0;
const float HORIZON = 0.52; // of the height, from the top
const float FLAT = 0.75; // radians to either side that are projected as on a flat picture

void sky() {
	float turn = atan(EYEDIR.x, -EYEDIR.z);
	float inner = clamp(turn, -FLAT, FLAT);
	float across = (tan(inner) + turn - inner) / (2.0 * HALF_HIGH);
	float up = EYEDIR.y / max(length(EYEDIR.xz) * cos(inner), 0.001) / (2.0 * HALF_HIGH);
	float u = abs(mod(across / WIDE + 1.5, 2.0) - 1.0);
	COLOR = textureLod(picture, vec2(u, clamp(HORIZON - up, 0.002, 0.998)), 0.0).rgb;
	COLOR = mix(COLOR, textureLod(picture, vec2(0.002), 0.0).rgb, smoothstep(0.51, 0.6, up)); // plain above the picture
}
