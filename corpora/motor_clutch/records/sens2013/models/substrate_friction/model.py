import math

from scipy.special import lambertw


def run(inputs, settings):
    x, a, b, ron = inputs["x"], inputs["a"], inputs["b"], inputs["ron"]
    W = float(lambertw(ron / math.e).real)
    vstar_t = ron * (1 + 1 / W)                 # Eq. 4, v*/v_beta
    v0t = a * vstar_t / b                       # imposed velocity on a rigid substrate
    v0pt = v0t * x / (1 + x)                    # v~0' = v~0 Ea/(k_b + Ea)
    logr = float(lambertw(v0pt).real)           # Eq. 2: v~ = r log r
    return {"F": ron * logr / (ron + math.exp(logr))}


def symbolic():
    import sympy as sp
    x, a, b, ron = sp.symbols("x a b ron", positive=True)
    W = sp.LambertW(ron / sp.E)
    v0pt = a * ron * (1 + 1 / W) / b * x / (1 + x)
    logr = sp.LambertW(v0pt)
    return {"F": ron * logr / (ron + sp.exp(logr))}
