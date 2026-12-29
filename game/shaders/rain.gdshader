// Falling rain. The drops fill a box that goes with the camera and come in again on the other side when they
// leave it, so no speed outruns them; each is drawn as the streak it leaves on film, along its way past the
// moving camera (after Tariq, "Rain", NVIDIA 2007): upright when standing, towards the lens at speed.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, fog_disabled;

#include "res://shaders/inc/views.gdshaderinc"

uniform vec3 color : source_color = vec3(0.8, 0.87, 0.94);

const vec3 BOX = vec3(36.0, 16.0, 36.0); // metres
const float SHUTTER = 0.024; // seconds

varying float v_light;

void vertex() {
	int own = own_view(CAMERA_POSITION_WORLD);
	vec3 dice = dice3(vec2(float(INSTANCE_ID), 3.0));
	vec3 fall = vec3(1.6, -17.0, 0.7) * (0.8 + 0.4 * dice.z);
	vec3 middle = CAMERA_POSITION_WORLD - INV_VIEW_MATRIX[2].xyz * 13.0;
	vec3 off = mod(dice * BOX + fall * TIME - middle, BOX) - BOX * 0.5;
	vec3 world = middle + off;
	vec3 streak = (fall - speeds[own]) * SHUTTER;
	streak *= min(1.0, 1.7 / length(streak));
	vec3 to_eye = CAMERA_POSITION_WORLD - world;
	float far = length(to_eye);
	vec3 aside = normalize(cross(streak, to_eye) + vec3(1e-5));
	world += streak * VERTEX.y * 0.5 + aside * VERTEX.x * (0.0025 + far * 0.0008);
	vec3 rim = smoothstep(BOX * 0.5, BOX * 0.36, abs(off));
	v_light = eyes[own].w * rim.x * rim.y * rim.z * smoothstep(0.7, 2.5, far) * (0.3 + 0.35 * dice.x);
	POSITION = v_light > 0.01 ? PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0) : vec4(0.0);
}

void fragment() {
	ALBEDO = color;
	ALPHA = v_light * smoothstep(0.0, 0.35, UV.y) * smoothstep(1.0, 0.8, UV.y) * (1.0 - abs(UV.x * 2.0 - 1.0) * 0.6);
}
