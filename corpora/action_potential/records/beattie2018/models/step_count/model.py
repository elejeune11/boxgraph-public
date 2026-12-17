"""Appendix B1.4: a protocol whose V_step runs from V_first to V_last in steps of dV has
(V_last - V_first)/dV + 1 sweeps."""


def run(inputs, settings):
    return {"n": (inputs["V_last"] - inputs["V_first"]) / inputs["dV"] + 1.0}


def symbolic():
    import sympy as sp
    v0, v1, dv = sp.symbols("V_first V_last dV", real=True)
    return {"n": (v1 - v0) / dv + 1}
