def run(inputs, settings):
    return {"n": inputs["n_pyr"] + inputs["n_int"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("n_pyr n_int", positive=True)
    return {"n": a + b}
