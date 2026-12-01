def run(inputs, settings):
    return {"ratio": inputs["a"] ** 2 / inputs["b"] ** 2}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("a b", positive=True)
    return {"ratio": a**2 / b**2}
