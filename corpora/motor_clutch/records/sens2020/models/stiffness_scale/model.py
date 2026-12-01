def run(inputs, settings):
    return {"scale": inputs["a0"] * inputs["koff0"] * inputs["L"] * 1e-6}


def symbolic():
    import sympy as sp
    a0, koff0, L = sp.symbols("a0 koff0 L", positive=True)
    return {"scale": a0 * koff0 * L * sp.Float(1e-6)}
