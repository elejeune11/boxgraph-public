# Eq. S2 in nondimensional form: F proportional to V; the prefactor is not stated for Fig. S2 (entered as 1).


def run(inputs, settings):
    return {"F": inputs["V"]}


def symbolic():
    import sympy as sp
    V = sp.symbols("V", positive=True)
    return {"F": V}
