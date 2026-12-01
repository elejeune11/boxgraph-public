# (b/a - 1) in percent.


def run(inputs, settings):
    return {"increase": (inputs["b"] / inputs["a"] - 1.0) * 100.0}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("a b", positive=True)
    return {"increase": (b / a - 1) * 100}
