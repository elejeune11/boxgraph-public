def run(inputs, settings):
    return {"ratio": inputs["Lp"] / inputs["Lf"]}


def symbolic():
    import sympy as sp
    Lp, Lf = sp.symbols("Lp Lf", positive=True)
    return {"ratio": Lp / Lf}
