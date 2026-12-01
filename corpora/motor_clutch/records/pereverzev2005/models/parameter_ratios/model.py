# Ratios the text computes from Table 1: k0_1c/k0_1s and -x_1c/x_1s.


def run(inputs, settings):
    return {"rate_ratio": inputs["k1c"] / inputs["k1s"], "distance_ratio": -inputs["x1c"] / inputs["x1s"]}


def symbolic():
    import sympy as sp
    k1c, k1s, x1s = sp.symbols("k1c k1s x1s", positive=True)
    x1c = sp.Symbol("x1c", negative=True)
    return {"rate_ratio": k1c / k1s, "distance_ratio": -x1c / x1s}
