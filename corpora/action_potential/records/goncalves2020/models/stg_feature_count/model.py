def run(inputs, settings):
    return {"total": inputs["n_base"] + inputs["n_added"]}


def symbolic():
    import sympy as sp
    n_base, n_added = sp.symbols("n_base n_added", positive=True)
    return {"total": n_base + n_added}
