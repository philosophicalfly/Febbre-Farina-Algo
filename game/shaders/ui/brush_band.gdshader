// The highlight band behind a focused item or a headline, in the Coupé cut: a leaning panel with
// the acute corners sharp and the obtuse ones rounded. progress 0 -> 1 wipes it in from the left,
// fade_out 0 -> 1 fades it away.
shader_type canvas_item;

#include "res://shaders/ui/ui_common.gdshaderinc"

uniform vec4 paint : source_color = vec4(0.91, 0.318, 0.486, 1.0);
uniform float progress = 1.0;
uniform float fade_out = 0.0;
uniform float seed = 1.0;
uniform vec2 rect_size = vec2(800.0, 120.0);
uniform float taper = 0.35; // kept for the callers; the shape no longer thins

void fragment() {
	float lean = 0.26; // UITheme.LEAN
	vec2 half_size = vec2(rect_size.x - rect_size.y * lean, rect_size.y * 0.9) * 0.5;
	vec2 p = UV * rect_size - rect_size * 0.5;
	vec2 q = vec2(p.x + p.y * lean, p.y);
	float round_px = min(22.0, half_size.y);
	float corner = q.x * q.y > 0.0 ? round_px : 2.0;
	float d = ui_sd_round_box(q, half_size, corner);
	float wipe = clamp((progress * 1.06 - (q.x + half_size.x) / (2.0 * half_size.x)) * half_size.x * 2.0, 0.0, 1.0);
	COLOR = vec4(paint.rgb, paint.a * clamp(0.5 - d, 0.0, 1.0) * wipe * (1.0 - fade_out) * COLOR.a);
}
