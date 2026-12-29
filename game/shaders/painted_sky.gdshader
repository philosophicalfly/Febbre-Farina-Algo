// The sky of every track, drawn flat like the rest of the game: a banded gradient, the sun (or the
// moon and the stars), the cel clouds of tools/build/sky_bake.gd and two ranges of mountains cut out
// of the strips of tools/febbre/build_sky.py.
// Nothing moves and the clouds cost one texture read.
// The clouds, the ranges and the bands of the gradient are a flat backdrop that slides as the camera
// turns. Wrapped round a cylinder, their level lines bent down at the sides of a wide lens as if the car
// sat inside a globe. No projection keeps both lines and shapes (Zorin and Barr, SIGGRAPH 1995): this
// one keeps the level lines straight.
shader_type sky;
render_mode use_debanding;

#include "res://shaders/inc/sun_air.gdshaderinc"

uniform sampler2D ranges : repeat_enable, filter_linear; // upper half: the near range
uniform sampler2D clouds : repeat_enable, filter_linear; // see sky_bake.gd
uniform vec3 top : source_color;
uniform vec3 horizon : source_color;
uniform vec3 near_lit : source_color;
uniform vec3 near_shade : source_color;
uniform vec3 far_lit : source_color;
uniform vec3 far_shade : source_color;
uniform vec3 snow : source_color;
uniform vec3 cloud_lit : source_color;
uniform vec3 cloud_shade : source_color;
uniform vec3 sun_col : source_color;
uniform vec3 sun_at = vec3(0.0, 0.34, 0.94); // towards the sun or the moon
uniform float sun_round = 0.0; // its bearing
uniform float night = 0.0;
uniform float body = 1.0; // 0 nothing, 1 the sun, 2 the moon
uniform float stars = 0.0;
uniform float aurora = 0.0;
uniform float cover = 1.0; // 0: no clouds at all
uniform float rays = 0.0; // 1: the sun is low, light fans out of it

const float RANGE_HIGH = 0.31; // radians, the height of a mountain strip
const float CLOUD_HIGH = 0.8; // top of the cloud panorama, as a slope (height over distance)
const vec3 GALAXY = vec3(0.802, 0.481, -0.353); // the pole of the Milky Way

float cut(float v, float px) {
	return smoothstep(0.5 - px, 0.5 + px, v);
}

// A flat disc of this radius: 1 inside, with an edge about a pixel wide.
float disc(float off, float radius, float px) {
	return smoothstep(radius + px, radius - px, off);
}

vec3 range(vec3 behind, vec2 uv, vec3 lit, vec3 shade, float up, float px) {
	vec3 m = textureLod(ranges, uv, 0.0).rgb;
	vec3 rock = mix(shade, lit, cut(m.g, px));
	rock = mix(rock, snow * mix(0.62, 1.0, cut(m.g, px)), cut(m.b, px));
	rock = mix(horizon, rock, smoothstep(-0.02, 0.09, up)); // its foot stands in the distance
	return mix(behind, rock, cut(m.r, px));
}

// One star at most in each little cube of space the eye looks through: no poles, no rows.
float star(vec3 dir, float fine, float share, float px) {
	vec3 cell = floor(dir * fine);
	vec3 dice = fract(sin(vec3(dot(cell, vec3(127.1, 311.7, 74.7)), dot(cell, vec3(269.5, 183.3, 246.1)), dot(cell, vec3(113.5, 271.9, 124.6)))) * 43758.5);
	vec3 place = normalize(cell + 0.3 + 0.4 * dice);
	float bright = fract(dice.x * 57.0);
	return step(1.0 - share, dice.z) * smoothstep(1.0, 0.2, distance(dir, place) / max(0.0009 + 0.0007 * bright, px)) * (0.15 + 0.85 * bright * bright * bright);
}

// The camera's forward, worked out at this pixel from how the eye's direction changes across the
// screen: a sky shader is given no view matrix, and each view of a split screen has its own. `right`
// and `down`: that change per width and height of the view, `aspect` its shape. With t the lens's half
// height and k the length of the ray to the plane at 1, a pinhole gives |right|^2 / aspect^2 + |down|^2
// = 4 (2u - c u^2) for u = t^2 / k^2, which solves in one step.
vec3 forward_of(vec3 eye, vec2 uv, vec3 right, vec3 down, float aspect) {
	vec2 at = (uv * 2.0 - 1.0) * vec2(aspect, 1.0);
	right /= 2.0 * aspect;
	down *= 0.5;
	float spread = dot(right, right) + dot(down, down);
	float kk = sqrt(max(1.0 - dot(at, at) * spread, 1e-6)); // 1 / k^2
	float t = sqrt(spread / ((1.0 + kk) * kk));
	float k = inversesqrt(kk);
	at *= t;
	right = k * right / t + at.x / k * eye;
	down = k * down / t + at.y / k * eye;
	return normalize(k * eye - at.x * right - at.y * down);
}

void sky() {
	float h = EYEDIR.y;
	float slope = h / max(length(EYEDIR.xz), 0.001); // height over distance
	float round_ = atan(EYEDIR.x, EYEDIR.z); // the bearing on the backdrop
	if (!AT_CUBEMAP_PASS) {
		vec3 ahead = forward_of(EYEDIR, SCREEN_UV, dFdx(EYEDIR) / dFdx(SCREEN_UV.x), dFdy(EYEDIR) / dFdy(SCREEN_UV.y),
				abs(dFdy(SCREEN_UV.y) / dFdx(SCREEN_UV.x)));
		vec2 level = normalize(ahead.xz);
		float depth = max(dot(EYEDIR.xz, level), 0.1);
		slope = h / depth;
		round_ = atan(level.x, level.y) - dot(EYEDIR.xz, vec2(-level.y, level.x)) / depth;
		h = slope / sqrt(1.0 + slope * slope);
	}
	float high = clamp(h, 0.0, 1.0);
	// the land's haze at the foot, a pale band over it, then the deep blue overhead, faintly stepped
	vec3 pale = mix(mix(horizon, top, 0.45), vec3(1.0), 0.12 * (1.0 - night));
	float deep = 1.0 - pow(1.0 - high, 2.6);
	deep = mix(deep, floor(deep * 9.0) / 9.0, 0.5);
	vec3 c = mix(mix(horizon, pale, smoothstep(0.0, 0.2, h)), top, deep);
	c = mix(c, horizon * 0.35, smoothstep(0.0, -0.25, h));
	if (!AT_CUBEMAP_PASS && h > -0.03) {
		float up = atan(slope);
		float pixel = length(fwidth(EYEDIR)) * 0.8;
		float off = distance(EYEDIR, sun_at); // radians from the sun or the moon, near enough
		if (stars > 0.0) {
			float dark = smoothstep(0.05, 0.3, EYEDIR.y) * stars;
			float side = dot(EYEDIR, GALAXY);
			float band = exp(-side * side * 16.0) * smoothstep(0.0, 0.3, EYEDIR.y);
			c += vec3(0.30, 0.34, 0.55) * band * band * 0.2 * stars;
			c += vec3(0.85, 0.9, 1.0) * (star(EYEDIR, 34.0, 0.4, pixel) + star(EYEDIR.zxy, 71.0, 0.25 + 0.5 * band, pixel) * 0.5) * dark;
		}
		if (aurora > 0.0) { // three curtains: a bright hem, light running up from it in stripes
			for (float k = 0.0; k < 3.0; k++) {
				float hem = 0.2 + 0.13 * k + 0.05 * sin(round_ * (3.0 + k) + k * 2.1) + 0.025 * sin(round_ * 9.0 + k);
				float above = (up - hem) / (0.2 + 0.05 * k);
				float light = smoothstep(-0.03, 0.03, above) * exp(-max(above, 0.0) * 2.6);
				light *= 0.62 + 0.38 * sin(round_ * (46.0 + 13.0 * k) + 3.0 * sin(round_ * 7.0));
				light *= smoothstep(-0.35, 0.5, sin(round_ * (1.0 + k) + 1.3 * k + 0.6));
				light = mix(light, floor(light * 5.0) / 5.0, 0.5);
				c += mix(vec3(0.05, 0.75, 0.42), vec3(0.42, 0.18, 0.72), clamp(above * 1.1, 0.0, 1.0)) * light * aurora * 0.75;
			}
		}
		if (body > 1.5) { // a crescent: the moon's disc less the one beside it
			float bite = distance(EYEDIR, normalize(sun_at + vec3(0.02, 0.016, -0.02)));
			c = mix(c, sun_col, disc(off, 0.04, pixel) * (1.0 - disc(bite, 0.037, pixel)));
		} else if (body > 0.5) { // two flat rings of glow, a rim and the face
			if (rays > 0.0) { // the fan: wedges of unlike width, gone a third of the sky away
				vec3 side = normalize(cross(sun_at, vec3(0.0, 1.0, 0.0)));
				vec3 from = EYEDIR - sun_at;
				float turn = atan(dot(from, cross(side, sun_at)), dot(from, side));
				float wedge = smoothstep(0.55, 0.62, 0.5 + 0.3 * sin(turn * 11.0) + 0.2 * sin(turn * 17.0 + 2.0));
				c = mix(c, sun_col, wedge * rays * 0.07 * (1.0 - smoothstep(0.1, 0.6, off)));
			}
			c = mix(c, sun_col, 0.18 * disc(off, 0.11, pixel));
			c = mix(c, sun_col, 0.30 * disc(off, 0.072, pixel));
			c = mix(c, sun_col * vec3(1.0, 0.78, 0.45), disc(off, 0.048, pixel));
			c = mix(c, mix(sun_col, vec3(1.0, 0.95, 0.6), 0.6), disc(off, 0.039, pixel));
		}
		if (cover > 0.5 && slope > 0.0 && slope < CLOUD_HIGH) {
			vec4 cloud = textureLod(clouds, vec2((round_ - sun_round) / TAU + 0.5, 1.0 - slope / CLOUD_HIGH), 0.0);
			vec3 tone = cloud.r > 0.5 ? mix(cloud_shade, cloud_lit, cloud.r * 2.0 - 1.0) : mix(cloud_shade * 0.82, cloud_shade, cloud.r * 2.0);
			c = mix(c, tone, cut(cloud.a, clamp(fwidth(cloud.a), 0.02, 0.5)));
		}
		if (up < RANGE_HIGH) {
			float px = clamp(length(fwidth(EYEDIR)) * 130.0, 0.03, 0.35); // an edge about a pixel wide
			float v = clamp(1.0 - up / RANGE_HIGH, 0.002, 0.996) * 0.5;
			c = range(c, vec2(round_ / TAU + 0.37, v + 0.5), far_lit, far_shade, up, px);
			c = range(c, vec2(round_ / TAU, v), near_lit, near_shade, up, px);
		}
	}
	// the same sunlit air as over the land, thinning out upwards
	c = mix(c, sun_air_color, air_towards(EYEDIR) * exp(-6.0 * max(h, 0.0)));
	COLOR = c;
}
