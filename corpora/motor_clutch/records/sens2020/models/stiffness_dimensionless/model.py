def run(inputs, settings):
    return {"kbar": inputs["k"] / (inputs["L"] * 1e-6 * inputs["a0"] * inputs["koff0"])}


def symbolic():
    import sympy as sp
    k, a0, koff0, L = sp.symbols("k a0 koff0 L", positive=True)
    return {"kbar": k / (L * sp.Float(1e-6) * a0 * koff0)}
