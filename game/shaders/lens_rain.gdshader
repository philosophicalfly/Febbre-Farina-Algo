// Raindrops on the lens. Each cell of two grids holds one drop: it lands, sits, and is then dragged away with a
// trail, down when standing and outwards in the wind of speed. The middle stays clear, to see the road.
shader_type canvas_item;

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform float wet = 0.0;
uniform float wind = 0.0; // 0 standing, 1 at top speed

vec3 dice3(vec2 seed) {
	vec3 p = fract(seed.xyx * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yzz) * p.zyx);
}

// The nearest drop of one grid: xy where this pixel is on it (-1..1), z how much of it covers the pixel.
vec3 drops(vec2 at, float cells, float seed, float pixel) {
	vec2 cell = floor(at * cells);
	vec3 dice = dice3(cell + seed);
	float clock = TIME * mix(0.22, 0.6, wind) * (0.7 + 0.6 * dice.x) + dice.y * 7.0;
	vec3 now = dice3(cell + seed + floor(clock) * 17.0);
	float age = fract(clock);
	vec2 home = (cell + 0.35 + 0.3 * now.xy) / cells;
	float size = mix(0.07, 0.17, now.z * now.z) / cells * smoothstep(0.0, 0.04, age) * (1.0 - smoothstep(0.85, 1.0, age));
	size *= step(now.x, 0.62) * smoothstep(0.26, 0.55, length(home * vec2(0.8, 1.0)));
	if (size < pixel) {
		return vec3(0.0);
	}
	vec2 way = normalize(mix(vec2(0.0, 1.0), normalize(home + vec2(0.0, 1e-4)), wind));
	float slid = smoothstep(0.4, 1.0, age) * 0.32 / cells;
	vec2 off = at - home - way * slid;
	vec2 along = vec2(dot(off, way), dot(off, vec2(-way.y, way.x)));
	float behind = clamp(-along.x / max(slid, 1e-4), 0.0, 1.0); // the trail thins towards where it came from
	along.x = along.x < 0.0 ? along.x / (1.0 + 0.4 * wind + slid * cells * 5.0) : along.x;
	vec2 on = along / (size * (1.0 - 0.6 * behind));
	return vec3(way * on.x + vec2(-way.y, way.x) * on.y, 1.0 - smoothstep(1.0 - pixel / size * 1.5, 1.0, length(on)));
}

void fragment() {
	vec2 size = 1.0 / vec2(abs(dFdx(UV.x)), abs(dFdy(UV.y)));
	vec2 at = (UV - 0.5) * vec2(size.x / size.y, 1.0);
	vec3 drop = drops(at, 5.0, 3.0, 1.0 / size.y);
	if (drop.z <= 0.0) {
		drop = drops(at, 11.0, 47.0, 1.0 / size.y);
	}
	if (drop.z <= 0.0) {
		discard;
	}
	float out_by = dot(drop.xy, drop.xy);
	vec3 bent = textureLod(screen, SCREEN_UV - drop.xy * (0.4 + out_by) * vec2(size.y / size.x, 1.0) * 0.05, 0.0).rgb; // upside down, as through a lens
	float glint = 1.0 - smoothstep(0.16, 0.26, length(drop.xy - vec2(-0.35, -0.42)));
	bent *= 1.08 - 0.45 * smoothstep(0.55, 1.0, out_by) * smoothstep(0.5, -0.6, drop.y); // dark above, light below
	bent += 0.22 * smoothstep(0.45, 0.95, out_by) * smoothstep(0.0, 0.8, drop.y);
	COLOR = vec4(mix(bent, vec3(1.0), glint * 0.85), drop.z * wet);
}
