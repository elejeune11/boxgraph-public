# Eq. 18: tau_2(f) = 3/2 tau(f/2), tau from Eq. 6 (f in pN, x in angstrom, kT in pN nm).
import math

KB = 1.380649e-2  # pN nm / K


def _tau(f, k1c, x1c, k1s, x1s, T):
    kT = KB * T
    return 1.0 / (k1c * math.exp(0.1 * x1c * f / kT) + k1s * math.exp(0.1 * x1s * f / kT))


def run(inputs, settings):
    p = (inputs["k1c"], inputs["x1c"], inputs["k1s"], inputs["x1s"], inputs["T"])
    return {"tau2": 1.5 * _tau(inputs["f"] / 2.0, *p)}


def symbolic():
    import sympy as sp
    f, k1c, k1s, x1s, T = sp.symbols("f k1c k1s x1s T", positive=True)
    x1c = sp.Symbol("x1c", negative=True)
    kT = sp.Rational(1380649, 10**8) * T
    h = f / 2
    tau = 1 / (k1c * sp.exp(x1c * h / (10 * kT)) + k1s * sp.exp(x1s * h / (10 * kT)))
    return {"tau2": sp.Rational(3, 2) * tau}
