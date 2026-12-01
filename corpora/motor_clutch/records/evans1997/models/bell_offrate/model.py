import math


def run(inputs, settings):
    return {"nu": inputs["omega0"] * math.exp(-(inputs["Eb"] - inputs["f"] * inputs["xb"]) / inputs["kT"])}


def symbolic():
    import sympy as sp
    omega0, Eb, f, xb, kT = sp.symbols("omega0 Eb f xb kT", positive=True)
    return {"nu": omega0 * sp.exp(-(Eb - f * xb) / kT)}
