def run(inputs, settings):
    return {"C": inputs["Cm"] * inputs["A"]}


def symbolic():
    import sympy as sp
    Cm, A = sp.symbols("Cm A", positive=True)
    return {"C": Cm * A}
