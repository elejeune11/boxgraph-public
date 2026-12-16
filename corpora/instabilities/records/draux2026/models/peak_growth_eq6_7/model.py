# Eqs. 6-7 rescaled with the Fig. 2 units: F-bar = 3 k0^2 - k0^-2 solved for k0 (positive root of
# 3 u^2 - F u - 1 = 0 in u = k0^2), then sigma-bar0 = 2 (k0^3 - 1/k0) (Eq. 7 times 2 mu/(B kS^3)).
import math


def run(inputs, settings):
    F = inputs["F"]
    u = (F + math.sqrt(F * F + 12.0)) / 6.0
    k0 = math.sqrt(u)
    return {"k0": k0, "sigma0": 2.0 * (k0 ** 3 - 1.0 / k0)}


def symbolic():
    import sympy as sp
    F = sp.symbols("F", positive=True)
    k0 = sp.sqrt((F + sp.sqrt(F ** 2 + 12)) / 6)
    return {"k0": k0, "sigma0": 2 * (k0 ** 3 - 1 / k0)}
