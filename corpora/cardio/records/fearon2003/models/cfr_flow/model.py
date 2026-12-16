def run(inputs, settings):
    return {"CFR": inputs["Q_hyp"] / inputs["Q_rest"]}


def symbolic():
    import sympy as sp
    Q_hyp, Q_rest = sp.symbols("Q_hyp Q_rest", positive=True)
    return {"CFR": Q_hyp / Q_rest}
