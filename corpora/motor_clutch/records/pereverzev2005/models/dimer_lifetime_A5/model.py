# Eq. A5: tau_2(f) = [tau(f/2) + 2 tau(f1)]/2 with f1 = phi f; tau from Eq. 6.
import math

KB = 1.380649e-2  # pN nm / K


def _tau(f, k1c, x1c, k1s, x1s, T):
    kT = KB * T
    return 1.0 / (k1c * math.exp(0.1 * x1c * f / kT) + k1s * math.exp(0.1 * x1s * f / kT))


def run(inputs, settings):
    p = (inputs["k1c"], inputs["x1c"], inputs["k1s"], inputs["x1s"], inputs["T"])
    f = inputs["f"]
    return {"tau2": 0.5 * (_tau(f / 2.0, *p) + 2.0 * _tau(inputs["phi"] * f, *p))}


def symbolic():
    import sympy as sp
    f, phi, k1c, k1s, x1s, T = sp.symbols("f phi k1c k1s x1s T", positive=True)
    x1c = sp.Symbol("x1c", negative=True)
    kT = sp.Rational(1380649, 10**8) * T

    def tau(g):
        return 1 / (k1c * sp.exp(x1c * g / (10 * kT)) + k1s * sp.exp(x1s * g / (10 * kT)))

    return {"tau2": (tau(f / 2) + 2 * tau(phi * f)) / 2}
