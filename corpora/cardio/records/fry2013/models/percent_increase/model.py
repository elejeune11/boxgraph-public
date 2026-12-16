# Percent increase from n0 to n1.


def run(inputs, settings):
    return {"increase": 100.0 * (inputs["n1"] / inputs["n0"] - 1.0)}


def symbolic():
    import sympy as sp
    n0, n1 = sp.symbols("n0 n1", positive=True)
    return {"increase": 100 * (n1 / n0 - 1)}
