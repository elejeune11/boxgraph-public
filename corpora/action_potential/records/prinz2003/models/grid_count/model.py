def run(inputs, settings):
    return {"N": inputs["n"] ** inputs["d"]}


def symbolic():
    import sympy as sp
    n, d = sp.symbols("n d", positive=True)
    return {"N": n ** d}
