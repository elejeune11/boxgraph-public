def run(inputs, settings):
    return {"Kbind": inputs["E"] / inputs["Kin"] - 1}


def symbolic():
    import sympy as sp
    E, Kin = sp.symbols("E Kin", positive=True)
    return {"Kbind": E / Kin - 1}
