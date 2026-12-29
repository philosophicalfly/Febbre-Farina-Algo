// A car upside down in the ice it stands on (fx/car_mirror.gd). A true planar mirror without a second
// picture: every point of the car is flipped through the road's plane and slid along the eye's line back
// up onto that plane. It covers the same pixel there, but lies on the ice, so whatever stands on the road
// hides it as it should. All in view space: the eye is the origin.

uniform vec3 ground; // a point of the road under the car
uniform vec3 ground_up = vec3(0.0, 1.0, 0.0);

const float LIFT = 0.004; // held off the road, as a share of the way to the eye
const float SORT = 0.05; // the nearer parts a little more, for the depth test to sort them

// Out: `high`, metres above the road of the point mirrored.
vec3 onto_ice(vec3 point, mat4 view, out float high) {
	vec3 up = mat3(view) * ground_up;
	vec3 road = (view * vec4(ground, 1.0)).xyz;
	high = max(dot(point - road, up), 0.0);
	vec3 under = point - 2.0 * high * up;
	float eye_high = max(-dot(road, up), 0.05);
	float share = eye_high / (eye_high + high); // of the way to `under`, where the line meets the road
	// one over the depth comes out as (1 + LIFT) / road's + SORT / under's: straight across a triangle on
	// screen, so the order is right at every pixel
	return under * share / (1.0 + LIFT + SORT * share);
}
