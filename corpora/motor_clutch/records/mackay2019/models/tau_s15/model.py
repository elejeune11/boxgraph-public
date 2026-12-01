import math


def run(inputs, settings):
    f = inputs["f"]
    return {"tau": 1.0 / (inputs["p_dec"] * math.exp(-inputs["c"] * f) + inputs["p_grow"] * math.exp(inputs["d"] * f))}


def symbolic():
    import sympy as sp
    p_dec, c, p_grow, d, f = sp.symbols("p_dec c p_grow d f", positive=True)
    return {"tau": 1 / (p_dec * sp.exp(-c * f) + p_grow * sp.exp(d * f))}
