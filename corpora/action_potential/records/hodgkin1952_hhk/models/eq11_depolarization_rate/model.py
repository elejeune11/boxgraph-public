def run(inputs, settings):
    # Eq. 11: dV/dt = -Ii/CM; uA/cm2 / (uF/cm2) = V/s. Depolarization rate = -dV/dt.
    dVdt = -inputs["Ii"] / inputs["Cm"]
    return {"rate": -dVdt}


def symbolic():
    import sympy as sp
    Ii, Cm = sp.symbols("Ii Cm", positive=True)
    return {"rate": Ii / Cm}
