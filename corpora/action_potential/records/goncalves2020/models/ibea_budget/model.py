def run(inputs, settings):
    return {"n": inputs["G"] * inputs["O"]}


def symbolic():
    import sympy as sp
    G, O = sp.symbols("G O", positive=True)
    return {"n": G * O}
