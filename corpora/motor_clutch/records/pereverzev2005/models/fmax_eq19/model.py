# Eq. 19: f_max = (kT/x_1s) ln[x_1s r / (k0_1s kT)]; x in angstrom (0.1 nm), kT in pN nm, r in pN/s.
import math

KB = 1.380649e-2  # pN nm / K


def run(inputs, settings):
    kT = KB * inputs["T"]
    x = 0.1 * inputs["x1s"]
    return {"fmax": kT / x * math.log(x * inputs["r"] / (inputs["k1s"] * kT))}


def symbolic():
    import sympy as sp
    r, k1s, x1s, T = sp.symbols("r k1s x1s T", positive=True)
    kT = sp.Rational(1380649, 10**8) * T
    x = x1s / 10
    return {"fmax": kT / x * sp.log(x * r / (k1s * kT))}
