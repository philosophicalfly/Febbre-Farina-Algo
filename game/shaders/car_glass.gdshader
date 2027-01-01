// Car windows: dark tinted glass one can see the interior through, with a painted reflection of
// the sky. The reflection grows towards grazing angles, as on real glass. It writes its depth, so that the rain,
// drawn after it, does not show inside the car.
shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_always, shadows_disabled;

global uniform float sr_glow; // 0 by day, up to 1 at night: the sky to reflect goes dark

uniform vec3 tint : source_color = vec3(0.022, 0.024, 0.028);
uniform vec3 zenith : source_color = vec3(0.30, 0.38, 0.48);
uniform vec3 horizon : source_color = vec3(0.80, 0.83, 0.85);
uniform vec3 ground : source_color = vec3(0.10, 0.10, 0.12);
uniform float opacity : hint_range(0.0, 1.0) = 0.5;
// The glass of a rival is solid from this far on, where nobody is drawn behind it (0: never).
uniform float solid_from = 0.0;

void fragment() {
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	vec3 sky = mix(horizon, zenith, smoothstep(0.05, 0.75, r.y));
	sky = mix(ground, sky, smoothstep(-0.06, 0.04, r.y));
	// two slanted streaks of bright cloud, crisp like the rest of the cel look
	float s = r.y + r.x * 0.35;
	float streak = smoothstep(0.50, 0.52, s) * (1.0 - smoothstep(0.64, 0.66, s))
			+ smoothstep(0.70, 0.72, s) * (1.0 - smoothstep(0.75, 0.77, s));
	float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float mirror = clamp(0.05 + 0.48 * fresnel + 0.12 * streak, 0.0, 1.0);
	ALBEDO = mix(tint, sky * mix(1.0, 0.2, clamp(sr_glow, 0.0, 1.0)), mirror);
	ALPHA = clamp(opacity + mirror * 0.45, 0.0, 0.95);
	if (solid_from > 0.0) {
		ALPHA = mix(ALPHA, 1.0, smoothstep(solid_from * 0.7, solid_from, length(VERTEX)));
	}
}
