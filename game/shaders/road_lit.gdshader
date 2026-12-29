// High quality: road.gdshader, with the shadows the sun casts.
shader_type spatial;
render_mode cull_back, fog_disabled, ambient_light_disabled, specular_disabled;

#include "res://shaders/inc/road.gdshaderinc"

varying float v_sun_open; // of the shade map

void fragment() {
	vec2 open = shade_at(v_world, vec3(0.0, 1.0, 0.0));
	v_sun_open = open.y;
	ALBEDO = road_colour(UV, UV2, v_land, v_fade, v_fog, open, v_world, CAMERA_POSITION_WORLD);
	NORMAL = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		// the darker of the live shadow and the map's, so that nothing is darkened twice
		DIFFUSE_LIGHT = vec3(mix(shade_sunlight(min(ATTENUATION, v_sun_open)), 1.0, v_fog));
	}
}
