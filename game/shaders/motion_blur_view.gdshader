// motion_blur.gdshader for a split-screen view: it reads the view's own picture, so nothing is copied.
shader_type canvas_item;

#include "res://shaders/inc/motion_blur.gdshaderinc"

void fragment() {
	if (blur > 0.0) {
		COLOR = vec4(sped(TEXTURE, UV, FRAGCOORD.xy), 1.0);
	}
}
