def run(inputs, settings):
    return {"n_defined": inputs["n_total"] * (1.0 - inputs["P_fail"] / 100.0)}


def symbolic():
    import sympy as sp
    n, p = sp.symbols("n_total P_fail", positive=True)
    return {"n_defined": n * (1 - p / 100)}
