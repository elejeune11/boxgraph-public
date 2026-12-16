def run(inputs, settings):
    return {"ratio": inputs["Lp"] / inputs["Ls"]}


def symbolic():
    import sympy as sp
    Lp, Ls = sp.symbols("Lp Ls", positive=True)
    return {"ratio": Lp / Ls}
