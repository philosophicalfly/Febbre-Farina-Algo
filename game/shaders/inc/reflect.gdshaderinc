// What shines in ice and water (Medium and High): the painted sky and its mountains along the
// reflected ray, a broken path towards the sun and streaks under lamps. The cars in the ice are
// car_mirror.gdshader's.
// Include after shade_map.gdshaderinc and land.gdshaderinc (sr_sun, sr_grain).

uniform int detail_level = 0; // 0 low, 1 medium, 2 high (theme_world.gd)
uniform vec3 mirror_top : source_color;
uniform vec3 mirror_horizon : source_color;
uniform vec3 mirror_sun : source_color;
uniform float mirror_night = 0.0;

const int LAMPS = 8;
uniform vec4 lamp_at[LAMPS]; // xyz, w > 0: there is one
uniform vec3 lamp_colour[LAMPS];

// the ripple of standing water: two slopes of the grain drifting across each other (`clock` 0: ice,
// whose unevenness stays where it is)
vec2 ripple(vec2 at, float amount, float clock) {
	vec2 a = texture(sr_grain, at * 0.09 + clock * vec2(0.013, 0.007)).rg;
	vec2 b = texture(sr_grain, at.yx * 0.23 - clock * vec2(0.021, 0.017)).rg;
	return (a + b - 1.0) * amount;
}

vec3 sky_along(vec3 r) {
	vec3 c = mix(mirror_horizon, mirror_top, sqrt(clamp(r.y, 0.0, 1.0)));
	// the mountains, as a ragged dark band low down
	float ridge = 0.035 + 0.09 * texture(sr_grain, vec2(atan(r.x, r.z) * 0.318, 0.3)).r;
	return mix(c, mirror_horizon * 0.55, 1.0 - smoothstep(ridge - 0.006, ridge + 0.006, r.y));
}

// Streaks under the lamps: long towards the eye, narrow across, drawn in two flat steps.
vec3 lamps_along(vec3 world, vec3 ray) {
	vec3 sum = vec3(0.0);
	for (int i = 0; i < LAMPS; i++) {
		if (lamp_at[i].w <= 0.0) {
			continue;
		}
		vec3 to = lamp_at[i].xyz - world;
		float far = length(to.xz);
		if (far > 90.0) {
			continue;
		}
		to /= length(to);
		float across = abs(to.x * ray.z - to.z * ray.x) / max(length(ray.xz), 0.05) * far;
		float along = abs(to.y - ray.y);
		float lit = step(0.0, dot(to.xz, ray.xz)) * (0.55 * step(across, 0.55) + 0.45 * step(across, 0.22))
				* (1.0 - smoothstep(0.08, 0.3, along)) * (1.0 - smoothstep(50.0, 90.0, far));
		sum = max(sum, lamp_colour[i] * lit);
	}
	return sum;
}

// `col` with its mirror: `gloss` 0 matt .. 1 still water. `eye` the camera. `rough` under 0: frozen.
vec3 mirrored(vec3 col, vec3 world, vec3 eye, float gloss, float rough) {
	if (detail_level == 0 || gloss <= 0.001) {
		return col;
	}
	vec3 view = normalize(world - eye);
	vec2 slope = ripple(world.xz, abs(rough), rough < 0.0 ? 0.0 : TIME);
	vec3 n = normalize(vec3(slope.x, 1.0, slope.y));
	vec3 r = reflect(view, n);
	r.y = max(r.y, 0.004);
	// Schlick's Fresnel, then drawn in steps
	float fresnel = 0.08 + 0.92 * pow(1.0 - clamp(-dot(view, n), 0.0, 1.0), 4.0);
	fresnel = mix(fresnel, floor(fresnel * 5.0 + 0.5) / 5.0, 0.5);
	float much = gloss * clamp(fresnel * 1.3, 0.0, 0.85);
	col = mix(col, sky_along(r), much);
	// the path of the sun (or moon): stretched up and down, broken by the ripples
	vec2 bearing = normalize(sr_sun.xz + vec2(1e-4));
	vec2 seen = normalize(r.xz);
	float aside = abs(seen.x * bearing.y - seen.y * bearing.x);
	float toward = step(0.0, dot(seen, bearing));
	float glint = toward * (1.0 - smoothstep(0.02, 0.07, aside)) * (1.0 - smoothstep(0.1, 0.35, abs(r.y - 0.2)))
			* step(0.55, texture(sr_grain, world.xz * vec2(0.31, 0.27) + slope * 2.0).r);
	col = mix(col, mirror_sun, glint * gloss * (mirror_night > 0.5 ? 0.3 : 0.65));
	col += lamps_along(world, r) * gloss * 0.7;
	return col;
}

// The baked land as drawn, before fog and the sun's shadow: paint, sky light, the shade map and, on
// lakes, the mirror. `sunlit`: what the map's shadow leaves (1 where light() draws it).
vec3 land_colour(vec3 baked, vec3 world, vec3 n, vec3 eye, float d, float sky, float sunlit) {
	vec3 col = land_light(land_paint(baked, world, n, d), world, n, eye) * shade_sky(sky) * sunlit;
	return detail_level == 0 ? col : mirrored(col, world, eye, shade_water(world, n) * 0.8, 0.16);
}
