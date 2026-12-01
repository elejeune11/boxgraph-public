def run(inputs, settings):
    return {"rf0": inputs["fbeta"] * inputs["inv_toff"]}


def symbolic():
    import sympy as sp
    inv_toff, fbeta = sp.symbols("inv_toff fbeta", positive=True)
    return {"rf0": fbeta * inv_toff}
