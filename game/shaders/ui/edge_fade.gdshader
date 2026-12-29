// Whatever a control draws fades away towards its top and bottom edges (widgets/car_selector.gd).
shader_type canvas_item;

uniform float height = 200.0;
uniform float edge = 20.0; // how much of it, at either end, is fading

varying float down;

void vertex() {
	down = VERTEX.y;
}

void fragment() {
	COLOR.a *= clamp(min(down, height - down) / max(edge, 1.0), 0.0, 1.0);
}
