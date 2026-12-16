def run(inputs, settings):
    return {"N": inputs["n1"] + inputs["n2"] + inputs["n3"] + inputs["n4"]}


def symbolic():
    import sympy as sp
    n1, n2, n3, n4 = sp.symbols("n1 n2 n3 n4", positive=True)
    return {"N": n1 + n2 + n3 + n4}
