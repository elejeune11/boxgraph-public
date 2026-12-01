import math


def k_eff(k1, inv_toff, fbeta, f12, fcross, f):
    """[k1 Phi_o + k2(f) exp(f/f12)] / [exp(f/f12) + Phi_o], written with exp((f - fcross)/f12) to stay finite."""
    w = math.exp((f - fcross) / f12)  # exp(f/f12)/Phi_o
    k2 = inv_toff * math.exp(f / fbeta)
    return (k1 + k2 * w) / (w + 1.0)


def run(inputs, settings):
    k = k_eff(inputs["k1"], inputs["inv_toff"], inputs["fbeta"], inputs["f12"], inputs["fcross"], inputs["f"])
    return {"k": k, "tau": 1.0 / k}


def symbolic():
    import sympy as sp
    k1, inv_toff, fbeta, f12, fcross, f = sp.symbols("k1 inv_toff fbeta f12 fcross f", positive=True)
    phi = sp.exp(fcross / f12)
    k = (k1 * phi + inv_toff * sp.exp(f / fbeta) * sp.exp(f / f12)) / (sp.exp(f / f12) + phi)
    return {"k": k, "tau": 1 / k}
