"""Supp. eqns 5 and 12: F = kappa v/koff per bound clutch; Ftot = Cb kappa v/koff.
pN/nm * nm/s / (1/s) = pN."""


def run(inputs, settings):
    F = inputs["kappa"] * inputs["v"] / inputs["koff"]
    return {"F": F, "Ftot": inputs["Cb"] * F}


def symbolic():
    import sympy as sp
    Cb, kappa, v, koff = sp.symbols("Cb kappa v koff", positive=True)
    F = kappa * v / koff
    return {"F": F, "Ftot": Cb * F}
