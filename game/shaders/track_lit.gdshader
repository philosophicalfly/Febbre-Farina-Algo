// High quality: the same colours as track.gdshader, plus cast shadows from the sun. Where nothing
// casts a shadow the light is exactly 1, so the colours are those of the other presets.
shader_type spatial;
render_mode cull_back, fog_disabled, ambient_light_disabled, specular_disabled;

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
varying float v_sun_open; // of the shade map

void vertex() {
	v_col = CUSTOM0.rgb * CUSTOM0.rgb * 1.6;
	v_fog = smoothstep(fog_near, fog_far, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz));
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// the baked land has no normals: take each face's own
	vec3 n = normalize(cross(dFdx(v_world), dFdy(v_world)));
	NORMAL = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	vec2 open = shade_at(v_world, n);
	v_sun_open = open.y;
	vec3 col = land_colour(v_col, v_world, n, CAMERA_POSITION_WORLD, length(VERTEX), open.x, 1.0);
	ALBEDO = through_air(mix(col, fog_color, v_fog), v_world - CAMERA_POSITION_WORLD, v_fog);
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		// a face turned from the sun was painted dark already
		float shade = 0.4 * (1.0 - v_fog) * smoothstep(0.05, 0.25, dot(NORMAL, LIGHT));
		// the darker of the live shadow and the map's, so that nothing is darkened twice
		DIFFUSE_LIGHT = vec3(min(1.0 - shade * (1.0 - smoothstep(0.2, 0.8, ATTENUATION)), mix(shade_sunlight(v_sun_open), 1.0, v_fog)));
	}
}
