def run(inputs, settings):
    return {"dE": inputs["E_high"] - inputs["E_low"]}


def symbolic():
    import sympy as sp
    E_high, E_low = sp.symbols("E_high E_low")
    return {"dE": E_high - E_low}
