// The turning wheels of a car merged into one mesh (ai/pace_bot.gd). A vertex of a wheel carries the
// wheel's hub in CUSTOM0.xyz and in .w 1 for a rear wheel, 2 for a front one, which also steers.

instance uniform vec2 wheels; // how far they have rolled and are steered (radians)

vec3 rolled(vec3 point, vec4 hub) {
	if (hub.w < 0.5) {
		return point;
	}
	vec3 arm = point - hub.xyz;
	float s = sin(wheels.x);
	float c = cos(wheels.x);
	arm.yz = vec2(arm.y * c + arm.z * s, arm.z * c - arm.y * s);
	if (hub.w > 1.5) {
		s = sin(wheels.y);
		c = cos(wheels.y);
		arm.xz = vec2(arm.x * c - arm.z * s, arm.x * s + arm.z * c);
	}
	return hub.xyz + arm;
}
