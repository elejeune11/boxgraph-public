import math


def run(inputs, settings):
    phi = inputs["f"] / inputs["fstar"]
    k = math.exp(-(phi - inputs["phi_c"])) + math.exp(phi - inputs["phi_s"])   # Eq. 2
    return {"tau": 1.0 / (inputs["k0"] * k)}


def symbolic():
    import sympy as sp
    f, fstar, phi_c, phi_s, k0 = sp.symbols("f fstar phi_c phi_s k0", positive=True)
    phi = f / fstar
    return {"tau": 1 / (k0 * (sp.exp(-(phi - phi_c)) + sp.exp(phi - phi_s)))}
