def run(inputs, settings):
    return {"v": inputs["L"] / inputs["t"]}


def symbolic():
    import sympy as sp
    L, t = sp.symbols("L t", positive=True)
    return {"v": L / t}
