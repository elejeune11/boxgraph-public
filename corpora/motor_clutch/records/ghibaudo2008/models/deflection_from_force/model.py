# nN / (nN/um) = um = 1000 nm


def run(inputs, settings):
    return {"dx": inputs["F"] / inputs["k"] * 1000.0}


def symbolic():
    import sympy as sp
    F, k = sp.symbols("F k", positive=True)
    return {"dx": F / k * 1000}
