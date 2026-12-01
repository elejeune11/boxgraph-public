import math

from scipy.special import lambertw


def run(inputs, settings):
    vt, ron = inputs["vt"], inputs["ron"]
    # v/v_beta = r log r  ->  log r = W(v/v_beta), r = exp(W)
    logr = float(lambertw(vt).real)
    r = math.exp(logr)
    return {"F": ron * logr / (ron + r)}


def symbolic():
    import sympy as sp
    vt, ron = sp.symbols("vt ron", positive=True)
    logr = sp.LambertW(vt)
    return {"F": ron * logr / (ron + sp.exp(logr))}
