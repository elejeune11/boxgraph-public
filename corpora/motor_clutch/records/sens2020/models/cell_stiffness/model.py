def run(inputs, settings):
    return {"ksigma": inputs["k"] / (inputs["L"] * 1e-6)}


def symbolic():
    import sympy as sp
    k, L = sp.symbols("k L", positive=True)
    return {"ksigma": k / (L * sp.Float(1e-6))}
