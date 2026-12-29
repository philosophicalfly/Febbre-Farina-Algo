// Full-screen transition. progress 0 -> 1: a racetrack seen from above, red lines on black, sweeps in
// from the left with solid black behind it until the screen is covered; 1 -> 2: the same track
// leaves to the right, showing the new scene. `seed` picks the piece of track.
// Kept light on purpose (owner's wish): no loops, no noise.
shader_type canvas_item;

uniform float progress = 0.0;
uniform vec2 rect_size = vec2(1920.0, 1080.0);
uniform vec4 ink : source_color = vec4(0.047, 0.055, 0.07, 1.0);
uniform vec4 accent : source_color = vec4(0.89, 0.078, 0.11, 1.0);
uniform float seed = 0.0;

// lengths are in screen heights
const float LEAN = 0.26; // as the cards
const float ROAD = 0.095; // half the road's width
const float KERB = 0.022;
const float LINE = 0.0035; // half a painted line
const vec2 BEND = vec2(0.11, 0.04); // how far the two waves of the road swing
const vec2 WAVE = vec2(5.0, 11.0);
const float REACH = 0.15 + (ROAD + KERB) * 1.65; // the furthest the track gets from its middle, on its steepest bend

float ease_io(float t) {
	t = clamp(t, 0.0, 1.0);
	return t * t * (3.0 - 2.0 * t);
}

void fragment() {
	float aspect = rect_size.x / max(rect_size.y, 1.0);
	float px = 1.0 / max(rect_size.y, 1.0);
	float along = UV.y + progress * 0.35; // the road runs on while it crosses
	vec2 turn = along * WAVE + seed * vec2(1.0, 2.3);
	float middle = dot(BEND, sin(turn));
	float slope = dot(BEND * WAVE, cos(turn));
	float bend = -dot(BEND * WAVE * WAVE, sin(turn));

	// both edges of the panel are the same road; they start and end fully off screen
	float x = UV.x * aspect + (UV.y - 1.0) * LEAN - middle;
	float upright = 1.0 / length(vec2(1.0, LEAN - slope));
	float from = -LEAN - REACH;
	float to = aspect + REACH;
	float front = (x - mix(from, to, ease_io(progress))) * upright;
	float back = (x - mix(from, to, ease_io(progress - 1.0))) * upright;
	float d = abs(front) < abs(back) ? front : back; // from the middle of the nearer road

	along -= d * (LEAN - slope) * upright; // paint lies square to the road

	// a kerb lies on the inside of each bend
	float inside = d * sign(bend);
	float block = step(0.5, fract(along * 22.0));
	float kerb = step(2.0, abs(bend)) * step(ROAD, inside) * step(inside, ROAD + KERB);
	float line = 1.0 - smoothstep(LINE, LINE + px, abs(abs(d) - ROAD + LINE * 3.0));
	float dash = (1.0 - smoothstep(LINE, LINE + px, abs(d))) * step(0.45, fract(along * 9.0));

	float cover = max(step(front, ROAD) * step(-ROAD, back), kerb);
	COLOR = vec4(mix(ink.rgb, accent.rgb, max(max(line, dash), kerb * block)), cover * COLOR.a);
}
