"""Eq. 1: the sum of the three amplitudes, and the lowest and highest potentials the sum of sines can reach."""


def run(inputs, settings):
    s = inputs["A1"] + inputs["A2"] + inputs["A3"]
    return {"A_sum": s, "V_lower": inputs["V0"] - s, "V_upper": inputs["V0"] + s}


def symbolic():
    import sympy as sp
    a1, a2, a3, v0 = sp.symbols("A1 A2 A3 V0")
    return {"A_sum": a1 + a2 + a3, "V_lower": v0 - (a1 + a2 + a3), "V_upper": v0 + (a1 + a2 + a3)}
