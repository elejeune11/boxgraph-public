# Eq. 8: alpha = -k0_1c x_1c / (k0_1s x_1s); Eq. 9: f_cr = kT/(x_1s - x_1c) ln(alpha).
# Units: x in angstrom (0.1 nm), kT in pN nm, f_cr in pN.
import math

KB = 1.380649e-2  # pN nm / K


def run(inputs, settings):
    kT = KB * inputs["T"]
    alpha = -inputs["k1c"] * inputs["x1c"] / (inputs["k1s"] * inputs["x1s"])
    fcr = kT / (0.1 * (inputs["x1s"] - inputs["x1c"])) * math.log(alpha)
    return {"alpha": alpha, "fcr": fcr}


def symbolic():
    import sympy as sp
    k1c, k1s, x1s, T = sp.symbols("k1c k1s x1s T", positive=True)
    x1c = sp.Symbol("x1c", negative=True)
    kT = sp.Rational(1380649, 10**8) * T
    alpha = -k1c * x1c / (k1s * x1s)
    return {"alpha": alpha, "fcr": 10 * kT / (x1s - x1c) * sp.log(alpha)}
