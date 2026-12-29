// How much sky and sun reach the ground of a track, from its shade map (tools/febbre/shade_map.py).
// Drawn as the rest of the game is: occlusion in two flat bands of the track's shade colour, the sun's
// shadow as dark as the High preset's.

global uniform vec4 sr_shade_tint;
global uniform vec3 sr_sun; // towards the sun

uniform sampler2D shade_map : filter_linear, repeat_disable; // open sky, open sun
uniform sampler2D shade_floor : filter_linear, repeat_disable; // metres over shade_base
uniform vec4 shade_area = vec4(0.0); // x0, z0, 1 / metres across, 1 / metres along
uniform float shade_base = 0.0;
uniform float shade_strength = 0.0; // 0: the track has no shade map

// What of the sky (x) and of the sun (y) gets to a point, 1 all. `n`: the face's normal in the world.
vec2 shade_at(vec3 world, vec3 n) {
	if (shade_strength <= 0.0) {
		return vec2(1.0);
	}
	// a wall reads the ground in front of it, not the one it stands on
	vec2 uv = (world.xz + n.xz * 2.0 - shade_area.xy) * shade_area.zw;
	vec2 open = textureLod(shade_map, uv, 0.0).rg;
	float above = world.y - shade_base - textureLod(shade_floor, uv, 0.0).r;
	float on_floor = smoothstep(-2.5, -1.0, above); // not under a bridge
	open = mix(vec2(1.0), open, on_floor * (1.0 - smoothstep(0.8, 3.0, above))); // not on a roof
	// the foot of every wall, trunk and post
	float upright = 1.0 - abs(n.y);
	open.x = min(open.x, 1.0 - 0.45 * upright * on_floor * (1.0 - smoothstep(0.0, 2.2, above)));
	// a face turned from the sun was painted dark already
	open.y = mix(1.0, open.y, smoothstep(0.05, 0.25, dot(n, sr_sun)));
	return mix(vec2(1.0), open, shade_strength);
}

// How much water lies here.
float shade_water(vec3 world, vec3 n) {
	if (shade_strength <= 0.0 || n.y < 0.9) {
		return 0.0;
	}
	vec2 uv = (world.xz - shade_area.xy) * shade_area.zw;
	float on_it = 1.0 - smoothstep(0.5, 1.5, abs(world.y - shade_base - textureLod(shade_floor, uv, 0.0).r));
	return textureLod(shade_map, uv, 0.0).b * on_it;
}

// The colour of occlusion for this much open sky.
vec3 shade_sky(float sky) {
	float hidden = 1.0 - sky;
	float band = 0.5 * smoothstep(0.04, 0.1, hidden) + 0.5 * smoothstep(0.17, 0.27, hidden);
	vec3 tint = sr_shade_tint.rgb / max(max(sr_shade_tint.r, max(sr_shade_tint.g, sr_shade_tint.b)), 0.05);
	return mix(vec3(1.0), tint * 0.45, band);
}

// How much the sun's shadow leaves of the light.
float shade_sunlight(float sun_open) {
	return 1.0 - 0.4 * (1.0 - smoothstep(0.2, 0.8, sun_open));
}
