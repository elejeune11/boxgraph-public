import math


def run(inputs, settings):
    ku = inputs["ku0"] * math.exp(inputs["gamma"] * inputs["f"])
    return {"ku": ku, "tau": 1.0 / ku}


def symbolic():
    import sympy as sp
    ku0, gamma, f = sp.symbols("ku0 gamma f", positive=True)
    ku = ku0 * sp.exp(gamma * f)
    return {"ku": ku, "tau": 1 / ku}
