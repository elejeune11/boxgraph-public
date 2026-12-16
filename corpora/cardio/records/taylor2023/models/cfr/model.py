# CFR = Q_hyp / Q_bl, both flows in mL/min.
def run(inputs, settings):
    return {"CFR": inputs["Q_hyp"] / inputs["Q_bl"]}


def symbolic():
    import sympy as sp
    Q_hyp, Q_bl = sp.symbols("Q_hyp Q_bl", positive=True)
    return {"CFR": Q_hyp / Q_bl}
