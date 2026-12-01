import math


def run(inputs, settings):
    i = inputs
    e12 = math.exp(i["gamma12"] * i["f"])
    ku = (i["Phi"] * i["k1"] * math.exp(-i["gamma1"] * i["f"]) + e12 * i["k2"] * math.exp(i["gamma2"] * i["f"])) / (
        i["Phi"] + e12)
    return {"ku": ku, "tau": 1.0 / ku}


def symbolic():
    import sympy as sp
    Phi, k1, gamma1, gamma12, k2, gamma2, f = sp.symbols("Phi k1 gamma1 gamma12 k2 gamma2 f", positive=True)
    e12 = sp.exp(gamma12 * f)
    ku = (Phi * k1 * sp.exp(-gamma1 * f) + e12 * k2 * sp.exp(gamma2 * f)) / (Phi + e12)
    return {"ku": ku, "tau": 1 / ku}
