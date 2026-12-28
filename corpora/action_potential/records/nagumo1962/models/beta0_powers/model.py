# beta0(mu) with the powers of mu that the discriminant of Eq. 28 gives (a corrected variant of
# beta0_printed, which is kept as printed):
#   beta0(mu) = (1/27) (2 mu^3 - 9 mu + 2 sqrt(mu^6 - 9 mu^4 + 27 mu^2 - 27))
# Returns None where the radicand is negative.
import math


def run(inputs, settings):
    mu = float(inputs["mu"])
    rad = mu ** 6 - 9.0 * mu ** 4 + 27.0 * mu ** 2 - 27.0
    if rad < 0.0:
        return {"beta0": None}
    return {"beta0": (2.0 * mu ** 3 - 9.0 * mu + 2.0 * math.sqrt(rad)) / 27.0}


def symbolic():
    import sympy as sp
    mu = sp.symbols("mu", positive=True)
    return {"beta0": (2 * mu ** 3 - 9 * mu + 2 * sp.sqrt(mu ** 6 - 9 * mu ** 4 + 27 * mu ** 2 - 27)) / 27}
