shader_type canvas_item;
// The track grid's rows above and below the one in focus end softly, whatever is behind.

uniform float top_fade = 0.0; // 1 when there is a row above

void fragment() {
	float y = SCREEN_UV.y;
	float a = 1.0 - smoothstep(0.93, 1.05, y);
	a *= mix(1.0, smoothstep(0.611, 0.619, y), top_fade);
	COLOR.a *= a;
}
