// The moving picture on a race type card: speed blur, round corners and an inked frame.
shader_type canvas_item;

#include "res://shaders/inc/motion_blur.gdshaderinc"

uniform vec2 size = vec2(520.0, 270.0); // px
uniform float shown = 1.0; // of the picture: it fades between two shots
const float ROUND = 22.0;
const float FRAME = 5.0;
const vec3 DUSK = vec3(0.30, 0.17, 0.27);
const vec3 INK = vec3(0.078, 0.071, 0.102);

void fragment() {
	vec2 q = abs(UV - 0.5) * size - size * 0.5 + ROUND;
	float outside = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - ROUND; // px beyond the edge
	float soft = fwidth(outside);
	COLOR.rgb = mix(mix(DUSK, sped(TEXTURE, UV, FRAGCOORD.xy), shown), INK, smoothstep(-FRAME - soft, -FRAME, outside));
	COLOR.a = 1.0 - smoothstep(-soft, 0.0, outside);
}
