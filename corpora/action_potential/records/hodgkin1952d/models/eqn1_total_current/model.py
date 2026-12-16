# Eqn. (1), p. 505: I = CM dV/dt + Ii, inward current positive, V the displacement from rest
# (depolarization negative). Solved for -dV/dt = (Ii - I)/CM; uA/cm2 / (uF/cm2) = V/s.


def run(inputs, settings):
    return {"rate": (inputs["Ii"] - inputs["I"]) / inputs["CM"]}


def symbolic():
    import sympy as sp
    I, Ii, CM = sp.symbols("I Ii CM", positive=True)
    return {"rate": (Ii - I) / CM}
