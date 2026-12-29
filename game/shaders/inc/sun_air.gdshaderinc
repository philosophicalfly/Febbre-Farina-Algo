// Sunlight caught in the air: what lies towards the sun fades into the sun's own warm colour. The sky does
// the same at the horizon, so the land still ends in it (scripts/world/sun_air.gd).

uniform vec4 sun_air = vec4(0.0, 1.0, 0.0, 0.0); // the way to the sun; w: how much light the air holds
uniform vec3 sun_air_color : source_color = vec3(1.0, 0.6, 0.25);

// The share of sunlit air looking along `ray`.
float air_towards(vec3 ray) {
	float toward = max(dot(ray, sun_air.xyz), 0.0);
	toward *= toward;
	return sun_air.w * toward * toward;
}

// The colour of a thing seen from the eye along `sight` (metres), already faded into the distance by `fog`.
vec3 through_air(vec3 col, vec3 sight, float fog) {
	if (sun_air.w == 0.0 || dot(sight, sun_air.xyz) <= 0.0) { // night and cloud, or the sun behind: Low counts on it
		return col;
	}
	float far = length(sight);
	return mix(col, sun_air_color, air_towards(sight / far) * max(1.0 - exp(-far * 0.007), fog));
}
