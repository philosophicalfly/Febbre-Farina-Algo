// The light and the surfaces of the car workshop (ui/widgets/garage_view.gd). Its lamps and its windows
// are worked out here, per pixel, and its occlusion comes from two small pictures the room makes of its own
// furniture: no light of the engine but the one over the car, whose shadow falls on it.

global uniform sampler2D sr_grain : filter_linear_mipmap, repeat_enable;

const int LAMPS = 7;
uniform vec3 lamps[LAMPS]; // the bulbs, metres
uniform vec3 lamp_color : source_color = vec3(1.0, 0.8, 0.56);
uniform vec3 dusk : source_color = vec3(1.0, 0.45, 0.16); // of the sky outside and the sun through the windows
uniform vec3 dusk_top : source_color = vec3(0.36, 0.24, 0.5);
uniform float windows[3]; // where they are along the far wall
uniform vec3 sun_ray; // the way the light falls in
uniform float wall_z; // of the far wall
uniform sampler2D floor_dark : filter_linear, repeat_disable; // 1 where something stands
uniform vec4 floor_area; // x0, z0, 1 / metres across, 1 / metres deep
uniform sampler2D wall_dark : filter_linear, repeat_disable;
uniform vec4 wall_area; // x0, y0, 1 / metres across, 1 / metres high
uniform float rich = 1.0; // 0: the small rooms, without bumps and shine

const vec2 WINDOW_HALF = vec2(1.05, 0.65);
const float WINDOW_Y = 3.3;

// How much of the low sun comes through a window to this point.
float sunbeam(vec3 at) {
	vec2 from = at.xy - sun_ray.xy * (at.z - wall_z) / sun_ray.z;
	float light = 0.0;
	for (int i = 0; i < 3; i++) {
		vec2 off = vec2(from.x - windows[i], from.y - WINDOW_Y);
		vec2 pane = smoothstep(WINDOW_HALF + 0.07, WINDOW_HALF - 0.07, abs(off));
		float bars = smoothstep(0.02, 0.09, abs(off.y)) * smoothstep(0.02, 0.09, abs(abs(off.x) - 0.52)) * smoothstep(0.02, 0.09, abs(off.x));
		light += pane.x * pane.y * bars;
	}
	return light;
}

// What the room sends to a point that faces `n`.
vec3 room_light(vec3 at, vec3 n) {
	vec3 sum = mix(vec3(0.17, 0.14, 0.16), vec3(0.3, 0.27, 0.31), n.y * 0.5 + 0.5);
	for (int i = 0; i < LAMPS; i++) {
		vec3 to = lamps[i] - at;
		float far = length(to);
		to /= far;
		float shade = smoothstep(0.12, 0.62, to.y); // the lampshade keeps it off the walls above
		float lit = clamp(dot(n, to) * 0.75 + 0.25, 0.0, 1.0);
		sum += lamp_color * lit * (0.2 + shade) * 2.3 / (1.0 + far * far * 0.13);
	}
	// drawn: half of it in steps, as on the cars
	float bright = max(sum.r, 0.001);
	sum *= mix(1.0, (floor(bright * 6.0) + smoothstep(0.35, 0.65, fract(bright * 6.0))) / 6.0 / bright, 0.45);
	return sum + dusk * sunbeam(at) * clamp(dot(n, -sun_ray), 0.0, 1.0) * 2.2;
}

// Darkness where things meet the floor, the far wall and each other.
float contact(vec3 at, vec3 n) {
	float dark = texture(floor_dark, (at.xz + n.xz * 0.3 - floor_area.xy) * floor_area.zw).r;
	float low = n.y > 0.7 ? 1.0 - smoothstep(0.02, 0.1, at.y) : 1.0 - smoothstep(0.0, 1.1, at.y);
	float open = 1.0 - (n.y > 0.7 ? 0.72 : 0.5) * dark * low;
	open *= 1.0 - 0.35 * (1.0 - abs(n.y)) * (1.0 - smoothstep(0.0, 0.5, at.y)); // the foot of all that stands
	float on_wall = step(0.5, n.z) * (1.0 - smoothstep(0.12, 0.2, at.z - wall_z));
	open *= 1.0 - 0.6 * on_wall * texture(wall_dark, (at.xy + vec2(0.0, 0.14) - wall_area.xy) * wall_area.zw).r;
	return open;
}

// The normal bent by a height (metres) known only at this pixel (Mikkelsen, "Bump Mapping Unparametrized
// Surfaces on the GPU", 2010).
vec3 bumped(vec3 at, vec3 n, float height) {
	vec3 along = dFdx(at);
	vec3 across = dFdy(at);
	vec3 r1 = cross(across, n);
	vec3 r2 = cross(n, along);
	float det = dot(along, r1);
	return normalize(abs(det) * n - sign(det) * (dFdx(height) * r1 + dFdy(height) * r2));
}

// The glint of the lamps on something smooth. `tight`: 8 dull to 200 polished.
vec3 glint(vec3 at, vec3 n, vec3 eye, float tight) {
	vec3 back = reflect(normalize(at - eye), n);
	float sum = 0.0;
	for (int i = 0; i < LAMPS; i++) {
		vec3 to = lamps[i] - at;
		sum += pow(max(dot(back, normalize(to)), 0.0), tight) / (1.0 + dot(to, to) * 0.02);
	}
	return lamp_color * sum;
}
