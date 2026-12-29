// The cameras of the picture (one, or one a player in split screen) and what each goes through
// (theme_world.gd). A shader finds its own by where it looks from.

uniform vec4 eyes[4]; // x y z; w: 1 in the open, 0 in a tunnel
uniform vec3 speeds[4]; // m/s

int own_view(vec3 eye) {
	int own = 0;
	for (int i = 1; i < 4; i++) {
		if (distance(eyes[i].xyz, eye) < distance(eyes[own].xyz, eye)) {
			own = i;
		}
	}
	return own;
}

vec3 dice3(vec2 seed) {
	vec3 p = fract(seed.xyx * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yzz) * p.zyx);
}
