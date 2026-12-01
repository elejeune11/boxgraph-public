# Slope of Eq. 11: Lambda <l> / 2. Lambda in pN/(nm s) is numerically kPa um/s, so Lambda [*] <l> [um] / 2
# is in kPa um^2/s. The printed Lambda (Eq. 8) has an extra kbar, entering by its number in pN/nm.
import math


def lam(inputs):
    C = 2.0 * math.pi * inputs["R"]
    ka, kd = inputs["ka"], inputs["kd0"]
    return inputs["F"] / 2.0 * (ka + kd) / inputs["Nac"] * (kd / ka) * 3.0 * inputs["kbar"] / C


def run(inputs, settings):
    return {"s": lam(inputs) * inputs["ell_mean"] / 2.0}


def symbolic():
    import sympy as sp
    F, Nac, kbar, R, ka, kd0, ell_mean = sp.symbols("F Nac kbar R ka kd0 ell_mean", positive=True)
    return {"s": F / 2 * (ka + kd0) / Nac * (kd0 / ka) * 3 * kbar / (2 * sp.pi * R) * ell_mean / 2}
