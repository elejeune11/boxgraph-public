# Eq. 6: 1/tau(f) = k0_1c exp(x_1c f/kT) + k0_1s exp(x_1s f/kT).
# Units: f in pN, x in angstrom (1 A = 0.1 nm), kT = kB T in pN nm (kB = 1.380649e-2 pN nm/K).
import math

KB = 1.380649e-2  # pN nm / K


def run(inputs, settings):
    kT = KB * inputs["T"]
    f = inputs["f"]
    inv = (inputs["k1c"] * math.exp(0.1 * inputs["x1c"] * f / kT)
           + inputs["k1s"] * math.exp(0.1 * inputs["x1s"] * f / kT))
    return {"inv_tau": inv, "tau": 1.0 / inv}


def symbolic():
    import sympy as sp
    f, k1c, k1s, x1s, T = sp.symbols("f k1c k1s x1s T", positive=True)
    x1c = sp.Symbol("x1c", negative=True)
    kT = sp.Rational(1380649, 10**8) * T
    inv = k1c * sp.exp(x1c * f / (10 * kT)) + k1s * sp.exp(x1s * f / (10 * kT))
    return {"inv_tau": inv, "tau": 1 / inv}
