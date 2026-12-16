def run(inputs, settings):
    if inputs["Pa"] == 0:
        return {"FFR": None}
    return {"FFR": inputs["Pd"] / inputs["Pa"]}


def symbolic():
    import sympy as sp
    Pd, Pa = sp.symbols("Pd Pa", positive=True)
    return {"FFR": Pd / Pa}
