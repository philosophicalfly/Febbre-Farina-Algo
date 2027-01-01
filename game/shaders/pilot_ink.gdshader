// The ink round the people in the cars: outline_hull.gdshader with the hair's movement.
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque, shadows_disabled, fog_disabled;

#include "res://shaders/inc/pilot.gdshaderinc"

uniform vec3 ink : source_color = vec3(0.105, 0.075, 0.120);

void vertex() {
	VERTEX = blown(VERTEX, UV, TIME);
	vec3 at = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 out_ = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	// as wide on screen near and far, but never wider than a finger is thick
	float metres = colour_of(UV) == EYE ? 0.0 : min(-at.z * 0.0036 / abs(PROJECTION_MATRIX[1][1]), 0.006);
	POSITION = PROJECTION_MATRIX * vec4(at + out_ * metres, 1.0);
}

void fragment() {
	ALBEDO = ink;
}
