// What makes the baked land more than flat colour, the same in every preset: paint that pools like
// watercolour, the light of the sky on every face, and light through leaves and snow.
// Include after shade_map.gdshaderinc (it has sr_sun).

global uniform sampler2D sr_grain : filter_linear_mipmap, repeat_enable;

uniform vec3 sky_sh[9]; // sky_light.gd: 1 on level ground
uniform float sky_amount = 0.0;
uniform float through_amount = 0.0;
uniform float rock_detail = 0.0; // 1: beds and cracks in bare rock (Medium and High)
uniform float relief = 0.0; // 1: rock and cliff faces are embossed (High)

// Pigment density (Bousseau et al., "Interactive watercolor rendering", 2006): where the paint pooled it
// is deeper in its own colour, where it ran thin lighter, never grey.
vec3 pooled(vec3 col, float density) {
	return max(col - (col - col * col) * (density - 1.0), 0.0);
}

// Bare rock (Medium and High): beds of paler and darker stone that dip and thicken, cracks along the grain's
// own ridges, and a bump of the two towards the sun. Only on steep faces of stone colour: leaves are more
// colourful, and what is built stands plumb.
vec3 rock_face(vec3 col, vec2 at, vec3 side, float d, float white) {
	if (rock_detail == 0.0) {
		return col;
	}
	float most = max(col.r, max(col.g, col.b));
	float grey = 1.0 - smoothstep(0.38, 0.55, (most - min(col.r, min(col.g, col.b))) / max(most, 0.01));
	float much = grey * (1.0 - white) * smoothstep(0.015, 0.06, side.y) * (1.0 - smoothstep(0.5, 0.75, side.y)) * (1.0 - smoothstep(120.0, 260.0, d));
	if (much <= 0.01) {
		return col;
	}
	float dip = at.y + 5.0 * (textureLod(sr_grain, at * 0.0045, 0.0).g - 0.5) + 0.7 * (texture(sr_grain, at * 0.03).g - 0.5) + at.x * 0.06;
	float bed = textureLod(sr_grain, vec2(at.x * 0.003, dip * 0.019), 0.0).r;
	float lower = textureLod(sr_grain, vec2(at.x * 0.003, dip * 0.019 - 0.012), 0.0).r;
	float ledge = smoothstep(0.02, 0.1, bed - lower) - smoothstep(0.02, 0.1, lower - bed);
	float crack = 1.0 - smoothstep(0.0, 0.05, abs(texture(sr_grain, at * vec2(0.021, 0.009) + 0.3).r - 0.5));
	crack *= smoothstep(0.42, 0.55, texture(sr_grain, at * 0.013).g);
	ledge *= smoothstep(0.35, 0.6, texture(sr_grain, at * 0.0075 + 0.6).g); // worn smooth here and there
	return col * (1.0 + much * (0.34 * (bed - 0.5) + 0.17 * ledge - 0.3 * crack));
}

// `n` the face, `d` metres from the eye.
vec3 land_paint(vec3 col, vec3 world, vec3 n, float d) {
	vec3 side = abs(n);
	vec2 at = side.y > 0.6 ? world.xz : (side.x > side.z ? world.zy : world.xy);
	float wash = texture(sr_grain, at * 0.011).g - 0.5;
	float near_by = 1.0 - smoothstep(14.0, 60.0, d);
	float speck = (texture(sr_grain, at * 0.19).r - 0.5) * near_by;
	float white = smoothstep(0.35, 0.6, min(col.r, min(col.g, col.b))); // paint stays clean
	col = pooled(col, 1.0 + (wash * 1.0 + speck * 0.45) * (1.0 - white));
	// rock: ledges that catch the sun, drawn from the slope of the grain towards it
	float steep = (1.0 - smoothstep(0.45, 0.75, side.y)) * relief * near_by;
	if (steep > 0.0) {
		vec2 to_sun = side.x > side.z ? sr_sun.zy : sr_sun.xy;
		vec2 p = at * vec2(0.07, 0.16);
		float fall = texture(sr_grain, p).r - texture(sr_grain, p + to_sun * 0.012).r;
		col *= 1.0 + steep * (0.22 * smoothstep(0.02, 0.07, fall) - 0.2 * smoothstep(0.02, 0.07, -fall));
	}
	return rock_face(col, at, side, d, white);
}

vec3 sky_on(vec3 n) {
	return sky_sh[0] * 0.282095 + 0.488603 * (sky_sh[1] * n.y + sky_sh[2] * n.z + sky_sh[3] * n.x)
			+ 1.092548 * (sky_sh[4] * n.x * n.y + sky_sh[5] * n.y * n.z + sky_sh[7] * n.x * n.z)
			+ sky_sh[6] * 0.315392 * (3.0 * n.z * n.z - 1.0) + sky_sh[8] * 0.546274 * (n.x * n.x - n.y * n.y);
}

// Level ground keeps its colour; what is turned elsewhere takes the tint of what it sees.
vec3 land_light(vec3 col, vec3 world, vec3 n, vec3 eye) {
	if (sky_amount > 0.0) {
		col *= clamp(mix(vec3(1.0), sky_on(n), sky_amount), vec3(0.72), vec3(1.16));
	}
	// Approximated translucency (Barre-Brisebois & Bouchard, GDC 2011): looking towards the sun, thin
	// leaves light up from behind; snow takes a warm edge where the light leaves it.
	vec2 to_eye = normalize(world.xz - eye.xz);
	float against = smoothstep(0.45, 0.95, dot(to_eye, normalize(sr_sun.xz + vec2(1e-4))));
	float leaf = smoothstep(0.015, 0.07, col.g - max(col.r, col.b)) * (1.0 - smoothstep(0.7, 0.95, n.y));
	col *= 1.0 + through_amount * leaf * against * vec3(0.9, 0.75, 0.1);
	float snow = smoothstep(0.3, 0.5, min(col.r, min(col.g, col.b))) * step(col.r, col.b * 1.05);
	float facing = dot(n, sr_sun);
	float terminator = smoothstep(-0.1, 0.1, facing) * (1.0 - smoothstep(0.3, 0.55, facing));
	return col * mix(vec3(1.0), vec3(1.12, 0.98, 0.86), through_amount * snow * terminator);
}
