import math


def run(inputs, settings):
    return {"h": math.sqrt(inputs["A1"] * (1 - inputs["E"]) + inputs["E"] * inputs["N2"] / inputs["Iin"])}


def symbolic():
    import sympy as sp
    A1, E, N2, Iin = sp.symbols("A1 E N2 Iin", positive=True)
    return {"h": sp.sqrt(A1 * (1 - E) + E * N2 / Iin)}
