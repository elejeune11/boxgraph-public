def run(inputs, settings):
    return {"n_total": inputs["n_stage1"] + inputs["n_added"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("n_stage1 n_added", positive=True)
    return {"n_total": a + b}
