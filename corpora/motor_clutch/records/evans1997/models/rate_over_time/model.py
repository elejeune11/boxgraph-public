# rate = f/t; t in ps.
def run(inputs, settings):
    return {"rate": inputs["f"] / (inputs["t"] * 1e-12)}


def symbolic():
    import sympy as sp
    f, t = sp.symbols("f t", positive=True)
    return {"rate": f / t * 10**12}
