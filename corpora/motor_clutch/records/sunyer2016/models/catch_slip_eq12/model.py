# Eq. 12 (SI p. 13): k = exp(phi_c - phi) + exp(phi - phi_s), phi = F/F*; read as a rate in 1/s.
import math


def run(inputs, settings):
    phi = inputs["F"] / inputs["Fstar"]
    k = math.exp(inputs["phi_c"] - phi) + math.exp(phi - inputs["phi_s"])
    return {"k_ub": k, "tau": 1.0 / k}


def symbolic():
    import sympy as sp
    F, Fstar, phi_c, phi_s = sp.symbols("F Fstar phi_c phi_s", positive=True)
    phi = F / Fstar
    k = sp.exp(phi_c - phi) + sp.exp(phi - phi_s)
    return {"k_ub": k, "tau": 1 / k}
