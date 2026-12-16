def run(inputs, settings):
    return {"scale": 1.0 / inputs["fraction"]}


def symbolic():
    import sympy as sp
    f = sp.symbols("fraction", positive=True)
    return {"scale": 1 / f}
