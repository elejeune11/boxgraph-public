def run(inputs, settings):
    return {"n": inputs["n1"] + inputs["n2"]}


def symbolic():
    import sympy as sp
    n1, n2 = sp.symbols("n1 n2", positive=True)
    return {"n": n1 + n2}
