# beta0(mu) as printed on p. 6 (the unnumbered equation after Eq. 28):
#   beta0(mu) = (1/27) (2 mu^2 - 9 mu + 2 sqrt(mu^4 - 9 mu^3 + 27 mu^2 - 27))
# Returns None where the printed radicand is negative.
import math


def run(inputs, settings):
    mu = float(inputs["mu"])
    rad = mu ** 4 - 9.0 * mu ** 3 + 27.0 * mu ** 2 - 27.0
    if rad < 0.0:
        return {"beta0": None}
    return {"beta0": (2.0 * mu ** 2 - 9.0 * mu + 2.0 * math.sqrt(rad)) / 27.0}


def symbolic():
    import sympy as sp
    mu = sp.symbols("mu", positive=True)
    return {"beta0": (2 * mu ** 2 - 9 * mu + 2 * sp.sqrt(mu ** 4 - 9 * mu ** 3 + 27 * mu ** 2 - 27)) / 27}
