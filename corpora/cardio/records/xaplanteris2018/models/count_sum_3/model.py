def run(inputs, settings):
    return {"N": inputs["n1"] + inputs["n2"] + inputs["n3"]}


def symbolic():
    import sympy as sp
    n1, n2, n3 = sp.symbols("n1 n2 n3", positive=True)
    return {"N": n1 + n2 + n3}
