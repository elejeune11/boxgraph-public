def run(inputs, settings):
    return {"n_comb": inputs["n_values"] ** inputs["n_dims"]}


def symbolic():
    import sympy as sp
    n, d = sp.symbols("n_values n_dims", positive=True)
    return {"n_comb": n ** d}
