def run(inputs, settings):
    return {"d": inputs["n_series"] * inputs["n_points"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("n_series n_points", positive=True)
    return {"d": a * b}
