# nN/um * nm = 1e-3 nN


def run(inputs, settings):
    return {"F": inputs["k"] * inputs["dx"] * 1e-3}


def symbolic():
    import sympy as sp
    k, dx = sp.symbols("k dx", positive=True)
    return {"F": k * dx / 1000}
