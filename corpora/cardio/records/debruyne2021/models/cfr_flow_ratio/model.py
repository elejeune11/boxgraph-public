def run(inputs, settings):
    return {"CFR": inputs["Qmax"] / inputs["Qrest"]}


def symbolic():
    import sympy as sp
    Qmax, Qrest = sp.symbols("Qmax Qrest", positive=True)
    return {"CFR": Qmax / Qrest}
