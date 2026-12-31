shader_type canvas_item;
// Repaints the picture of a car: what has the hue of its factory paint takes the new one, and keeps its shading.
uniform vec3 factory : source_color;
uniform vec3 paint : source_color;

vec3 to_hsv(vec3 c) {
	vec4 p = mix(vec4(c.bg, -1.0, 2.0 / 3.0), vec4(c.gb, 0.0, -1.0 / 3.0), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-5)), d / (q.x + 1e-5), q.x);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 was = to_hsv(c.rgb);
	vec3 base = to_hsv(factory);
	float hue = abs(fract(was.x - base.x + 0.5) - 0.5);
	float body = smoothstep(0.09, 0.05, hue) * smoothstep(base.y * 0.35, base.y * 0.6, was.y) * smoothstep(0.03, 0.1, was.z);
	vec3 shaded = paint * min(was.z / max(base.z, 0.2), 1.4);
	COLOR = vec4(mix(c.rgb, shaded, body), c.a) * COLOR.a;
	COLOR.rgb = mix(c.rgb, shaded, body);
}
