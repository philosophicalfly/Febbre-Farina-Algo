// Speed blur along the lines that run out from the far end of the road (a chase camera mostly moves
// forward; after McGuire et al., "A Reconstruction Filter for Plausible Motion Blur", 2012, with the
// velocity taken as radial). The car, the road ahead and the middle of the view stay sharp.

uniform float blur = 0.0; // 0 below 160 km/h, 1 at 300

const int TAPS = 6;

vec3 sped(sampler2D picture, vec2 uv, vec2 fragment) {
	vec2 out_by = uv - vec2(0.5, 0.45);
	float far = length(out_by);
	// sharp: an ellipse over the car and the road it is on
	float car = length((uv - vec2(0.5, 0.68)) * vec2(2.4, 3.2));
	float much = blur * smoothstep(0.18, 0.62, far) * smoothstep(0.7, 1.15, car);
	if (much <= 0.0) {
		return textureLod(picture, uv, 0.0).rgb;
	}
	vec2 stride = out_by * much * 0.075 / float(TAPS);
	// each pixel starts elsewhere along its line, so that the taps do not show as copies
	float jitter = fract(52.9829189 * fract(dot(fragment, vec2(0.06711056, 0.00583715)))) - 0.5;
	vec3 sum = vec3(0.0);
	for (int i = 0; i < TAPS; i++) {
		sum += textureLod(picture, uv - stride * (float(i) + jitter), 0.0).rgb;
	}
	return sum / float(TAPS);
}
