// The people in the cars (vehicle/pilot.gd). UV.x says which colour of the palette a vertex has, UV.y how many
// metres of hair hang free above it: the hair swings from its root, keeping its length.
shader_type spatial;
render_mode cull_back, depth_draw_opaque;

#include "res://shaders/inc/toon.gdshaderinc"

uniform vec3 palette[10] : source_color;
// Where the hair is drawn to, as sideways metres for each metre it hangs, and how wildly it flutters (0 to 1).
uniform vec3 pull;
uniform float flutter;
// Light the car's roof and glass would swallow.
uniform float lift = 0.0;

const float HAIR = 2.0;

void vertex() {
	float colour = floor(UV.x * 16.0);
	if (colour == HAIR) {
		float hang = UV.y;
		float phase = TIME * 21.0 + VERTEX.x * 37.0 - hang * 24.0;
		vec3 wave = vec3(sin(phase), 0.6 * sin(phase * 1.31 + 2.0), 0.4 * sin(phase * 0.83)) * flutter;
		vec3 way = vec3(0.0, -1.0, 0.0) + (pull + wave * 0.35) * smoothstep(0.0, 0.16, hang);
		VERTEX += normalize(way) * hang + vec3(0.0, hang, 0.0);
		VERTEX += (wave * 0.005 + pull * 0.004) * smoothstep(0.08, 0.17, VERTEX.y);
	}
}

void fragment() {
	vec3 c = palette[int(UV.x * 16.0)];
	ALBEDO = c;
	EMISSION = c * lift;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
