// A rival merged into one mesh (ai/pace_bot.gd): track.gdshader, with the colours in COLOR.
shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

#include "res://shaders/inc/wheels.gdshaderinc"

uniform vec3 fog_color : source_color = vec3(0.6, 0.7, 0.8);
uniform float fog_near = 150.0;
uniform float fog_far = 750.0;

varying vec3 v_col;
varying float v_fog;

void vertex() {
	VERTEX = rolled(VERTEX, CUSTOM0);
	v_col = COLOR.rgb * COLOR.rgb * 1.6;
	v_fog = smoothstep(fog_near, fog_far, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz));
}

void fragment() {
	ALBEDO = mix(v_col, fog_color, v_fog);
}
