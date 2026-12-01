# Fold change of the optimal stiffness: ratio of the two optima.


def run(inputs, settings):
    return {"fold": inputs["ks_low"] / inputs["ks_base"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("ks_low ks_base", positive=True)
    return {"fold": a / b}
