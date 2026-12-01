import math

from scipy.special import lambertw


def run(inputs, settings):
    v0t, ron = inputs["v0t"], inputs["ron"]
    # stationary point of Eq. 7: v = v0, so Eq. 2 at v~ = v0/v_beta; v0/v_beta = r0 log r0
    logr = float(lambertw(v0t).real)
    return {"F": ron * logr / (ron + math.exp(logr))}


def symbolic():
    import sympy as sp
    v0t, ron = sp.symbols("v0t ron", positive=True)
    logr = sp.LambertW(v0t)
    return {"F": ron * logr / (ron + sp.exp(logr))}
