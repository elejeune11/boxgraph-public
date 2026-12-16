"""Eq. 4: U_mut = K_n / (K_n + [T]). Concentrations in nM."""


def run(inputs, settings):
    Kn, T = inputs["Kn"], inputs["T"]
    return {"Umut": Kn / (Kn + T)}


def symbolic():
    import sympy as sp

    Kn, T = sp.symbols("Kn T", positive=True)
    return {"Umut": Kn / (Kn + T)}
