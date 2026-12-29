// Second pass of the car in the ice: the colours of its merged mesh (car_flat.gdshader), strongest at a
// low angle (Schlick) and at the wheels, gone at the edge of the road.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

#include "res://shaders/inc/car_mirror.gdshaderinc"
#include "res://shaders/inc/wheels.gdshaderinc"

const vec3 UNDERSIDE = vec3(0.012, 0.013, 0.018); // the models have no floor: the inside of the body

uniform vec3 road_right = vec3(1.0, 0.0, 0.0);
uniform float lateral; // of `ground`, from the middle of the road
uniform float half_width = 7.0;
uniform float shine = 0.0; // 1 on ice

varying vec3 v_col;
varying float v_high;

void vertex() {
	v_col = COLOR.rgb * COLOR.rgb * 1.6;
	float high;
	VERTEX = onto_ice((MODELVIEW_MATRIX * vec4(rolled(VERTEX, CUSTOM0), 1.0)).xyz, VIEW_MATRIX, high) * 0.999997; // (just in front of the first pass)
	v_high = high;
}

void fragment() {
	vec3 on_ice = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float grazing = pow(1.0 - clamp(dot(normalize(CAMERA_POSITION_WORLD - on_ice), ground_up), 0.0, 1.0), 3.0);
	float off = abs(dot(on_ice - ground, road_right) + lateral);
	ALBEDO = FRONT_FACING ? UNDERSIDE : v_col; // (flipped, the outside of the body faces away)
	ALPHA = shine * mix(0.85, 1.0, grazing) * (1.0 - 0.35 * clamp(v_high / 1.3, 0.0, 1.0))
			* (1.0 - smoothstep(half_width - 1.2, half_width - 0.2, off));
}
