def run(inputs, settings):
    return {"n_both": inputs["n_chose_A"] + inputs["n_chose_B"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("n_chose_A n_chose_B", positive=True)
    return {"n_both": a + b}
