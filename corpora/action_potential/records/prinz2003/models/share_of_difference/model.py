def run(inputs, settings):
    return {"pct": 100.0 * (inputs["a"] - inputs["b"]) / inputs["whole"]}


def symbolic():
    import sympy as sp
    a, b, whole = sp.symbols("a b whole", positive=True)
    return {"pct": 100 * (a - b) / whole}
