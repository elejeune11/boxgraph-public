def run(inputs, settings):
    return {"E": inputs["V"] / inputs["d"]}


def symbolic():
    import sympy as sp
    V, d = sp.symbols("V d", positive=True)
    return {"E": V / d}
