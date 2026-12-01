# Eq. 14: k = E A / L0 (N/m^2 * m^2 / m = N/m).


def run(inputs, settings):
    return {"k": inputs["E"] * inputs["A"] / inputs["L0"]}


def symbolic():
    import sympy as sp
    E, A, L0 = sp.symbols("E A L0", positive=True)
    return {"k": E * A / L0}
