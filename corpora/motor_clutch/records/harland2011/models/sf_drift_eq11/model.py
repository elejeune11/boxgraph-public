# Eq. 11 with Lambda as printed in Eq. 8 (extra factor kbar, entering by its number in pN/nm; see sf_drift_eq10).
import math


def lam(inputs):
    C = 2.0 * math.pi * inputs["R"]
    ka, kd = inputs["ka"], inputs["kd0"]
    return inputs["F"] / 2.0 * (ka + kd) / inputs["Nac"] * (kd / ka) * 3.0 * inputs["kbar"] / C


def run(inputs, settings):
    return {"v": 1e3 * lam(inputs) * inputs["alpha"] * inputs["ell_mean"] / (2.0 * inputs["beta"] ** 2)}


def symbolic():
    import sympy as sp
    F, Nac, kbar, R, ka, kd0, alpha, beta, ell_mean = sp.symbols("F Nac kbar R ka kd0 alpha beta ell_mean", positive=True)
    lam = F / 2 * (ka + kd0) / Nac * (kd0 / ka) * 3 * kbar / (2 * sp.pi * R)
    return {"v": 1000 * lam * alpha * ell_mean / (2 * beta**2)}
