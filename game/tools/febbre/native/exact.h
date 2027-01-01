/* sin, cos, atan2, acos and log with the same bits on every machine: exact.py says why, and does the very same steps. */
#ifndef EXACT_H
#define EXACT_H
#include <math.h>

static double exact_poly(double x, const double *factors, int n) {
    double out = factors[0];
    for (int i = 1; i < n; i++) out = out * x + factors[i];
    return out;
}

static double exact_wave(double x, int quarter) {
    static const double s_[] = {1.58969099521155010221e-10, -2.50507602534068634195e-08, 2.75573137070700676789e-06,
                                -1.98412698298579493134e-04, 8.33333333332248946124e-03, -1.66666666666666324348e-01},
                        c_[] = {-1.13596475577881948265e-11, 2.08757232129817482790e-09, -2.75573143513906633035e-07,
                                2.48015872894767294178e-05, -1.38888888888741095749e-03, 4.16666666666666019037e-02};
    double n = nearbyint(x * (2 / 3.14159265358979323846));
    double r = (x - n * 1.57079632673412561417e+00) - n * 6.07710050650619224932e-11, z = r * r;
    int turn = ((int)n + quarter) & 3;
    double out = turn & 1 ? 1.0 - 0.5 * z + z * z * exact_poly(z, c_, 6) : r + r * z * exact_poly(z, s_, 6);
    return turn & 2 ? -out : out;
}

static double exact_sin(double x) { return exact_wave(x, 0); }
static double exact_cos(double x) { return exact_wave(x, 1); }

static double exact_atan2(double y, double x) {
    static const double a_[] = {1.62858201153657823623e-02, -3.65315727442169155270e-02, 4.97687799461593236017e-02, -5.83357013379057348645e-02,
                                6.66107313738753120669e-02, -7.69187620504482999495e-02, 9.09088713343650656196e-02, -1.11111104054623557880e-01,
                                1.42857142725034663711e-01, -1.99999999998764832476e-01, 3.33333333333329318027e-01};
    const double pi = 3.14159265358979323846;
    double high = fabs(y), wide = fabs(x), most = high > wide ? high : wide;
    double t = (high > wide ? wide : high) / (most > 0 ? most : 1.0);
    int bent = t > 0.4142135623730950;
    double r = bent ? (t - 1.0) / (t + 1.0) : t;
    double a = (bent ? pi / 4 : 0.0) + (r - r * (r * r) * exact_poly(r * r, a_, 11));
    if (high > wide) a = pi / 2 - a;
    return copysign(signbit(x) ? pi - a : a, y);
}

static double exact_acos(double x) { return exact_atan2(sqrt((1.0 - x) * (1.0 + x)), x); }

static double exact_log(double x) {
    static const double l_[] = {1.479819860511658591e-01, 1.531383769920937332e-01, 1.818357216161805012e-01, 2.222219843214978396e-01,
                                2.857142874366239149e-01, 3.999999999940941908e-01, 6.666666666666735130e-01};
    int e;
    double m = frexp(x, &e);
    if (m < 0.7071067811865476) m *= 2.0, e--;
    double f = m - 1.0, s = f / (2.0 + f), z = s * s, half = 0.5 * f * f;
    return e * 6.93147180369123816490e-01 - ((half - (s * (half + z * exact_poly(z, l_, 7)) + e * 1.90821492927058770002e-10)) - f);
}

#endif
