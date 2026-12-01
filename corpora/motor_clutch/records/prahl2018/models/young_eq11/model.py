# Eq. 11: E = EI / I (N m^2 / m^4 = N/m^2).


def run(inputs, settings):
    return {"E": inputs["EI"] / inputs["I"]}


def symbolic():
    import sympy as sp
    EI, I = sp.symbols("EI I", positive=True)
    return {"E": EI / I}
