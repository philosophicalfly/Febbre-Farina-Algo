"""Mathematics with the same bits on every machine: an online race is drawn from its seed by every player's game.

IEEE 754 fixes the results of + - * / and sqrt, and of nothing else: sin, pow and their like differ in the last bit
from one system to the next, and matrix products, np.interp and the dice's uniform() by how a processor fuses a
multiplication into an addition. Here everything is made of the exact ones (after fdlibm). The modules a track is
drawn by use these and never the library's: tests/tools/test_exact.py keeps watch."""
import math

import numpy as np

PI_2, PI_2_TAIL = 1.57079632673412561417e+00, 6.07710050650619224932e-11  # pi / 2: its first 33 bits, and the rest
SIN = (1.58969099521155010221e-10, -2.50507602534068634195e-08, 2.75573137070700676789e-06, -1.98412698298579493134e-04,
       8.33333333332248946124e-03, -1.66666666666666324348e-01)
COS = (-1.13596475577881948265e-11, 2.08757232129817482790e-09, -2.75573143513906633035e-07, 2.48015872894767294178e-05,
       -1.38888888888741095749e-03, 4.16666666666666019037e-02)
ATAN = (1.62858201153657823623e-02, -3.65315727442169155270e-02, 4.97687799461593236017e-02, -5.83357013379057348645e-02,
        6.66107313738753120669e-02, -7.69187620504482999495e-02, 9.09088713343650656196e-02, -1.11111104054623557880e-01,
        1.42857142725034663711e-01, -1.99999999998764832476e-01, 3.33333333333329318027e-01)
LOG = (1.479819860511658591e-01, 1.531383769920937332e-01, 1.818357216161805012e-01, 2.222219843214978396e-01,
       2.857142874366239149e-01, 3.999999999940941908e-01, 6.666666666666735130e-01)
EXP = (4.13813679705723846039e-08, -1.65339022054652515390e-06, 6.61375632143793436117e-05, -2.77777777770155933842e-03,
       1.66666666666666019037e-01)
LN2, LN2_TAIL = 6.93147180369123816490e-01, 1.90821492927058770002e-10


def _poly(x, factors):
    out = factors[0]
    for c in factors[1:]:
        out = out * x + c
    return out


def _wave(x, quarter):
    """sin of `x` and `quarter` right angles more."""
    many = isinstance(x, np.ndarray)
    x = x.astype(float) if many else float(x)
    n = np.rint(x * (2 / math.pi)) if many else float(round(x * (2 / math.pi)))
    r = (x - n * PI_2) - n * PI_2_TAIL
    z = r * r
    s = r + r * z * _poly(z, SIN)
    c = 1.0 - 0.5 * z + z * z * _poly(z, COS)
    turn = (n.astype(np.int64) if many else int(n)) + quarter & 3
    if many:
        out = np.where(turn & 1, c, s)
        return np.where(turn & 2, -out, out)
    out = c if turn & 1 else s
    return -out if turn & 2 else out


def sin(x):
    return _wave(x, 0)


def cos(x):
    return _wave(x, 1)


def _atan(x):
    """Of 0 <= x <= 1."""
    bent = x > 0.4142135623730950
    if isinstance(x, np.ndarray):
        r = np.where(bent, (x - 1.0) / (x + 1.0), x)
        return np.where(bent, math.pi / 4, 0.0) + (r - r * (r * r) * _poly(r * r, ATAN))
    r = (x - 1.0) / (x + 1.0) if bent else x
    return (math.pi / 4 if bent else 0.0) + (r - r * (r * r) * _poly(r * r, ATAN))


def atan2(y, x):
    if isinstance(y, np.ndarray) or isinstance(x, np.ndarray):
        y, x = np.broadcast_arrays(np.asarray(y, float), np.asarray(x, float))
        high, wide = np.abs(y), np.abs(x)
        most = np.maximum(high, wide)
        a = _atan(np.minimum(high, wide) / np.where(most > 0, most, 1.0))
        a = np.where(high > wide, math.pi / 2 - a, a)
        return np.copysign(np.where(np.signbit(x), math.pi - a, a), y)
    y, x = float(y), float(x)
    high, wide = abs(y), abs(x)
    a = _atan(min(high, wide) / (max(high, wide) or 1.0))
    a = math.pi / 2 - a if high > wide else a
    return math.copysign(math.pi - a if math.copysign(1.0, x) < 0 else a, y)


def acos(x):
    return atan2(math.sqrt((1.0 - x) * (1.0 + x)), x)


def hypot(x, y):
    d = x * x + y * y
    return np.sqrt(d) if isinstance(d, np.ndarray) else math.sqrt(d)


def log(x):
    """Of x > 0."""
    m, e = np.frexp(np.asarray(x, float))
    low = m < 0.7071067811865476
    m, e = np.where(low, m * 2.0, m), e - low
    f = m - 1.0
    s = f / (2.0 + f)
    z = s * s
    half = 0.5 * f * f
    return e * LN2 - ((half - (s * (half + z * _poly(z, LOG)) + e * LN2_TAIL)) - f)


def exp(x):
    x = np.asarray(x, float)
    n = np.rint(x / math.log(2))
    high, low = x - n * LN2, n * LN2_TAIL
    r = high - low
    c = r - r * r * _poly(r * r, EXP)
    return np.ldexp(1.0 - ((low - r * c / (2.0 - c)) - high), n.astype(int))


def power(x, y):
    """Of x >= 0, y > 0."""
    x = np.asarray(x, float)
    out = np.where(x > 0, exp(y * log(np.where(x > 0, x, 1.0))), 0.0)
    return out if out.ndim else float(out)


def dot(a, b):
    """a @ b."""
    a, b = np.asarray(a), np.asarray(b)
    if b.ndim == 1:
        return (a * b).sum(-1)
    return sum(a[..., k, None] * b[k] for k in range(len(b)))


def norm(v, axis=None, keepdims=False):
    return np.sqrt((v * v).sum(axis, keepdims=keepdims))


def interp(x, xp, fp):
    """np.interp."""
    x, xp, fp = np.asarray(x, float), np.asarray(xp, float), np.asarray(fp, float)
    k = np.clip(np.searchsorted(xp, x, side="right") - 1, 0, len(xp) - 2)
    wide = xp[k + 1] - xp[k]
    share = np.clip((x - xp[k]) / np.where(wide > 0, wide, 1.0), 0.0, 1.0)
    return np.where(x >= xp[-1], fp[-1], fp[k] + share * (fp[k + 1] - fp[k]))


def smoothed(values, width):
    """The mean of every `width` neighbours, where all of them are there."""
    return sum(values[k:len(values) - width + 1 + k] for k in range(width)) / width


class Rng(np.random.Generator):
    """numpy's dice; of their real numbers only random() is exact as it comes."""

    def __init__(self, seed):
        super().__init__(np.random.PCG64(seed))

    def uniform(self, low=0.0, high=1.0, size=None):
        return low + (high - low) * self.random(size)
