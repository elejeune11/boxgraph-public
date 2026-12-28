# kT/q in mV from the absolute temperature in K (exact SI constants).
K_B = 1.380649e-23  # J/K
Q_E = 1.602176634e-19  # C


def run(inputs, settings):
    return {"kTq": K_B * inputs["T"] / Q_E * 1e3}


def symbolic():
    import sympy as sp
    T = sp.symbols("T", positive=True)
    return {"kTq": sp.Rational(1380649, 10**29) * T / sp.Rational(1602176634, 10**28) * 1000}
