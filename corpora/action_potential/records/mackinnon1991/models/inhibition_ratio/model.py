"""Fold increase of the inhibition constant: K_mut / K_wt."""


def run(inputs, settings):
    return {"ratio": inputs["Kmut"] / inputs["Kwt"]}


def symbolic():
    import sympy as sp

    Kmut, Kwt = sp.symbols("Kmut Kwt", positive=True)
    return {"ratio": Kmut / Kwt}
