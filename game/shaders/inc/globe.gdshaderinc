// Shared by the World Tour globe's map and clouds: an equirectangular picture wrapped on the ball,
// lit by one sun.

uniform vec3 sun = vec3(-0.45, 0.5, 0.74);
varying vec3 own;
varying vec3 world;

void vertex() {
	own = VERTEX;
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0)).xyz;
}

// Where `own` lies on the picture, and its slopes. The picture's edges meet on the far side: no jump
// there, or a seam of the smallest mipmap shows.
vec2 map_at(out vec2 dx, out vec2 dy) {
	vec3 p = normalize(own);
	vec2 at = vec2(atan(p.x, p.z) / TAU + 0.5, acos(clamp(p.y, -1.0, 1.0)) / PI);
	dx = dFdx(at);
	dy = dFdy(at);
	dx.x -= round(dx.x);
	dy.x -= round(dy.x);
	return at;
}

// 1 where the sun is on the ball, 0 on the night side.
float daylight() {
	return smoothstep(-0.45, 0.5, dot(normalize(world), normalize(sun)));
}
