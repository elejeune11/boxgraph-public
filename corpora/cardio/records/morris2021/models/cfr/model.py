def run(inputs, settings):
    return {"CFR": inputs["Q_hyp"] / inputs["Q_bl"]}


def symbolic():
    import sympy as sp
    Qh, Qb = sp.symbols("Q_hyp Q_bl", positive=True)
    return {"CFR": Qh / Qb}
