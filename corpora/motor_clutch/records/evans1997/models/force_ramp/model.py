# f = rate * t; t in ps.
def run(inputs, settings):
    return {"f": inputs["rate"] * inputs["t"] * 1e-12}


def symbolic():
    import sympy as sp
    rate, t = sp.symbols("rate t", positive=True)
    return {"f": rate * t / 10**12}
