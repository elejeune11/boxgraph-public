"""Eq. 1, FD = xi v + kappa sum_i q_i x_i, solved for the instantaneous speed v."""


def run(inputs, settings):
    return {"v": (inputs["FD"] - inputs["Fel"]) / inputs["xi"]}   # pN / (pN s/nm) = nm/s


def symbolic():
    import sympy as sp
    FD, xi, Fel = sp.symbols("FD xi Fel", positive=True)
    return {"v": (FD - Fel) / xi}
