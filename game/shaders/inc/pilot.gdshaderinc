// The people in the cars (vehicle/pilot.gd), sculpted by tools/febbre/build_drivers.py, which says what a vertex
// carries in UV and UV2. Their paint and the ink round them share the hair's movement: it swings from its root,
// keeping its length.

const int EYE = 3;
const int HAIR = 2;

// Where the hair is drawn to, as sideways metres for each metre it hangs, and how wildly it flutters (0 to 1).
uniform vec3 pull;
uniform float flutter;

int colour_of(vec2 uv) {
	return int(uv.x * 256.0) & 15;
}

vec3 blown(vec3 at, vec2 uv, float time) {
	if (colour_of(uv) != HAIR) {
		return at;
	}
	float hang = uv.y;
	float phase = time * 21.0 + at.x * 37.0 - hang * 24.0;
	vec3 wave = vec3(sin(phase), 0.6 * sin(phase * 1.31 + 2.0), 0.4 * sin(phase * 0.83)) * flutter;
	vec3 way = vec3(0.0, -1.0, 0.0) + (pull + wave * 0.35) * smoothstep(0.0, 0.16, hang);
	at += normalize(way) * hang + vec3(0.0, hang, 0.0);
	return at + (wave * 0.005 + pull * 0.004) * smoothstep(0.08, 0.17, at.y);
}
