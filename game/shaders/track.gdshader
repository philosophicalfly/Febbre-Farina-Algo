// Baked low-poly geometry: vertex colours (stored as square roots) and distance fog. The colours come
// in CUSTOM0, so that a track file's numbers can be handed to the graphics chip without unpacking them.
shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

#include "res://shaders/inc/shade_map.gdshaderinc"
#include "res://shaders/inc/land.gdshaderinc"
#include "res://shaders/inc/reflect.gdshaderinc"
#include "res://shaders/inc/sun_air.gdshaderinc"

uniform vec3 fog_color : source_color = vec3(0.6, 0.7, 0.8);
uniform float fog_near = 150.0;
uniform float fog_far = 750.0;

varying vec3 v_col;
varying float v_fog;
varying vec3 v_world;

void vertex() {
	v_col = CUSTOM0.rgb * CUSTOM0.rgb * 1.6;
	v_fog = smoothstep(fog_near, fog_far, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz));
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// the baked land has no normals: take each face's own
	vec3 n = normalize(cross(dFdx(v_world), dFdy(v_world)));
	vec2 open = shade_at(v_world, n);
	vec3 col = land_colour(v_col, v_world, n, CAMERA_POSITION_WORLD, length(VERTEX), open.x, shade_sunlight(open.y));
	ALBEDO = through_air(mix(col, fog_color, v_fog), v_world - CAMERA_POSITION_WORLD, v_fog);
}
