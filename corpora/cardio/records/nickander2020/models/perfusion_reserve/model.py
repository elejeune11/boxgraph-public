"""MPR = stress perfusion / rest perfusion."""


def run(inputs, settings):
    return {"MPR": inputs["Q_stress"] / inputs["Q_rest"]}


def symbolic():
    import sympy as sp
    Qs, Qr = sp.symbols("Q_stress Q_rest", positive=True)
    return {"MPR": Qs / Qr}
