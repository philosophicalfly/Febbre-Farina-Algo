// The blur of speed over the whole window (post_fx.gd shows it only above 160 km/h).
shader_type canvas_item;

#include "res://shaders/inc/motion_blur.gdshaderinc"

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;

void fragment() {
	COLOR = vec4(sped(screen, SCREEN_UV, FRAGCOORD.xy), 1.0);
}
