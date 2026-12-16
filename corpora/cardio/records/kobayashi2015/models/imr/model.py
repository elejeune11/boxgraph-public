def run(inputs, settings):
    # mmHg x s -> mmHg s
    return {"IMR": inputs["Pd"] * inputs["Tmn"]}


def symbolic():
    import sympy as sp
    Pd, Tmn = sp.symbols("Pd Tmn", positive=True)
    return {"IMR": Pd * Tmn}
