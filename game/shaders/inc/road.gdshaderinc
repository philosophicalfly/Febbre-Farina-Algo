// A road painted per pixel (tools/febbre/roads.py makes its mesh, build_roads.py its textures).
// UV: metres right of the middle, metres along. UV2: half width, light and wear.
// CUSTOM0: the lit colour of the land beside it (square root), and how much of the other surface
// shows: 0 inside a sector, 0.5 where two meet.

uniform vec3 fog_color : source_color = vec3(0.6, 0.7, 0.8);
uniform float fog_near = 150.0;
uniform float fog_far = 750.0;

// every pair: this sector's surface, and the one it wears into at the end it is near
uniform sampler2D detail : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D other_detail : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float tile[2]; // metres of road in it
uniform int edge[2]; // 0 painted lines and kerbs, 1 a stone kerb, 2 frays into the land, 3 a beam
uniform vec3 base[2] : source_color;
uniform vec3 second[2] : source_color;
uniform vec3 rut[2] : source_color;
uniform vec3 line_color[2] : source_color;
uniform vec3 middle_color[2] : source_color;
uniform vec3 kerb_a[2] : source_color;
uniform vec3 kerb_b[2] : source_color;
uniform float second_glow[2]; // fire in the cracks
uniform float comes_first = 1.0; // 1: the other surface follows this one, 0: it lies behind
uniform vec3 daylight = vec3(1.0); // on level ground (not "light": road_lit.gdshader has light())
uniform float lines_glow = 0.0; // night: paint shines back at the headlights

// 0 matt, 1 puddles (where the texture's green is), 2 ice, 3 snow that sparkles, 4 polished stone or steel
uniform int shine_kind[2];
uniform float rain = 0.0;

#include "res://shaders/inc/shade_map.gdshaderinc"
#include "res://shaders/inc/land.gdshaderinc"
#include "res://shaders/inc/reflect.gdshaderinc"
#include "res://shaders/inc/sun_air.gdshaderinc"

varying vec3 v_land;
varying float v_fade;
varying float v_fog;
varying vec3 v_world;

void vertex() {
	v_land = CUSTOM0.rgb * CUSTOM0.rgb * 1.6;
	v_fade = CUSTOM0.a;
	v_fog = smoothstep(fog_near, fog_far, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz));
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float stripe(float x, float at, float half_width, float soft) {
	return 1.0 - smoothstep(half_width - soft, half_width + soft, abs(x - at));
}

// One surface, lit, with the land beside it; `d`: its texture here; `bump`: how much this pixel rises
// towards the sun; `density`: of its paint; `mirror`: out, how much it shines and how rough it is.
vec3 surface(int w, vec3 d, vec2 at, vec2 more, vec3 land, float bump, float density, inout vec2 mirror) {
	float half_road = more.x;
	float side = abs(at.x);
	float out_by = side - half_road; // metres past the edge[w]
	float soft = max(fwidth(at.x), 0.01);
	float lane = half_road < 6.5 ? 2.0 : (half_road < 8.5 ? 3.0 : (half_road < 10.7 ? 4.0 : 5.0));
	float lane_width = 2.0 * half_road / lane;
	float in_lane = (fract((at.x + half_road) / lane_width) - 0.5) * lane_width; // from the lane's middle
	float tone = d.r * 1.992;

	// where the wheels run
	float worn = 1.0 - smoothstep(0.25, 0.75, abs(abs(in_lane) - 0.95) + (d.b - 0.5) * (edge[w] == 2 ? 0.9 : 0.3));
	vec3 col = mix(base[w], rut[w], worn * (edge[w] == 2 ? 0.75 : 0.5));
	col = mix(col, second[w], d.g) * mix(tone, 1.0, d.g * second_glow[w]);
	vec3 lit = daylight * more.y;
	vec3 fire = second[w] * second_glow[w] * d.g * 1.7;
	// joints, ruts, stones and ripples stand up: lit on the side of the sun, shaded behind, in cels
	col *= 1.0 + 0.2 * smoothstep(0.015, 0.06, bump) - 0.18 * smoothstep(0.015, 0.06, -bump);
	col = col * lit + fire;

	land *= 1.0 + (d.b - 0.5) * 0.28 * (1.0 - smoothstep(0.0, 5.0, out_by)); // gravel thrown out of the road
	float outside; // 0 road, 1 land
	if (edge[w] == 0) {
		float shine = lines_glow;
		float scuff = 0.72 + 0.28 * smoothstep(0.25, 0.5, d.b);
		float paint = stripe(side, half_road - 0.42, 0.11, soft);
		vec3 ink = line_color[w];
		if (lane < 2.5) { // two lanes: a double line down the middle, broken on one side
			float two = stripe(at.x, 0.17, 0.07, soft) * step(fract(at.y / 12.0), 0.5) + stripe(at.x, -0.17, 0.07, soft);
			ink = mix(ink, middle_color[w], step(side, 1.0));
			paint = max(paint, min(two, 1.0));
		} else if (side < half_road - lane_width * 0.5) {
			float gap = lane_width * 0.5 - abs(in_lane);
			paint = max(paint, (1.0 - smoothstep(0.1 - soft, 0.1 + soft, gap)) * step(fract(at.y / 12.0), 0.5));
		}
		col = mix(col, ink * mix(lit, vec3(1.0), shine), paint * scuff);
		vec3 kerb = mix(kerb_a[w], kerb_b[w], step(fract(at.y / 4.0), 0.5)) * (0.9 + 0.2 * d.b);
		float on_kerb = smoothstep(-soft, soft, out_by) * (1.0 - smoothstep(0.82 - soft, 0.82 + soft, out_by));
		col = mix(col, kerb * mix(lit, vec3(1.0), shine * 0.8), on_kerb);
		outside = smoothstep(0.82 - soft, 0.82 + soft, out_by);
	} else if (edge[w] == 1) {
		col *= 1.0 - 0.35 * stripe(side, half_road - 0.28, 0.22, soft); // the gutter
		vec3 stone = mix(base[w], vec3(0.62, 0.6, 0.56), 0.55) * (0.88 + 0.24 * step(0.5, fract(at.y * 0.5))) * (1.0 - 0.45 * stripe(fract(at.y * 0.5 + 0.5) * 2.0 - 1.0, 0.0, 0.03, max(fwidth(at.y), 0.01)));
		float on_kerb = smoothstep(-soft, soft, out_by) * (1.0 - smoothstep(0.55 - soft, 0.55 + soft, out_by));
		col = mix(col, stone * lit, on_kerb);
		outside = smoothstep(0.55 - soft, 0.55 + soft, out_by);
	} else if (edge[w] == 2) {
		float frayed = out_by + (d.b - 0.5) * 2.2 + 0.35 * sin(at.y * 0.262 + 3.0 * sign(at.x)) - 0.1;
		col = mix(col, mix(second[w], base[w], 0.35) * lit, stripe(frayed, -0.16, 0.14, soft) * 0.55); // the drawn edge[w]
		col = mix(col, base[w] * 1.1 * tone * lit, smoothstep(-1.1, -0.5, frayed) * 0.45);
		outside = smoothstep(-soft, soft, frayed);
	} else {
		float on_beam = smoothstep(-0.35 - soft, -0.35 + soft, out_by);
		vec3 beam = mix(second[w], base[w], 0.35 + 0.5 * step(out_by, -0.05)) * (1.0 - 0.5 * stripe(fract(at.y / 4.0) * 4.0, 2.0, 0.04, max(fwidth(at.y), 0.01)));
		col = mix(col, beam * lit, on_beam);
		outside = smoothstep(0.3 - soft, 0.3 + soft, out_by);
	}
	vec2 here = shine_kind[w] == 1 ? vec2(smoothstep(0.35, 0.6, d.g), 0.035) : (shine_kind[w] == 2 ? vec2(0.45, -0.015)
			: (shine_kind[w] == 4 ? vec2(0.28, 0.09) : vec2(0.0)));
	mirror = vec2(here.x * (1.0 - outside), here.y);
	return mix(pooled(col, density), land, outside);
}

float dice_of(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

// Glitter on snow (after Wang & Bowles, "Robust and Flexible Real-Time Sparkle", 2016): grains of
// 6 cm, a few of which face the sun from where the eye is just now.
vec3 sparkle(vec3 col, vec3 world, vec3 eye) {
	float d = distance(world, eye);
	if (d > 30.0) {
		return col;
	}
	vec2 cell = floor(world.xz * 16.0);
	float dice = dice_of(cell);
	float turn = dot(normalize(eye - world).xz, vec2(cos(dice * 40.0), sin(dice * 40.0)));
	float glint = step(0.988, dice) * smoothstep(0.82, 0.95, abs(fract(turn * 3.0 + dice * 17.0) * 2.0 - 1.0));
	return mix(col, mirror_sun * 1.1, glint * (1.0 - smoothstep(12.0, 30.0, d)));
}

// Drops ringing on a wet road: one in each 70 cm cell, at its own time.
float rings(vec2 at, float soft) {
	vec2 cell = floor(at * 1.4);
	float dice = dice_of(cell);
	float age = fract(TIME * 1.7 + dice * 7.0);
	vec2 from = fract(at * 1.4) - 0.3 - 0.4 * vec2(dice, fract(dice * 57.0));
	return (1.0 - smoothstep(0.02, 0.02 + soft, abs(length(from) - age * 0.3))) * (1.0 - age);
}

// The road at this pixel. `ground`: its place in the world; `eye`: the camera; `open`: of the shade map.
vec3 road_colour(vec2 at, vec2 more, vec3 beside, float share, float fog, vec2 open, vec3 ground, vec3 eye) {
	vec2 uv = at / tile[0];
	vec3 d = texture(detail, uv).rgb;
	float bump = 0.0;
	float near_by = 1.0 - smoothstep(18.0, 55.0, distance(ground, eye));
	if (detail_level > 0 && near_by > 0.0) {
		// the sun's bearing in the texture's own directions
		vec2 world_x = dFdx(ground.xz);
		vec2 world_y = dFdy(ground.xz);
		float det = world_x.x * world_y.y - world_x.y * world_y.x;
		if (abs(det) > 1e-9) {
			vec2 step_px = vec2(sr_sun.x * world_y.y - sr_sun.z * world_y.x, sr_sun.z * world_x.x - sr_sun.x * world_x.y) / det;
			vec2 step_uv = (dFdx(at) * step_px.x + dFdy(at) * step_px.y) * 0.05 / tile[0];
			bump = (d.r - textureGrad(detail, uv + step_uv, dFdx(uv), dFdy(uv)).r) * near_by;
		}
		if (edge[0] == 2 && shine_kind[0] != 2) {
			// loose ground: patches taken from elsewhere in the texture hide that it repeats (Quilez,
			// "Texture repetition"); a patterned surface must keep its pattern
			float other = smoothstep(0.42, 0.58, texture(sr_grain, at * 0.021).g);
			d = mix(d, textureGrad(detail, uv + vec2(0.37, 0.61), dFdx(uv), dFdy(uv)).rgb, other);
		}
	}
	// pigment that pooled, and lines with the small wobble of a brush
	float pool = texture(sr_grain, at * vec2(0.033, 0.014)).g - 0.5;
	vec2 wobble = vec2((texture(sr_grain, at * 0.12).r - 0.5) * 0.045, 0.0);
	vec2 mirror = vec2(0.0);
	// the land beside it is painted like all the other land (land_colour in reflect.gdshaderinc)
	vec3 land = beside;
	if (abs(at.x) > more.x - 1.6) {
		vec3 n = normalize(cross(dFdx(ground), dFdy(ground)));
		n *= n.y < 0.0 ? -1.0 : 1.0;
		land = land_light(land_paint(beside, ground, n, distance(ground, eye)), ground, n, eye);
	}
	float density = 1.0 + pool * 0.9;
	vec3 col = surface(0, d, at + wobble, more, land, bump, density, mirror);
	if (share > 0.0) {
		// one surface wears into the other in patches and tongues; both sides of the border use the
		// same pattern, turned round, so nothing shows where they meet
		vec3 e = textureLod(other_detail, at / tile[1], 1.0).rgb;
		float patches = 0.5 + 0.17 * sin(at.y * 0.3927 + at.x * 0.55) + 0.12 * sin(at.y * 0.9163 - at.x * 1.1) + 0.3 * (d.b + e.b - 1.0);
		patches = clamp(patches, 0.16, 0.84);
		patches = mix(1.0 - patches, patches, comes_first);
		float worn_in = smoothstep(patches - 0.16, patches + 0.16, share);
		vec2 other_mirror = vec2(0.0);
		col = mix(col, surface(1, e, at + wobble, more, land, 0.0, density, other_mirror), worn_in);
		mirror = mix(mirror, other_mirror, worn_in);
	}
	float pool_of_rain = 0.0;
	if (rain > 0.0) { // a dark film of water, deeper in the hollows
		float on_road = 1.0 - smoothstep(-0.2, 0.4, abs(at.x) - more.x);
		pool_of_rain = rain * on_road * smoothstep(0.54, 0.6, texture(sr_grain, at * vec2(0.045, 0.021) + 0.4).g);
		col *= 1.0 - rain * (0.12 + 0.2 * on_road + 0.1 * pool_of_rain);
		mirror.x = max(mirror.x, rain * on_road * 0.34 + pool_of_rain * 0.42);
		mirror.y = mix(max(mirror.y, 0.05), 0.012, pool_of_rain);
	}
	col *= shade_sky(open.x);
	col = mirrored(col, ground, eye, mirror.x * (0.55 + 0.45 * open.y), mirror.y);
	if (pool_of_rain > 0.0 && detail_level > 0) {
		float soft = fwidth(at.x) * 1.4;
		col += mirror_horizon * 0.22 * rings(at, soft) * pool_of_rain * (1.0 - smoothstep(0.03, 0.09, soft));
	}
	if (detail_level > 0 && shine_kind[share > 0.5 ? 1 : 0] == 3) {
		col = sparkle(col, ground, eye);
	}
	return through_air(mix(col, fog_color, fog), ground - eye, fog);
}
