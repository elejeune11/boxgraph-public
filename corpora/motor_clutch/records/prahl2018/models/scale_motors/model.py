# A drug scales the motor number by its multiplier: n_drug = m n.


def run(inputs, settings):
    return {"n_drug": inputs["m"] * inputs["n"]}


def symbolic():
    import sympy as sp
    n, m = sp.symbols("n m", positive=True)
    return {"n_drug": m * n}
