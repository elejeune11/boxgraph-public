import math


def run(inputs, settings):
    i = inputs
    ku = i["ku1"] * math.exp(-i["gamma1"] * i["f"]) + i["ku2"] * math.exp(i["gamma2"] * i["f"])
    return {"ku": ku, "tau": 1.0 / ku}


def symbolic():
    import sympy as sp
    ku1, gamma1, ku2, gamma2, f = sp.symbols("ku1 gamma1 ku2 gamma2 f", positive=True)
    ku = ku1 * sp.exp(-gamma1 * f) + ku2 * sp.exp(gamma2 * f)
    return {"ku": ku, "tau": 1 / ku}
