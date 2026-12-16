def run(inputs, settings):
    return {"FFR": inputs["Pd"] / inputs["Pa"]}


def symbolic():
    import sympy as sp
    Pd, Pa = sp.symbols("Pd Pa", positive=True)
    return {"FFR": Pd / Pa}
