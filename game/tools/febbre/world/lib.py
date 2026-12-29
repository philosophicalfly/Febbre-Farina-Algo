"""Every maker of models by name, and `build`, which turns a recipe's spec into one mesh. The makers
live in a file for each family; sizes are metres, colours are sRGB hex."""
import animals  # noqa: F401  (each import registers its makers)
import buildings  # noqa: F401
import landmarks  # noqa: F401
import monuments  # noqa: F401
import plants  # noqa: F401
import rocks  # noqa: F401
import settings  # noqa: F401
import showpieces  # noqa: F401
import structures  # noqa: F401
import things  # noqa: F401
import waters  # noqa: F401
from kit import BUILDERS, Mesh, tone

TINTED = ("wall", "colour", "leaf", "hull")


def _primitive(name):
    def make(**params):
        return getattr(Mesh(), name)(**params)
    BUILDERS[name] = make


for _name in ("box", "rod", "cyl", "rings", "ball", "quad", "roof", "plate", "tube", "dome"):  # for pieces of a list
    _primitive(_name)


def build(spec):
    """A mesh from a spec: (maker, {params}), or a list of such, each with an optional `at` and `yaw`."""
    if isinstance(spec, tuple):
        return BUILDERS[spec[0]](**spec[1])
    m = Mesh()
    for name, params in spec:
        p = dict(params)
        m.add(BUILDERS[name](**{k: v for k, v in p.items() if k not in ("at", "yaw")}), p.get("at", (0, 0, 0)), p.get("yaw", 0.0))
    return m


def variant(spec, k):
    """Another one of the same kind: k = 0 is the spec itself."""
    if not k:
        return spec
    if not isinstance(spec, tuple):
        return [variant(part, k) for part in spec]
    name, params = spec
    params = dict(params)
    if "seed" in BUILDERS[name].__code__.co_varnames:
        params["seed"] = params.get("seed", 1) + 101 * k
    for key in TINTED:
        if key in params:
            params[key] = tone(params[key], (0.88, 1.1)[k % 2])
    return name, params
