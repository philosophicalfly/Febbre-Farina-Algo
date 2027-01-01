// The people in the cars, painted: flat colours with sharp edges, a darker tone in the folds, a shine on the hair.
shader_type spatial;
render_mode cull_back, depth_draw_opaque;

#include "res://shaders/inc/toon.gdshaderinc"
#include "res://shaders/inc/pilot.gdshaderinc"

uniform vec3 palette[11] : source_color;
uniform vec3 iris : source_color;
// Light the car's roof and glass would swallow, painted on from ahead and above.
uniform float lift = 0.0;
// Where the eyes look, as a share of the eyeball, and who blinks when.
uniform vec2 gaze;
uniform float blink;

varying vec3 v_at;
varying vec3 v_out;

const vec3 SHADE = vec3(0.62, 0.52, 0.66); // the colour of the folds, as a tint

void vertex() {
	VERTEX = blown(VERTEX, UV, TIME);
	v_at = VERTEX;
	v_out = NORMAL;
}

vec3 eye(vec2 at) {
	at = at * 2.0 - 1.0;
	float lid = smoothstep(0.035, 0.0, fract(TIME * 0.21 + blink)) * 1.4; // comes down and goes up
	vec2 off = at - gaze;
	float r = length(off);
	float soft = fwidth(r);
	vec3 c = mix(vec3(0.93, 0.92, 0.88), iris * 0.45, smoothstep(0.60 + soft, 0.60, r)); // a dark ring round the iris
	c = mix(c, mix(iris, iris * 1.9, smoothstep(0.1, -0.4, off.y)), smoothstep(0.52 + soft, 0.52, r));
	c = mix(c, vec3(0.02, 0.015, 0.02), smoothstep(0.26 + soft, 0.26, r));
	c = mix(c, vec3(1.0), smoothstep(0.15 + soft, 0.15, length(off - vec2(-0.20, 0.24))));
	c *= mix(1.0, 0.66, smoothstep(0.28, 0.36, at.y)); // in the shadow of the lid
	return mix(c, palette[0] * 0.9, step(0.75 - lid, at.y));
}

void fragment() {
	int code = int(UV.x * 256.0);
	int colour = code & 15;
	vec3 c = palette[colour];
	if (colour == EYE) {
		c = eye(UV2);
	} else {
		float soft = max(fwidth(UV2.x), 0.0002);
		c = mix(c, palette[code >> 4], smoothstep(-soft, soft, UV2.x));
		c *= mix(vec3(1.0), SHADE, colour == HAIR ? smoothstep(0.20, 0.25, UV2.y) : smoothstep(0.34, 0.40, UV2.y));
		if (colour == HAIR) { // a ring of light round the crown, broken by the locks
			float up = normalize(v_out).y + 0.07 * sin(v_at.x * 210.0) + 0.05 * sin(v_at.x * 90.0 + v_at.z * 140.0);
			float shine = smoothstep(0.50, 0.53, up) * smoothstep(0.72, 0.69, up) * step(UV2.y, 0.30);
			c = mix(c, c * 1.9 + vec3(0.045), shine * 0.75);
		}
	}
	ALBEDO = c;
	vec3 ahead = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(-0.35, 0.75, -0.55, 0.0)).xyz);
	EMISSION = c * lift * mix(SHADE * 0.85, vec3(1.0), smoothstep(-0.02, 0.02, dot(NORMAL, ahead)));
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
