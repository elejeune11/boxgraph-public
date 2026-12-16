def run(inputs, settings):
    return {"points": inputs["T"] + 1.0}


def symbolic():
    import sympy as sp
    T = sp.symbols("T", positive=True)
    return {"points": T + 1}
