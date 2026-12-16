def run(inputs, settings):
    return {"n": inputs["n_art"] + inputs["n_cap"] + inputs["n_ven"]}


def symbolic():
    import sympy as sp
    a, c, v = sp.symbols("n_art n_cap n_ven", positive=True)
    return {"n": a + c + v}
