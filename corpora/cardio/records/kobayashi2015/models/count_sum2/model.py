def run(inputs, settings):
    return {"N": inputs["n1"] + inputs["n2"]}


def symbolic():
    import sympy as sp
    n1, n2 = sp.symbols("n1 n2", positive=True)
    return {"N": n1 + n2}
