def run(inputs, settings):
    return {"pct": 100.0 * (inputs["k1"] + inputs["k2"]) / inputs["n"]}


def symbolic():
    import sympy as sp
    k1, k2, n = sp.symbols("k1 k2 n", positive=True)
    return {"pct": 100 * (k1 + k2) / n}
