// The flat, dark, see-through panel of every menu card. Drawn by widgets/paper_card.gd over a rect with
// room for the lean.
shader_type canvas_item;
render_mode blend_mix;

#include "res://shaders/ui/ui_common.gdshaderinc"

uniform vec2 card_size = vec2(400.0, 300.0);
uniform float radius = 26.0;
// sideways lean per pixel of height: cards are parallelograms when small, upright when big
uniform float lean = 0.0;
uniform float reveal = 1.0;
uniform float reveal_angle = 0.35;

// the one panel colour of the game (UITheme.PANEL)
const vec3 PANEL = vec3(0.055);
const float PANEL_ALPHA = 0.9;

varying vec2 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	vec2 half_size = card_size * 0.5;
	vec2 p = local - half_size;
	// the Coupé cut: top left and bottom right rounded, the other two sharp
	vec2 q = vec2(p.x + p.y * lean, p.y);
	float corner = q.x * q.y * (lean < 0.0 ? -1.0 : 1.0) > 0.0 ? radius : 2.0;
	float d = ui_sd_round_box(q, half_size, corner);
	float inside = clamp(0.5 - d, 0.0, 1.0);

	// Brush reveal: a ragged diagonal front that washes the card in.
	float u = (local.x + local.y * reveal_angle) / (card_size.x + card_size.y * reveal_angle);
	u += (ui_fbm(local * 0.02) - 0.5) * 0.12;
	float m = smoothstep(u - 0.04, u + 0.01, reveal * 1.15 - 0.05);

	COLOR = vec4(PANEL, inside * PANEL_ALPHA * m * COLOR.a);
}
