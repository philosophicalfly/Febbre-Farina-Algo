// The road and its verges: painted per pixel, light baked in.
shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

#include "res://shaders/inc/road.gdshaderinc"

void fragment() {
	vec2 open = shade_at(v_world, vec3(0.0, 1.0, 0.0));
	ALBEDO = road_colour(UV, UV2, v_land, v_fade, v_fog, open, v_world, CAMERA_POSITION_WORLD)
			* mix(shade_sunlight(open.y), 1.0, v_fog);
}
