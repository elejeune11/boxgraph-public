# F = kappa / (k0d + ka exp(-1/(4 beta))) * ka (2 beta + 1) / (k0d 2 beta) * v
# pN/nm * (1/s)/(1/s) / (1/s) * nm/s = pN.
import math


def run(inputs, settings):
    kappa, ka, k0d, v, beta = (inputs[k] for k in ("kappa", "ka", "k0d", "v", "beta"))
    coef_rate = (2.0 * beta + 1.0) / (2.0 * beta)
    coef_ka = math.exp(-1.0 / (4.0 * beta))
    F = kappa / (k0d + ka * coef_ka) * ka * coef_rate / k0d * v
    return {"F": F, "coef_rate": coef_rate, "coef_ka": coef_ka}


def symbolic():
    import sympy as sp
    kappa, ka, k0d, v, beta = sp.symbols("kappa ka k0d v beta", positive=True)
    coef_rate = (2 * beta + 1) / (2 * beta)
    coef_ka = sp.exp(-1 / (4 * beta))
    return {"F": kappa / (k0d + ka * coef_ka) * ka * coef_rate / k0d * v,
            "coef_rate": coef_rate, "coef_ka": coef_ka}
