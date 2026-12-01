# Eq. 10 with alpha from Eq. 8. Only ratios of the distances enter, so their unit cancels.


def run(inputs, settings):
    k1c, x1c, k1s, x1s = inputs["k1c"], inputs["x1c"], inputs["k1s"], inputs["x1s"]
    alpha = -k1c * x1c / (k1s * x1s)
    eff = x1s * (k1s + k1c) / (k1c * (x1s - x1c)) * alpha ** (-x1c / (x1s - x1c))
    return {"eff": eff}


def symbolic():
    import sympy as sp
    k1c, k1s, x1s = sp.symbols("k1c k1s x1s", positive=True)
    x1c = sp.Symbol("x1c", negative=True)
    alpha = -k1c * x1c / (k1s * x1s)
    return {"eff": x1s * (k1s + k1c) / (k1c * (x1s - x1c)) * alpha ** (-x1c / (x1s - x1c))}
