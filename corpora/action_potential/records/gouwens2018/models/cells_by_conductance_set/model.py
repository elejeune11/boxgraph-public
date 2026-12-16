def run(inputs, settings):
    return {"n_total": inputs["n_B_only"] + inputs["n_A_only"] + inputs["n_both"]}


def symbolic():
    import sympy as sp
    a, b, c = sp.symbols("n_B_only n_A_only n_both", positive=True)
    return {"n_total": a + b + c}
