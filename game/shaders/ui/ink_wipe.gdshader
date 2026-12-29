// Full-screen transition. progress 0 -> 1: one dark leaning panel with a red edge slides in from
// the left until the screen is covered; 1 -> 2: it leaves to the right, showing the new scene.
// Kept light on purpose (owner's wish): no teeth, no loops, no noise.
shader_type canvas_item;

uniform float progress = 0.0;
uniform vec2 rect_size = vec2(1920.0, 1080.0);
uniform vec4 ink : source_color = vec4(0.047, 0.055, 0.07, 1.0);
uniform vec4 accent : source_color = vec4(0.89, 0.078, 0.11, 1.0);
uniform float seed = 0.0;

const float LEAN = 0.26; // as the cards
const float EDGE = 0.035; // of the height

float ease_io(float t) {
	t = clamp(t, 0.0, 1.0);
	return t * t * (3.0 - 2.0 * t);
}

void fragment() {
	float aspect = rect_size.x / max(rect_size.y, 1.0);
	float x = UV.x * aspect + (UV.y - 1.0) * LEAN;
	// the edges start and end fully off screen
	float from = -LEAN - EDGE;
	float to = aspect + EDGE;
	float front = mix(from, to, ease_io(progress));
	float back = mix(from, to, ease_io(progress - 1.0));
	float cover = step(x, front) * step(back, x);
	float trim = step(x, front + EDGE) * step(back - EDGE, x) * (1.0 - cover);
	float a = max(cover, trim);
	COLOR = vec4(mix(ink.rgb, accent.rgb, trim), a * COLOR.a);
}
