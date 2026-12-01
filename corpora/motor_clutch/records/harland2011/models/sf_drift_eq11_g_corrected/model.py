# Eq. 11 with alpha / beta^2 taken as one input g (the abscissa of Fig. 4, bottom), Lambda without kbar:
# (F/2)((ka + kd0)/Nac)(kd0/ka)(3/C) in pN/(nm s) = kPa um/s; result in um/s.
import math


def lam(inputs):
    C = 2.0 * math.pi * inputs["R"]
    ka, kd = inputs["ka"], inputs["kd0"]
    return inputs["F"] / 2.0 * (ka + kd) / inputs["Nac"] * (kd / ka) * 3.0 / C


def run(inputs, settings):
    return {"v": 1e3 * lam(inputs) * inputs["g"] * inputs["ell_mean"] / 2.0}


def symbolic():
    import sympy as sp
    F, Nac, kbar, R, ka, kd0, g, ell_mean = sp.symbols("F Nac kbar R ka kd0 g ell_mean", positive=True)
    lam = F / 2 * (ka + kd0) / Nac * (kd0 / ka) * 3 / (2 * sp.pi * R)
    return {"v": 1000 * lam * g * ell_mean / 2}
