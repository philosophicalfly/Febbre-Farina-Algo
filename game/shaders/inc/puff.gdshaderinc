// A drawn puff of dust, smoke or steam (tools/febbre/build_puffs.py): a hard edge, a thin darker outline
// and three flat tones from the track's own sun. It breaks up into wisps instead of fading.
// Include after toon.gdshaderinc.

uniform sampler2D puffs : filter_linear_mipmap, repeat_disable;

// `turn`: cosine and sine of the picture's turn; `sun` as the camera sees it; `gone`: 0 whole, 1 eaten up.
// `inside`: out, how much of the puff covers this pixel.
vec3 puff(vec2 uv, vec2 turn, vec3 sun, float gone, vec3 colour, out float inside) {
	vec3 drawn = texture(puffs, uv).rgb;
	float cut = mix(0.1, 1.02, gone);
	float soft = max(fwidth(drawn.b), 0.004);
	inside = smoothstep(cut - soft, cut + soft, drawn.b);
	vec2 n = drawn.rg * 2.0 - 1.0;
	n = vec2(n.x * turn.x - n.y * turn.y, n.x * turn.y + n.y * turn.x);
	float facing = dot(vec3(n, sqrt(max(1.0 - dot(n, n), 0.0))), sun);
	// the light of the baked land: its ambient colour, and more or less of the sun's
	float tone = mix(mix(0.34, 0.52, smoothstep(-0.14, -0.06, facing)), 0.74, smoothstep(0.3, 0.38, facing));
	vec3 light = sr_shade_tint.rgb + sr_rim_color.rgb * tone;
	light = mix(vec3(sr_luma(light)), light, 0.3); // only a breath of the evening's colour: smoke scatters it all
	return colour * light
			* mix(0.72, 1.0, smoothstep(cut + 0.06, cut + 0.06 + 2.0 * soft, drawn.b)); // the outline
}
