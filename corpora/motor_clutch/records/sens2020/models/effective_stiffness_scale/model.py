def run(inputs, settings):
    return {"scale": inputs["a0"] * inputs["koff0"]}


def symbolic():
    import sympy as sp
    a0, koff0 = sp.symbols("a0 koff0", positive=True)
    return {"scale": a0 * koff0}
