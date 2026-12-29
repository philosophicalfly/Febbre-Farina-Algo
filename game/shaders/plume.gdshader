// Steam, smoke, geysers and the spray of waterfalls (scripts/world/plumes.gd): one quad a puff, which faces
// the eye. All that moves is worked out here from TIME: a puff leaves the vent, rises, swells, is carried off
// by the wind and breaks up; then it starts again. INSTANCE_CUSTOM: its place in the row of puffs (0 to 1),
// height and radius of the plume in metres, and its kind: 0 steam or smoke, 1 a geyser's jet, 2 spray.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;

#include "res://shaders/inc/toon.gdshaderinc"
#include "res://shaders/inc/puff.gdshaderinc"

global uniform vec3 sr_sun; // towards it

uniform vec3 fog_color : source_color = vec3(0.6, 0.7, 0.8);
uniform float fog_near = 150.0;
uniform float fog_far = 750.0;

const float EVERY = 11.0; // seconds from one eruption to the next

varying flat vec2 v_turn;
varying flat vec3 v_sun;
varying flat float v_gone;
varying flat float v_fog;

void vertex() {
	vec3 vent = MODEL_MATRIX[3].xyz;
	float place = INSTANCE_CUSTOM.x;
	float height = INSTANCE_CUSTOM.y;
	float radius = INSTANCE_CUSTOM.z;
	bool jet = INSTANCE_CUSTOM.w > 0.5 && INSTANCE_CUSTOM.w < 1.5;
	bool spray = INSTANCE_CUSTOM.w > 1.5;
	float own = dot(vent.xz, vec2(0.37, 0.61)); // no two vents in step
	float lasts = spray ? 1.6 : height / (jet ? 14.0 : 1.6 + 0.75 * sqrt(height)); // seconds up to the top
	float clock = TIME / lasts + place + fract(own);
	float age = fract(clock);
	float dice = fract(sin(floor(clock) * 12.99 + place * 78.23 + own) * 43758.5);
	float turn = dice * TAU;

	vec3 at = vec3(0.0);
	float size;
	if (jet) { // a column that shoots up, topples and falls back; each eruption higher and lower in turn
		float force = 0.35 + 0.65 * smoothstep(0.1, 0.35, abs(fract(TIME / EVERY + own) - 0.5) * 2.0);
		at.y = height * force * (1.0 - pow(1.0 - age, 2.2));
		at.xz = vec2(cos(turn), sin(turn)) * radius * age * age * 1.6;
		size = radius * mix(0.9, 1.9, age);
	} else if (spray) { // thrown up and out from where the water strikes
		at.y = height * (1.0 - pow(1.0 - age, 2.0));
		at.xz = vec2(cos(turn), sin(turn) * 0.6) * radius * (0.4 + 1.3 * age);
		size = radius * mix(0.5, 1.5, age);
	} else {
		at.y = height * age * (1.25 - 0.25 * age);
		// the wind takes it, the more the higher it is
		at.xz = normalize(sr_wind.xy) * height * 0.3 * age * age
				+ vec2(sin(clock * 2.1 + turn), cos(clock * 1.7 + turn)) * radius * 0.35 * age;
		size = radius * mix(0.55, 2.1, sqrt(age)) * (0.85 + 0.3 * dice);
	}
	size *= smoothstep(0.0, 0.08, age);
	v_gone = smoothstep(jet ? 0.7 : 0.4, 1.0, age);

	vec3 centre = (VIEW_MATRIX * vec4(vent + at, 1.0)).xyz;
	float far = length(centre);
	v_fog = smoothstep(fog_near, fog_far, far);
	v_gone = mix(1.0, v_gone, smoothstep(2.0, 7.0, far)); // none over the whole screen
	size *= step(far, fog_far);
	v_turn = vec2(cos(turn + age), sin(turn + age));
	v_sun = normalize((VIEW_MATRIX * vec4(sr_sun, 0.0)).xyz);
	UV = (UV + vec2(float(INSTANCE_ID % 4), 0.0)) * vec2(0.25, 0.5);
	vec2 corner = vec2(VERTEX.x * v_turn.x - VERTEX.y * v_turn.y, VERTEX.x * v_turn.y + VERTEX.y * v_turn.x) * size * 2.0;
	POSITION = PROJECTION_MATRIX * vec4(centre + vec3(corner, 0.0), 1.0);
	// a slope behind it does not cut it off in a straight line: it counts as a little nearer than it is
	vec4 nearer = PROJECTION_MATRIX * vec4(centre * (1.0 - min(size / max(far, 0.1), 0.5)), 1.0);
	POSITION.z = nearer.z / nearer.w * POSITION.w;
}

void fragment() {
	float inside;
	vec3 c = puff(UV, v_turn, v_sun, v_gone, COLOR.rgb, inside);
	if (inside < 0.01) {
		discard;
	}
	ALBEDO = mix(c, fog_color, v_fog);
	ALPHA = inside * 0.88;
}
