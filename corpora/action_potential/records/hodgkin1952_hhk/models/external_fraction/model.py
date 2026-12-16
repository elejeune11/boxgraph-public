def run(inputs, settings):
    c, d = inputs["c"], inputs["d"]
    return {"f": 100.0 * ((1.0 - d) * (1.0 + c) - 1.0) / c}


def symbolic():
    import sympy as sp
    c, d = sp.symbols("c d", positive=True)
    return {"f": 100 * ((1 - d) * (1 + c) - 1) / c}
