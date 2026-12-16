def run(inputs, settings):
    return {"ratio": inputs["Pd"] / inputs["Pa"]}


def symbolic():
    import sympy as sp
    Pd, Pa = sp.symbols("Pd Pa", positive=True)
    return {"ratio": Pd / Pa}
