// What is laid over the rendered frame, under the UI. It only adds filters: film grain, speed
// lines, the cinema bars and the fades of cuts. It never reads or regrades the picture, so the
// colours and the light are the same in every quality setting.
shader_type canvas_item;
render_mode blend_mix;

uniform float speed = 0.0;
uniform vec3 speed_color : source_color = vec3(1.0);
uniform float letterbox = 0.0;
uniform float fade = 0.0;
uniform vec3 fade_color : source_color = vec3(0.0);
uniform float grain_amount = 0.03;
uniform float enabled = 1.0;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	// the streaks radiate from the middle of this rectangle: the screen, or one half of it
	vec2 size = 1.0 / abs(vec2(dFdx(UV.x), dFdy(UV.y)));
	float aspect = size.x / size.y;
	vec2 cp = (UV - vec2(0.5, 0.54)) * vec2(aspect, 1.0);
	float r = length(cp);

	// grain: as many dark specks as light ones, so the average colour stays put
	float g = (hash12(SCREEN_UV * res + fract(TIME * 7.0) * 64.0) - 0.5) * 2.0;
	vec3 col = vec3(step(0.0, g));
	float a = abs(g) * grain_amount * enabled;

	if (speed > 0.001 && enabled > 0.5) {
		float seg = atan(cp.y, cp.x) / 6.2831853 * 190.0;
		float id = floor(seg);
		float frame = floor(TIME * 20.0);
		// faster: more streaks, reaching further towards the middle
		float on = step(0.9 - 0.2 * speed, hash12(vec2(id, frame)));
		float r0 = mix(0.42, 0.75, hash12(vec2(id * 1.7, frame + 3.0))) * max(aspect, 1.0) * 0.6 * (1.15 - 0.2 * speed);
		float w = abs(fract(seg) - 0.5);
		float thin = 1.0 - smoothstep(0.05, 0.05 + 0.14 * clamp((r - r0) * 2.0, 0.0, 1.0), w);
		float streak = on * thin * smoothstep(r0, r0 + 0.2, r) * speed * 0.65;
		col = mix(col, speed_color, clamp(streak * 3.0, 0.0, 1.0));
		a = max(a, streak);
	}

	col = mix(col, fade_color, step(0.001, fade));
	a = max(a, fade);
	float lb = letterbox * 0.11;
	if (SCREEN_UV.y < lb || SCREEN_UV.y > 1.0 - lb) {
		col = vec3(0.04);
		a = 1.0;
	}
	COLOR = vec4(col, a);
}
