def run(inputs, settings):
    return {"n": inputs["n_scen"] * inputs["n_time"] * inputs["n_var"]}


def symbolic():
    import sympy as sp
    a, b, c = sp.symbols("n_scen n_time n_var", positive=True)
    return {"n": a * b * c}
