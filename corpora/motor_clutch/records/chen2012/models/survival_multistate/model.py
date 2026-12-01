import math


def run(inputs, settings):
    s = sum(inputs[f"w{i}"] * math.exp(-inputs[f"k{i}"] * inputs["t"]) for i in (1, 2, 3))
    return {"ln_sf": math.log(s), "rupture_probability": 1.0 - s}


def symbolic():
    import sympy as sp
    w1, w2, w3, k1, k2, k3, t = sp.symbols("w1 w2 w3 k1 k2 k3 t", positive=True)
    s = w1 * sp.exp(-k1 * t) + w2 * sp.exp(-k2 * t) + w3 * sp.exp(-k3 * t)
    return {"ln_sf": sp.log(s), "rupture_probability": 1 - s}
