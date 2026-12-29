// First pass of the car in the ice: only its depth, so that the see-through second pass
// (car_mirror.gdshader) draws the nearest side of the car alone.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, blend_mix, cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;

#include "res://shaders/inc/car_mirror.gdshaderinc"
#include "res://shaders/inc/wheels.gdshaderinc"

void vertex() {
	float high;
	VERTEX = onto_ice((MODELVIEW_MATRIX * vec4(rolled(VERTEX, CUSTOM0), 1.0)).xyz, VIEW_MATRIX, high);
}

void fragment() {
	ALPHA = 0.0;
}
