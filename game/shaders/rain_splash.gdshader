// Raindrops that burst: a small drawn crown whose beads fly up and out and fall again. On the ground round the
// camera, at the height the track's shade map gives, or at fixed places on a car (`on_car`).
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, fog_disabled;

#include "res://shaders/inc/shade_map.gdshaderinc"
#include "res://shaders/inc/views.gdshaderinc"

uniform vec3 color : source_color = vec3(0.86, 0.92, 0.97);
uniform bool on_car = false;

const float ACROSS = 34.0; // metres of ground, mostly before the camera

varying flat float v_age; // 0..1
varying flat float v_light;
varying flat float v_dice;

void vertex() {
	int own = own_view(CAMERA_POSITION_WORLD);
	vec3 dice = dice3(vec2(float(INSTANCE_ID), 11.0));
	float clock = TIME * (2.6 + dice.x) + dice.y * 9.0;
	v_age = fract(clock);
	dice = dice3(vec2(float(INSTANCE_ID), floor(clock)));
	v_dice = dice.z;
	float size = mix(0.13, 0.32, dice.z * dice.z);
	vec3 world = MODEL_MATRIX[3].xyz;
	v_light = eyes[own].w;
	if (on_car) {
		size *= 0.5;
		v_light *= step(0.35, dice.x);
	} else {
		vec2 middle = CAMERA_POSITION_WORLD.xz - normalize(INV_VIEW_MATRIX[2].xz + vec2(1e-5)) * ACROSS * 0.42;
		vec2 off = mod(dice.xy * ACROSS - middle, ACROSS) - ACROSS * 0.5;
		world.xz = middle + off;
		world.y = shade_base + textureLod(shade_floor, (world.xz - shade_area.xy) * shade_area.zw, 0.0).r + 0.02;
		vec2 rim = smoothstep(vec2(0.5), vec2(0.4), abs(off) / ACROSS);
		v_light *= rim.x * rim.y;
	}
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - world);
	vec3 across = normalize(cross(vec3(0.0, 1.0, 0.0), to_eye));
	world += (across * VERTEX.x + cross(to_eye, across) * (VERTEX.y + 0.8)) * size + to_eye * 0.12; // before what it stands on
	POSITION = v_light > 0.01 ? PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0) : vec4(0.0);
}

void fragment() {
	vec2 at = vec2(UV.x * 2.0 - 1.0, 1.8 - UV.y * 2.0); // the drop fell at 0, 0
	float soft = max(fwidth(at.x), 0.02);
	float inside = 0.0;
	for (int k = 0; k < 5; k++) { // the beads
		float way = (float(k) - 2.0) * 0.36 + 0.2 * sin(v_dice * 40.0 + float(k) * 2.4);
		float high = 1.0 - 0.3 * abs(way) + 0.35 * sin(v_dice * 90.0 + float(k) * 4.1);
		vec2 bead = vec2(way * (0.25 + v_age), 3.6 * high * v_age * (1.0 - v_age));
		float wide = 0.13 * (1.0 - 0.55 * v_age);
		inside = max(inside, 1.0 - smoothstep(wide - soft, wide + soft, length(at - bead)));
	}
	float ring = length(at * vec2(1.0, 2.8)); // seen flat on the ground
	inside = max(inside, (1.0 - smoothstep(0.05, 0.05 + soft * 2.0, abs(ring - 0.15 - 0.75 * v_age))) * 0.55);
	ALBEDO = color;
	ALPHA = inside * v_light * (1.0 - v_age * v_age) * 0.75;
}
