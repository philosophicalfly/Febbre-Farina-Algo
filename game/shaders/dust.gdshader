// What the wheels throw up: drawn clouds of dust, and little clods. Flat pictures that face the camera
// (tools/febbre/build_puffs.py), with a hard edge, a thin darker outline and three flat tones from the
// track's own sun. A cloud swells fast, then breaks up into round wisps that shrink away; it never fades like
// a film over the screen. Clouds go before they reach the camera, and none covers the middle of the car.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;

#include "res://shaders/inc/toon.gdshaderinc"
#include "res://shaders/inc/puff.gdshaderinc"

uniform vec3 sun_dir = vec3(0.45, 0.7, 0.3);
uniform float clod = 0.0; // 0 a cloud, 1 a clod
/// View distance (m) where a piece is gone / whole.
uniform float near_fade_start = 1.8;
uniform float near_fade_end = 4.2;
/// Car centre (world), updated every frame by CarFX, and the radius (m) kept clear in front of it.
uniform vec3 focus = vec3(0.0);
uniform float clear_radius = 0.75;
uniform float thick = 1.0; // less: the clouds are smaller and break up sooner (tyre smoke)

varying flat vec2 v_turn; // cosine and sine of the picture's turn
varying flat vec3 v_sun; // as the camera sees it
varying flat float v_gone; // 0 whole, 1 eaten up

void vertex() {
	float age = INSTANCE_CUSTOM.y;
	vec3 centre = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	float left = 1.0 - age;
	size *= mix(mix(0.3, 1.0, 1.0 - left * left * left), smoothstep(0.0, 0.25, left), clod);
	float lens = smoothstep(near_fade_start, near_fade_end, length(centre));
	// between the camera and the car's middle
	vec3 f = (VIEW_MATRIX * vec4(focus, 1.0)).xyz;
	vec3 dir = f / max(length(f), 0.001);
	float ahead = dot(centre, dir);
	float beside = length(centre - dir * ahead);
	float hides = (1.0 - smoothstep(clear_radius, clear_radius + 0.8, beside)) * step(ahead, length(f)) * (1.0 - clod);
	v_gone = 1.0 - (1.0 - smoothstep(0.35, 1.0, age) * (1.0 - clod)) * lens * (1.0 - 0.7 * hides) * mix(0.55, 1.0, thick);
	size *= mix(1.0, lens, 0.6) * mix(0.5, 1.0, thick);

	int which = INSTANCE_ID % 4;
	UV = (UV + vec2(float(which), clod)) * vec2(0.25, 0.5);
	v_turn = vec2(cos(INSTANCE_CUSTOM.x), sin(INSTANCE_CUSTOM.x));
	v_sun = normalize((VIEW_MATRIX * vec4(sun_dir, 0.0)).xyz);
	vec2 corner = vec2(VERTEX.x * v_turn.x - VERTEX.y * v_turn.y, VERTEX.x * v_turn.y + VERTEX.y * v_turn.x) * size;
	POSITION = PROJECTION_MATRIX * vec4(centre + vec3(corner, 0.0), 1.0);
	// the road does not cut a straight line through its foot: it counts as a little nearer than it is
	vec4 nearer = PROJECTION_MATRIX * vec4(centre * (1.0 - min(size * 0.7 / max(length(centre), 0.1), 0.5)), 1.0);
	POSITION.z = nearer.z / nearer.w * POSITION.w;
}

void fragment() {
	float inside;
	vec3 ground = mix(COLOR.rgb, vec3(sr_luma(COLOR.rgb)), 0.45 * (1.0 - clod)); // fine dust is greyer than its earth
	vec3 c = puff(UV, v_turn, v_sun, v_gone, ground, inside);
	if (inside < 0.01) {
		discard;
	}
	ALBEDO = c;
	ALPHA = inside;
}
