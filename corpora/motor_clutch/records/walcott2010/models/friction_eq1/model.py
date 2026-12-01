# Eq. 1 / Eq. S2: F = kappa * ka / (k0d (k0d + ka)) * v.  pN/nm * nm/s * (1/s)/(1/s^2) = pN.


def run(inputs, settings):
    kappa, ka, k0d, v = inputs["kappa"], inputs["ka"], inputs["k0d"], inputs["v"]
    return {"F": kappa * ka / (k0d * (k0d + ka)) * v}


def symbolic():
    import sympy as sp
    kappa, ka, k0d, v = sp.symbols("kappa ka k0d v", positive=True)
    return {"F": kappa * ka / (k0d * (k0d + ka)) * v}
