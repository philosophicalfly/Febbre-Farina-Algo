// Everything in the car workshop but its floor, in one mesh: the colour in COLOR.rgb, what it is made of
// in COLOR.a (garage_view.gd, Stuff). The copy under the floor is its reflection.
shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;

#include "res://shaders/inc/workshop.gdshaderinc"

// garage_view.gd, Stuff; 0 is cloth and skin
const int PAINT = 1;
const int STEEL = 2;
const int WOOD = 3;
const int BRICK = 4;
const int RUBBER = 5;
const int GLOW = 6;
const int EVENING = 7;

varying vec3 v_at;
varying vec3 v_normal;
varying flat int v_stuff;

void vertex() {
	v_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_normal = mat3(MODEL_MATRIX) * NORMAL;
	v_stuff = int(COLOR.a * 8.0 + 0.5);
}

void fragment() {
	vec3 at = v_at;
	vec3 n = normalize(v_normal);
	bool image = at.y < -0.001;
	if (image) { // the reflection is lit as the thing itself
		at.y = -at.y;
		n.y = -n.y;
	}
	vec3 c = COLOR.rgb;
	vec3 shine = vec3(0.0);
	if (v_stuff == GLOW) {
		c *= 1.1;
	} else if (v_stuff == EVENING) {
		float up = (at.y - WINDOW_Y) / WINDOW_HALF.y * 0.5 + 0.5;
		c = mix(dusk * 1.15, dusk_top, smoothstep(0.15, 1.0, floor(up * 7.0) / 7.0));
	} else {
		vec3 side = abs(n);
		vec2 uv = side.y > 0.6 ? at.xz : (side.x > 0.6 ? at.zy : at.xy);
		float rough = texture(sr_grain, uv * 0.31).r - 0.5;
		float fine = texture(sr_grain, uv * 1.7).g - 0.5;
		float height = 0.0;
		float tight = 0.0;
		if (v_stuff == WOOD) { // wood: long fibres, darker rings, each plank from another place
			vec2 along = side.y > 0.6 ? uv.yx : uv;
			float own = fract(dot(c, vec3(91.7, 53.1, 77.3))) * 9.0;
			float fibre = texture(sr_grain, along * vec2(1.9, 0.09) + own).g - 0.5;
			float ring = texture(sr_grain, along * vec2(0.55, 0.035) + own).r - 0.5;
			c *= 1.0 + 1.5 * fibre + 1.2 * ring;
			c *= 1.0 - 0.5 * smoothstep(0.13, 0.2, ring);
			height = fibre * 0.014;
			tight = 10.0;
		} else if (v_stuff == BRICK) { // brick
			c *= 1.0 + 0.9 * rough + 0.9 * fine;
			height = (fine + rough) * 0.012;
		} else if (v_stuff == STEEL) { // steel: brushed and worn
			float brush = texture(sr_grain, uv * vec2(0.4, 6.0)).g - 0.5;
			c *= 1.0 + 0.5 * brush + 0.5 * rough;
			height = brush * 0.0012;
			tight = 34.0;
		} else if (v_stuff == PAINT) { // paint, chipped here and there and dirty low down
			float chip = smoothstep(0.25, 0.28, fine + 0.6 * rough);
			c = mix(c * (1.0 + 0.35 * rough), vec3(0.045, 0.04, 0.045), chip * 0.75);
			height = -chip * 0.002;
			tight = 60.0 * (1.0 - chip) + 6.0;
		} else if (v_stuff == RUBBER) { // rubber and felt
			c *= 1.0 + 0.6 * fine + 0.4 * rough;
			height = fine * 0.004;
			tight = 7.0;
		} else { // cloth and skin
			c *= 1.0 + 0.25 * fine;
		}
		if (rich > 0.0 && !image) {
			n = bumped(at, n, height);
			if (tight > 0.0) {
				shine = glint(at, n, CAMERA_POSITION_WORLD, tight) * mix(vec3(0.16), c, 0.5) * (tight / 60.0);
			}
		}
		float open = contact(at, n);
		c = c * room_light(at, n) * open;
		shine *= open;
	}
	ALBEDO = v_stuff >= GLOW ? vec3(0.0) : COLOR.rgb;
	EMISSION = c + shine;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ROUGHNESS = 1.0;
}

void light() { // only the lamp over the car reaches this layer
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
}
